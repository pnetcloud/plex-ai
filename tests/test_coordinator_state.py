"""Read-only validation of bounded coordinator session state."""

import copy
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/plex-setup/scripts/check_coordinator_state.py"
TEMPLATE = ROOT / "skills/plex/assets/coordinator-state.template"
SPEC = importlib.util.spec_from_file_location("plex_coordinator_state", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def outcome(identifier, **overrides):
    item = {
        "id": identifier,
        "goal": "Finish the approved outcome",
        "reference": f"/tasks/{identifier}",
        "owner": "coordinator",
        "authorization": "user request",
        "priority": "normal",
        "next_action": "Continue the assigned work",
        "blocker": "",
        "resume_condition": "",
    }
    item.update(overrides)
    return item


def decision(identifier, **overrides):
    item = {
        "id": identifier,
        "decision": "Keep the accepted priority",
        "authority": "user",
        "reference": f"/tasks/{identifier}",
    }
    item.update(overrides)
    return item


def completed(identifier, **overrides):
    item = {
        "id": identifier,
        "goal": "Finish the approved outcome",
        "reference": f"/tasks/{identifier}",
        "owner": "coordinator",
        "authorization": "user request",
        "priority": "normal",
        "result_reference": f"/results/{identifier}",
    }
    item.update(overrides)
    return item


def state():
    return {
        "version": 1,
        "session_id": "session-123",
        "primary_id": "main",
        "active": [outcome("main", priority="primary")],
        "queued": [],
        "paused": [],
        "recently_completed": [],
        "decisions": [],
    }


class CoordinatorStateTests(unittest.TestCase):
    def setUp(self):
        self.value, errors = MODULE.load_bytes(TEMPLATE.read_bytes())
        self.assertEqual(errors, [])

    def invalid(self, value, needle=None):
        errors = MODULE.validate(value)
        self.assertTrue(errors, value)
        if needle:
            self.assertTrue(any(needle in error for error in errors), errors)

    def test_credential_values_never_reach_output_or_migration(self):
        value = state()
        for prefix in ("Bearer ", "ghp_", "https://user:", "api_key="):
            secret = prefix + "x" * 24 + "@example.org"
            value["active"][0]["reference"] = secret
            for raw in (json.dumps(value), MODULE.render_markdown(value)):
                decoded, errors = MODULE.load_bytes(raw.replace("x" * 24, r"\u0078" * 24).encode())
                self.assertIsNone(decoded)
                self.assertIn("credential", errors[0])
                self.assertNotIn(secret, str(errors))
        value["active"][0]["reference"] = "Read API_KEY from the host secret store"
        self.assertEqual(MODULE.validate_bytes(json.dumps(value).encode()), [])

    def test_malformed_state_does_not_echo_input(self):
        errors = MODULE.validate_bytes(b"# Plex coordinator state\n## confidential-input")
        self.assertTrue(errors)
        self.assertNotIn("confidential-input", str(errors))

    def test_workspace_scope_cannot_answer_a_workflow_gate(self):
        policy = (ROOT / "skills/plex/references/interaction.md").read_text()
        self.assertIn("Plex adds no prompt for uncommitted changes alone", policy)
        self.assertIn("for that exact gate", policy)
        self.assertIn("block only dependent work", policy)
        contract = (ROOT / "teams/bmad/workflow-contract.md").read_text()
        self.assertIn("A workspace rule never supplies user consent", contract)
        for file in ("teams/bmad/coordinator.md", "teams/pnet/coordinator.md",
                     "skills/plex-setup/assets/AGENTS.md.template"):
            text = (ROOT / file).read_text()
            self.assertNotIn("dirty-tree authorization", text)
            self.assertNotIn("pass that authorization", text)

    def test_template_is_valid_and_validation_is_read_only(self):
        before = TEMPLATE.read_bytes()
        self.assertEqual(MODULE.validate(self.value), [])
        self.assertEqual(TEMPLATE.read_bytes(), before)

    def test_markdown_roundtrip_preserves_metadata_references_and_escaped_text(self):
        data = state()
        data["active"][0]["goal"] = 'Verify "quoted" input | 界\n## Paused\n<script>'
        data["paused"] = [outcome('id "quoted"', resume_condition="Accepted evidence arrives")]
        data["recently_completed"] = [completed("done")]
        data["decisions"] = [decision("slots", active_limit=2)]
        rendered = MODULE.render_markdown(data).encode("utf-8")
        value, errors = MODULE.load_bytes(rendered)
        self.assertEqual(errors, [])
        self.assertEqual(value, data)
        legacy, errors = MODULE.load_bytes(json.dumps(data).encode("utf-8"))
        self.assertEqual(errors, [])
        self.assertEqual(legacy, value)
        self.assertEqual(MODULE.render_markdown(value).encode("utf-8"), rendered)

    def test_markdown_rejects_ambiguous_fields_sections_and_item_identity(self):
        text = MODULE.render_markdown(state())
        cases = [
            text.replace('# Plex coordinator state', '# Another format', 1),
            text.replace('- **version:** 1', '- **version:** 1\n- **version:** 1', 1),
            text + '\n## Active\n',
            text + '\n## Unknown\n',
            text.replace('## Active', '### "orphan"\n## Active', 1),
            text.replace('### "main"', '- **goal:** "orphan"\n### "main"', 1),
            text.replace('### "main"', '### 3', 1),
            text.replace('- **owner:** "coordinator"', '- **id:** "other"', 1),
            text.replace('- **owner:** "coordinator"', '- **owner:** {"x": 1, "x": 2}', 1),
            text + '\nUnstructured notes\n',
            text.replace('- **version:** 1', '- **version:** true', 1),
            text.replace('## Paused', '', 1),
        ]
        for invalid in cases:
            with self.subTest(text=invalid):
                self.assertTrue(MODULE.validate_bytes(invalid.encode("utf-8")))
        duplicate = state()
        duplicate["queued"].append(outcome("main"))
        self.assertTrue(MODULE.validate_bytes(MODULE.render_markdown(duplicate).encode("utf-8")))

    def test_markdown_cli_conversion_does_not_write_or_hide_invalid_state(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            source = root / "session-123.json"
            before = json.dumps(state()).encode("utf-8")
            source.write_bytes(before)
            result = subprocess.run([sys.executable, str(SCRIPT), str(source), "--markdown"],
                                    capture_output=True, cwd=temp)
            self.assertEqual(result.returncode, 0, result.stderr)
            converted, errors = MODULE.load_bytes(result.stdout)
            self.assertEqual(errors, [])
            self.assertEqual(converted, state())
            self.assertEqual(source.read_bytes(), before)
            self.assertEqual(list(root.iterdir()), [source])
            source.write_text('# Plex coordinator state\n## Unknown\n')
            before = source.read_bytes()
            result = subprocess.run([sys.executable, str(SCRIPT), str(source), "--markdown"],
                                    capture_output=True, cwd=temp)
            self.assertEqual(result.returncode, 1)
            self.assertEqual(json.loads(result.stdout)["status"], "invalid")
            self.assertEqual(source.read_bytes(), before)

    def test_migrated_legacy_path_redirects_only_to_the_same_session(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            legacy = root / "session-123.json"
            markdown = legacy.with_suffix(".md")
            markdown.write_text(MODULE.render_markdown(state()))
            self.assertEqual(MODULE.load_file(legacy), (state(), []))
            result = subprocess.run([sys.executable, str(SCRIPT), str(legacy)],
                                    capture_output=True, cwd=temp)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["canonical_path"], str(markdown))
            self.assertFalse(legacy.exists())
            wrong = root / "another-session.md"
            wrong.write_text(markdown.read_text())
            self.assertTrue(MODULE.validate_file(wrong))
            self.assertTrue(MODULE.validate_file(wrong.with_suffix(".json")))
            wrong.with_suffix(".json").write_text(json.dumps(state()))
            self.assertTrue(MODULE.validate_file(wrong.with_suffix(".json")))

    def test_private_work_ignore_rule_covers_session_state(self):
        with tempfile.TemporaryDirectory() as temp:
            repo = Path(temp)
            subprocess.run(["git", "init", "-q", str(repo)], check=True)
            work = repo / ".plex/work"
            work.mkdir(parents=True)
            ignore = work / ".gitignore"
            ignore.write_text("# coordinator-owned private state\n*\n", encoding="utf-8")
            state_file = work / "session-1.json"
            state_file.write_text("{}\n", encoding="utf-8")
            result = subprocess.run(
                ["git", "-C", str(repo), "check-ignore", "-q", "--no-index",
                 ".plex/work/session-1.json"],
                capture_output=True,
            )
            self.assertEqual(result.returncode, 0, result.stderr.decode())

    def test_shared_lifecycle_contract_covers_continuation_edges(self):
        reference = " ".join(
            (ROOT / "skills/plex/references/coordinator-state.md").read_text().split()
        )
        checks = (
            "A related followup amends its existing outcome and assignment.",
            "Record an unrelated request in `queued` without dispatch.",
            "When it becomes active, root chooses the route",
            "Follow explicit user priorities and supersession decisions.",
            "Compact at substantive transitions and before context compaction.",
            "hand off its result reference to the canonical",
            "Workers receive only their assigned goal, inputs and constraints",
        )
        for statement in checks:
            with self.subTest(statement=statement):
                self.assertIn(statement, reference)

    def test_root_task_classification_uses_one_shared_routing_contract(self):
        reference = " ".join(
            (ROOT / "skills/plex/references/task-flows.md").read_text().split()
        )
        for task_class in ("`execution-ready`", "`product-ux`", "`architecture`", "`diagnosis`"):
            self.assertIn(task_class, reference)
        self.assertIn("unresolved decision about boundaries", reference)
        self.assertIn("change stays within a known component/boundary", reference)
        self.assertIn("shared interfaces, data ownership or invariants", reference)
        self.assertIn("Missing documentation alone is insufficient", reference)
        self.assertIn("Root selects the class and required role order", reference)
        self.assertIn("Dispatch ready work directly", reference)
        self.assertNotIn("coordinator → PM intake", reference)
        self.assertIn("A technical plan alone needs no PO gate", reference)

    def test_structure_primary_and_item_ids_are_checked(self):
        for value in (None, [], "state", 1):
            with self.subTest(value=value):
                self.invalid(value)
        for change in (
            lambda data: data.pop("active"),
            lambda data: data.update(extra=True),
            lambda data: data.update(version=True),
            lambda data: data.update(primary_id="missing"),
            lambda data: data["queued"].append(outcome("main")),
            lambda data: data["active"].append({"id": "incomplete"}),
        ):
            data = state()
            change(data)
            with self.subTest(data=data):
                self.invalid(data)

    def test_count_limits_and_recorded_active_limit_override(self):
        data = state()
        data["active"].append(outcome("second"))
        self.assertEqual(MODULE.validate(data), [])
        data["active"].append(outcome("third"))
        self.invalid(data, "active")
        data["decisions"] = [decision("limit", active_limit=3)]
        self.assertEqual(MODULE.validate(data), [])
        data["decisions"][0]["authority"] = "coordinator"
        self.invalid(data, "active_limit")
        data["decisions"][0].update(authority="user", active_limit=2)
        self.invalid(data, "active_limit")

        for field, allowed in (("queued", 8), ("paused", 8), ("recently_completed", 4),
                               ("decisions", 16)):
            data = state()
            if field == "paused":
                data[field] = [outcome(f"paused-{i}", resume_condition="resume after blocker clears")
                               for i in range(allowed)]
            elif field == "recently_completed":
                data[field] = [completed(f"done-{i}")
                               for i in range(allowed)]
            elif field == "decisions":
                data[field] = [decision(f"decision-{i}") for i in range(allowed)]
            else:
                data[field] = [outcome(f"queued-{i}") for i in range(allowed)]
            self.assertEqual(MODULE.validate(data), [], field)
            if field == "paused":
                data[field].append(outcome("paused-over", resume_condition="resume later"))
            elif field == "recently_completed":
                data[field].append(completed("done-over"))
            elif field == "decisions":
                data[field].append(decision("decision-over"))
            else:
                data[field].append(outcome("queued-over"))
            self.invalid(data, field)

    def test_paused_commitments_and_completed_results_need_references(self):
        data = state()
        data["paused"] = [outcome("paused-1")]
        self.invalid(data, "resume_condition")
        data["paused"][0]["resume_condition"] = "resume after approval"
        self.assertEqual(MODULE.validate(data), [])
        data["recently_completed"] = [completed("done-1", result_reference="")]
        self.invalid(data, "result_reference")

    def test_string_limits_count_unicode_characters(self):
        data = state()
        data["active"][0]["goal"] = "界" * 1024
        self.assertEqual(MODULE.validate(data), [])
        data["active"][0]["goal"] += "界"
        self.invalid(data, "goal")

        data = state()
        data["session_id"] = "s" * 512
        data["active"][0]["authorization"] = "a" * 512
        data["active"][0]["priority"] = "p" * 512
        data["active"][0]["reference"] = "界" * 512
        self.assertEqual(MODULE.validate(data), [])
        for field, value in (("session_id", "s" * 513),
                             ("authorization", "a" * 513),
                             ("priority", "p" * 513),
                             ("reference", "界" * 513)):
            invalid = copy.deepcopy(data)
            if field == "session_id":
                invalid[field] = value
            else:
                invalid["active"][0][field] = value
            with self.subTest(field=field):
                self.invalid(invalid, field)

        data = state()
        data["active"][0]["id"] = data["primary_id"] = "i" * 64
        data["active"][0]["owner"] = "o" * 512
        data["active"][0]["next_action"] = "n" * 256
        data["active"][0]["blocker"] = "b" * 256
        data["active"][0]["resume_condition"] = "r" * 256
        data["active"][0]["reference"] = "é" * 512
        self.assertEqual(MODULE.validate(data), [])
        for field, value, needle in (("id", "i" * 65, "id"),
                                     ("owner", "o" * 513, "owner"),
                                     ("next_action", "n" * 257, "next_action"),
                                     ("blocker", "b" * 257, "blocker"),
                                     ("resume_condition", "r" * 257, "resume_condition"),
                                     ("reference", "é" * 513, "reference")):
            invalid = copy.deepcopy(data)
            invalid["active"][0][field] = value
            if field == "id":
                invalid["primary_id"] = value
            with self.subTest(field=field):
                self.invalid(invalid, needle)

    def test_compacted_state_keeps_canonical_refs_and_paused_resume(self):
        original = state()
        original["active"].extend((outcome("active-2"), outcome("active-3")))
        original["queued"] = [outcome("queued-1", next_action="Check readiness before routing")]
        original["paused"] = [outcome("paused-1", resume_condition="resume after the data repair",
                                       reference="https://tracker.example/paused-1")]
        original["decisions"] = [
            decision("priority-1", reference="https://tracker.example/decision-1"),
            decision("limit-1", active_limit=3,
                     reference="https://tracker.example/active-limit-1"),
        ]
        compacted = copy.deepcopy(original)
        compacted["active"][0]["goal"] = "Complete the approved outcome; see /tasks/main"
        compacted["queued"][0]["goal"] = "Review queued request; see /tasks/queued-1"
        self.assertEqual(MODULE.validate(compacted), [])
        self.assertTrue(compacted["active"][0]["goal"])
        self.assertEqual(compacted["active"][0]["authorization"],
                         original["active"][0]["authorization"])
        self.assertEqual(compacted["paused"][0]["id"], original["paused"][0]["id"])
        self.assertEqual(compacted["paused"][0]["resume_condition"],
                         original["paused"][0]["resume_condition"])
        self.assertEqual(compacted["paused"][0]["reference"], original["paused"][0]["reference"])
        self.assertEqual(compacted["decisions"], original["decisions"])

    def test_readable_checkpoint_keeps_long_handles_and_more_than_eight_decisions(self):
        data = state()
        owner = "/root/plex_dev_" + "bounded_implementation_" * 4
        data["active"][0]["owner"] = owner
        data["decisions"] = [decision(f"decision-{i}", decision="Accepted scope: " + "x" * 450,
                                      reference=f"/workspace/tasks/decision-{i}.md#" + "a" * 64)
                             for i in range(16)]
        raw = (json.dumps(data, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
        self.assertGreater(len(raw), 8192)
        self.assertEqual(MODULE.validate_bytes(raw), [])
        self.assertEqual(json.loads(raw)["active"][0]["owner"], owner)
        self.assertEqual(len(json.loads(raw)["decisions"]), 16)

    def test_utf8_byte_limit_and_cli_are_read_only(self):
        raw = json.dumps(state(), ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        exact = raw + b" " * (32768 - len(raw))
        self.assertEqual(MODULE.validate_bytes(exact), [])
        self.assertTrue(any("32768" in error for error in MODULE.validate_bytes(exact + b" ")))
        self.assertTrue(MODULE.validate_bytes(b"{\xff"))
        self.assertTrue(MODULE.validate_bytes(b'{"version":1,"version":1}'))
        deeply_nested = b"[" * 1100 + b"0" + b"]" * 1100
        recursion_errors = MODULE.validate_bytes(deeply_nested)
        self.assertTrue(recursion_errors, "deeply nested JSON must return a validation error")
        with patch.object(MODULE.json, "loads", side_effect=RecursionError("nested input")):
            recursion_errors = MODULE.validate_bytes(b"{}")
        self.assertTrue(any("invalid state JSON:" in error for error in recursion_errors),
                        recursion_errors)

        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "session-123.json"
            path.write_bytes(exact)
            before = path.read_bytes()
            result = subprocess.run([sys.executable, str(SCRIPT), str(path)],
                                    text=True, capture_output=True, cwd=temp)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "valid")
            self.assertEqual(path.read_bytes(), before)
            self.assertEqual(list(Path(temp).iterdir()), [path])
            path.write_bytes(exact + b" ")
            before = path.read_bytes()
            result = subprocess.run([sys.executable, str(SCRIPT), str(path)],
                                    text=True, capture_output=True, cwd=temp)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "invalid")
            self.assertEqual(path.read_bytes(), before)
            path.write_bytes(deeply_nested)
            result = subprocess.run([sys.executable, str(SCRIPT), str(path)],
                                    text=True, capture_output=True, cwd=temp)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertEqual(json.loads(result.stdout)["status"], "invalid")


if __name__ == "__main__":
    unittest.main()
