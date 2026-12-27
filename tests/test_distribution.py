"""Exercise the shipped bytes independently of the source tree."""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile

import distribution


class DistributionTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(prefix="plex dist ")
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.out = self.root / "dist"
        distribution.build(self.out)
        self.release = self.out / "release"
        self.env = dict(os.environ, HOME=str(self.root), CODEX_HOME=str(self.root / ".codex"),
                        CLAUDE_CONFIG_DIR=str(self.root / ".claude"), DISABLE_TELEMETRY="1",
                        DISABLE_AUTOUPDATER="1", PYTHONDONTWRITEBYTECODE="1")

    def run_cli(self, *args, cwd=None):
        proc = subprocess.run(args, cwd=cwd or self.root, env=self.env, text=True,
                              capture_output=True, timeout=90)
        self.assertEqual(proc.returncode, 0, proc.stderr or proc.stdout)
        return proc.stdout

    def lifecycle(self, package, host):
        project = self.root / ("test " + host)
        project.mkdir(exist_ok=True)
        resolver = package / "skills/plex-setup/scripts/resolve_config.py"

        def run(*args):
            return json.loads(self.run_cli(sys.executable, str(resolver), *args, cwd=project))

        catalog = run("list")
        self.assertEqual(set(catalog["teams"]), {"pnet", "bmad"})
        self.assertTrue(all(catalog["model_profiles"][name] for name in catalog["teams"]))
        target = (str(project), "--host", host)
        run("apply", *target, "--team", "pnet", "--model-profile", "pro", "--instructions")
        preset = project / ".plex/preset.toml"
        before = preset.read_bytes()
        run("apply", *target)
        self.assertEqual(run("check", *target)["status"], "in_sync")
        if host == "codex":
            for profile, limit in (("pro", 2), ("ultra", 8), ("pro", 2)):
                result = run("chat", str(project), "--select", f"{profile} x{limit} auto",
                             "--active", "1", "--role", "dev")
                self.assertEqual(result["available"], limit - 1)
                self.assertEqual(result["launches"]["dev"]["agent_type"], "plex-dev")
        self.assertEqual(before, preset.read_bytes())
        self.assertEqual(run("uninstall", *target)["status"], "planned")
        self.assertEqual(run("check", *target)["status"], "in_sync")
        self.assertEqual(run("uninstall", *target, "--yes")["status"], "uninstalled")
        self.assertEqual(run("uninstall", *target)["status"], "unconfigured")

    def test_archives(self):
        second = self.root / "second"
        distribution.build(second)
        sums = (self.release / "SHA256SUMS").read_text().splitlines()
        self.assertEqual(len(sums), 4)
        for line in sums:
            digest, name = line.split()
            data = (self.release / name).read_bytes()
            self.assertEqual(hashlib.sha256(data).hexdigest(), digest)
            self.assertEqual(data, (second / "release" / name).read_bytes())
            host = name.split("-")[1]
            dest = self.root / host
            with zipfile.ZipFile(self.release / name) as z:
                self.assertFalse(any(".." in Path(n).parts or n.startswith("/") or
                                     "__pycache__" in n or ".plex/" in n for n in z.namelist()))
                z.extractall(dest)
            if host == "skill":
                self.assertEqual(list(dest.rglob("SKILL.md")), [dest / "plex/SKILL.md"])
                self.lifecycle(dest / "plex/runtime", "codex")
            else:
                manifest = json.loads((dest / f".{host}-plugin/plugin.json").read_bytes())
                self.assertEqual(name, f"plex-{host}-v{manifest['version']}.zip")
                self.assertTrue(manifest["author"]["name"])
                self.assertTrue((dest / "README.md").is_file())
                self.lifecycle(dest, host)

    def test_tag_and_reuse_guard(self):
        with self.assertRaises(ValueError):
            distribution.build(self.root / "bad", "v0.0.0")
        with self.assertRaises(FileExistsError):
            distribution.build(self.out)

    @unittest.skipUnless(shutil.which("skills"), "Vercel Skills CLI unavailable")
    def test_skills_cli(self):
        for mode in [[], ["--copy"]]:
            project = self.root / ("copy" if mode else "link")
            project.mkdir()
            self.run_cli("skills", "add", str(self.out / "portable"), "--skill", "plex",
                         "-a", "codex", "-y", *mode, cwd=project)
            self.lifecycle(project / ".agents/skills/plex/runtime", "codex")

    @unittest.skipUnless(shutil.which("agy"), "Antigravity CLI unavailable")
    def test_strict_archive(self):
        self.run_cli("agy", "plugin", "validate", str(next(self.release.glob("plex-antigravity-*.zip"))),
                     "--strict", "--json")

    @unittest.skipUnless(shutil.which("codex"), "Codex CLI unavailable")
    def test_codex_marketplace(self):
        (self.root / ".codex").mkdir()
        self.run_cli("codex", "plugin", "marketplace", "add", str(self.out / "marketplace"), "--json")
        self.run_cli("codex", "plugin", "add", "plex@plex", "--json")
        inventory = json.loads(self.run_cli("codex", "plugin", "list", "--marketplace", "plex", "--json"))
        self.assertTrue(inventory["installed"][0]["enabled"])
        manifest, = (self.root / ".codex/plugins/cache").rglob(".codex-plugin/plugin.json")
        self.lifecycle(manifest.parents[1], "codex")

    @unittest.skipUnless(shutil.which("claude"), "Claude Code CLI unavailable")
    def test_claude_marketplace(self):
        self.run_cli("claude", "plugin", "marketplace", "add", str(self.out / "marketplace"))
        self.run_cli("claude", "plugin", "install", "plex@plex", "--scope", "user")
        plugins = json.loads(self.run_cli("claude", "plugin", "list", "--json"))
        plugin, = [item for item in plugins if item["id"] == "plex@plex"]
        self.assertTrue(plugin["enabled"])
        self.lifecycle(Path(plugin["installPath"]), "claude")

    def test_partial_source_copy_reports_missing_catalog(self):
        src = Path(distribution.ROOT, "skills/plex-setup")
        target = self.root / "partial/skills/plex-setup"
        shutil.copytree(src, target)
        result = subprocess.run([sys.executable, target / "scripts/resolve_config.py", "list"],
                                cwd=self.root, env=self.env, text=True, capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Incomplete Plex package", result.stderr)
