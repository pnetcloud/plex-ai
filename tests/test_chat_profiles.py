"""Codex launch options belong to one chat, not a mutable global selection."""
from pathlib import Path
import tempfile
import tomllib
import unittest

from test_config import MODULE as config


class ChatProfileTests(unittest.TestCase):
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
