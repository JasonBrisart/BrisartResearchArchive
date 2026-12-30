"""
File: gui/tests/test_auto_profiles_window.py

Purpose
-------
Checks the Automatic Profiles steps that do not need a display: turning
automatic profiles on shows the storage notice the first time and stays
off when it is declined; the default or a chosen storage folder is kept;
the notice is not shown again once accepted; turning off says nothing was
deleted; and the plan text lists every person and file.

Communication / relationships
-----------------------------
Depends on: gui.widgets.auto_profiles_window, biometrics.engine.
profile_storage. Message boxes and the folder picker are replaced.
Standard library: os, tempfile, unittest, unittest.mock.

Settings / parameters
---------------------
Settings are written to a temporary file through
BRISART_AUTO_PROFILES_SETTINGS.

Edge cases
----------
Declined notice, declined default folder with a cancelled picker.

Known limitations
-----------------
- Skips where tkinter cannot be imported; the window itself needs a display
  and is not opened here.

Examples
--------
python -m unittest gui.tests.test_auto_profiles_window
"""
import os
import tempfile
import unittest
from unittest import mock

try:
    from gui.widgets import auto_profiles_window as apw
except ImportError:                                         # no tkinter in this Python
    apw = None

from biometrics.engine import profile_storage


@unittest.skipIf(apw is None, "requires tkinter")
class AutoProfilesWindowTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        env = mock.patch.dict(os.environ, {"BRISART_AUTO_PROFILES_SETTINGS": os.path.join(self.tmp.name, "s.json")})
        env.start()
        self.addCleanup(env.stop)

    def answers(self, *yes, folder=""):
        replies = list(yes)
        asked = []

        def ask(title, text, parent=None):
            asked.append(text)
            return replies.pop(0)
        patches = [mock.patch.object(apw.messagebox, "askyesno", ask),
                   mock.patch.object(apw.filedialog, "askdirectory", return_value=folder)]
        for patch in patches:
            patch.start()
            self.addCleanup(patch.stop)
        return asked

    def test_declining_the_notice_keeps_it_off(self):
        asked = self.answers(False)
        self.assertFalse(apw.ask_to_enable(None))
        self.assertIn("agreed", asked[0])
        self.assertFalse(profile_storage.load()["enabled"])

    def test_accepting_with_a_chosen_folder_then_not_asked_again(self):
        chosen = os.path.join(self.tmp.name, "profiles here")
        asked = self.answers(True, False, True, False, folder=chosen)
        self.assertTrue(apw.ask_to_enable(None))
        values = profile_storage.load()
        self.assertEqual((values["enabled"], values["agreed"], values["location"], values["ask_each"]),
                         (True, True, chosen, True))                    # chose "ask me first"
        profile_storage.update(enabled=False)
        self.assertTrue(apw.ask_to_enable(None))
        self.assertEqual(len(asked), 4)                                   # no second notice, only the mode
        self.assertIn("How should new profiles be made", asked[3])
        self.assertFalse(profile_storage.load()["ask_each"])              # chose "automatically"

    def test_cancelled_picker_keeps_the_default(self):
        self.answers(True, False, True, folder="")
        apw.ask_to_enable(None)
        self.assertEqual(profile_storage.load()["location"], "")

    def test_sync_saves_nothing_without_an_open_vault(self):
        profile_storage.update(enabled=True)
        tab = mock.Mock()
        tab.vault_unlocked.return_value = False
        with mock.patch.object(apw.messagebox, "showinfo") as info:
            apw.run_sync(None, tab)
        self.assertIn("vault is unlocked", info.call_args.args[1])
        tab.identity_source.assert_not_called()                          # nothing read, nothing saved
        apw.run_sync(None, tab, quiet_when_empty=True)                    # the after-unlock sync stays quiet
        self.assertEqual(info.call_count, 1)

    def test_turning_off_says_nothing_was_deleted(self):
        profile_storage.update(enabled=True, location=self.tmp.name)
        with mock.patch.object(apw.messagebox, "showinfo") as info:
            apw.disable(None)
        self.assertIn("Nothing was deleted", info.call_args.args[1])
        self.assertFalse(profile_storage.load()["enabled"])

    def test_plan_text(self):
        result = {"people": [{"label": "Profile 3", "new": True, "files": {"iris": ["a.png"], "face": ["b.png"]}}],
                  "rows": [{"decision": "new", "modality": "iris", "label": "Profile 3", "percent": 91,
                            "path": "a.png", "reason": ""},
                           {"decision": "unreadable", "modality": "", "label": "", "percent": 0,
                            "path": "c.csv", "reason": "needs a modality word"}]}
        text = apw.plan_text(["a.png", "c.csv"], result)
        self.assertIn("Profile 3 (new): 1 face, 1 iris", text)
        self.assertIn("needs a modality word", text)
        self.assertIn("1 new, 1 unreadable", text)


if __name__ == "__main__":
    unittest.main()
