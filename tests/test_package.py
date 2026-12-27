"""Package contracts and an isolated native install; no model calls."""

import json
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch

import yaml


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("plex_package_installer", ROOT / "setup.py")
INSTALLER = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(INSTALLER)
ALL_ROLES = (
    "analyst", "pm", "po", "ux", "architect", "dev", "qa", "reviewer", "explorer", "researcher", "devops",
)


def read_json(path):
    return json.loads(path.read_text())




class PackageTests(unittest.TestCase):
    def test_legacy_registration_ownership_and_retry(self):
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"CODEX_HOME": temp}):
            config = Path(temp) / "config.toml"
            def legacy(source, installed=True):
                text = f'[marketplaces.pnet-plex]\nsource_type = "local"\nsource = "{source}"\n'
                if installed:
                    text += '[plugins."pnet-plex@pnet-plex"]\nenabled = true\n'
                config.write_text(text)
                return INSTALLER.legacy_plugin_commands("codex", ROOT)

            self.assertEqual(legacy(temp), [])
            commands = legacy(ROOT)
            self.assertEqual(commands[0], ["codex", "plugin", "remove", "pnet-plex@pnet-plex", "--json"])
            self.assertEqual(legacy(ROOT, installed=False), commands[1:])
            config.write_text("")
            self.assertEqual(INSTALLER.legacy_plugin_commands("codex", ROOT), [])

    def test_legacy_claude_project_registration_is_preserved(self):
        market = [{"name": "pnet-plex", "installLocation": str(ROOT)}]
        project = {"id": "pnet-plex@pnet-plex", "scope": "project"}
        user = dict(project, scope="user")
        with patch.object(INSTALLER, "run", side_effect=[json.dumps(market), json.dumps([user, project])]):
            self.assertEqual(INSTALLER.legacy_plugin_commands("claude", ROOT), [
                ["claude", "plugin", "uninstall", user["id"], "--scope", "user", "--keep-data"]
            ])

    def test_build_exports_only_reviewed_files_and_refreshes_without_stale_files(self):
        with tempfile.TemporaryDirectory() as temp:
            checkout = Path(temp).resolve() / "checkout"
            checkout.mkdir()
            shutil.copy2(ROOT / ".gitignore", checkout / ".gitignore")
            for line in (ROOT / ".gitignore").read_text().splitlines():
                if line.startswith("!/") and not line.endswith("/"):
                    for source in ROOT.glob(line[2:]):
                        target = checkout / source.relative_to(ROOT)
                        target.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(source, target)
            private = checkout / "skills/plex/private.txt"
            private.write_text("must not ship")
            private_state = checkout / ".plex/work/session-a/state.json"
            private_state.parent.mkdir(parents=True, exist_ok=True)
            private_state.write_text('{"private":"session state"}')
            private_markdown = private_state.with_suffix(".md")
            private_markdown.write_text("# Private session state")
            public = checkout / "skills/plex/references/new-guide.md"
            public.write_text("New reusable guide")
            cache = checkout / "skills/plex/__pycache__/skill.pyc"
            cache.parent.mkdir()
            cache.write_bytes(b"not source")
            with patch.object(INSTALLER, "ROOT", checkout):
                package = INSTALLER.build_plugin("claude")
                self.assertFalse((package / private.relative_to(checkout)).exists())
                self.assertFalse((package / ".plex/work/session-a/state.json").exists())
                self.assertFalse((package / private_markdown.relative_to(checkout)).exists())
                self.assertFalse((package / cache.relative_to(checkout)).exists())
                self.assertEqual((package / public.relative_to(checkout)).read_bytes(), public.read_bytes())
                self.assertFalse((package / ".gitignore").exists())
                self.assertFalse((package / ".codex-plugin").exists())
                self.assertEqual((package / "THIRD_PARTY_NOTICES.md").read_bytes(),
                                 (checkout / "THIRD_PARTY_NOTICES.md").read_bytes())
                before = {p.relative_to(package): p.read_bytes() for p in package.rglob("*") if p.is_file()}
                self.assertEqual(INSTALLER.build_plugin("claude"), package)
                self.assertEqual(before, {p.relative_to(package): p.read_bytes() for p in package.rglob("*") if p.is_file()})
                (package / "stale.txt").write_text("old export")
                skill = checkout / "skills/plex/SKILL.md"
                skill.write_text(skill.read_text() + "\nUpdated source.\n")
                INSTALLER.build_plugin("claude")
                self.assertFalse((package / "stale.txt").exists())
                self.assertEqual((package / "skills/plex/SKILL.md").read_bytes(), skill.read_bytes())
                skill.unlink()
                with self.assertRaisesRegex(ValueError, "Missing or unsafe"):
                    INSTALLER.build_plugin("claude")
                self.assertTrue((package / "skills/plex/SKILL.md").is_file())

    def test_hosts_expose_the_same_plugin_and_skills(self):
        hosts = ("codex", "claude", "antigravity")
        packages = [INSTALLER.build_plugin(host) for host in hosts]
        manifests = [read_json(ROOT / "plugins" / host / f".{host}-plugin/plugin.json")
                     for host in ("codex", "claude", "antigravity")]
        for manifest in manifests[1:]:
            self.assertEqual(manifest["name"], manifests[0]["name"])
            self.assertEqual(manifest["version"], manifests[0]["version"])
        skill_sets = []
        for package, manifest, host in zip(packages, manifests, hosts):
            skill = (package / "skills/plex/SKILL.md").read_text(encoding="utf-8")
            for marker in ("**Plex Pro**", "**→ Dev**", "hosts.<host>.<role>",
                           "**↻ Dev**", "**✓ Done**", "[plex:<role>:<short_task>]"):
                self.assertIn(marker, skill, host)
            for team in ("pnet", "bmad"):
                coordinator = Path("teams") / team / "coordinator.md"
                self.assertEqual((package / coordinator).read_bytes(), (ROOT / coordinator).read_bytes())
            workflow_contract = Path("teams/bmad/workflow-contract.md")
            self.assertEqual((package / workflow_contract).read_bytes(), (ROOT / workflow_contract).read_bytes())
            task_flows = Path("skills/plex/references/task-flows.md")
            self.assertEqual((package / task_flows).read_bytes(), (ROOT / task_flows).read_bytes())
            for relative in ("teams/bmad/team.toml", "teams/bmad/agents/pm.md",
                             "skills/plex/references/interaction.md",
                             "skills/plex-setup/scripts/resolve_config.py"):
                source = Path(relative)
                self.assertEqual((package / source).read_bytes(), (ROOT / source).read_bytes())
            resolver_path = package / "skills/plex-setup/scripts/resolve_config.py"
            resolver_spec = importlib.util.spec_from_file_location(f"packaged_config_{host}", resolver_path)
            packaged_config = importlib.util.module_from_spec(resolver_spec)
            resolver_spec.loader.exec_module(packaged_config)
            bmad = packaged_config.resolve({"team": "bmad"})

            def developer_instructions(resolved, role):
                generated = packaged_config.render_role(resolved, host, role)
                if host == "codex":
                    return tomllib.loads(generated)["developer_instructions"]
                sections = generated.split("---", 2)
                self.assertEqual(len(sections), 3)
                metadata = yaml.safe_load(sections[1])
                self.assertEqual(metadata["name"], f"plex-{role}")
                return sections[2].strip()

            bmad_instructions = developer_instructions(bmad, "pm")
            self.assertIn("For a direct standalone workflow assignment", bmad_instructions)
            self.assertNotIn("bmad-spec", bmad_instructions)
            self.assertIn("semantic validation", bmad_instructions.lower())
            bmad_po = developer_instructions(bmad, "po")
            self.assertIn("PO `VALIDATE`", bmad_po)
            self.assertIn("source requirements", bmad_po.lower())
            bmad_dev = developer_instructions(bmad, "dev")
            self.assertIn("exact input bundle", bmad_dev.lower())
            self.assertIn("configured review mode is not proof", bmad_dev.lower())
            self.assertIn("report gaps to root without starting another review", bmad_dev.lower())
            self.assertIn("installed equivalent", bmad_dev.lower())
            self.assertIn("same dev at a safe boundary", bmad_dev.lower())
            task_flow_text = (package / task_flows).read_text().lower()
            self.assertIn("structural assignment checks", task_flow_text)
            self.assertIn("not semantic validation", task_flow_text)
            self.assertIn("actual operation and adapter used", task_flow_text)
            self.assertIn("without restarting intake", task_flow_text)
            self.assertIn("same dev at a safe boundary", task_flow_text)
            assignment_text = (package / "skills/plex/references/assignments.md").read_text().lower()
            for rule in ("never create a temporary file in plan", "never clone the goal",
                         "only on explicit request", "including pm", "empty writable paths"):
                self.assertIn(rule, " ".join(assignment_text.split()))
            for rule in ("dispatch ready work directly", "do not submit built/done",
                         "request `no-code` review", "read-only diagnosis"):
                self.assertIn(rule, task_flow_text)
            review = assignment_text.split("### implementation acceptance", 1)[1].split("### ", 1)[0]
            for rule in ("mandatory project/workflow gates", "without a separate reviewer",
                         "require independent review for new behavior", "risk outweighs diff size",
                         "count completed independent build review once", "if covered, do not redispatch",
                         "only uncovered risk or material changes", "rerun affected checks"):
                self.assertIn(rule, review)
            self.assertNotIn("require independent code review unless", assignment_text)
            self.assertIn("including `auto`, reassess only changed scope", task_flow_text)
            self.assertIn("keep diagnosis, tool changes, fixes and verification with the current executor", task_flow_text)
            interaction = (package / "skills/plex/references/interaction.md").read_text().lower()
            self.assertIn("explicit user decision or a supported, authorized noninteractive transition for that exact gate", interaction)
            self.assertIn("in `auto`, report the missing decision and block only dependent work", interaction)
            self.assertIn("project adapter used", assignment_text)
            self.assertIn("load-bearing companions", assignment_text)
            bmad_coordinator = (package / "teams/bmad/coordinator.md").read_text().lower()
            pnet_instructions = developer_instructions(
                packaged_config.resolve({"team": "pnet"}), "dev")
            self.assertNotIn("For a direct standalone workflow assignment", pnet_instructions)
            self.assertIn("self-review is not independent", pnet_instructions.lower())
            pnet_coordinator = (package / "teams/pnet/coordinator.md").read_text().lower()
            for coordinator in (pnet_coordinator, bmad_coordinator):
                self.assertIn("task-flows.md#intake-before-routing", coordinator)
                self.assertIn("assignments.md#implementation-acceptance", coordinator)
                self.assertIn("interaction.md#questions-and-blockers", coordinator)
            for relative in ("references/assignments.md", "assets/assignment.md.template",
                             "scripts/check_assignment.py", "assets/response.md.template",
                             "assets/coordinator-state.template", "references/coordinator-state.md"):
                source = Path("skills/plex") / relative
                self.assertEqual((package / source).read_bytes(), (ROOT / source).read_bytes())
            checker = Path("skills/plex-setup/scripts/check_coordinator_state.py")
            self.assertEqual((package / checker).read_bytes(), (ROOT / checker).read_bytes())
            self.assertFalse((package / "skills/plex-setup/scripts/releases.py").exists())
            skill_root = (package / manifest.get("skills", "./skills")).resolve()
            self.assertTrue(skill_root.is_relative_to(package))
            names = set()
            for path in skill_root.glob("*/SKILL.md"):
                header = yaml.safe_load(path.read_text().split("---", 2)[1])
                self.assertEqual(header["name"], path.parent.name)
                self.assertNotIn(header["name"], names)
                names.add(header["name"])
            self.assertTrue(names)
            skill_sets.append(names)
        self.assertEqual(skill_sets[0], skill_sets[1])
        self.assertEqual(skill_sets[0], skill_sets[2])
        native = read_json(ROOT / ".agents/plugins/marketplace.json")
        claude = read_json(ROOT / ".claude-plugin/marketplace.json")
        for market in (native, claude):
            self.assertEqual(len(market["plugins"]), 1)
            self.assertEqual(market["plugins"][0]["name"], manifests[0]["name"])
        native_source = native["plugins"][0]["source"]["path"]
        claude_source = claude["plugins"][0]["source"]
        self.assertEqual((ROOT / native_source).resolve(), packages[0])
        self.assertEqual((ROOT / claude_source).resolve(), packages[1])

    def test_team_role_catalog_matches_definition(self):
        all_roles = set()
        for team in (ROOT / "teams").glob("*/team.toml"):
            roles = set(tomllib.loads(team.read_text())["roles"])
            all_roles.update(roles)
            assets = team.parent / "agents"
            self.assertEqual({p.stem for p in assets.glob("*.md")}, roles)
            self.assertFalse(any(p.is_dir() for p in assets.iterdir()))
        self.assertEqual(all_roles, set(ALL_ROLES))

    def test_role_instructions_match_across_hosts(self):
        for team in (ROOT / "teams").glob("*/team.toml"):
            resolved = INSTALLER.CONFIG.resolve({"team": team.parent.name})
            for role in resolved["roles"]:
                with self.subTest(team=team.parent.name, role=role):
                    codex = tomllib.loads(INSTALLER.CONFIG.render_role(resolved, "codex", role))
                    for host in ("claude", "antigravity"):
                        body = INSTALLER.CONFIG.render_role(resolved, host, role).split("---", 2)[2].strip()
                        self.assertEqual(body, codex["developer_instructions"].strip())

    def test_each_team_renders_native_roles_for_all_hosts(self):
        for path in (ROOT / "teams").glob("*/team.toml"):
            preset = tomllib.loads(path.read_text())
            resolved = INSTALLER.CONFIG.resolve({"team": path.parent.name})
            with self.subTest(team=path.parent.name):
                self.assertIn(preset.get("process", "plain"), ("plain", "bmad"))
                self.assertIs(type(preset["max_agents"]), int)
                self.assertGreater(preset["max_agents"], 0)
                self.assertTrue(preset["roles"])
                self.assertEqual(len(preset["roles"]), len(set(preset["roles"])))
                for host in INSTALLER.CONFIG.HOSTS:
                    for role in preset["roles"]:
                        with self.subTest(host=host, role=role):
                            text = INSTALLER.CONFIG.render_role(resolved, host, role)
                            data = tomllib.loads(text) if host == "codex" else yaml.safe_load(text.split("---", 2)[1])
                            self.assertEqual(data["name"], f"plex-{role}")
                            self.assertTrue(data["description"])
                            if host == "codex":
                                self.assertTrue(data["developer_instructions"])
                                self.assertNotIn("model", data)
                                self.assertNotIn("model_reasoning_effort", data)
                                for skill in preset.get("skills", {}).get(role, []):
                                    self.assertIn(skill, data["developer_instructions"])
                            else:
                                self.assertEqual(data["model"], "inherit")
                                if host == "antigravity":
                                    self.assertIsInstance(data["tools"], list)
                if preset["process"] == "bmad":
                    self.assertEqual(set(preset["skills"]), set(preset["roles"]) - {"devops"})
                    for bindings in preset["skills"].values():
                        self.assertTrue(bindings)
                        self.assertEqual(len(bindings), len(set(bindings)))

    @unittest.skipUnless(shutil.which("codex"), "Codex CLI is not installed")
    def test_native_codex_install_contains_presets_skills_and_assets(self):
        with tempfile.TemporaryDirectory(prefix="plex-package-test-") as temp:
            env = {**os.environ, "CODEX_HOME": temp}

            def run(*args, cwd=temp):
                result = subprocess.run(
                    ["codex", *args], env=env, cwd=cwd, text=True,
                    capture_output=True, timeout=60,
                )
                self.assertEqual(result.returncode, 0, result.stderr)
                return json.loads(result.stdout)

            export = INSTALLER.build_plugin("codex")
            marketplace = read_json(ROOT / ".agents/plugins/marketplace.json")
            manifest = read_json(export / ".codex-plugin/plugin.json")
            run("plugin", "marketplace", "add", str(ROOT), "--json")
            run("plugin", "add", f'{manifest["name"]}@{marketplace["name"]}', "--json")
            inventory = run("plugin", "list", "--marketplace", marketplace["name"], "--json")
            self.assertEqual(len(inventory["installed"]), 1)
            installed = inventory["installed"][0]
            self.assertEqual(installed["version"], manifest["version"])
            self.assertTrue(installed["enabled"] and installed["installed"])
            roots = list((Path(temp).resolve() / "plugins/cache").rglob(".codex-plugin/plugin.json"))
            self.assertEqual(len(roots), 1)
            package = roots[0].parents[1]
            for directory in ("skills", "teams"):
                for source in (ROOT / directory).rglob("*"):
                    if source.is_file() and "__pycache__" not in source.parts:
                        copied = package / source.relative_to(ROOT)
                        self.assertTrue(copied.is_file(), copied)
                        self.assertTrue(copied.resolve().is_relative_to(package))
                        self.assertEqual(copied.read_bytes(), source.read_bytes())

            project_dir = Path(temp).resolve() / "sample-project"
            project_dir.mkdir()
            script_path = package / "skills/plex-setup/scripts/resolve_config.py"
            apply_res = subprocess.run(
                [
                    sys.executable, str(script_path),
                    "apply", str(project_dir),
                    "--host", "codex",
                    "--team", "bmad",
                    "--model-profile", "openai-plus",
                ],
                capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(apply_res.returncode, 0, apply_res.stderr)
            applied_payload = json.loads(apply_res.stdout)
            self.assertEqual(
                applied_payload["effective_roles"]["architect"],
                {"model": "gpt-6.2-sol", "reasoning": "medium"},
            )
            self.assertEqual(
                applied_payload["effective_roles"]["pm"],
                tomllib.loads((ROOT / "teams/bmad/profiles/openai.toml").read_text())["profiles"]["plus"]["pm"],
            )

            codex_config = Path(temp).resolve() / "config.toml"
            existing_cfg = codex_config.read_text() if codex_config.exists() else ""
            codex_config.write_text(
                existing_cfg + f'\n[projects."{project_dir.resolve()}"]\ntrust_level = "trusted"\n'
            )
            doctor_res = subprocess.run(
                ["codex", "doctor", "--json"],
                env=env, cwd=str(project_dir), text=True,
                capture_output=True, timeout=60,
            )
            doctor = json.loads(doctor_res.stdout)
            self.assertEqual(doctor["checks"]["config.load"]["status"], "ok", doctor["checks"]["config.load"])

    @unittest.skipUnless(shutil.which("claude"), "Claude Code CLI is not installed")
    def test_native_claude_validate_install_and_apply(self):
        with tempfile.TemporaryDirectory(prefix="plex-claude-test-") as temp:
            env = {**os.environ, "CLAUDE_CONFIG_DIR": temp, "DISABLE_AUTOUPDATER": "1"}

            def run(*args):
                result = subprocess.run(["claude", *args], env=env, cwd=temp,
                                        text=True, capture_output=True, timeout=60)
                self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
                return result.stdout

            export = INSTALLER.build_plugin("claude")
            validation = json.loads(run("plugin", "validate", str(export), "--json"))
            self.assertTrue(validation["success"], validation)
            for command in INSTALLER.plugin_commands("claude"):
                run(*command[1:])
            installed = [item for item in json.loads(run("plugin", "list", "--json"))
                         if not item["id"].endswith("@builtin")]
            self.assertEqual(len(installed), 1)
            self.assertEqual(installed[0]["id"], "plex@plex")
            self.assertTrue(installed[0]["enabled"])
            manifest = read_json(export / ".claude-plugin/plugin.json")
            self.assertEqual(installed[0]["version"], manifest["version"])
            package = Path(installed[0]["installPath"]).resolve()
            script = package / "skills/plex-setup/scripts/resolve_config.py"
            for team in ("pnet", "bmad"):
                project = Path(temp) / team
                project.mkdir()
                for operation, options in (("apply", ["--team", team, "--model-profile", "plus", "--instructions"]),
                                           ("check", [])):
                    result = subprocess.run(
                        [sys.executable, str(script), operation, str(project), "--host", "claude", *options],
                        env=env, text=True, capture_output=True, timeout=10)
                    self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
                    payload = json.loads(result.stdout)
                self.assertEqual(payload["status"], "in_sync")
                self.assertIn("plex:managed:start", (project / "CLAUDE.md").read_text())
                self.assertEqual(len(list((project / ".claude/agents").glob("plex-*.md"))),
                                 len(INSTALLER.CONFIG.resolve({"team": team})["roles"]))

            # Exercise the checkout entrypoint too: it must grant the cache path, not .build.
            project = Path(temp) / "pnet"
            result = subprocess.run([sys.executable, str(ROOT / "setup.py"), "--host", "claude", "--allow-claude-read",
                                     "--project", str(project), "--team", "pnet", "--yes", "--no-command"],
                                    env=env, text=True, capture_output=True, timeout=60)
            self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
            permissions = json.loads((project / ".claude/settings.local.json").read_text())["permissions"]["allow"]
            self.assertIn(f"Read(/{package}/skills/plex/**)", permissions)
            self.assertFalse(any(str(export) in rule for rule in permissions))
            receipt = tomllib.loads((project / ".plex/applied.toml").read_text())
            self.assertEqual(receipt["hosts"]["claude"]["permissions"]["package"], str(package))

    @unittest.skipUnless(shutil.which("claude"), "Claude Code CLI is not installed")
    def test_native_claude_update_refreshes_existing_cache(self):
        with tempfile.TemporaryDirectory(prefix="plex-claude-upgrade-") as temp:
            root = Path(temp)
            market = root / "market"
            (market / ".claude-plugin").mkdir(parents=True)
            plugin = market / "plugin"
            (plugin / ".claude-plugin").mkdir(parents=True)
            (market / ".claude-plugin/marketplace.json").write_text(json.dumps({
                "name": "plex-upgrade-fixture", "owner": {"name": "Fixture"},
                "plugins": [{"name": "plex", "source": "./plugin"}]}))
            manifest = plugin / ".claude-plugin/plugin.json"
            manifest.write_text('{"name":"plex","version":"0.0.1"}')
            env = {**os.environ, "CLAUDE_CONFIG_DIR": str(root / "config"), "DISABLE_AUTOUPDATER": "1"}
            def run(*args):
                result = subprocess.run(["claude", "plugin", *args], cwd=root, env=env,
                                        capture_output=True, text=True, timeout=60)
                self.assertEqual(result.returncode, 0, result.stderr or result.stdout)
                return result.stdout
            run("marketplace", "add", str(market))
            identity = "plex@plex-upgrade-fixture"
            run("install", identity, "--scope", "user")
            manifest.write_text('{"name":"plex","version":"0.0.2"}')
            run("marketplace", "add", str(market))
            for command in INSTALLER.plugin_commands("claude")[1:]:
                run(*[identity if arg == "plex@plex" else arg for arg in command[2:]])
            installed = json.loads(run("list", "--json"))[0]
            self.assertEqual(installed["version"], "0.0.2")
            self.assertTrue((Path(installed["installPath"]) / ".claude-plugin/plugin.json").is_file())

    @unittest.skipUnless(shutil.which("agy"), "Antigravity CLI is not installed")
    def test_native_antigravity_validate_and_install(self):
        with tempfile.TemporaryDirectory(prefix="plex-agy-test-") as temp:
            env = {**os.environ, "HOME": temp}
            export = INSTALLER.build_plugin("antigravity")
            val_res = subprocess.run(
                ["agy", "plugin", "validate", str(export), "--strict", "--json"],
                env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(val_res.returncode, 0, val_res.stderr or val_res.stdout)
            val_data = json.loads(val_res.stdout)
            self.assertEqual(val_data["findings"], [])
            self.assertEqual(val_data["components"]["skills"], 2)

            inst_res = subprocess.run(
                ["agy", "plugin", "install", str(export)],
                env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(inst_res.returncode, 0, inst_res.stderr)

            list_res = subprocess.run(
                ["agy", "plugin", "list", "--json"],
                env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(list_res.returncode, 0, list_res.stderr)
            installed = json.loads(list_res.stdout)
            self.assertEqual(len(installed), 1)
            self.assertEqual(installed[0]["name"], "plex")
            self.assertTrue(installed[0]["enabled"])

            project_dir = Path(temp).resolve() / "sample-project"
            project_dir.mkdir()
            script_path = Path(installed[0]["path"]) / "skills/plex-setup/scripts/resolve_config.py"
            apply_res = subprocess.run(
                [
                    sys.executable, str(script_path),
                    "apply", str(project_dir),
                    "--host", "antigravity",
                    "--team", "bmad",
                    "--model-profile", "google-plus",
                ],
                capture_output=True, text=True, timeout=10,
            )
            self.assertEqual(apply_res.returncode, 0, apply_res.stderr)
            applied_payload = json.loads(apply_res.stdout)
            self.assertEqual(
                applied_payload["effective_roles"]["architect"],
                {"model": "inherit", "reasoning": "medium"},
            )
            self.assertEqual(
                applied_payload["effective_roles"]["dev"],
                {"model": "inherit", "reasoning": "xhigh"},
            )

            shutil.copyfile(export / "assets/hero.webp", project_dir / ".agents/hero.webp")
            (project_dir / ".agents/plugin.json").write_text(
                '{"name":"project-agents","version":"1.0.0","logo":"hero.webp"}')
            agents_val = subprocess.run(
                ["agy", "plugin", "validate", str(project_dir / ".agents"), "--strict", "--json"],
                env=env, capture_output=True, text=True, timeout=30,
            )
            self.assertEqual(agents_val.returncode, 0, agents_val.stderr or agents_val.stdout)
            agents_data = json.loads(agents_val.stdout)
            self.assertEqual(agents_data["findings"], [])
            self.assertEqual(agents_data["components"]["agents"], 8)


if __name__ == "__main__":
    unittest.main()
