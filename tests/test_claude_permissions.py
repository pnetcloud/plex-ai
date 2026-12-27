"""Managed Claude allow rules let roles read the registered Plex package without prompts."""
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import tomllib
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location('plex_claude_permissions', ROOT / 'skills/plex-setup/scripts/resolve_config.py')
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)


class ClaudePermissionTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name).resolve()
        self.settings = self.root / '.claude/settings.local.json'
        patcher = patch.dict(os.environ, {'CLAUDE_CONFIG_DIR': str(self.root / 'claude-home')})
        patcher.start()
        self.addCleanup(patcher.stop)

    def receipt(self):
        return tomllib.loads((self.root / '.plex/applied.toml').read_text())['hosts']['claude']

    def test_default_setup_never_grants_permissions(self):
        C.apply_project(self.root, 'claude', team='bmad')
        self.assertFalse(self.settings.exists())
        self.assertNotIn('permissions', self.receipt())
        self.assertEqual(C.check_project(self.root, 'claude')['status'], 'in_sync')

    def test_only_resources_are_readable(self):
        self.assertEqual(C.claude_permission_rules(), [
            f'Read(/{C.ROOT}/{folder}/**)' for folder in ('skills/plex', 'skills/plex-setup', 'teams')])

    def make_package(self, package):
        for name in ('skills/plex', 'skills/plex-setup', 'teams'):
            (package / name).mkdir(parents=True)

    def test_private_backups_even_with_permissive_umask(self):
        self.settings.parent.mkdir()
        self.settings.write_text('{"model":"personal"}')
        old = os.umask(0)
        try:
            result = C.apply_project(self.root, 'claude', team='pnet', allow_claude_read=True)
        finally:
            os.umask(old)
        folder = self.root / result['backup_dir']
        self.assertEqual(folder.stat().st_mode & 0o777, 0o700)
        self.assertEqual((folder / "settings.before.json").stat().st_mode & 0o777, 0o600)
        self.assertEqual((folder.parent / ".gitignore").read_bytes(), b"*\n")

    def test_new_settings_are_created_owned_and_removed(self):
        C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')
        allow = json.loads(self.settings.read_text())['permissions']['allow']
        self.assertEqual(allow, C.claude_permission_rules())
        self.assertEqual(self.receipt()['permissions'], {
            'relpath': '.claude/settings.local.json', 'rules': allow, 'created': True, 'package': str(C.ROOT)})
        self.assertEqual(C.check_project(self.root, 'claude')['status'], 'in_sync')
        result = C.uninstall_project(self.root, 'claude')
        self.assertTrue(result['permission_rules_removed'])
        self.assertFalse(self.settings.exists())

    def test_personal_settings_and_rules_are_preserved(self):
        package_rule = C.claude_permission_rules()[0]
        self.settings.parent.mkdir()
        self.settings.write_text(json.dumps({
            'model': 'sonnet', 'permissions': {'allow': ['Bash(npm test:*)', package_rule], 'deny': ['Read(.env)']}}))
        C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')
        data = json.loads(self.settings.read_text())
        self.assertEqual(data['model'], 'sonnet')
        self.assertEqual(data['permissions']['deny'], ['Read(.env)'])
        self.assertEqual(data['permissions']['allow'][:2], ['Bash(npm test:*)', package_rule])
        owned = self.receipt()['permissions']
        self.assertNotIn(package_rule, owned['rules'])
        self.assertFalse(owned['created'])
        C.uninstall_project(self.root, 'claude')
        self.assertEqual(json.loads(self.settings.read_text()), {
            'model': 'sonnet', 'permissions': {'allow': ['Bash(npm test:*)', package_rule], 'deny': ['Read(.env)']}})

    def test_forged_receipt_cannot_remove_personal_permissions(self):
        self.settings.parent.mkdir()
        original = b'{"permissions":{"allow":["Bash(npm test:*)"]}}'
        self.settings.write_bytes(original)
        record = {"package": str(C.ROOT), "relpath": ".claude/settings.local.json",
                  "created": False, "rules": ["Bash(npm test:*)"]}
        with self.assertRaisesRegex(ValueError, "Unrecognized"):
            C.plan_claude_permissions(self.root, "project", record, remove=True)
        self.assertEqual(self.settings.read_bytes(), original)

    def test_old_grants_can_be_narrowed_without_new_commands(self):
        self.settings.parent.mkdir()
        legacy = [f"Read(/{C.ROOT}/**)", f"Bash(python3 {C.ROOT}/skills/plex/scripts/check_assignment.py:*)"]
        record = {"package": str(C.ROOT), "relpath": ".claude/settings.local.json",
                  "created": False, "rules": legacy}
        self.settings.write_text(json.dumps({"permissions": {"allow": legacy}}))
        keep = C.plan_claude_permissions(self.root, "project", record)
        self.assertEqual(keep["before"], keep["after"])
        change = C.plan_claude_permissions(self.root, "project", record, allow_read=True)
        self.assertEqual(json.loads(change["after"])["permissions"]["allow"], C.claude_permission_rules())

    def test_removed_owned_rule_is_a_conflict(self):
        C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')
        data = json.loads(self.settings.read_text())
        data['permissions']['allow'] = data['permissions']['allow'][1:]
        self.settings.write_text(json.dumps(data))
        report = C.check_project(self.root, 'claude')
        self.assertEqual(report['status'], 'conflict')
        with self.assertRaisesRegex(ValueError, 'Claude permission rules changed or missing'):
            C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')

    def test_moved_package_replaces_only_owned_rules(self):
        C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')
        old = self.receipt()['permissions']['rules']
        moved = self.root / 'moved-package'
        self.make_package(moved)
        C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet', claude_package=moved)
        allow = json.loads(self.settings.read_text())['permissions']['allow']
        self.assertEqual(allow, C.claude_permission_rules(package=moved))
        self.assertEqual(C.check_project(self.root, 'claude')['status'], 'in_sync')
        self.assertFalse(set(old) & set(allow))

    def test_legacy_receipt_without_rules_does_not_grant_permissions(self):
        C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')
        receipt = tomllib.loads((self.root / '.plex/applied.toml').read_text())
        del receipt['hosts']['claude']['permissions']
        (self.root / '.plex/applied.toml').write_text(C.metadata_toml(receipt))
        self.settings.unlink()
        self.assertEqual(C.check_project(self.root, 'claude')['status'], 'in_sync')
        C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')
        self.assertEqual(C.check_project(self.root, 'claude')['status'], 'in_sync')

    def test_invalid_settings_are_preserved(self):
        self.settings.parent.mkdir()
        self.settings.write_text('{not json')
        with self.assertRaisesRegex(ValueError, 'Invalid Claude settings'):
            C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')
        self.assertEqual(self.settings.read_text(), '{not json')
        self.assertFalse((self.root / '.claude/agents/plex-pm.md').exists())

    def test_user_scope_uses_user_settings(self):
        C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet', scope='user')
        settings = self.root / 'claude-home/settings.json'
        self.assertEqual(json.loads(settings.read_text())['permissions']['allow'], C.claude_permission_rules())
        self.assertFalse(self.settings.exists())
        C.uninstall_project(self.root, 'claude', scope='user')
        self.assertFalse(settings.exists())

    def test_bmad_rules_cover_skills_without_granting_runtime_execution(self):
        C.apply_project(self.root, 'claude', allow_claude_read=True, team='bmad')
        allow = json.loads(self.settings.read_text())['permissions']['allow']
        self.assertEqual(allow, C.claude_permission_rules())
        self.assertFalse(any('uv run' in rule for rule in allow))
        C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')
        allow = json.loads(self.settings.read_text())['permissions']['allow']
        self.assertEqual(allow, C.claude_permission_rules())
        self.assertEqual(C.check_project(self.root, 'claude')['status'], 'in_sync')

    def test_user_scope_bmad_rules_omit_project_runtime(self):
        rules = C.claude_permission_rules(process='bmad')
        self.assertFalse(any('/bmad*/**' in rule for rule in rules))
        self.assertFalse(any('_bmad/scripts' in rule for rule in rules))

    def test_permissions_rollback_with_the_existing_transaction(self):
        self.settings.parent.mkdir()
        original = b'{"model":"personal", "permissions":{"deny":["Read(.env)"]}}'
        self.settings.write_bytes(original)
        write = C._atomic_write_bytes
        def fail_receipt(path, data):
            if path.name == 'applied.toml':
                raise OSError('receipt write failed')
            return write(path, data)
        with patch.object(C, '_atomic_write_bytes', side_effect=fail_receipt):
            with self.assertRaisesRegex(OSError, 'receipt write failed'):
                C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')
        self.assertEqual(self.settings.read_bytes(), original)
        self.assertFalse((self.root / '.plex/applied.toml').exists())

    def test_settings_symlink_and_concurrent_write_are_preserved(self):
        self.settings.parent.mkdir()
        external = self.root / 'external.json'
        external.write_text('{"model":"personal"}')
        self.settings.symlink_to(external)
        with self.assertRaisesRegex(ValueError, 'symlink'):
            C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')
        self.assertEqual(external.read_text(), '{"model":"personal"}')
        self.settings.unlink()
        self.settings.write_text('{}')
        write = C._atomic_write_bytes
        def race(path, data):
            result = write(path, data)
            if path == self.settings:
                self.settings.write_text('{"model":"concurrent"}')
            return result
        with patch.object(C, '_atomic_write_bytes', side_effect=race):
            with self.assertRaises(ValueError):
                C.apply_project(self.root, 'claude', allow_claude_read=True, team='pnet')
        self.assertEqual(json.loads(self.settings.read_text()), {'model': 'concurrent'})

    def test_quoted_package_paths_and_explicit_cache_survive_refresh(self):
        package = self.root / 'plugin path with spaces'
        self.make_package(package)
        C.apply_project(self.root, 'claude', team='pnet', claude_package=package, allow_claude_read=True)
        allow = json.loads(self.settings.read_text())['permissions']['allow']
        self.assertEqual(allow, C.claude_permission_rules(package))
        before = self.settings.read_bytes()
        C.apply_project(self.root, 'claude', team='pnet')
        self.assertEqual(self.settings.read_bytes(), before)
        self.assertEqual(self.receipt()['permissions']['package'], str(package))
        self.assertEqual(C.check_project(self.root, 'claude')['status'], 'in_sync')

    def test_other_hosts_do_not_touch_claude_settings(self):
        with patch.dict(os.environ, {'CODEX_HOME': str(self.root / 'codex-home')}):
            C.apply_project(self.root, 'antigravity', team='pnet')
        self.assertFalse(self.settings.exists())


if __name__ == '__main__':
    unittest.main()
