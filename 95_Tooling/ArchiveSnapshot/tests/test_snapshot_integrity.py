"""
File: tests/test_snapshot_integrity.py

Purpose
-------
Verify engine/integrity_check.py: a snapshot compared with the live folder reports what matches,
  changed, is missing, cannot be read, is refused as an unsafe path, or is new, and the report and the
  exit-worthy `ok` flag say so. The first seven tests are the ones the file has had since 2.x.

Communication / relationships
-----------------------------
Imports engine/integrity_check.py, engine/manifest.py, engine/snapshot_builder.py (for real snapshots)
  and tests/support.py. Run by unittest discovery and by pytest in
  .github/workflows/test-98-archive-snapshot.yml.

Settings / parameters
---------------------
Hand-written manifests for the unit cases; real snapshots for the added-file cases.

Edge cases
----------
Manifest paths that are absolute, contain .., or use a drive letter; a recorded file that has
  become a link, a folder, or unreadable; files added since the snapshot under the snapshot's own exclusion
  rules; a snapshot made without hashes; Windows-style separators.

Known limitations
-----------------
Unreadable files are simulated by patching the hash function, because a test running as root can read
  anything.

Examples
--------
    python -m unittest tests.test_snapshot_integrity
"""

import hashlib
import json
import os
import unittest
from unittest import mock

from support import TempDirTestCase, make_project, symlink_skip

from engine.app_info import MANIFEST_FILENAME
from engine.integrity_check import build_verify_report, load_manifest, verify_snapshot_against_source
from engine.settings import ArchiveSettings
from engine.snapshot_builder import create_snapshot


