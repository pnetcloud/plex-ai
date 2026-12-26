"""Installer entry points, unattended runs and isolated native installation."""

import json
import importlib.util
import io
from contextlib import redirect_stdout, redirect_stderr
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import tomllib
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]


class InstallerTests(unittest.TestCase):
    def test_interaction_is_shared_between_clients_and_preserved_on_refresh(self):
        spec = importlib.util.spec_from_file_location("plex_interaction_installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            options = ["--scope", "project", "--project", temp, "--roles-only", "--yes", "--no-instructions"]
            self.assertEqual(installer.main([*options, "--client", "codex", "--client", "claude", "--interaction", "auto"]), 0)
            self.assertEqual(installer.main([*options, "--client", "codex", "--model-profile", "plus"]), 0)
            preset = tomllib.loads((Path(temp) / ".plex/preset.toml").read_text())
            self.assertNotIn("coordinator_token_budget", preset)
            self.assertNotIn("subagent_token_budget", preset)
            snapshot = tomllib.loads((Path(temp) / ".plex/resolved.toml").read_text())
            self.assertEqual(snapshot["interaction"], "auto")
            for host in ("codex", "claude"):
                self.assertEqual(installer.CONFIG.check_project(Path(temp), host)["status"], "in_sync")

    def test_interactive_interaction_is_selected_once_shared_and_reused(self):
        spec = importlib.util.spec_from_file_location("plex_mode_installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            options = ["--project", temp, "--scope", "project", "--roles-only", "--no-instructions",
                       "--team", "pnet", "--model-profile", "plus", "--max-agents", "2",
                       "--client", "codex", "--client", "claude"]
            for expected_default in ("balanced", "auto"):
                def choose(label, choices, default):
                    if label == "Interaction mode":
                        self.assertEqual(default, expected_default)
                        self.assertEqual(set(choices), set(installer.CONFIG.INTERACTIONS))
                        return "auto"
                    if label == "Apply this plan?":
                        self.assertEqual(default, "yes")
                    return default
                with patch.object(installer.sys.stdin, "isatty", return_value=True), \
                        patch.object(installer, "choose", side_effect=choose) as menu:
                    self.assertEqual(installer.main(options), 0)
                self.assertEqual(sum(call.args[0] == "Interaction mode" for call in menu.call_args_list), 1)
                self.assertEqual(tomllib.loads((Path(temp) / ".plex/preset.toml").read_text())["interaction"], "auto")
                for host in ("codex", "claude"):
                    state = installer.CONFIG.check_project(Path(temp), host)
                    self.assertEqual(state["resolved"]["interaction"], "auto")
                    self.assertEqual(state["status"], "in_sync")
            with patch.object(installer.sys.stdin, "isatty", return_value=True), \
                    patch.object(installer, "choose", return_value="yes") as menu:
                self.assertEqual(installer.main([*options, "--interaction", "interactive"]), 0)
                self.assertNotIn("Interaction mode", [call.args[0] for call in menu.call_args_list])
            self.assertEqual(tomllib.loads((Path(temp) / ".plex/preset.toml").read_text())["interaction"], "interactive")

    def test_existing_installation_refresh_skips_menus_preserves_legacy_profile_and_instruction_choices(self):
        spec = importlib.util.spec_from_file_location("plex_refresh_installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            project = Path(temp).resolve()
            installer.CONFIG.apply_project(project, "codex", team="pnet", model_profile="openai-plus",
                                           interaction="auto", max_agents=2,
                                           host_overrides={"codex": {"dev": {"reasoning": "high"}}})
            installer.CONFIG.apply_project(project, "claude", instructions=True)
            preset = project / ".plex/preset.toml"
            before = preset.read_bytes()
            def choose(label, choices, default):
                if label == "Existing Plex installation":
                    self.assertEqual(default, "refresh")
                    return "refresh"
                self.assertEqual(label, "Apply this plan?")
                self.assertEqual(default, "yes")
                return default
            with patch.object(installer.sys.stdin, "isatty", return_value=True), \
                    patch.object(installer, "choose", side_effect=choose) as menu, \
                    patch.object(installer, "ask_text", side_effect=AssertionError("Unexpected settings question")):
                self.assertEqual(installer.main(["--project", temp, "--scope", "project", "--roles-only",
                                                 "--client", "codex", "--client", "claude"]), 0)
            self.assertEqual(sum(call.args[0] == "Existing Plex installation" for call in menu.call_args_list), 1)
            self.assertEqual(preset.read_bytes(), before)
            self.assertFalse((project / "AGENTS.md").exists())
            self.assertTrue((project / "CLAUDE.md").is_file())
            for host in ("codex", "claude"):
                self.assertEqual(installer.CONFIG.check_project(project, host)["status"], "in_sync")

    def test_refresh_applies_compatibility_fixes_and_retains_overrides(self):
        spec = importlib.util.spec_from_file_location("plex_upgrade_installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            project = Path(temp).resolve()
            installer.CONFIG.apply_project(project, "codex", team="pnet", model_profile="plus",
                                           host_overrides={"codex": {"dev": {"reasoning": "high"}}}, instructions=True)
            preset = project / ".plex/preset.toml"
            preset.write_text(preset.read_text().replace('interaction = "balanced"\n', ''))
            file = project / "AGENTS.md"
            content = file.read_bytes()
            start, end = installer.CONFIG.instruction_span(content)
            legacy = content[start:end].replace(installer.CONFIG.PLEX_START, b"<!-- plex:start -->").replace(installer.CONFIG.PLEX_END, b"<!-- plex:end -->")
            file.write_bytes(b"Personal instructions.\n" + legacy + b"\n")
            receipt_path = project / ".plex/applied.toml"
            receipt = tomllib.loads(receipt_path.read_text())
            receipt["hosts"]["codex"]["instructions"]["sha256"] = installer.CONFIG.sha256_bytes(legacy)
            receipt_path.write_text(installer.CONFIG.metadata_toml(receipt))
            with patch.object(installer.sys.stdin, "isatty", return_value=True), \
                    patch.object(installer, "choose", side_effect=lambda label, choices, default: "refresh" if label == "Existing Plex installation" else "yes"):
                self.assertEqual(installer.main(["--project", temp, "--scope", "project", "--client", "codex", "--roles-only"]), 0)
            saved = tomllib.loads(preset.read_text())
            self.assertEqual(saved["interaction"], "balanced")
            self.assertEqual(saved["codex"]["dev"], {"reasoning": "high"})
            self.assertTrue(file.read_bytes().startswith(b"Personal instructions.\n"))
            self.assertIn(installer.CONFIG.PLEX_START, file.read_bytes())
            self.assertNotIn(b"<!-- plex:start -->", file.read_bytes())
            self.assertEqual(installer.CONFIG.check_project(project, "codex")["status"], "in_sync")

    def test_unknown_receipt_format_stops_before_plugin_or_role_writes(self):
        spec = importlib.util.spec_from_file_location("plex_future_installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            project = Path(temp).resolve()
            installer.CONFIG.apply_project(project, "codex")
            receipt_path = project / ".plex/applied.toml"
            receipt = tomllib.loads(receipt_path.read_text())
            receipt["future_format"] = 999
            receipt_path.write_text(installer.CONFIG.metadata_toml(receipt))
            before = {p: p.read_bytes() for p in project.rglob("*") if p.is_file()}
            with patch.object(installer, "build_plugin") as build:
                self.assertEqual(installer.main(["--project", temp, "--client", "codex", "--roles-only", "--yes"]), 1)
                build.assert_not_called()
            self.assertEqual(before, {p: p.read_bytes() for p in project.rglob("*") if p.is_file()})

    def test_preview_and_roles_only_do_not_build_plugins(self):
        spec = importlib.util.spec_from_file_location("plex_installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()), \
                patch.object(installer, "build_plugin") as build:
            for host in ("codex", "claude", "antigravity"):
                self.assertEqual(installer.main(["--scope", "project", "--no-instructions", "--project", temp, "--host", host,
                                                 "--dry-run"]), 0)
            self.assertEqual(installer.main(["--scope", "project", "--no-instructions", "--project", temp, "--host", "codex",
                                             "--roles-only", "--yes"]), 0)
            build.assert_not_called()

    def test_user_command_install_repeat_and_run_from_project(self):
        with tempfile.TemporaryDirectory() as temp:
            env = {
                **os.environ,
                "HOME": temp,
                "UV_CACHE_DIR": os.environ.get("UV_CACHE_DIR", str(Path.home() / ".cache/uv")),
                "UV_PYTHON_INSTALL_DIR": os.environ.get("UV_PYTHON_INSTALL_DIR", str(Path.home() / ".local/share/uv/python")),
                "PATH": f"{Path(shutil.which('uv')).parent}:/usr/bin:/bin",
            }
            command = Path(temp).resolve() / ".local/bin/plex"
            for _ in range(2):
                result = self.run_setup("--install-command", env=env)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(command.resolve(), ROOT / "setup.sh")
                self.assertIn('export PATH=', result.stdout)
            project = Path(temp).resolve() / "project with spaces"
            project.mkdir()
            result = subprocess.run(
                [str(command), "--project", ".", "--host", "codex", "--dry-run"],
                cwd=project, env=env, input="", capture_output=True, text=True, timeout=15,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn(str(project), result.stdout)
            self.assertEqual(list(project.iterdir()), [])
            fallback_bin = Path(temp).resolve() / "fallback-bin"
            fallback_bin.mkdir()
            (fallback_bin / "python3").symlink_to(sys.executable)
            fallback = subprocess.run(
                [str(command), "--project", ".", "--host", "codex", "--roles-only", "--yes"],
                cwd=project, env={**env, "PATH": f"{fallback_bin}:/usr/bin:/bin"}, input="",
                capture_output=True, text=True, timeout=15,
            )
            self.assertEqual(fallback.returncode, 0, fallback.stderr)
            self.assertTrue((project / ".plex/applied.toml").is_file())

    def test_wrong_claude_cache_version_does_not_write_roles(self):
        spec = importlib.util.spec_from_file_location("plex_cache_guard", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            home = Path(temp).resolve() / 'home'
            project = Path(temp).resolve() / 'project'
            project.mkdir()
            package = home / 'cache/old'
            (package / '.claude-plugin').mkdir(parents=True)
            (package / '.claude-plugin/plugin.json').write_text('{"name":"plex","version":"0.0.1"}')
            inventory = json.dumps([{'id': 'plex@plex', 'scope': 'user', 'enabled': True, 'installPath': str(package)}])
            with patch.dict(os.environ, {'HOME': str(home), 'CLAUDE_CONFIG_DIR': str(home / '.claude')}), patch.object(installer, 'build_plugin'), patch.object(installer.shutil, 'which', return_value='/bin/claude'), patch.object(installer, 'run', return_value=inventory):
                self.assertEqual(installer.main(['--host', 'claude', '--project', str(project), '--team', 'pnet', '--yes', '--no-command']), 1)
            self.assertFalse((project / '.claude/agents/plex-pm.md').exists())
            self.assertFalse((project / '.claude/settings.local.json').exists())

    def test_full_install_shares_plugin_and_creates_command_with_local_team(self):
        spec = importlib.util.spec_from_file_location("plex_full_installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()) as output:
            home = Path(temp).resolve() / "home"
            project = Path(temp).resolve() / "project"
            project.mkdir()
            (project / "CLAUDE.md").write_text("Personal rules.\n")
            env = {"HOME": str(home), "CLAUDE_CONFIG_DIR": str(home / ".claude")}
            package = home / 'cache/plex'
            (package / '.claude-plugin').mkdir(parents=True)
            (package / '.claude-plugin/plugin.json').write_text(json.dumps({'name': 'plex', 'version': json.loads((ROOT / 'plugins/claude/.claude-plugin/plugin.json').read_text())['version']}))
            inventory = json.dumps([{"id": "plex@plex", "scope": "user", "enabled": True, "installPath": str(package)}])
            with patch.dict(os.environ, env), patch.object(installer, "build_plugin"), \
                    patch.object(installer.shutil, "which", return_value="/bin/claude"), \
                    patch.object(installer, "run", return_value=inventory) as run:
                args = ["--host", "claude", "--project", str(project), "--yes"]
                self.assertEqual(installer.main(args), 0)
                self.assertIn(["claude", "plugin", "install", "plex@plex", "--scope", "user"],
                              [call.args[0] for call in run.call_args_list])
                self.assertEqual((home / ".local/bin/plex").resolve(), ROOT / "setup.sh")
                self.assertEqual(len(list((project / ".claude/agents").glob("plex-*.md"))), 7)
                self.assertTrue((project / "CLAUDE.md").read_text().startswith("Personal rules.\n"))
                self.assertFalse((project / "skills").exists())
                before = {p.relative_to(project): p.read_bytes() for p in project.rglob('*') if p.is_file()}
                self.assertEqual(installer.main(args), 0)
                self.assertEqual(before, {p.relative_to(project): p.read_bytes() for p in project.rglob('*') if p.is_file()})
            self.assertIn("No separate plex-setup step", output.getvalue())

    def test_disabled_plugin_stops_before_team_or_command_writes(self):
        spec = importlib.util.spec_from_file_location("plex_failed_plugin", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            project = Path(temp).resolve() / "project"
            project.mkdir()
            with patch.dict(os.environ, {"HOME": str(Path(temp).resolve() / "home")}), \
                    patch.object(installer, "build_plugin"), \
                    patch.object(installer.shutil, "which", return_value="/bin/claude"), \
                    patch.object(installer, "run", return_value="[]"):
                self.assertEqual(installer.main(["--host", "claude", "--project", str(project), "--yes"]), 1)
            self.assertEqual(list(project.iterdir()), [])
            self.assertFalse((Path(temp).resolve() / "home/.local/bin/plex").exists())

    def test_existing_other_checkout_or_foreign_command_does_not_block_setup(self):
        spec = importlib.util.spec_from_file_location("plex_existing_command", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        for kind in ("other-checkout", "foreign-file", "broken-link"):
            with self.subTest(kind=kind), tempfile.TemporaryDirectory() as temp, \
                    redirect_stdout(io.StringIO()) as output:
                root = Path(temp).resolve()
                home, project = root / "home", root / "project"
                project.mkdir()
                command = home / ".local/bin/plex"
                command.parent.mkdir(parents=True)
                if kind == "foreign-file":
                    command.write_text("personal command")
                else:
                    target = root / "other/setup.sh"
                    if kind == "other-checkout":
                        target.parent.mkdir()
                        target.write_text("existing Plex checkout")
                    command.symlink_to(target)
                before = os.readlink(command) if command.is_symlink() else command.read_text()
                package = home / 'cache/plex'
                (package / '.claude-plugin').mkdir(parents=True)
                (package / '.claude-plugin/plugin.json').write_text(json.dumps({'name': 'plex', 'version': json.loads((ROOT / 'plugins/claude/.claude-plugin/plugin.json').read_text())['version']}))
                inventory = json.dumps([{"id": "plex@plex", "scope": "user", "enabled": True, "installPath": str(package)}])
                with patch.dict(os.environ, {"HOME": str(home)}), \
                        patch.object(installer, "build_plugin"), \
                        patch.object(installer.shutil, "which", return_value="/bin/claude"), \
                        patch.object(installer, "run", return_value=inventory):
                    self.assertEqual(installer.main(["--host", "claude", "--project", str(project), "--yes"]), 0)
                self.assertEqual(before, os.readlink(command) if command.is_symlink() else command.read_text())
                self.assertEqual(installer.CONFIG.check_project(project, "claude")["status"], "in_sync")
                self.assertIn("Keeping existing command", output.getvalue())

    def test_user_command_upgrades_this_checkouts_previous_shortcut(self):
        with tempfile.TemporaryDirectory() as temp:
            command = Path(temp).resolve() / ".local/bin/plex"
            command.parent.mkdir(parents=True)
            command.symlink_to(ROOT / "setup.py")
            result = self.run_setup("--install-command", env={**os.environ, "HOME": temp})
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(command.resolve(), ROOT / "setup.sh")

    def test_source_checkout_is_not_the_implicit_target_project(self):
        spec = importlib.util.spec_from_file_location("plex_target_installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            with patch.object(installer.sys.stdin, "isatty", return_value=True), \
                    patch.object(installer.Path, "cwd", return_value=ROOT), \
                    patch.object(installer, "choose", side_effect=lambda label, choices, default: "no" if label == "Apply this plan?" else default), \
                    patch.object(installer, "ask_text", side_effect=["", temp, "3"]) as prompt:
                self.assertEqual(installer.main(["--host", "codex", "--roles-only"]), 0)
            self.assertEqual(prompt.call_args_list[0].args, ("Project directory", ""))
            self.assertEqual(prompt.call_args_list[1].args, ("Project directory", ""))
            self.assertEqual(list(Path(temp).resolve().iterdir()), [])

    def test_user_command_preserves_foreign_file_and_broken_link(self):
        with tempfile.TemporaryDirectory() as temp:
            env = {**os.environ, "HOME": temp}
            command = Path(temp).resolve() / ".local/bin/plex"
            command.parent.mkdir(parents=True)
            command.write_text("existing command")
            result = self.run_setup("--install-command", env=env)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(command.read_text(), "existing command")
            command.unlink()
            command.symlink_to(Path(temp).resolve() / "missing")
            result = self.run_setup("--install-command", env=env)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(os.readlink(command), str(Path(temp).resolve() / "missing"))

    def test_interactive_menu_can_cancel_without_writes(self):
        spec = importlib.util.spec_from_file_location("plex_installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()) as output:
            with patch.object(installer.sys.stdin, "isatty", return_value=True), \
                    patch("builtins.input", side_effect=["invalid", "pnet", "inherit", "balanced", "0", "bad", "", "no"]):
                result = installer.main(["--scope", "project", "--no-instructions", "--project", temp, "--host", "codex", "--roles-only"])
            self.assertEqual(result, 0)
            self.assertIn("Choose a listed name", output.getvalue())
            self.assertIn("Cancelled", output.getvalue())
            self.assertIn("Enter a positive whole number", output.getvalue())
            self.assertLess(output.getvalue().index("1. inherit"), output.getvalue().index("openai-basic"))
            self.assertIn("Use client defaults for subagent models and reasoning", output.getvalue())
            self.assertIn("Mixed models for execution, planning and review", output.getvalue())
            self.assertIn("Root coordinator", output.getvalue())
            self.assertEqual(list(Path(temp).resolve().iterdir()), [])

    def test_shared_concurrency_prompt_persists_and_cli_can_override(self):
        spec = importlib.util.spec_from_file_location("plex_installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            common = ["--project", temp, "--host", "codex", "--roles-only", "--scope", "project", "--no-instructions"]
            for default in ("3", "6"):
                with patch.object(installer.sys.stdin, "isatty", return_value=True), \
                        patch.object(installer, "choose", side_effect=lambda label, choices, default: {
                            "Existing Plex installation": "configure", "Work mode": "pnet",
                            "Model profile": "inherit", "Interaction mode": "balanced", "Apply this plan?": "yes",
                        }.get(label, default)), \
                        patch.object(installer, "ask_text", return_value="6") as prompt:
                    self.assertEqual(installer.main(common), 0)
                prompt.assert_called_once_with("Parallel agents", default)
                source = Path(temp).resolve() / ".plex/preset.toml"
                self.assertEqual(tomllib.loads(source.read_text())["max_agents"], 6)
            result = self.run_setup(*common, "--yes", "--max-agents", "2")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(tomllib.loads(source.read_text())["max_agents"], 2)
            result = self.run_setup(*common, "--yes", "--model-profile", "openai-plus")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(tomllib.loads(source.read_text())["max_agents"], 2)

    def test_missing_bmad_can_switch_to_pnet_without_initialization(self):
        spec = importlib.util.spec_from_file_location("plex_bmad_fallback", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        def choose(label, choices, default):
            if "runtime" in label:
                return "pnet"
            return "yes" if label == "Apply this plan?" else default
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()), \
                patch.object(installer.sys.stdin, "isatty", return_value=True), \
                patch.object(installer, "choose", side_effect=choose), \
                patch.object(installer, "ask_text", side_effect=lambda label, default: default), \
                patch.object(installer, "plan_bmad_init") as plan:
            self.assertEqual(installer.main(["--project", temp, "--host", "codex", "--scope", "project",
                                             "--team", "bmad", "--roles-only", "--no-instructions"]), 0)
            plan.assert_not_called()
            self.assertFalse((Path(temp) / "_bmad").exists())
            self.assertEqual(tomllib.loads((Path(temp) / ".plex/resolved.toml").read_text())["team"], "pnet")

    def test_bmad_init_dry_run_never_discovers_or_writes_runtime(self):
        spec = importlib.util.spec_from_file_location("plex_bmad_preview", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()), \
                patch.object(installer, "plan_bmad_init") as plan:
            self.assertEqual(installer.main(["--project", temp, "--host", "codex", "--scope", "project",
                                             "--team", "bmad", "--init-bmad", "--dry-run"]), 0)
            with patch.object(installer, "run", side_effect=AssertionError("preview ran a command")):
                self.assertEqual(installer.main(["--project", temp, "--host", "codex", "--scope", "project",
                                                 "--team", "bmad", "--install-bmad", "--dry-run"]), 0)
            plan.assert_not_called()
            self.assertEqual(list(Path(temp).iterdir()), [])

    def test_bmad_skill_catalog_parser_handles_cli_terminal_output(self):
        spec = importlib.util.spec_from_file_location("plex_bmad_catalog", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        output = ("\x1b[?25l◇ Available Skills\r\n│\r\n│    bmad\r\n│\r\n"
                  "│    bmad-agent-po\r\n│\r\n└ Use --skill <name> to install specific skills\n\x1b[?25h")
        self.assertEqual(installer.parse_bmad_source_skills(output), {"bmad", "bmad-agent-po"})

    def test_bmad_dependency_installation_preflights_and_only_installs_missing_skills(self):
        spec = importlib.util.spec_from_file_location("plex_bmad_dependencies", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        for host, agent in installer.BMAD_AGENTS.items():
            with self.subTest(host=host), tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
                root = Path(temp)
                required = installer.bmad_required_skills()
                retained = required[0]
                retained_path = root / retained / "SKILL.md"
                retained_path.parent.mkdir(parents=True)
                retained_path.write_text("keep this version")

                def catalog(names):
                    return ("◇ Available Skills\n│\n" + "".join(f"│    {name}\n│\n" for name in names)
                            + "└ Use --skill <name> to install specific skills\n")

                def run_with_catalog(source_names, install_names):
                    def run(command, project):
                        self.assertIn(installer.BMAD_SKILLS_SOURCE, command)
                        if "--list" in command:
                            return catalog(source_names)
                        self.assertEqual(command[command.index("--agent") + 1], agent)
                        self.assertEqual("--copy" in command, host == "claude")
                        self.assertEqual(command[command.index("--skill") + 1:-1], install_names)
                        self.assertEqual(command[-1], "--yes")
                        self.assertNotIn("*", command)
                        for name in install_names:
                            path = root / name / "SKILL.md"
                            path.parent.mkdir(parents=True, exist_ok=True)
                            path.write_text("fixture")
                    return run

                missing = [name for name in required if name != retained]
                with patch.object(installer.shutil, "which", return_value="npx"), \
                        patch.object(installer, "bmad_user_skills", return_value=root), \
                        patch.object(installer, "run", side_effect=run_with_catalog(
                            [name for name in required if name != "bmad-agent-po"], missing)) as run:
                    with self.assertRaisesRegex(ValueError, "bmad-agent-po.*No user skills were changed"):
                        installer.install_bmad_dependencies(ROOT, host)
                    self.assertEqual(run.call_count, 1)
                self.assertEqual(retained_path.read_text(), "keep this version")
                self.assertFalse((root / "bmad-agent-po/SKILL.md").exists())

                with patch.object(installer.shutil, "which", return_value="npx"), \
                        patch.object(installer, "bmad_user_skills", return_value=root), \
                        patch.object(installer, "run", side_effect=run_with_catalog(required, missing)) as run:
                    installer.install_bmad_dependencies(ROOT, host)
                    self.assertEqual(run.call_count, 2)
                self.assertEqual(retained_path.read_text(), "keep this version")
                self.assertTrue(all((root / name / "SKILL.md").is_file() for name in required))

    def test_bmad_install_skips_complete_skills_and_protects_incomplete_paths(self):
        spec = importlib.util.spec_from_file_location("plex_bmad_skip", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            root = Path(temp)
            for name in installer.bmad_required_skills():
                path = root / name / "SKILL.md"
                path.parent.mkdir(parents=True)
                path.write_text("existing")
            with patch.object(installer, "bmad_user_skills", return_value=root), \
                    patch.object(installer, "run", side_effect=AssertionError("unnecessary command")), \
                    patch.object(installer.shutil, "which", side_effect=AssertionError("unnecessary npx check")):
                installer.install_bmad_dependencies(ROOT, "claude")
            incomplete = root / "bmad-agent-po"
            (incomplete / "SKILL.md").unlink()
            (incomplete / "notes.txt").write_text("user data")
            with patch.object(installer, "bmad_user_skills", return_value=root), \
                    patch.object(installer, "run", side_effect=AssertionError("must not overwrite")):
                with self.assertRaisesRegex(ValueError, "left unchanged"):
                    installer.install_bmad_dependencies(ROOT, "claude")
            self.assertEqual((incomplete / "notes.txt").read_text(), "user data")

    def test_codex_bmad_install_uses_official_plugins_without_copying_skills(self):
        spec = importlib.util.spec_from_file_location("plex_bmad_codex_plugins", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        plugin_names = ("bmad-core-tools", "bmad-method")
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            home = Path(temp).resolve()
            codex_home = home / ".codex"
            installed = []

            def run(command, project):
                self.assertEqual(project, ROOT)
                self.assertEqual(command[:2], ["codex", "plugin"])
                if command[2:] == ["list", "--json", "--marketplace", "bmad"]:
                    return json.dumps({"installed": installed})
                if command[2:] == ["marketplace", "list", "--json"]:
                    market = {"name": "bmad", "marketplaceSource": {"source": installer.BMAD_CODEX_MARKETPLACE}}
                    return json.dumps({"marketplaces": [market] if installed else []})
                if command[2] == "marketplace":
                    self.assertEqual(command[3:], ["add", installer.BMAD_CODEX_MARKETPLACE, "--json"])
                    return "{}"
                self.assertEqual(command[2], "add")
                name = command[3].removesuffix("@bmad")
                self.assertIn(name, plugin_names)
                marker = codex_home / "plugins/cache/bmad" / name / "7.2.1/skills" / (
                    "bmod-" + name.removeprefix("bmad-")) / "SKILL.md"
                marker.parent.mkdir(parents=True)
                marker.write_text("fixture")
                installed.append({"name": name, "marketplaceName": "bmad", "installed": True,
                                  "enabled": True, "version": "7.2.1"})
                return "{}"

            with (patch.dict(os.environ, {"HOME": str(home), "CODEX_HOME": str(codex_home)}),
                  patch.object(installer, "host_cli", return_value="codex"),
                  patch.object(installer, "run", side_effect=run) as command):
                installer.install_bmad_dependencies(ROOT, "codex")
                self.assertEqual([x["name"] for x in installed], list(plugin_names))
                self.assertFalse((home / ".agents/skills").exists())
                command.reset_mock()
                installer.install_bmad_dependencies(ROOT, "codex")
                self.assertEqual(command.call_count, 2)
                self.assertTrue(all("list" in call.args[0] for call in command.call_args_list))

    def test_missing_bmad_plugins_offer_installation_or_clean_cancel(self):
        spec = importlib.util.spec_from_file_location("plex_bmad_offer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        for answer in ("yes", "no"):
            with self.subTest(answer=answer), tempfile.TemporaryDirectory() as temp, \
                    redirect_stdout(io.StringIO()):
                project = Path(temp).resolve()
                plan = {"skill": project / "installed/bmad", "command": [], "answers": {}}
                def choose(label, choices, default):
                    if label == "Install required official BMad dependencies for this user?":
                        return answer
                    return "yes" if label == "Apply this plan?" else default
                def initialize(project, plan):
                    scripts = project / "_bmad/scripts"
                    scripts.mkdir(parents=True)
                    for name in installer.BMAD_RUNTIME_SCRIPTS:
                        (scripts / name).write_text("print('{}')")
                with patch.object(installer.sys.stdin, "isatty", return_value=True), \
                        patch.object(installer, "choose", side_effect=choose), \
                        patch.object(installer, "ask_text", side_effect=lambda label, default: default), \
                        patch.object(installer, "plan_bmad_init", side_effect=[installer.BMadNotInstalled("missing"), plan]), \
                        patch.object(installer, "install_bmad_dependencies") as install, \
                        patch.object(installer, "initialize_bmad", side_effect=initialize):
                    self.assertEqual(installer.main(["--project", str(project), "--scope", "project", "--host", "codex",
                                                     "--team", "bmad", "--roles-only", "--no-instructions"]), 0)
                    if answer == "yes":
                        install.assert_called_once_with(project, "codex")
                        self.assertEqual(len(list((project / ".codex/agents").glob("plex-*.toml"))), 8)
                    else:
                        install.assert_not_called()
                        self.assertEqual(list(project.iterdir()), [])

    def test_bmad_init_plan_asks_only_official_questions_and_cleans_answer_file(self):
        spec = importlib.util.spec_from_file_location("plex_bmad_init", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()):
            project = Path(temp).resolve()
            skill = project / "installed/bmad"
            questions = [{"module": "method", "key": "output.folder", "prompt": "Output folder?",
                          "default": "docs"}]
            def run(command, cwd):
                if "--list-config-questions" in command:
                    return json.dumps(questions)
                answers = Path(command[command.index("--module-answers") + 1])
                parsed = tomllib.loads(answers.read_text())
                self.assertEqual(parsed, {"modules": {"method": {"output.folder": 'a"b\nc'}}})
                runtime = project / "_bmad/scripts"
                runtime.mkdir(parents=True)
                for name in installer.BMAD_RUNTIME_SCRIPTS:
                    (runtime / name).write_text("# official fixture")
                paths.append(answers)
                return ""
            paths = []
            with patch.object(installer, "find_bmad_skill", return_value=skill), \
                    patch.object(installer.shutil, "which", return_value="uv"), \
                    patch.object(installer, "ask_text", return_value='a"b\nc') as ask, \
                    patch.object(installer, "run", side_effect=run):
                plan = installer.plan_bmad_init(project, "codex", None, True)
                ask.assert_called_once_with("Output folder?", "docs")
                self.assertFalse((project / "_bmad").exists())
                installer.initialize_bmad(project, plan)
            self.assertTrue(installer.bmad_runtime_ready(project))
            self.assertFalse(installer.needs_bmad_init(project, False))
            self.assertTrue(installer.needs_bmad_init(project, True))
            method = project / "_bmad/method/scripts"
            method.mkdir(parents=True)
            (method / "tickets.py").touch()
            self.assertFalse(installer.needs_bmad_init(project, True))
            self.assertFalse(installer.bmad_runtime_files(project)["spec_lint"])
            self.assertFalse(paths[0].exists())

    def test_bmad_setup_discovery_requires_enabled_installed_codex_plugin(self):
        spec = importlib.util.spec_from_file_location("plex_bmad_discovery", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp:
            home = Path(temp).resolve()
            project = home / "project"
            project.mkdir()
            skill = home / ".codex/plugins/cache/bmad/bmad-core-tools/7.2.1/skills/bmad"
            for name in ("SKILL.md", "module-manifest.toml", "scripts/setup.py", "assets/config.template.toml"):
                target = skill / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text("fixture")
            marker = skill.parent / "bmod-core-tools/SKILL.md"
            marker.parent.mkdir()
            marker.write_text("fixture")
            entry = {"name": "bmad-core-tools", "installed": True, "enabled": True,
                     "marketplaceName": "bmad", "version": "7.2.1"}
            method = {**entry, "name": "bmad-method"}
            method_marker = home / ".codex/plugins/cache/bmad/bmad-method/7.2.1/skills/bmod-method/SKILL.md"
            method_marker.parent.mkdir(parents=True)
            method_marker.write_text("fixture")
            with (patch.dict(os.environ, {"HOME": str(home), "CODEX_HOME": str(home / ".codex")}),
                  patch.object(installer.shutil, "which", return_value="fixture"),
                  patch.object(installer, "codex_bmad_marketplace", return_value=True),
                  patch.object(installer, "bmad_plugin_inventory", return_value=[entry, method]) as inventory):
                self.assertEqual(installer.find_bmad_skill(project, "codex"), skill)
                with patch.object(installer, "run", return_value="[]"):
                    plan = installer.plan_bmad_init(project, "codex", None, False)
                    self.assertEqual(plan["command"].count("--root"), 2)
                    explicit = installer.plan_bmad_init(project, "codex", skill, False)
                    self.assertEqual(explicit["command"], plan["command"])
                    inventory.return_value = [
                        {"id": item["name"]+"@bmad", "scope": "user", "version": "7.2.1",
                         "enabled": True, "installPath": str(root.parent)}
                        for item, root in [(entry, skill.parent), (method, method_marker.parent.parent)]]
                    self.assertEqual(installer.plan_bmad_init(project, "claude", skill, False)["command"],
                                     plan["command"])
                    with self.assertRaisesRegex(ValueError, "Method runtime missing"):
                        installer.initialize_bmad(project, plan)
                inventory.return_value = [entry]
                with self.assertRaisesRegex(installer.BMadNotInstalled, "Core Tools and Method"):
                    installer.find_bmad_skill(project, "codex")
                inventory.return_value = [{**entry, "enabled": False}]
                with self.assertRaisesRegex(ValueError, "disabled"):
                    installer.find_bmad_skill(project, "codex")
                inventory.return_value = []
                with self.assertRaises(installer.BMadNotInstalled):
                    installer.find_bmad_skill(project, "codex")
                old = project / ".agents/skills/bmad"
                shutil.copytree(skill, old)
                self.assertEqual(installer.find_bmad_skill(project, "codex"), old)
                inventory.return_value = [entry, method]
                self.assertEqual(installer.find_bmad_skill(project, "codex"), skill)
                self.assertEqual(installer.find_bmad_skill(project, "codex", old), old)

    def test_bmad_antigravity_global_skill_precedence(self):
        spec = importlib.util.spec_from_file_location("installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, {"HOME": str(Path(temp) / "alias")}):
            home = Path(temp).resolve() / "home"
            home.mkdir()
            # macOS also exposes temporary homes through /var -> /private/var.
            (Path(temp) / "alias").symlink_to(home, target_is_directory=True)
            self.assertEqual(installer.bmad_user_skills("antigravity").resolve(), home / ".agents/skills")
            for folder in (".gemini/antigravity/skills", ".agents/skills", ".gemini/config/skills"):
                skill = home / folder / "bmad"
                for name in ("SKILL.md", "bmod.toml", "scripts/setup.py", "assets/config.template.toml"):
                    (skill / name).parent.mkdir(parents=True, exist_ok=True)
                    (skill / name).touch()
                self.assertEqual(installer.find_bmad_skill(home / "project", "antigravity"), skill)

    def test_bmad_codex_foreign_marketplace_preserved(self):
        spec = importlib.util.spec_from_file_location("installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        foreign = {"name": "bmad", "marketplaceSource": {"source": "other"}}
        with patch.object(installer, "run", return_value=json.dumps({"marketplaces": [foreign]})) as run:
            with self.assertRaisesRegex(ValueError, "differs"):
                installer.install_bmad_dependencies(ROOT, "codex")
            self.assertEqual(run.call_count, 1)
            self.assertIn("list", run.call_args.args[0])

    def test_interactive_bmad_init_can_be_cancelled_without_writes(self):
        spec = importlib.util.spec_from_file_location("plex_installer", ROOT / "setup.py")
        installer = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(installer)
        with tempfile.TemporaryDirectory() as temp, redirect_stdout(io.StringIO()) as output, \
                redirect_stderr(io.StringIO()) as errors:
            with patch.object(installer.sys.stdin, "isatty", return_value=True), \
                    patch("builtins.input", side_effect=["bmad", "cancel"]), \
                    patch.object(installer, "run") as run, \
                    patch.object(installer.shutil, "which", return_value="/mock/codex"):
                result = installer.main(["--scope", "project", "--no-instructions", "--project", temp, "--host", "codex"])
            self.assertEqual(result, 0)
            self.assertEqual(errors.getvalue(), "")
            self.assertNotIn("Model profile", output.getvalue())
            run.assert_not_called()
            self.assertEqual(list(Path(temp).resolve().iterdir()), [])

    def run_setup(self, *args, env=None, stdin=""):
        return subprocess.run(
            [sys.executable, str(ROOT / "setup.py"), *map(str, args)],
            input=stdin, capture_output=True, text=True, timeout=60, env=env,
        )

    def test_preview_is_read_only_without_host_cli(self):
        with tempfile.TemporaryDirectory(prefix="plex-preview-") as temp:
            result = self.run_setup("--project", temp, "--host", "claude", "--team", "pnet",
                                    "--model-profile", "anthropic-pro", "--dry-run")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("claude plugin install", result.stdout)
            self.assertIn("sonnet", result.stdout)
            self.assertEqual(list(Path(temp).resolve().iterdir()), [])
            self.assertNotIn("\033", result.stdout)
            ag_res = self.run_setup("--project", temp, "--host", "antigravity", "--team", "pnet",
                                    "--model-profile", "google-plus", "--dry-run")
            self.assertEqual(ag_res.returncode, 0, ag_res.stderr)
            self.assertIn("agy plugin install", ag_res.stdout)
            self.assertIn("flash", ag_res.stdout)
            self.assertEqual(list(Path(temp).resolve().iterdir()), [])

    def test_roles_only_setup_repeat_and_profile_switch_preserve_overrides(self):
        with tempfile.TemporaryDirectory(prefix="plex-installer-") as temp:
            common = ["--project", temp, "--host", "codex", "--roles-only", "--yes"]
            result = self.run_setup(*common, "--team", "pnet", "--model-profile", "openai-plus")
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("configuration in sync", result.stdout)
            root = Path(temp).resolve()
            before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            result = self.run_setup(*common)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(before, {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})
            preset = root / ".plex/preset.toml"
            preset.write_text(preset.read_text() + '\n[codex.dev]\nreasoning = "max"\n')
            result = self.run_setup(*common, "--model-profile", "openai-pro")
            self.assertEqual(result.returncode, 0, result.stderr)
            worker = tomllib.loads((root / ".codex/agents/plex-dev.toml").read_text())
            reviewer = tomllib.loads((root / ".codex/agents/plex-reviewer.toml").read_text())
            self.assertNotIn("model_reasoning_effort", worker)
            self.assertNotIn("model", reviewer)
            launches = json.loads(subprocess.check_output([
                sys.executable, str(ROOT / "skills/plex-setup/scripts/resolve_config.py"), "chat", str(root)
            ]))["launches"]
            self.assertEqual(launches["dev"]["reasoning_effort"], "max")
            self.assertEqual(launches["reviewer"]["model"], "gpt-6.2-sol")

    def test_invalid_input_and_missing_bmad_stop_without_writes(self):
        with tempfile.TemporaryDirectory(prefix="plex-installer-invalid-") as temp:
            cases = [
                ["--max-agents", "0", "--yes"],
                ["--max-agents", "-1", "--yes"],
                ["--team", "missing", "--yes"],
                ["--team", "bmad", "--yes"],
                ["--team", "pnet"],
            ]
            for extra in cases:
                with self.subTest(extra=extra):
                    result = self.run_setup("--project", temp, "--host", "codex", "--roles-only", *extra)
                    self.assertNotEqual(result.returncode, 0)
                    self.assertEqual(list(Path(temp).resolve().iterdir()), [])

    @unittest.skipUnless(shutil.which("sh"), "POSIX shell unavailable")
    def test_shell_entry_works_from_another_directory(self):
        with tempfile.TemporaryDirectory() as temp:
            result = subprocess.run(["sh", str(ROOT / "setup.sh"), "--help"], cwd=temp,
                                    capture_output=True, text=True, timeout=10)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("--roles-only", result.stdout)
            fallback_bin = Path(temp).resolve() / "fallback-bin"
            fallback_bin.mkdir()
            (fallback_bin / "python3").symlink_to(sys.executable)
            env = {**os.environ, "PATH": f"{fallback_bin}:/usr/bin:/bin"}
            fallback = subprocess.run(["sh", str(ROOT / "setup.sh"), "--help"], cwd=temp,
                                      env=env, capture_output=True, text=True, timeout=10)
            self.assertEqual(fallback.returncode, 0, fallback.stderr)
            self.assertIn("--command", fallback.stdout)

    @unittest.skipUnless(shutil.which("codex"), "Codex CLI unavailable")
    def test_native_install_uses_only_disposable_codex_profile(self):
        with tempfile.TemporaryDirectory(prefix="plex-installer-native-") as temp:
            project = Path(temp).resolve() / "project with spaces"
            project.mkdir()
            profile = Path(temp).resolve() / "profile"
            profile.mkdir()
            env = {**os.environ, "HOME": temp, "CODEX_HOME": str(profile)}
            result = self.run_setup("--project", project, "--host", "codex", "--team", "pnet",
                                    "--model-profile", "inherit", "--yes", env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            inventory = subprocess.run(["codex", "plugin", "list", "--json"], env=env,
                                       capture_output=True, text=True, timeout=30)
            self.assertEqual(inventory.returncode, 0, inventory.stderr)
            installed = json.loads(inventory.stdout)["installed"]
            self.assertTrue(any(p["name"] == "plex" and p["enabled"] for p in installed))
            self.assertTrue((project / ".plex/applied.toml").is_file())
            self.assertEqual(
                {path.stem for path in (project / ".codex/agents").glob("*.toml")},
                {"plex-pm", "plex-explorer", "plex-researcher", "plex-dev", "plex-reviewer", "plex-qa", "plex-devops"},
            )

    @unittest.skipUnless(shutil.which("codex") and shutil.which("agy"), "Codex and Antigravity CLIs required")
    def test_multi_client_native_install_and_repeat(self):
        with tempfile.TemporaryDirectory(prefix="plex-multi-client-") as temp:
            root = Path(temp).resolve()
            project = root / 'project'
            project.mkdir()
            profile = root / 'codex'
            profile.mkdir()
            env = {**os.environ, 'HOME':temp, 'CODEX_HOME':str(profile)}
            args = ['--project', project, '--client', 'codex', '--client', 'antigravity',
                    '--team', 'pnet', '--model-profile', 'plus', '--yes']
            for _ in range(2):
                before = {p.relative_to(project):p.read_bytes() for p in project.rglob('*') if p.is_file()}
                result = self.run_setup(*args, env=env)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn('All selected clients are in sync', result.stdout)
                if before:
                    self.assertEqual(before, {p.relative_to(project):p.read_bytes() for p in project.rglob('*') if p.is_file()})
            self.assertEqual(len(list((project / '.codex/agents').glob('plex-*.toml'))), 7)
            self.assertEqual(len(list((project / '.agents/agents').glob('plex-*.md'))), 7)
            self.assertEqual((root / '.local/bin/plex').resolve(), ROOT / 'setup.sh')

    @unittest.skipUnless(shutil.which("agy"), "Antigravity CLI unavailable")
    def test_native_install_uses_only_disposable_antigravity_home(self):
        with tempfile.TemporaryDirectory(prefix="plex-installer-agy-") as temp:
            project = Path(temp).resolve() / "project with spaces"
            project.mkdir()
            home = Path(temp).resolve() / "home"
            home.mkdir()
            env = {**os.environ, "HOME": str(home)}
            result = self.run_setup("--project", project, "--host", "antigravity", "--team", "pnet",
                                    "--model-profile", "google-plus", "--yes", env=env)
            self.assertEqual(result.returncode, 0, result.stderr)
            inventory = subprocess.run(["agy", "plugin", "list", "--json"], env=env,
                                       capture_output=True, text=True, timeout=30)
            self.assertEqual(inventory.returncode, 0, inventory.stderr)
            installed = json.loads(inventory.stdout)
            self.assertTrue(any(p["name"] == "plex" and p["enabled"] for p in installed))
            self.assertTrue((project / ".plex/applied.toml").is_file())
            self.assertEqual(
                {path.stem for path in (project / ".agents/agents").glob("*.md")},
                {"plex-pm", "plex-explorer", "plex-researcher", "plex-dev", "plex-reviewer", "plex-qa", "plex-devops"},
            )


if __name__ == "__main__":
    unittest.main()
