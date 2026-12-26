"""Codex launch options belong to one chat, not a mutable global selection."""
from pathlib import Path
import os
import tempfile
from unittest.mock import patch
import tomllib
import unittest

from test_config import MODULE as config


class ChatProfileTests(unittest.TestCase):
    def setUp(self):
        home = tempfile.TemporaryDirectory()
        self.addCleanup(home.cleanup)
        env = patch.dict(os.environ, {"CODEX_HOME": home.name})
        env.start()
        self.addCleanup(env.stop)

    def test_named_profiles_are_isolated_and_roles_are_unpinned(self):
        for team in ("pnet", "bmad"):
            with self.subTest(team=team), tempfile.TemporaryDirectory() as temp:
                root = Path(temp).resolve()
                config.apply_project(root, "codex", team=team)
                def contents():
                    return {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
                baseline = contents()
                role = tomllib.loads((root / ".codex/agents/plex-dev.toml").read_text())
                self.assertNotIn("model", role)
                self.assertNotIn("model_reasoning_effort", role)
                for tier, model, effort in ((None, "gpt-6.1-terra", "max"),
                                             ("ultra", "gpt-6.3-astra", "low"),
                                             ("pro", "gpt-6.1-terra", "max")):
                    chat = config.codex_chat(root, tier, "dev")
                    self.assertEqual(chat["default"], "pro")
                    self.assertEqual(chat["launches"], {"dev": {
                        "agent_type": "plex-dev", "fork_turns": "none",
                        "model": model, "reasoning_effort": effort}})
                for prefix in ("pro", "ultra"):
                    short = config.codex_chat(root, prefix + "+")
                    self.assertEqual(short, config.codex_chat(root, prefix.upper() + "  Plus"))
                    self.assertEqual(short, config.codex_chat(root, prefix + "-plus"))
                self.assertEqual(contents(), baseline)

    def test_saved_settings_survive_selection_and_refresh(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            config.apply_project(root, "codex", model_profile="plus",
                                 host_overrides={"codex": {"dev": {"reasoning": "high"}}})
            self.assertEqual(config.codex_chat(root, "ultra")["launches"]["dev"]["reasoning_effort"], "high")
            config.apply_project(root, "codex")
            self.assertEqual(config.codex_chat(root)["profile"], "plus")
            config.apply_project(root, "codex", model_profile="ultra-plus")
            self.assertEqual(config.codex_chat(root)["profile"], "ultra-plus")
            with self.assertRaises(ValueError):
                config.codex_chat(root, "pro plus plus")
            with self.assertRaises(ValueError):
                config.codex_chat(root, "pro", "foreign")
            (root / ".codex/agents/plex-dev.toml").write_text('model = "stale"')
            with self.assertRaises(ValueError):
                config.codex_chat(root, "plus")

    def test_chat_settings_and_queue(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            config.apply_project(root, "codex", team="pnet")
            def chat(command="", current="", active=0):
                return config.codex_chat(root, select=command.split(), current=current.split(), active=active)
            self.assertEqual(chat()["defaults"], dict(profile="pro", interaction="balanced", max_agents=4))
            before = {p: p.read_bytes() for p in root.rglob("*") if p.is_file()}
            for cmd, expected in (("pro x2 balanced", 2), ("auto ultra X8", 8), ("pro ×2", 2)):
                self.assertEqual(chat(cmd, active=1)["available"], expected - 1)
                self.assertEqual(chat(cmd, active=expected)["launches"], {})
            reduced = chat("x2", "ultra plus x8 auto", 6)
            self.assertEqual((reduced["profile"], reduced["interaction"], reduced["available"]),
                             ("ultra-plus", "auto", 0))
            switched = chat("pro", "ultra x8 auto")
            self.assertEqual(switched["max_agents"], 4)
            self.assertEqual(switched["overrides"], {"profile": "pro", "interaction": "auto"})
            self.assertEqual(chat()["overrides"], {})
            self.assertEqual(chat("interactive", "pro x8")["max_agents"], 8)
            self.assertEqual(chat("x20")["max_agents"], 16)
            self.assertEqual(chat("x20")["requested"], 20)
            for cmd in ("x0", "x-1", "x1.5", "x2 X4", "auto balanced", "ultra pro", "x" + "9"*20):
                with self.assertRaises(ValueError):
                    chat(cmd)
            with self.assertRaises(ValueError):
                chat(active=-1)
            self.assertEqual(before, {p: p.read_bytes() for p in root.rglob("*") if p.is_file()})

    def test_explicit_native_limit_and_saved_defaults(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp).resolve()
            (root / ".codex").mkdir()
            (root / ".codex/config.toml").write_text("[agents]\nmax_threads = 3\n")
            config.apply_project(root, "codex", team="bmad", interaction="auto", max_agents=6)
            result = config.codex_chat(root, select=["ultra+", "x8"], active=2)
            self.assertEqual((result["native_limit"], result["available"]), (3, 1))
            self.assertEqual(result["defaults"]["max_agents"], 6)
            self.assertEqual(result["interaction"], "auto")