class SnapshotIntegrityTests(TempDirTestCase):
    def setUp(self):
        super().setUp()
        self.root = self.base
        self.source = self.root / 'source'
        self.snapshot = self.root / 'snapshot'
        self.source.mkdir()
        self.snapshot.mkdir()

    def record(self, data=b'original', use_hash=True):
        (self.source / 'file.txt').write_bytes(data)
        record = {'relative_path': 'file.txt', 'size_bytes': len(data)}
        if use_hash:
            record['sha256'] = hashlib.sha256(data).hexdigest()
        (self.snapshot / MANIFEST_FILENAME).write_text(
            json.dumps({'included_files': [record]}), encoding='utf-8')

    def verify(self, **kwargs):
        return verify_snapshot_against_source(self.snapshot, self.source, **kwargs)

    def test_unchanged_file_matches_recorded_hash(self):
        self.record()
        result = self.verify()
        self.assertEqual(result['matched'], ['file.txt'])
        self.assertEqual(result['changed_count'], 0)
        self.assertEqual(result['missing_count'], 0)
        self.assertTrue(result['ok'])

    def test_same_size_content_change_is_detected_by_hash(self):
        self.record(b'abc')
        (self.source / 'file.txt').write_bytes(b'xyz')
        result = self.verify()
        self.assertEqual(result['changed_count'], 1)
        self.assertFalse(result['ok'])

    def test_deleted_file_is_reported_missing(self):
        self.record()
        (self.source / 'file.txt').unlink()
        self.assertEqual(self.verify()['missing'], ['file.txt'])

    def test_directory_in_place_of_file_is_reported_missing(self):
        self.record()
        path = self.source / 'file.txt'
        path.unlink()
        path.mkdir()
        self.assertEqual(self.verify()['missing_count'], 1)

    def test_size_change_is_detected_without_hash(self):
        self.record(use_hash=False)
        (self.source / 'file.txt').write_bytes(b'longer replacement')
        result = self.verify()
        self.assertEqual(result['changed_count'], 1)
        self.assertFalse(result['compared_by_hash'])
        self.assertIn('compared by size only', build_verify_report(result))

    def test_missing_manifest_is_rejected(self):
        with self.assertRaises(FileNotFoundError):
            load_manifest(self.snapshot)

    def test_malformed_manifest_is_rejected(self):
        (self.snapshot / MANIFEST_FILENAME).write_text('{invalid', encoding='utf-8')
        with self.assertRaises(json.JSONDecodeError):
            load_manifest(self.snapshot)

    # ---- added in 3.0.0 -------------------------------------------------------------------

    def test_a_manifest_path_that_leaves_the_folder_is_refused_not_read(self):
        (self.root / 'outside.txt').write_bytes(b'x')
        for path in ('../outside.txt', '..\\outside.txt', str(self.root / 'outside.txt'), 'C:/x', 'a/../../outside.txt'):
            with self.subTest(path=path):
                record = {'relative_path': path, 'size_bytes': 1, 'sha256': hashlib.sha256(b'x').hexdigest()}
                (self.snapshot / MANIFEST_FILENAME).write_text(json.dumps({'included_files': [record]}), encoding='utf-8')
                with mock.patch('engine.integrity_check.sha256_file', side_effect=AssertionError('read outside')):
                    result = self.verify()
                self.assertEqual(result['invalid_count'], 1)
                self.assertEqual(result['matched'], [])
                self.assertFalse(result['ok'])
                self.assertIn('Refused Paths', build_verify_report(result))

    def test_windows_separators_in_a_manifest_are_understood(self):
        (self.source / 'docs').mkdir()
        (self.source / 'docs' / 'a.txt').write_bytes(b'x')
        record = {'relative_path': 'docs\\a.txt', 'size_bytes': 1, 'sha256': hashlib.sha256(b'x').hexdigest()}
        (self.snapshot / MANIFEST_FILENAME).write_text(json.dumps({'included_files': [record]}), encoding='utf-8')
        self.assertEqual(self.verify()['matched_count'], 1)

    def test_a_recorded_file_that_became_a_link_is_not_followed(self):
        symlink_skip(self, self.base)
        self.record(b'abc')
        target = self.root / 'other.txt'
        target.write_bytes(b'abc')
        (self.source / 'file.txt').unlink()
        os.symlink(target, self.source / 'file.txt')
        result = self.verify()
        self.assertEqual(result['unreadable_count'], 1)
        self.assertEqual(result['matched'], [])
        self.assertIn('symbolic link', result['unreadable'][0]['reason'])

    def test_a_file_that_cannot_be_hashed_is_unreadable_not_changed(self):
        self.record()
        with mock.patch('engine.integrity_check.sha256_file', side_effect=PermissionError('denied')):
            result = self.verify()
        self.assertEqual((result['unreadable_count'], result['changed_count']), (1, 0))
        self.assertFalse(result['ok'])
        self.assertIn('Could Not Be Read', build_verify_report(result))

    def test_added_files_are_found_using_the_snapshots_own_rules_and_do_not_fail_ok(self):
        project = make_project(self.base, 'live', {'a.txt': 'a', 'big.bin': 'x' * 50})
        result = create_snapshot(project, ArchiveSettings(max_file_bytes=20, include_zip_snapshot=False))
        (project / 'new.txt').write_text('n')
        (project / 'node_modules').mkdir()
        (project / 'node_modules' / 'x.js').write_text('x')
        (project / 'other.tmp').write_text('t')
        (project / 'SNAPSHOT_ACTIVE').mkdir()
        (project / 'SNAPSHOT_ACTIVE' / 'f.md').write_text('inbox')
        report = verify_snapshot_against_source(result.export_dir, project)
        self.assertEqual(report['added'], ['new.txt'])
        self.assertEqual(report['added_count'], 1)
        self.assertTrue(report['ok'])
        text = build_verify_report(report)
        self.assertIn('New Files Since The Snapshot', text)
        self.assertIn('not an exact match', text)

    def test_detect_added_can_be_switched_off(self):
        project = make_project(self.base, 'live')
        result = create_snapshot(project, ArchiveSettings(include_zip_snapshot=False))
        (project / 'new.txt').write_text('n')
        self.assertEqual(verify_snapshot_against_source(result.export_dir, project, detect_added=False)['added'], [])

    def test_an_old_snapshot_that_included_the_inbox_does_not_report_it_as_new(self):
        project = make_project(self.base, 'live', {'a.txt': 'a', 'SNAPSHOT_ACTIVE/PROJECT_CONTEXT_HELPER/PROJECT_CONTEXT.md': 'ctx'})
        old_rules = ArchiveSettings(include_zip_snapshot=False, include_project_context_bundle=False)
        old_rules.excluded_dirs.discard('SNAPSHOT_ACTIVE')
        result = create_snapshot(project, old_rules)
        manifest = json.loads(result.manifest_path.read_text(encoding='utf-8'))
        self.assertEqual(len(manifest['included_files']), 2)
        report = verify_snapshot_against_source(result.export_dir, project)
        self.assertEqual((report['added'], report['matched_count'], report['ok']), ([], 2, True))

    def test_real_snapshot_round_trip_reports_ok_then_detects_each_kind_of_drift(self):
        project = make_project(self.base, 'live', {'keep.txt': 'k', 'edit.txt': 'e', 'drop.txt': 'd'})
        result = create_snapshot(project)
        self.assertTrue(verify_snapshot_against_source(result.export_dir, project)['ok'])
        (project / 'edit.txt').write_text('E!')
        (project / 'drop.txt').unlink()
        (project / 'add.txt').write_text('a')
        drift = verify_snapshot_against_source(result.export_dir, project)
        self.assertEqual([c['relative_path'] for c in drift['changed']], ['edit.txt'])
        self.assertEqual(drift['missing'], ['drop.txt'])
        self.assertEqual(drift['added'], ['add.txt'])
        self.assertFalse(drift['ok'])
        self.assertIn('Some recorded files differ', build_verify_report(drift))


if __name__ == '__main__':
    unittest.main()
