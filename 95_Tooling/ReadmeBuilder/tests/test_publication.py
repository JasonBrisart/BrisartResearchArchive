"""Publication safety and output layout."""
import tempfile
import unittest
from pathlib import Path
from documents.build import publication_plan, publish_readmes

class PublicationTests(unittest.TestCase):
    def test_single_file_and_overwrite(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            root.mkdir()
            (root / "run.py").write_text('"""Example."""\n')
            plan = publication_plan([root])
            self.assertEqual([p.name for p, _ in plan], ["README.md"])
            publish_readmes([root])
            with self.assertRaises(FileExistsError):
                publish_readmes([root])
            self.assertEqual(len(publish_readmes([root], overwrite=True)), 1)

    def test_folder_publication(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            (root / "pkg").mkdir(parents=True)
            (root / "pkg" / "mod.py").write_text('"""Module."""\n')
            plan = publication_plan([root], folders=True)
            self.assertTrue(any(p == root / "pkg" / "README.md" for p, _ in plan))
            self.assertTrue(all(p.name == "README.md" for p, _ in plan))
            full = publication_plan([root], folders=True, folder_artifacts=True)
            self.assertTrue(any(p == root / "pkg" / "README_BUILDER_MANIFEST.json" for p, _ in full))
