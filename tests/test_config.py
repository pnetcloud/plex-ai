"""Configuration resolution, deterministic role rendering, check and apply lifecycle tests."""

import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/plex-setup/scripts/resolve_config.py"
SPEC = importlib.util.spec_from_file_location("plex_config", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
resolve = MODULE.resolve
render_host_roles = MODULE.render_host_roles
check_project = MODULE.check_project
apply_project = MODULE.apply_project


class ConfigTests(unittest.TestCase):
    def test_legacy_bindings_are_limited_to_packaged_role_skills(self):
        for process, role, names in [
            ("plain", "dev", ["custom-dev"]),
            ("bmad", "architect", ["bmad-agent-architect", "custom-arch-skill"]),
            ("bmad", "dev", ["bmad-agent-dev", "bmad-agent-pm"]),
            ("bmad", "dev", ["bmad-agent-dev", "other.\nNew instruction"]),
        ]:
            with self.subTest(names=names), self.assertRaisesRegex(ValueError, "skills"):
                resolve({"process": process, "roles": [role], "skills": {role: names}})


    def test_legacy_presets_cannot_add_workflows_or_assign_them_as_bindings(self):
        config = {"process": "bmad", "roles": ["dev"], "skills": {"dev": ["bmad-agent-dev"]}}
        for name in ("bmad-build", "new-workflow"):
            with self.subTest(name=name):
                with self.assertRaisesRegex(ValueError, "workflows"):
                    resolve({**config, "workflows": {"dev": [{"skill": name, "description": "Injected"}]}})
                with self.assertRaisesRegex(ValueError, "skills.dev"):
                    resolve({**config, "skills": {"dev": ["bmad-agent-dev", name]}})

    def test_refresh_adds_native_devops_without_bmad_binding_or_other_role_writes(self):
        original = MODULE.named_file
        for team in ("pnet", "bmad"):
            for host in MODULE.HOSTS:
                with self.subTest(team=team, host=host), tempfile.TemporaryDirectory() as temp:
                    root = Path(temp)
                    def old_team(directory, name, team_name=None):
                        result = original(directory, name, team_name)
                        if directory == "teams" and name == team:
                            result = {**result, "roles": [role for role in result["roles"] if role != "devops"]}
                        return result
                    with patch.object(MODULE, "named_file", side_effect=old_team):
                        apply_project(root, host, team=team, model_profile="pro-plus")
                    devops = root / MODULE.host_role_relpath(host, "devops")
                    self.assertFalse(devops.exists())
                    result = apply_project(root, host)
                    self.assertEqual(result["written_roles"], ["devops"])
                    self.assertTrue(devops.exists())
                    resolved = resolve({"team": team, "model_profile": "pro-plus"})
                    self.assertNotIn("devops", resolved["skills"])
                    self.assertNotIn("devops", resolved["workflows"])
                    self.assertEqual(check_project(root, host)["status"], "in_sync")
                    self.assertEqual(apply_project(root, host)["written_roles"], [])

    def test_interaction_defaults_validation_and_preset_round_trip(self):
        for team in ("pnet", "bmad"):
            resolved = resolve({"team": team})
            self.assertEqual(resolved["interaction"], "balanced")
            self.assertNotIn("coordinator_token_budget", resolved)
            self.assertNotIn("subagent_token_budget", resolved)
            for mode in MODULE.INTERACTIONS:
                original = {"team": team, "interaction": mode}
                text = MODULE.build_preset_toml(original, model_profile="plus")
                self.assertEqual(tomllib.loads(text)["interaction"], mode)
                self.assertEqual(resolve(tomllib.loads(text))["interaction"], mode)
                changed = MODULE.build_preset_toml(original, interaction="auto")
                self.assertEqual(tomllib.loads(changed)["interaction"], "auto")
        for value in ("autonomous", "", True, [], None):
            with self.subTest(value=value), self.assertRaisesRegex(ValueError, "interaction"):
                resolve({"team": "pnet", "interaction": value})

    def test_retired_budget_settings_are_ignored_and_not_generated(self):
        for value in (0, 50000, -1, True, "old", None):
            config = {"team": "pnet", "coordinator_token_budget": value,
                      "subagent_token_budget": value}
            with self.subTest(value=value):
                self.assertEqual(resolve(config), resolve({"team": "pnet"}))
                saved = tomllib.loads(MODULE.build_preset_toml(config))
                self.assertNotIn("coordinator_token_budget", saved)
                self.assertNotIn("subagent_token_budget", saved)

    def test_default_interaction_is_written_for_new_and_legacy_presets(self):
        for host in MODULE.HOSTS:
            with self.subTest(host=host), tempfile.TemporaryDirectory() as temp:
                project = Path(temp).resolve()
                apply_project(project, host)
                preset = project / ".plex/preset.toml"
                config = tomllib.loads(preset.read_text())
                self.assertEqual(config["interaction"], "balanced")
                self.assertNotIn("coordinator_token_budget", config)
                self.assertNotIn("subagent_token_budget", config)
                preset.write_text(preset.read_text().replace('interaction = "balanced"\n', '')
                                  + f'\n[{host}.dev]\nreasoning = "high"\n')
                apply_project(project, host)
                config = tomllib.loads(preset.read_text())
                self.assertEqual(config["interaction"], "balanced")
                self.assertEqual(config[host]["dev"], {"reasoning": "high"})
                self.assertEqual(check_project(project, host)["status"], "in_sync")

    def test_refresh_removes_legacy_budgets_for_all_clients_and_scopes(self):
        for host in MODULE.HOSTS:
            for scope in ("project", "user"):
                with self.subTest(host=host, scope=scope), tempfile.TemporaryDirectory() as temp:
                    project = Path(temp).resolve()
                    with patch.dict("os.environ", {"HOME": str(project), "CODEX_HOME": str(project / ".codex")}):
                        apply_project(project, host, team="pnet", model_profile="plus",
                                      max_agents=7, interaction="auto", scope=scope)
                        root = MODULE.installation_root(project, host, scope)
                        preset = root / ".plex/preset.toml"
                        original = tomllib.loads(preset.read_text())
                        preset.write_text("coordinator_token_budget = 90000\nsubagent_token_budget = 30000\n" + preset.read_text())
                        apply_project(project, host, scope=scope)
                        self.assertEqual(tomllib.loads(preset.read_text()), original)
                        snapshot = tomllib.loads((root / ".plex/resolved.toml").read_text())
                        self.assertNotIn("coordinator_token_budget", snapshot)
                        self.assertNotIn("subagent_token_budget", snapshot)
                        self.assertEqual(check_project(project, host, scope)["status"], "in_sync")
                        before = preset.read_bytes()
                        apply_project(project, host, scope=scope)
                        self.assertEqual(preset.read_bytes(), before)

    def test_apply_interaction_change_preserves_roles_and_survives_team_switch(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp).resolve()
            apply_project(project, "codex", team="pnet")
            before = {p.name: p.read_bytes() for p in (project / ".codex/agents").iterdir()}
            apply_project(project, "codex", interaction="auto")
            self.assertEqual(check_project(project, "codex")["status"], "in_sync")
            self.assertEqual(before, {p.name: p.read_bytes() for p in (project / ".codex/agents").iterdir()})
            self.assertEqual(tomllib.loads((project / ".plex/resolved.toml").read_text())["interaction"], "auto")
            apply_project(project, "codex", team="bmad")
            self.assertEqual(tomllib.loads((project / ".plex/preset.toml").read_text())["interaction"], "auto")
            apply_project(project, "codex", interaction="interactive")
            self.assertEqual(check_project(project, "codex")["resolved"]["interaction"], "interactive")

    def test_team_workflow_catalog_is_resolved_without_eager_skill_activation(self):
        team = tomllib.loads((ROOT / "teams/bmad/team.toml").read_text())
        resolved = resolve({"team": "bmad"})
        self.assertEqual(resolved["workflows"], team["workflows"])
        self.assertEqual(set(resolved["workflows"]), set(team["roles"]) - {"devops"})
        self.assertEqual(resolve({"team": "pnet"})["workflows"], {})
        self.assertEqual(resolved["skills"]["analyst"], ["bmad-agent-analyst"])
        self.assertEqual({item["operation"] for item in resolved["workflows"]["po"]
                          if "operation" in item},
                         {"SPEC", "TICKETS", "REFINE", "BOARD", "VALIDATE", "REPLAN", "STORE"})
        self.assertTrue(all(item["skill"] == "bmad-agent-po" for item in resolved["workflows"]["po"]
                            if "operation" in item))
        self.assertIn("bmad-build-auto", {item["skill"] for item in resolved["workflows"]["dev"]})
        unavailable = {"bmad-spec", "bmad-create-epics-and-stories",
                       "bmad-sprint-planning", "bmad-correct-course"}
        unavailable.update({"bmad-architecture", "bmad-prd", "bmad-ux", "bmad-prfaq", "bmad-product-brief"})
        for role in ("analyst", "pm", "ux", "architect"):
            self.assertIn(resolved["skills"][role][0], {item["skill"] for item in resolved["workflows"][role]})
        catalog_skills = {entry["skill"] for entries in resolved["workflows"].values() for entry in entries}
        self.assertTrue(unavailable.isdisjoint(catalog_skills))
        self.assertIn("bmad-walkthrough", {item["skill"] for item in resolved["workflows"]["dev"]})
        for host in MODULE.HOSTS:
            text = MODULE.render_role(resolved, host, "analyst")
            self.assertNotIn("bmad-product-brief", text)
            self.assertNotIn("bmad-prfaq", text)

    def test_direct_workflow_guidance_renders_only_for_bmad_on_each_host(self):
        bmad = resolve({"team": "bmad"})
        pnet = resolve({"team": "pnet"})
        for host in MODULE.HOSTS:
            for role in bmad["workflows"]:
                with self.subTest(host=host, role=role):
                    text = MODULE.render_role(bmad, host, role)
                    self.assertIn("For a direct standalone workflow assignment", text)
                    self.assertIn("skip the persona/menu activation steps below", text)
                    for skill in bmad["skills"][role]:
                        self.assertIn(skill, text)
            self.assertNotIn("For a direct standalone workflow assignment",
                             MODULE.render_role(pnet, host, "dev"))
            self.assertNotIn("For a direct standalone workflow assignment",
                             MODULE.render_role(bmad, host, "devops"))
            for role, skill in (("pm", "bmad-spec"), ("po", "bmad-create-epics-and-stories"),
                                ("po", "bmad-sprint-planning"), ("po", "bmad-correct-course"),
                                ("dev", "bmad-walkthrough")):
                self.assertNotIn(skill, MODULE.render_role(bmad, host, role))

    def test_invalid_workflow_catalog_is_rejected(self):
        valid = {"skill": "bmad-build", "description": "Implement a change."}
        cases = [
            {"unknown": [valid]}, {"dev": []}, {"dev": "bmad-build"},
            {"dev": [valid, valid]}, {"dev": ["bmad-build"]},
            {"pm": [{"skill": "bmad-spec", "description": "Write a spec."},
                    {"skill": "bmad-spec", "description": "Another description."}]},
            {"dev": [{"skill": "bmad-build", "description": "Run QA.", "operation": "QA"},
                     {"skill": "bmad-build", "description": "Run checks.", "operation": "QA"}]},
            {"dev": [{"skill": "../other", "description": "Change."}]},
            {"dev": [{"skill": "bmad-build", "description": " "}]},
            {"dev": [{**valid, "operation": []}]},
            {"dev": [{**valid, "operation": ""}]},
            {"dev": [{**valid, "extra": True}]},
        ]
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            shutil.copytree(ROOT / "teams", root / "teams")
            team = tomllib.loads((root / "teams/pnet/team.toml").read_text())
            original = MODULE.named_file
            for workflows in cases:
                def named_file(directory, name, team_name=None):
                    if directory == "teams" and name == "pnet":
                        return {**team, "workflows": workflows}
                    return original(directory, name, team_name)
                with self.subTest(workflows=workflows), patch.object(MODULE, "ROOT", root), \
                        patch.object(MODULE, "named_file", side_effect=named_file):
                    with self.assertRaisesRegex(ValueError, "workflows"):
                        resolve({"team": "pnet"})

    def test_catalog_change_requires_snapshot_refresh_without_rewriting_native_roles(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            shutil.copytree(ROOT / "teams", root / "teams")
            project = root / "project"
            project.mkdir()
            with patch.object(MODULE, "ROOT", root):
                apply_project(project, "codex", team="bmad", model_profile="inherit")
                roles_before = {p.name: p.read_bytes() for p in (project / ".codex/agents").iterdir()}
                team_path = root / "teams/bmad/team.toml"
                team_path.write_text(team_path.read_text().replace(
                    "Research a topic or compare options using cited evidence.", "Research with cited sources."))
                self.assertEqual(check_project(project, "codex")["status"], "needs_refresh")
                apply_project(project, "codex")
                self.assertEqual(check_project(project, "codex")["status"], "in_sync")
                self.assertEqual(roles_before, {p.name: p.read_bytes() for p in (project / ".codex/agents").iterdir()})
                snapshot = tomllib.loads((project / ".plex/resolved.toml").read_text())
                self.assertEqual(snapshot["workflows"]["analyst"][0]["description"], "Research with cited sources.")
                self.assertEqual(snapshot["workflows"], tomllib.loads(team_path.read_text())["workflows"])

    def test_shared_tiers_reuse_each_clients_vendor_settings(self):
        for team in ('pnet', 'bmad'):
            for tier in tomllib.loads((ROOT / f'teams/{team}/profiles/openai.toml').read_text())['profiles']:
                shared = resolve({'team':team, 'model_profile':tier})
                for host, vendor in [('codex','openai'), ('claude','anthropic'), ('antigravity','google')]:
                    standalone = resolve({'team':team, 'model_profile':f'{vendor}-{tier}'})
                    self.assertEqual(shared['hosts'][host], standalone['hosts'][host])

    def test_structured_skill_activation_keeps_role_context_and_merges_once(self):
        text = ('Role identity.\n\nSkill activation:\n'
                'Before substantive work, resolve and read these real installed skills '
                'using the host active skill inventory: bmad-agent-dev, bmad-build. '
                'Missing skills are blockers.\n\nWorking mode:\n1. Follow the installed workflow.\n')
        result = MODULE._inject_skill_bindings(text, ['bmad-agent-dev', 'bmad-build', 'custom-check'])
        self.assertTrue(result.startswith('Role identity.\n\nSkill activation:\n'))
        self.assertIn('bmad-agent-dev, bmad-build, custom-check.', result)
        self.assertEqual(result.count('Before substantive work'), 1)
        self.assertTrue(result.endswith('Working mode:\n1. Follow the installed workflow.\n'))
        self.assertEqual(MODULE._inject_skill_bindings(result, ['custom-check']), result)
        self.assertEqual(MODULE._inject_skill_bindings(text, []), text)

    def test_multiline_instructions_round_trip_without_text_changes(self):
        values = ('', 'One line', '\nLeading and trailing\n\n',
                  'First paragraph.\n\nSecond paragraph.',
                  'Quotes: """\nPath: C:\\new\\test\nLiteral: \\n\nРусский 中文 🧭',
                  'Controls: \t\r\b\f\x00\x1f\x7f')
        for value in values:
            with self.subTest(value=value):
                rendered = 'developer_instructions = ' + MODULE.toml_multiline(value)
                self.assertEqual(tomllib.loads(rendered)['developer_instructions'], value)
        for process in ('plain', 'bmad'):
            resolved = resolve({'team': 'pnet' if process == 'plain' else 'bmad'})
            for role, item in render_host_roles(resolved, 'codex').items():
                asset = MODULE.load_role(process, role)
                expected = MODULE._inject_skill_bindings(asset['instructions'],
                                                         resolved['skills'].get(role, []))
                self.assertIn('developer_instructions = """\n', item['content'])
                actual = tomllib.loads(item['content'])['developer_instructions']
                if process == 'bmad' and role in resolved['workflows']:
                    direct_entry_prefix = (
                        "For a persona or menu assignment, use the declared role skill below as the entry and "
                        "follow its activation. For a direct standalone workflow assignment, skip the persona/menu "
                        "activation steps below, resolve only the skill supplied by the coordinator, and follow its "
                        "own entry and return contract; the role binding is not a prerequisite. If both entries name "
                        "the same skill, activate it once. Load only the selected workflow.\n\n"
                    )
                    self.assertEqual(actual, direct_entry_prefix + expected)
                else:
                    self.assertEqual(actual, expected)

    def test_antigravity_renders_only_explicit_native_tiers(self):
        for model in MODULE.ANTIGRAVITY_NATIVE_MODELS:
            with self.subTest(model=model):
                resolved = resolve({"team": "pnet", "antigravity": {"model": model}})
                for role in render_host_roles(resolved, "antigravity").values():
                    self.assertIn(f'model: {json.dumps(model)}\n', role["content"])
        for model in ("claude-opus-5-5-medium", "claude-sonnet-5-5-low",
                      "gemini-4-argon-medium", "gemini-3.8-flash-high", "gemini-4-neon-high"):
            with self.subTest(model=model):
                resolved = resolve({"team": "pnet", "antigravity": {"model": model}})
                with self.assertRaisesRegex(ValueError, "native model routing does not support"):
                    render_host_roles(resolved, "antigravity")

    def test_unsupported_antigravity_routing_is_a_read_only_conflict(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp).resolve()
            apply_project(project, "antigravity", team="pnet", model_profile="inherit")
            before = {p: p.read_bytes() for p in project.rglob("*") if p.is_file()}
            with self.assertRaisesRegex(ValueError, "No model substitution"):
                apply_project(project, "antigravity", host_overrides={
                    "antigravity": {"pm": {"model": "claude-opus-5-5-medium"}}})
            self.assertEqual(before, {p: p.read_bytes() for p in project.rglob("*") if p.is_file()})
            (project / ".plex/preset.toml").write_text(
                'team = "pnet"\n[antigravity.pm]\nmodel = "claude-opus-5-5-medium"\n')
            state = check_project(project, "antigravity")
            self.assertEqual(state["status"], "conflict")
            self.assertEqual(state["hosts"]["antigravity"]["status"], "conflict")
            self.assertIn("native model routing does not support", " ".join(state["conflicts"]))
            self.assertNotEqual(check_project(project, "codex")["status"], "conflict")

    def test_removed_model_named_profiles_are_rejected(self):
        for name in ("sol-luna", "openai-sol-luna", "astra-luna", "openai-astra-luna",
                     "opus-sonnet", "anthropic-opus-sonnet"):
            with self.subTest(profile=name), self.assertRaises(ValueError):
                resolve({"team": "pnet", "model_profile": name})

    def test_failed_write_rolls_back_and_can_be_retried(self):
        for configured in (False, True):
            with self.subTest(configured=configured), tempfile.TemporaryDirectory() as temp:
                project = Path(temp).resolve()
                if configured:
                    apply_project(project, "codex", team="bmad", model_profile="inherit")
                paths = [*project.glob(".codex/agents/*"), *project.glob(".plex/*.json"),
                         *project.glob(".plex/*.toml")]
                before = {p: p.read_bytes() for p in paths}
                original = MODULE._atomic_write_bytes
                count = 0

                def fail_once(path, data):
                    nonlocal count
                    count += 1
                    if count == 2:
                        raise OSError("simulated write failure")
                    return original(path, data)

                with patch.object(MODULE, "_atomic_write_bytes", fail_once):
                    with self.assertRaises(OSError):
                        apply_project(project, "codex", team="pnet", model_profile="openai-plus")
                after_paths = [*project.glob(".codex/agents/*"), *project.glob(".plex/*.json"),
                               *project.glob(".plex/*.toml")]
                self.assertEqual({p: p.read_bytes() for p in after_paths}, before)
                self.assertFalse((project / ".plex/.apply.lock").exists())
                apply_project(project, "codex", team="pnet", model_profile="openai-plus")
                self.assertEqual(check_project(project, "codex")["status"], "in_sync")

    def test_concurrent_metadata_edits_are_preserved_and_roles_rolled_back(self):
        for relpath in (".plex/preset.toml", ".plex/resolved.toml", ".plex/applied.toml"):
            with self.subTest(path=relpath), tempfile.TemporaryDirectory() as temp:
                project = Path(temp).resolve()
                apply_project(project, "codex", team="pnet")
                before = {p: p.read_bytes() for p in project.glob(".codex/agents/*")}
                original = MODULE._atomic_write_bytes
                edited = False

                def edit_once(path, data):
                    nonlocal edited
                    if path.parent.name == "agents" and not edited:
                        edited = True
                        (project / relpath).write_bytes(b"concurrent user edit")
                    return original(path, data)

                with patch.object(MODULE, "_atomic_write_bytes", edit_once):
                    with self.assertRaisesRegex(ValueError, "Concurrent modification"):
                        apply_project(project, "codex", team="bmad", model_profile="openai-plus")
                self.assertTrue(edited)
                self.assertEqual((project / relpath).read_bytes(), b"concurrent user edit")
                self.assertEqual({p: p.read_bytes() for p in project.glob(".codex/agents/*")}, before)

    def test_rollback_preserves_concurrent_role_edit_and_reports_recovery(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp).resolve()
            apply_project(project, "codex", team="pnet")
            original = MODULE._atomic_write_bytes
            role_path = project / ".codex/agents/plex-dev.toml"
            def fail_after_edit(path, data):
                if path == project / ".codex/agents/plex-reviewer.toml":
                    role_path.write_bytes(b"concurrent role edit")
                    raise OSError("simulated failure")
                return original(path, data)

            with patch.object(MODULE, "_atomic_write_bytes", fail_after_edit):
                with self.assertRaisesRegex(ValueError, "rollback needs recovery"):
                    apply_project(project, "codex", team="bmad", model_profile="openai-plus")
            self.assertEqual(role_path.read_bytes(), b"concurrent role edit")

    def test_existing_apply_lock_prevents_changes(self):
        with tempfile.TemporaryDirectory() as temp:
            project = Path(temp).resolve()
            lock = project / ".plex/.apply.lock"
            lock.parent.mkdir()
            lock.write_text("another process")
            with self.assertRaisesRegex(ValueError, "Another apply"):
                apply_project(project, "codex", team="pnet")
            self.assertEqual(lock.read_text(), "another process")
            self.assertFalse((project / ".codex").exists())

    def test_all_shipped_team_profile_combinations(self):
        for team in (ROOT / "teams").glob("*/team.toml"):
            for profile in MODULE.list_catalog()["model_profiles"][team.parent.name]:
                with self.subTest(team=team.parent.name, profile=profile):
                    result = resolve({"team": team.parent.name, "model_profile": profile})
                    self.assertEqual(result["roles"], tomllib.loads(team.read_text())["roles"])
                    for host in ("codex", "claude", "antigravity"):
                        self.assertEqual(set(result["hosts"][host]), set(result["roles"]))
                    if profile.startswith("openai-") or profile in MODULE.PROFILE_TIERS:
                        for high_role in set(result["roles"]) & {"pm", "architect", "reviewer"}:
                            self.assertIn(result["hosts"]["codex"][high_role]["reasoning"], MODULE.EFFORTS)
                    else:
                        self.assertTrue(all(v == {} for v in result["hosts"]["codex"].values()))
                    if not profile.startswith("anthropic-") and profile not in MODULE.PROFILE_TIERS:
                        self.assertTrue(all(v == {"model": "inherit"}
                                            for v in result["hosts"]["claude"].values()))
                    if not profile.startswith("google-") and profile not in MODULE.PROFILE_TIERS:
                        self.assertTrue(all(v == {"model": "inherit"}
                                            for v in result["hosts"]["antigravity"].values()))

    def test_named_team_uses_its_own_templates(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            shutil.copytree(ROOT / "teams", root / "teams")
            shutil.copytree(root / "teams/pnet", root / "teams/focused")
            asset = root / "teams/focused/agents/dev.md"
            asset.write_text(asset.read_text().replace("Working mode:", "Selected team marker\n\nWorking mode:"))
            with patch.object(MODULE, "ROOT", root):
                resolved = resolve({"team": "focused"})
                for host in MODULE.HOSTS:
                    self.assertIn("Selected team marker", MODULE.render_role(resolved, host, "dev"))
                    self.assertNotIn("Selected team marker", MODULE.render_role(resolve({"team": "pnet"}), host, "dev"))

    def test_invalid_source_metadata_is_rejected_before_apply(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            shutil.copytree(ROOT / "teams", root / "teams")
            asset = root / "teams/pnet/agents/dev.md"
            original = asset.read_text()
            for before, after in (
                ('access = "workspace-write"', 'access = "full-access"'),
                ('web = true', 'web = "true"'),
                ('delegation = false', 'delegation = []'),
                ('name = "plex-dev"', 'name = "other"'),
                ('+++', '---'),
                ('web = true', 'web = true\nunknown = true'),
                ('access = "workspace-write"', 'access = []'),
            ):
                with self.subTest(after=after), patch.object(MODULE, "ROOT", root):
                    asset.write_text(original.replace(before, after))
                    with self.assertRaises(ValueError):
                        resolve({"team": "pnet"})

    def test_render_inherits_codex_permissions_and_preserves_other_host_tools(self):
        plain = resolve({"team": "pnet"})
        bmad = resolve({"team": "bmad"})
        for team in (plain, bmad):
            for role in team["roles"]:
                rendered = tomllib.loads(MODULE.render_role(team, "codex", role))
                self.assertNotIn("sandbox_mode", rendered)
                self.assertNotIn("approval_policy", rendered)
        self.assertIn("tools: Read, Glob, Grep\n", MODULE.render_role(plain, "claude", "explorer"))
        self.assertIn("tools: Read, Glob, Grep, WebSearch, WebFetch\n", MODULE.render_role(plain, "claude", "researcher"))
        self.assertNotIn("tools:", MODULE.render_role(bmad, "claude", "dev"))
        for team in (plain, bmad):
            for role in team["roles"]:
                source = MODULE.load_role(team["process"], role, team["team"])
                self.assertEqual("disallowedTools: Agent\n" in MODULE.render_role(team, "claude", role),
                                 not source["delegation"])
        for team, role, expected in ((plain, "explorer", False), (plain, "researcher", False),
                                     (plain, "dev", True), (bmad, "dev", True)):
            text = MODULE.render_role(team, "antigravity", role)
            self.assertEqual("  - write_to_file\n" in text, expected)
            self.assertEqual("  - define_subagent\n" in text, team is bmad)
            self.assertEqual("  - search_web\n" in text, role != "explorer")

    def test_refresh_removes_legacy_codex_sandbox_without_changing_parent_permissions(self):
        for team in ("pnet", "bmad"):
            with self.subTest(team=team), tempfile.TemporaryDirectory() as temp:
                project = Path(temp).resolve()
                config = project / ".codex/config.toml"
                config.parent.mkdir()
                config.write_text('approval_policy = "on-request"\nsandbox_mode = "read-only"\n')
                apply_project(project, "codex", team=team, model_profile="plus", instructions=True)
                parent_config = config.read_bytes()
                instructions = (project / "AGENTS.md").read_bytes()
                receipt_path = project / ".plex/applied.toml"
                receipt = tomllib.loads(receipt_path.read_text())
                legacy_files = {}
                for role, info in receipt["hosts"]["codex"]["files"].items():
                    path = project / info["relpath"]
                    access = MODULE.load_role("bmad" if team == "bmad" else "plain", role, team)["access"]
                    legacy = f'sandbox_mode = "{access}"\n'.encode() + path.read_bytes()
                    path.write_bytes(legacy)
                    info["sha256"] = hashlib.sha256(legacy).hexdigest()
                    legacy_files[path] = legacy
                receipt_path.write_text(MODULE.metadata_toml(receipt))
                result = apply_project(project, "codex", model_profile="pro", instructions=True)
                self.assertEqual(check_project(project, "codex")["status"], "in_sync")
                for path, legacy in legacy_files.items():
                    self.assertNotIn("sandbox_mode", tomllib.loads(path.read_text()))
                    self.assertNotIn("approval_policy", tomllib.loads(path.read_text()))
                    self.assertEqual((project / result["backup_dir"] / path.name).read_bytes(), legacy)
                self.assertEqual(config.read_bytes(), parent_config)
                self.assertEqual((project / "AGENTS.md").read_bytes(), instructions)
                self.assertEqual(apply_project(project, "codex")["written_roles"], [])

    def test_missing_team_template_never_falls_back(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            shutil.copytree(ROOT / "teams", root / "teams")
            (root / "teams/bmad/agents/reviewer.md").unlink()
            with patch.object(MODULE, "ROOT", root):
                with self.assertRaisesRegex(ValueError, "team bmad/reviewer"):
                    resolve({"team": "bmad"})
                self.assertEqual(resolve({"team": "pnet"})["roles"],
                                 ["pm", "explorer", "researcher", "dev", "reviewer", "qa", "devops"])

    def test_vendor_tiers(self):
        catalog = MODULE.list_catalog()["model_profiles"]["bmad"]
        self.assertEqual(set(catalog), {"inherit", *MODULE.PROFILE_TIERS} | {
            f"{vendor}-{tier}"
            for vendor in ("openai", "anthropic", "google", "google-anthropic")
            for tier in MODULE.PROFILE_TIERS
        })
        expected = {
            "openai-basic": ("gpt-6-luna", "gpt-6-luna"),
            "openai-plus": ("gpt-6.2-sol", "gpt-6-luna"),
            "openai-pro": ("gpt-6.2-sol", "gpt-6.1-terra"),
            "openai-pro-plus": ("gpt-6.2-sol", "gpt-6.2-sol"),
            "openai-ultra": ("gpt-6.3-astra", "gpt-6.3-astra"),
            "openai-ultra-plus": ("gpt-6.3-astra", "gpt-6.3-astra"),
            "anthropic-basic": ("claude-haiku-5-5", "claude-haiku-5-5"),
            "anthropic-plus": ("claude-sonnet-5-5", "claude-haiku-5-5"),
            "anthropic-pro": ("claude-sonnet-5-5", "claude-haiku-5-5"),
            "anthropic-pro-plus": ("claude-sonnet-5-5", "claude-sonnet-5-5"),
            "anthropic-ultra": ("claude-opus-5-5", "claude-sonnet-5-5"),
            "anthropic-ultra-plus": ("claude-opus-5-5", "claude-sonnet-5-5"),
            "google-basic": ("inherit", "inherit"),
            "google-plus": ("inherit", "inherit"),
            "google-pro": ("inherit", "inherit"),
            "google-pro-plus": ("inherit", "inherit"),
            "google-anthropic-basic": ("claude-sonnet-5-5-low", "claude-sonnet-5-5-low"),
            "google-anthropic-plus": ("claude-sonnet-5-5-medium", "claude-sonnet-5-5-low"),
            "google-anthropic-pro": ("claude-sonnet-5-5-high", "claude-sonnet-5-5-low"),
            "google-anthropic-pro-plus": ("claude-sonnet-5-5-high", "claude-sonnet-5-5-medium"),
        }
        for profile, (strong, dev) in expected.items():
            host = (
                "codex" if profile.startswith("openai-")
                else "claude" if profile.startswith("anthropic-")
                else "antigravity"
            )
            resolved = resolve({"team": "bmad", "model_profile": profile})["hosts"][host]
            self.assertEqual(resolved["architect"]["model"], strong)
            review_model = {"openai-basic": "gpt-6.2-sol", "anthropic-basic": "claude-sonnet-5-5",
                            "google-basic": "inherit", "google-anthropic-basic": "claude-sonnet-5-5-medium",
                            "google-anthropic-plus": "claude-sonnet-5-5-medium"}.get(profile, strong)
            self.assertEqual(resolved["reviewer"]["model"], review_model)
            pm = {"openai-pro-plus": "gpt-6.2-sol", "anthropic-pro-plus": "claude-sonnet-5-5",
                  "google-anthropic-plus": "claude-sonnet-5-5-low",
                  "google-anthropic-pro": "claude-sonnet-5-5-medium",
                  "google-anthropic-pro-plus": "claude-sonnet-5-5-medium",
                  "openai-ultra": "gpt-6.2-sol", "openai-ultra-plus": "gpt-6.2-sol",
                  "anthropic-ultra": "claude-sonnet-5-5", "anthropic-ultra-plus": "claude-sonnet-5-5"}.get(profile, strong)
            self.assertEqual(resolved["pm"]["model"], pm)
            self.assertEqual(resolved["dev"]["model"], dev)

    def test_openai_basic_is_shared_and_other_tiers_are_explicit(self):
        document = tomllib.loads((ROOT / "teams/bmad/profiles/openai.toml").read_text())
        roles = {"analyst", "pm", "po", "ux", "architect", "dev", "reviewer", "devops"}
        for tier, profile in document["profiles"].items():
            if tier == "basic":
                self.assertEqual(profile, {"model": "gpt-6-luna", "reasoning": "high",
                                           "reviewer": {"model": "gpt-6.2-sol", "reasoning": "medium"}})
            else:
                self.assertEqual(set(profile), roles)
            for role, values in (profile.items() if tier != "basic" else []):
                self.assertEqual(set(values), {"model", "reasoning"})
            for team in ("pnet", "bmad"):
                if f"openai-{tier}" not in MODULE.load_model_profiles(team):
                    continue
                resolved = resolve({"team": team, "model_profile": f"openai-{tier}"})
                for role, values in resolved["hosts"]["codex"].items():
                    team_profile = tomllib.loads((ROOT / f"teams/{team}/profiles/openai.toml").read_text())["profiles"][tier]
                    expected = ({k: v for k, v in team_profile.items() if k in {"model", "reasoning"}}
                                | team_profile.get(role, {})) if tier == "basic" else team_profile[role]
                    self.assertEqual(values, expected)

    def test_codex_ultra_execution_roles(self):
        for team in ("pnet", "bmad"):
            for tier, effort in (("ultra", "low"), ("ultra-plus", "medium")):
                for profile in (tier, f"openai-{tier}"):
                    roles = resolve({"team": team, "model_profile": profile})["hosts"]["codex"]
                    for role in ("dev", "devops"):
                        with self.subTest(team=team, profile=profile, role=role):
                            self.assertEqual(roles[role], {"model": "gpt-6.3-astra", "reasoning": effort})

    def test_anthropic_role_balance_has_explicit_exceptions(self):
        # Provider recipes remain independent; Terra does not change the existing Haiku role.
        models = {"gpt-6-luna": "claude-haiku-5-5", "gpt-6.1-terra": "claude-haiku-5-5", "gpt-6.2-sol": "claude-sonnet-5-5", "gpt-6.3-astra": "claude-opus-5-5"}
        bmad_anthropic_exceptions = {
            "plus": {"devops": {"model": "claude-sonnet-5-5", "reasoning": "medium"}},
            "pro": {
                "architect": {"model": "claude-sonnet-5-5", "reasoning": "high"},
                "reviewer": {"model": "claude-sonnet-5-5", "reasoning": "high"},
                "devops": {"model": "claude-sonnet-5-5", "reasoning": "high"},
            },
            "pro-plus": {
                "ux": {"model": "claude-sonnet-5-5", "reasoning": "high"},
                "architect": {"model": "claude-sonnet-5-5", "reasoning": "high"},
                "reviewer": {"model": "claude-sonnet-5-5", "reasoning": "high"},
                "devops": {"model": "claude-sonnet-5-5", "reasoning": "high"},
            },
            "ultra": {"ux": {"model": "claude-opus-5-5", "reasoning": "low"}},
        }
        for tier in MODULE.PROFILE_TIERS:
            for team in ("pnet", "bmad"):
                if f"openai-{tier}" not in MODULE.load_model_profiles(team):
                    continue
                openai = resolve({"team": team, "model_profile": f"openai-{tier}"})["hosts"]["codex"]
                anthropic = resolve({"team": team, "model_profile": f"anthropic-{tier}"})["hosts"]["claude"]
                self.assertEqual(set(openai), set(anthropic))
                for role, values in openai.items():
                    expected = {
                        "model": models[values["model"]], "reasoning": values["reasoning"],
                    }
                    if tier in ("ultra", "ultra-plus") and role in ("dev", "devops"):
                        expected = {
                            "model": "claude-sonnet-5-5" if role == "dev" else "claude-opus-5-5",
                            "reasoning": "medium" if tier == "ultra" else "high",
                        }
                    if team == "bmad":
                        expected.update(bmad_anthropic_exceptions.get(tier, {}).get(role, {}))
                    self.assertEqual(anthropic[role], expected,
                                     (team, tier, role))

    def test_six_tiers_keep_coordinator_first_and_role_order(self):
        for team, roles in {
            "bmad": ["pm", "analyst", "architect", "ux", "po", "dev", "reviewer", "devops"],
            "pnet": ["pm", "explorer", "researcher", "dev", "reviewer", "qa", "devops"],
        }.items():
            for vendor in ("openai", "anthropic", "google", "google-anthropic"):
                path = ROOT / f"teams/{team}/profiles/{vendor}.toml"
                text = path.read_text()
                document = tomllib.loads(text)
                self.assertEqual(list(document["profiles"]), list(MODULE.PROFILE_TIERS))
                for tier in MODULE.PROFILE_TIERS:
                    self.assertLess(text.index(f"[coordinator.{tier}]"),
                                    text.index(f"[profiles.{tier}"))
                    if tier != "basic":
                        self.assertEqual(list(document["profiles"][tier]), roles)
                    resolved = resolve({"team": team, "model_profile": f"{vendor}-{tier}"})
                    self.assertNotIn("coordinator", resolved["roles"])

    def test_ultra_plus_follows_the_explicit_effort_exception(self):
        levels = ["low", "medium", "high", "xhigh", "max"]
        exceptions = {
            ("bmad", "openai", "ux"): {"model": "gpt-6.3-astra", "reasoning": "medium"},
        }
        for team in ("pnet", "bmad"):
            for vendor, host in (("openai", "codex"), ("anthropic", "claude"),
                                 ("google", "antigravity")):
                ultra = resolve({"team": team, "model_profile": f"{vendor}-ultra"})["hosts"][host]
                stronger = resolve({"team": team, "model_profile": f"{vendor}-ultra-plus"})["hosts"][host]
                for role, settings in ultra.items():
                    key = (team, vendor, role)
                    if key in exceptions:
                        expected = exceptions[key]
                        self.assertEqual(settings, expected, key)
                    else:
                        expected = {
                            "model": settings["model"],
                            "reasoning": levels[min(levels.index(settings["reasoning"]) + 1,
                                                    levels.index("xhigh" if vendor == "google" else "max"))],
                        }
                    self.assertEqual(stronger[role], expected, key)

    def test_new_vendor_file_discovery_and_invalid_sections(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            directory = root / "teams/pnet/profiles"
            directory.mkdir(parents=True)
            (directory.parent / "team.toml").write_text('process = "plain"\nroles = ["pm", "dev", "reviewer"]\n')
            profile = directory / "example.toml"
            profile.write_text('host = "codex"\n[profiles.basic]\nmodel = "example-model"\n')
            with patch.object(MODULE, "ROOT", root):
                self.assertEqual(MODULE.load_model_profiles("pnet")["example-basic"]["codex"], {"model": "example-model"})
                self.assertNotIn("claude", MODULE.named_file("profiles", "example-basic", "pnet"))
                profile.write_text('host = "codex"\n[profiles]\nbasic = "not a table"\n')
                with self.assertRaisesRegex(ValueError, "expected a table"):
                    MODULE.load_model_profiles("pnet")

    def test_precedence_is_per_field(self):
        config = {"team": "bmad", "model_profile": "openai-plus",
                  "codex": {"reasoning": "low", "architect": {"model": "custom-model"},
                            "dev": {"reasoning": "max"}}}
        roles = resolve(config)["hosts"]["codex"]
        self.assertEqual(roles["architect"], {"model": "custom-model", "reasoning": "low"})
        self.assertEqual(roles["pm"], {"model": "gpt-6.2-sol", "reasoning": "low"})
        self.assertEqual(roles["reviewer"], {"model": "gpt-6.2-sol", "reasoning": "low"})
        self.assertEqual(roles["dev"], {"model": "gpt-6-luna", "reasoning": "max"})

    def test_switches_preserve_overrides_without_mutating_source(self):
        config = {"team": "bmad", "model_profile": "openai-plus",
                  "codex": {"dev": {"reasoning": "max"}}}
        original = json.dumps(config, sort_keys=True)
        first = resolve(config)
        self.assertEqual(json.dumps(config, sort_keys=True), original)
        self.assertEqual(first, resolve(config))
        config["team"] = "pnet"
        switched = resolve(config)
        self.assertEqual(switched["model_profile"], "openai-plus")
        self.assertEqual(switched["inactive_overrides"]["codex"], [])
        self.assertEqual(switched["hosts"]["codex"]["dev"]["reasoning"], "max")
        self.assertEqual(switched["hosts"]["codex"]["pm"],
                         MODULE.named_file("profiles", "openai-plus", "pnet")["codex"]["pm"])
        config["team"] = "bmad"
        config["model_profile"] = "openai-pro"
        roles = resolve(config)["hosts"]["codex"]
        self.assertEqual(roles["architect"]["model"], "gpt-6.2-sol")
        self.assertEqual(roles["dev"]["reasoning"], "max")
        config["model_profile"] = "inherit"
        self.assertEqual(resolve(config)["hosts"]["codex"]["dev"], {"reasoning": "max"})
        del config["codex"]
        self.assertEqual(resolve(config)["hosts"]["codex"]["dev"], {})

    def test_legacy_full_presets_remain_supported(self):
        for path in (ROOT / "teams").glob("*/team.toml"):
            config = {key: value for key, value in tomllib.loads(path.read_text()).items()
                      if key in {"process", "roles", "skills", "max_agents"}}
            config["codex"] = {"model": "custom-model"}
            self.assertEqual(resolve(config)["hosts"]["codex"]["reviewer"], {"model": "custom-model"})
        plain_team = resolve({"roles": ["pm", "dev", "reviewer"], "process": "plain"})
        self.assertEqual(plain_team["roles"], ["pm", "dev", "reviewer"])

    def test_default_team_migrates_to_pnet_on_refresh(self):
        self.assertEqual(resolve({"team": "default"})["team"], "pnet")
        source = MODULE.build_preset_toml({"team": "default", "model_profile": "openai-plus"})
        self.assertEqual(tomllib.loads(source)["team"], "pnet")

    def test_profiles_are_team_local_without_fallback(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            shutil.copytree(ROOT / "teams", root / "teams")
            profile = root / "teams/pnet/profiles/openai.toml"
            profile.write_text(profile.read_text().replace("gpt-6.2-sol", "team-specific-model"))
            with patch.object(MODULE, "ROOT", root):
                self.assertEqual(resolve({"team": "pnet", "model_profile": "openai-plus"})[
                    "hosts"]["codex"]["pm"]["model"], "team-specific-model")
                self.assertEqual(resolve({"team": "bmad", "model_profile": "openai-plus"})[
                    "hosts"]["codex"]["pm"]["model"], "gpt-6.2-sol")
                profile.unlink()
                existing = {"team": "bmad", "model_profile": "openai-plus"}
                with self.assertRaisesRegex(ValueError, "Unknown profiles"):
                    MODULE.build_preset_toml(existing, team="pnet")
                self.assertEqual(existing, {"team": "bmad", "model_profile": "openai-plus"})
                selected = MODULE.build_preset_toml(existing, team="pnet", model_profile="inherit")
                self.assertEqual(tomllib.loads(selected)["model_profile"], "inherit")

    def test_profile_roles_match_their_team(self):
        for name, team in MODULE.list_catalog()["teams"].items():
            for profile in MODULE.load_model_profiles(name).values():
                for host, settings in profile.items():
                    if host == "coordinator":
                        continue
                    roles = set(settings) - {"model", "reasoning"}
                    if roles:
                        self.assertLessEqual(roles, set(team["roles"]))
                        if "model" not in settings:
                            self.assertEqual(roles, set(team["roles"]))

    def test_coordinator_ladder_matches_across_teams_and_providers(self):
        providers = {
            "openai": ("codex", [
                ("gpt-6-luna", "high"), ("gpt-6.2-sol", "low"),
                ("gpt-6.2-sol", "medium"), ("gpt-6.2-sol", "high"),
                ("gpt-6.3-astra", "low"), ("gpt-6.3-astra", "medium"),
            ]),
            "anthropic": ("claude", [
                ("claude-haiku-5-5", "high"), ("claude-haiku-5-5", "high"), ("claude-haiku-5-5", "xhigh"),
                ("claude-haiku-5-5", "max"), ("claude-sonnet-5-5", "low"), ("claude-sonnet-5-5", "high"),
            ]),
            "google": ("antigravity", [
                ("gemini-4-hydrogen-medium", "medium"), ("gemini-4-hydrogen-high", "high"),
                ("gemini-4-hydrogen-xhigh", "xhigh"), ("gemini-4-carbon-medium", "medium"),
                ("gemini-4-neon-medium", "medium"), ("gemini-4-neon-high", "high"),
            ]),
            "google-anthropic": ("antigravity", [
                ("claude-sonnet-5-5-low", "high"),
                ("claude-sonnet-5-5-low", "high"),
                ("claude-sonnet-5-5-low", "xhigh"),
                ("claude-sonnet-5-5-low", "max"),
                ("claude-sonnet-5-5-medium", "low"),
                ("claude-sonnet-5-5-high", "high"),
            ]),
        }
        for team in ("pnet", "bmad"):
            for vendor, (host, recommendations) in providers.items():
                for tier, recommendation in zip(MODULE.PROFILE_TIERS, recommendations, strict=True):
                    with self.subTest(team=team, vendor=vendor, tier=tier):
                        resolved = resolve({"team": team, "model_profile": f"{vendor}-{tier}"})
                        model, effort = recommendation
                        self.assertEqual(resolved["coordinator"][host], {"model": model, "reasoning": effort})
                        self.assertNotIn("coordinator", resolved["roles"])

    def test_invalid_coordinator_recommendations_are_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            folder = root / "teams/pnet/profiles"
            folder.mkdir(parents=True)
            (folder.parent / "team.toml").write_text('roles = ["dev"]\n')
            for recommendation in ('[coordinator.unknown]\nmodel = "test"',
                                   '[coordinator.basic]\nmodel = "two words"',
                                   '[coordinator.basic]\nreasoning = "invalid"',
                                   '[coordinator.basic]\nextra = true'):
                with self.subTest(recommendation=recommendation), patch.object(MODULE, "ROOT", root):
                    (folder / "openai.toml").write_text(
                        'host = "codex"\n[profiles.basic]\nmodel = "test"\n' + recommendation)
                    with self.assertRaises(ValueError):
                        MODULE.load_model_profiles("pnet")

    def test_invalid_settings_are_rejected(self):
        cases = [
            {"team": "missing"}, {"team": "../bmad"},
            {"team": "pnet", "model_profile": "../inherit"},
            {"team": "pnet", "model_profile": "missing"},
            {"team": "pnet", "roles": ["worker"]},
            {"team": "pnet", "max_agents": True},
            {"team": "pnet", "max_agents": 0},
            {"team": "pnet", "codex": {"reviewr": {"model": "x"}}},
            {"team": "pnet", "codex": {"reasoning": "typo"}},
            {"team": "pnet", "codex": {"reasoning": []}},
            {"team": "pnet", "codex": {"model": ""}},
            {"team": "pnet", "codex": {"model": "inherit"}},
            {"team": "pnet", "claude": {"reasoning": "ultra"}},
            {"team": "pnet", "antigravity": {"model": "sonnet"}},
            {"team": "pnet", "antigravity": {"reasoning": "ultra"}},
            {"team": "pnet", "includes": ["other.toml"]},
            {"roles": ["dev", "dev"]},
            {"roles": ["../dev"]},
            *({"roles": [role], "process": "plain"}
              for role in ("unknown-role", "worker", "tester")),
            {"roles": ["dev"], "process": "bmad", "skills": {}},
            {"roles": ["dev"], "skills": {"dev": ["x", "x"]}},
        ]
        for config in cases:
            with self.subTest(config=config), self.assertRaises(ValueError):
                resolve(config)

    def test_cli_outputs_hashed_snapshot_and_never_writes(self):
        with tempfile.TemporaryDirectory(prefix="plex-config-test-") as temp:
            source = Path(temp).resolve() / "preset.toml"
            for content, success in [('team = "bmad"\nmodel_profile = "openai-plus"\n', True),
                                     ('team = "missing"\n', False), ('team = [', False)]:
                source.write_text(content)
                before = source.read_bytes()
                result = subprocess.run([sys.executable, str(SCRIPT), str(source)],
                                        capture_output=True, text=True, timeout=10)
                self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
                self.assertEqual(source.read_bytes(), before)
                self.assertEqual(list(Path(temp).resolve().iterdir()), [source])
                if success:
                    snapshot = json.loads(result.stdout)
                    self.assertEqual(snapshot["source_sha256"], hashlib.sha256(before).hexdigest())
                    self.assertEqual(snapshot["team"], "bmad")
                else:
                    self.assertEqual(result.stdout, "")
                    self.assertIn("Plex configuration error:", result.stderr)

    def test_render_host_roles_injects_models_and_extra_skills(self):
        inherit_resolved = resolve({"team": "pnet", "model_profile": "inherit"})
        codex_inherit = render_host_roles(inherit_resolved, "codex")
        parsed_worker = tomllib.loads(codex_inherit["dev"]["content"])
        self.assertNotIn("model", parsed_worker)
        self.assertNotIn("model_reasoning_effort", parsed_worker)

        custom_bmad = resolve({
            "process": "bmad",
            "roles": ["architect"],
            "skills": {"architect": ["bmad-agent-architect"]},
            "model_profile": "openai-plus",
        })
        codex_bmad = render_host_roles(custom_bmad, "codex")
        parsed_arch = tomllib.loads(codex_bmad["architect"]["content"])
        self.assertEqual(parsed_arch["model"], "gpt-6.2-sol")
        self.assertEqual(parsed_arch["model_reasoning_effort"], "medium")
        self.assertIn("bmad-agent-architect", parsed_arch["developer_instructions"])

        claude_opus = resolve({"team": "pnet", "model_profile": "anthropic-ultra"})
        claude_roles = render_host_roles(claude_opus, "claude")
        self.assertIn('\nmodel: "claude-sonnet-5-5"\n', claude_roles["pm"]["content"])
        self.assertIn('\nmodel: "claude-opus-5-5"\n', claude_roles["reviewer"]["content"])
        self.assertIn('\nmodel: "claude-sonnet-5-5"\n', claude_roles["dev"]["content"])

        ag_plus = resolve({"team": "pnet", "model_profile": "google-plus"})
        ag_roles = render_host_roles(ag_plus, "antigravity")
        self.assertEqual(ag_roles["pm"]["relpath"], ".agents/agents/plex-pm.md")
        self.assertIn('\nmodel: "inherit"\n', ag_roles["pm"]["content"])
        self.assertIn('\neffort: low\n', ag_roles["pm"]["content"])
        self.assertIn('\nmodel: "inherit"\n', ag_roles["dev"]["content"])
        self.assertIn('\neffort: xhigh\n', ag_roles["dev"]["content"])

    def test_apply_check_and_switch_lifecycle_with_backups_and_dual_hosts(self):
        with tempfile.TemporaryDirectory(prefix="plex-lifecycle-test-") as temp:
            project = Path(temp).resolve()
            initial_check = check_project(project, host="codex")
            self.assertEqual(initial_check["status"], "needs_setup")

            applied_codex = apply_project(
                project, host="codex", team="bmad", model_profile="openai-plus"
            )
            self.assertEqual(applied_codex["status"], "applied")
            self.assertEqual(applied_codex["team"], "bmad")
            self.assertIsNone(applied_codex["backup_dir"])
            self.assertEqual(check_project(project, host="codex")["status"], "in_sync")

            applied_claude = apply_project(project, host="claude")
            self.assertEqual(applied_claude["status"], "applied")
            applied_ag = apply_project(project, host="antigravity")
            self.assertEqual(applied_ag["status"], "applied")
            self.assertTrue((project / ".agents/agents/plex-pm.md").is_file())
            self.assertEqual(check_project(project)["status"], "in_sync")

            switched_codex = apply_project(project, host="codex", team="pnet")
            self.assertEqual(switched_codex["team"], "pnet")
            self.assertEqual(switched_codex["archived_roles"], ["analyst", "architect", "po", "ux"])
            self.assertIsNotNone(switched_codex["backup_dir"])
            self.assertTrue(switched_codex["other_host"]["needs_refresh"])
            self.assertEqual(switched_codex["other_hosts_needing_refresh"], ["claude", "antigravity"])

            backup_path = project / switched_codex["backup_dir"]
            for retired in ("analyst", "architect", "po", "ux"):
                self.assertTrue((backup_path / f"plex-{retired}.toml").is_file())
                self.assertFalse((project / f".codex/agents/plex-{retired}.toml").exists())

            self.assertEqual(check_project(project, host="codex")["status"], "in_sync")
            self.assertEqual(check_project(project, host="claude")["status"], "needs_refresh")
            self.assertEqual(check_project(project, host="antigravity")["status"], "needs_refresh")

            refreshed_claude = apply_project(project, host="claude")
            self.assertEqual(refreshed_claude["archived_roles"], ["analyst", "architect", "po", "ux"])
            refreshed_ag = apply_project(project, host="antigravity")
            self.assertEqual(refreshed_ag["archived_roles"], ["analyst", "architect", "po", "ux"])
            self.assertEqual(check_project(project)["status"], "in_sync")

    def test_conflicts_abort_before_writes(self):
        with tempfile.TemporaryDirectory(prefix="plex-conflict-test-") as temp:
            project = Path(temp).resolve()
            unmanaged = project / ".codex/agents/plex-dev.toml"
            unmanaged.parent.mkdir(parents=True)
            unmanaged.write_text('name = "plex-dev"\n')
            with self.assertRaises(ValueError) as ctx:
                apply_project(project, host="codex", team="pnet")
            self.assertIn("Unmanaged file collision", str(ctx.exception))
            self.assertFalse((project / ".plex/preset.toml").exists())

        with tempfile.TemporaryDirectory(prefix="plex-edit-conflict-test-") as temp:
            project = Path(temp).resolve()
            apply_project(project, host="codex", team="pnet", model_profile="inherit")
            worker_path = project / ".codex/agents/plex-dev.toml"
            worker_path.write_text(worker_path.read_text() + "# local edit\n")
            check_state = check_project(project, host="codex")
            self.assertEqual(check_state["status"], "conflict")
            with self.assertRaises(ValueError) as ctx:
                apply_project(project, host="codex", model_profile="openai-plus")
            self.assertIn("modified outside Plex", str(ctx.exception))
            self.assertIn("# local edit", worker_path.read_text())

    def test_role_replacement_requires_owned_paths_and_exact_preview_hash(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            apply_project(root, "codex", team="bmad", model_profile="pro")
            path = root / ".codex/agents/plex-dev.toml"
            path.write_text(path.read_text() + "# edited\n")
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            approved = {".codex/agents/plex-dev.toml": digest}
            path.write_text(path.read_text() + "# newer edit\n")
            preset = (root / ".plex/preset.toml").read_bytes()
            with self.assertRaisesRegex(ValueError, "modified outside Plex"):
                apply_project(root, "codex", model_profile="pro-plus", replace_modified_roles=approved)
            self.assertEqual((root / ".plex/preset.toml").read_bytes(), preset)
            self.assertIn("# newer edit", path.read_text())
            with self.assertRaisesRegex(ValueError, "Only previously managed"):
                apply_project(root, "codex", replace_modified_roles={"AGENTS.md": digest})

    def test_reconfigure_archives_modified_role_when_switching_teams(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            apply_project(root, "codex", team="bmad", model_profile="pro")
            path = root / ".codex/agents/plex-ux.toml"
            path.write_text(path.read_text() + "# custom UX\n")
            edited = path.read_bytes()
            apply_project(root, "codex", team="pnet", model_profile="pro-plus",
                          replace_modified_roles={".codex/agents/plex-ux.toml": hashlib.sha256(edited).hexdigest()})
            self.assertFalse(path.exists())
            self.assertTrue(any(p.read_bytes() == edited for p in (root / ".plex/backups").rglob(path.name)))
            self.assertEqual(check_project(root, "codex")["status"], "in_sync")


if __name__ == "__main__":
    unittest.main()
