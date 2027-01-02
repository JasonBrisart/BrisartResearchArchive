"""
File: gui/tests/test_typing_window.py

Purpose
-------
Checks the typing window (gui/widgets/typing_window.py) on an instance built without opening a window (its widgets are
stand-ins): the helper lists the profiles whose typing statistics can be read and names the ones that cannot; the window reads
every profile when it opens, says when the keyring is locked, and works out which profile to learn into (a name typed for a new
one, else the chosen one, else it says to choose); Start makes an identify or a learn session, refuses to learn with nobody chosen,
and Pause saves; only this window's own keys count, a key held down (auto-repeat) counts once, a release with no press is ignored, a bad
event is skipped, and the times handed on are the press and the release; learning saves every SAVE_KEYS keys, and saving flushes the keys
that are not yet a whole batch, seals the profile, makes a profile for a new name, and says why it could not rather than failing; the box
does not grow without end; the status names the profiles, shows the shares and what was left out; closing pauses, saves and closes; and
nothing typed is kept -- the sealed profile holds statistics and the session forgets the keys of a stretch once it has been taken up.

Contains 29 test case(s) across 3 TestCase classes.

Communication / relationships
-----------------------------
Depends on: gui.widgets.typing_window; biometrics.engine.typing_profile, attachments, enrollment.
Standard library: hashlib, json, random, unittest, unittest.mock.
Discovered and run by tests/run_tests.py (skipped where tkinter cannot be imported); nothing imports it.

Settings / parameters
---------------------
- The sealing is the in-memory stand-in also used by test_trait_history.py; the clock (time.perf_counter) is replaced so a key's hold and
  gap are exact.

Edge cases
----------
- A profile whose stored typing statistics are damaged is left out of the list and named in the detail line; it is not fatal.

Known limitations
-----------------
- Skips where tkinter cannot be imported. The window has never been shown on a display and no real key has been pressed in it (KI-068).

Examples
--------
python -m unittest gui.tests.test_typing_window
"""
import hashlib
import json
import random
import unittest
from unittest import mock

try:
    from gui.widgets import typing_window as tw
except ImportError:                                         # no tkinter in this Python
    tw = None

from biometrics.engine import attachments, typing_profile as tp
from biometrics.identity.identity_record import new_record

KEY = b"k" * 32


def _attach(record, filename, data, master_key):
    updated = dict(record)
    updated["attachments"] = dict(record.get("attachments", {}))
    updated["attachments"][filename] = {"payload": {"d": bytes(data).hex(), "k": master_key.hex()},
                                        "original_size_bytes": len(data), "sha256": hashlib.sha256(bytes(data)).hexdigest()}
    return updated


def _extract(record, filename, master_key):
    entry = (record.get("attachments") or {}).get(filename)
    if entry is None or entry["payload"]["k"] != master_key.hex():
        raise attachments.AttachmentError("failed to authenticate.")
    return bytes.fromhex(entry["payload"]["d"])


class Var:
    def __init__(self, value=""):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = value


def typed(keys, seed=1):
    """Events (key, down_ms, up_ms) of ``keys`` letters typed in a steady way with a little variation."""
    rng = random.Random(seed)
    now, out = 1000.0, []
    for i in range(keys):
        now += rng.uniform(90, 260)
        out.append((rng.choice("etaoinshrdlu") if i % 7 else "space", now, now + rng.uniform(60, 130)))
    return out


def bare():
    """A TypingWindow made without opening one: its widgets are mocks and its variables are plain holders."""
    window = tw.TypingWindow.__new__(tw.TypingWindow)
    window._down, window._session, window._docs, window._labels = {}, None, {}, {}
    window._paused, window._unsaved, window._problems, window._locked = True, 0, [], None
    window._mode, window._target, window._new_name = Var("identify"), Var(""), Var("")
    for name in ("text", "status", "detail", "recording", "start", "choice", "banner"):
        setattr(window, name, mock.Mock())
    window.text.index.return_value = "3.0"
    window.text.get.return_value = "abc"
    window.destroy, window.after = mock.Mock(), mock.Mock()
    window.identity_source = mock.Mock(side_effect=ValueError("Unlock the biometrics keyring"))
    return window


@unittest.skipIf(tw is None, "requires tkinter")
class SealedCase(unittest.TestCase):
    def setUp(self):
        for name, fake in (("attach_bytes", _attach), ("extract_attachment_bytes", _extract)):
            patcher = mock.patch.object(attachments, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.window = bare()
        self.ana = new_record("ana", "Ana Lopez", "d")
        self.bea = new_record("bea", "Bea Ruiz", "d")
        self.store = mock.Mock()
        self.records = [self.ana, self.bea]
        self.window.identity_source = lambda: (self.records, KEY, self.store)

    def learned(self, record, keys, seed=1):
        doc = tp.learn(tp.new_doc(), tp.summarise(typed(keys, seed)))
        return tp.save(record, doc, KEY)


class HelperTests(SealedCase):
    def test_every_profile_whose_typing_can_be_read_is_listed_by_label_and_a_damaged_one_is_named(self):
        damaged = attachments.attach_bytes(new_record("cal", "Cal Vega", "d"), tp.ATTACHMENT, b"{broken", KEY)
        choices, problems = tw.profile_choices([self.bea, damaged, self.ana], KEY)
        self.assertEqual(choices, [("ana", "Ana Lopez"), ("bea", "Bea Ruiz")])
        self.assertEqual(len(problems), 1)
        self.assertIn("Cal Vega", problems[0])

    def test_the_sentence_under_the_box_is_the_sessions_own(self):
        self.assertEqual(tw.describe({"text": "probably Ana (93%) after 400 keystrokes"}), "probably Ana (93%) after 400 keystrokes")

    def test_the_banner_says_the_text_is_not_kept_and_what_is(self):
        self.assertIn("not kept", tw.BANNER)
        self.assertIn("statistics", tw.BANNER)


class ProfilesAndSessionsTests(SealedCase):
    def test_a_locked_keyring_is_said_and_nothing_is_listed(self):
        window = bare()
        window._refresh_profiles()
        self.assertEqual(window._locked, "Unlock the biometrics keyring")
        self.assertEqual(window._docs, {})
        window.choice.configure.assert_called_with(values=[])

    def test_the_window_reads_every_profiles_typing_when_it_opens(self):
        self.records = [self.learned(self.ana, 400), self.bea]
        self.window._refresh_profiles()
        self.assertIsNone(self.window._locked)
        self.assertEqual(self.window._labels, {"ana": "Ana Lopez", "bea": "Bea Ruiz"})
        self.assertGreater(self.window._docs["ana"]["keys"], 0)
        self.assertEqual(self.window._docs["bea"]["keys"], 0)
        self.window.choice.configure.assert_called_with(values=["Ana Lopez", "Bea Ruiz"])

    def test_a_typed_name_wins_over_the_chosen_profile_which_wins_over_nothing(self):
        self.window._refresh_profiles()
        self.assertEqual(self.window._target_id(), (None, None))
        self.window._target.set("Bea Ruiz")
        self.assertEqual(self.window._target_id(), ("bea", "Bea Ruiz"))
        self.window._new_name.set("  Dan Roe ")
        self.assertEqual(self.window._target_id(), (None, "Dan Roe"))

    def test_identify_makes_an_identify_session_and_resets_the_unsaved_count(self):
        self.window._unsaved = 9
        self.assertTrue(self.window._start_session())
        self.assertEqual((self.window._session.mode, self.window._unsaved), ("identify", 0))

    def test_learn_with_nobody_chosen_says_to_choose_and_does_not_start(self):
        self.window._mode.set("learn")
        self.assertFalse(self.window._start_session())
        self.assertIn("Choose a profile", self.window.status.configure.call_args.kwargs["text"])
        self.assertIsNone(self.window._session)

    def test_learn_as_a_chosen_profile_targets_it(self):
        self.window._mode.set("learn")
        self.window._target.set("Ana Lopez")
        self.assertTrue(self.window._start_session())
        self.assertEqual((self.window._session.mode, self.window._session.target), ("learn", "ana"))

    def test_learn_as_a_new_name_makes_an_id_from_it_and_an_empty_profile(self):
        self.window._mode.set("learn")
        self.window._new_name.set("Dan O'Roe!")
        self.assertTrue(self.window._start_session())
        self.assertEqual(self.window._session.target, "typing-dan-o-roe")
        self.assertEqual(self.window._labels["typing-dan-o-roe"], "Dan O'Roe!")
        self.assertEqual(self.window._session.docs["typing-dan-o-roe"]["keys"], 0)

    def test_start_and_pause_toggle_recording_and_pausing_saves(self):
        self.window._show_recording = mock.Mock()
        self.window._save = mock.Mock()
        self.window.toggle()
        self.assertFalse(self.window._paused)
        self.window.text.focus_set.assert_called_once()
        self.window._save.assert_not_called()
        self.window.toggle()
        self.assertTrue(self.window._paused)
        self.window._save.assert_called_once()

    def test_start_in_learn_mode_with_nobody_chosen_stays_paused(self):
        self.window._show_recording = mock.Mock()
        self.window._mode.set("learn")
        self.window.toggle()
        self.assertTrue(self.window._paused)

    def test_changing_the_mode_saves_drops_the_session_and_pauses(self):
        self.window._show_recording = mock.Mock()
        self.window._save = mock.Mock()
        self.window._start_session()
        self.window._paused = False
        self.window._mode_changed()
        self.window._save.assert_called_once()
        self.assertIsNone(self.window._session)
        self.assertTrue(self.window._paused)
        self.window._show_recording.assert_called_once()

    def test_the_recording_label_and_button_follow_the_state(self):
        self.window._show_recording()
        self.assertIn("Paused", self.window.recording.configure.call_args.kwargs["text"])
        self.assertEqual(self.window.start.configure.call_args.kwargs["text"], "Start")
        self.window._paused = False
        self.window._show_recording()
        self.assertIn("RECORDING", self.window.recording.configure.call_args.kwargs["text"])
        self.assertEqual(self.window.start.configure.call_args.kwargs["text"], "Pause")


class KeysSavingAndShowingTests(SealedCase):
    def press_and_release(self, key, down, up):
        with mock.patch.object(tw.time, "perf_counter", return_value=down / 1000.0):
            self.window._on_press(mock.Mock(keysym=key))
        with mock.patch.object(tw.time, "perf_counter", return_value=up / 1000.0):
            self.window._on_release(mock.Mock(keysym=key))

    def start(self, mode="identify", target=None):
        self.window._mode.set(mode)
        if target:
            self.window._target.set(target)
        self.window._refresh_profiles()
        self.assertTrue(self.window._start_session())
        self.window._paused = False

    def test_a_paused_window_or_no_session_records_nothing(self):
        self.press_and_release("a", 100, 190)
        self.assertEqual(self.window._down, {})
        self.start()
        self.window._paused = True
        self.press_and_release("a", 100, 190)
        self.assertEqual(self.window._session.keys, 0)

    def test_a_press_and_release_hand_the_session_the_key_and_the_two_times(self):
        self.start()
        self.window._session = mock.Mock(mode="identify")
        self.press_and_release("a", 5000, 5095)
        self.window._session.feed.assert_called_once()
        key, down, up = self.window._session.feed.call_args.args
        self.assertEqual((key, round(down), round(up)), ("a", 5000, 5095))
        self.assertEqual(self.window._unsaved, 1)

    def test_a_key_held_down_counts_once_and_a_release_with_no_press_is_ignored(self):
        self.start()
        self.window._session = mock.Mock(mode="identify")
        with mock.patch.object(tw.time, "perf_counter", return_value=1.0):
            self.window._on_press(mock.Mock(keysym="a"))
        with mock.patch.object(tw.time, "perf_counter", return_value=2.0):
            self.window._on_press(mock.Mock(keysym="a"))                  # auto-repeat: the press time is the first one
        self.assertEqual(self.window._down["a"], 1000.0)
        self.window._on_release(mock.Mock(keysym="z"))
        self.window._session.feed.assert_not_called()

    def test_an_event_the_session_refuses_is_skipped_not_counted(self):
        self.start()
        self.window._session = mock.Mock(mode="identify")
        self.window._session.feed.side_effect = tp.TypingError("bad")
        self.press_and_release("a", 100, 190)
        self.assertEqual(self.window._unsaved, 0)

    def test_learning_saves_every_save_keys_keys(self):
        self.start("learn", "Ana Lopez")
        self.window._save = mock.Mock()
        for i in range(tw.SAVE_KEYS):
            self.press_and_release("e", 1000 + i * 200, 1000 + i * 200 + 90)
        self.window._save.assert_called_once()

    def test_the_box_is_cut_back_when_it_grows_too_long(self):
        self.start()
        self.window.text.index.return_value = "401.0"
        self.press_and_release("a", 100, 190)
        self.window.text.delete.assert_called_once_with("1.0", "end-2000c")
        self.window.text.delete.reset_mock()
        self.window.text.index.return_value = "3.0"
        self.window.text.get.return_value = "x" * (tw.MAX_TEXT + 1)
        self.press_and_release("a", 300, 390)
        self.window.text.delete.assert_called_once()

    def test_saving_flushes_the_keys_that_are_not_a_whole_batch_and_seals_the_profile(self):
        self.start("learn", "Ana Lopez")
        events = typed(tp.LEARN_BATCH + 25, seed=5)
        for key, down, up in events:
            self.press_and_release(key, down, up)
        whole = self.window._session.docs["ana"]["keys"]                                   # a whole batch; the last 25 are still waiting
        self.assertTrue(tp.LEARN_BATCH - 5 <= whole <= tp.LEARN_BATCH)
        self.window._save()
        after = self.window._session.docs["ana"]["keys"]
        self.assertTrue(20 <= after - whole <= 25, after - whole)
        self.store.save.assert_called_once()
        saved = self.store.save.call_args.args[0]
        self.assertEqual(tp.load(saved, KEY)["keys"], after)
        self.assertEqual(self.window._unsaved, 0)
        self.assertEqual(self.window._docs["ana"]["keys"], after)

    def test_a_new_profile_is_made_for_a_new_name_when_it_is_saved(self):
        self.window._mode.set("learn")
        self.window._new_name.set("Dan Roe")
        self.window._refresh_profiles()
        self.window._start_session()
        self.window._paused = False
        for key, down, up in typed(tp.LEARN_BATCH, seed=6):
            self.press_and_release(key, down, up)
        made = new_record("typing-dan-roe", "Dan Roe", "d")
        with mock.patch("biometrics.engine.enrollment.create_identity", return_value=made) as create:
            self.window._save()
        create.assert_called_once()
        self.assertEqual(create.call_args.args[:2], ("typing-dan-roe", "Dan Roe"))
        self.assertEqual(self.store.save.call_args.args[0]["identity_id"], "typing-dan-roe")

    def test_identify_mode_never_saves_and_a_save_with_nothing_learned_does_nothing(self):
        self.start("identify")
        for key, down, up in typed(150, seed=7):
            self.press_and_release(key, down, up)
        self.window._save()
        self.store.save.assert_not_called()
        self.start("learn", "Ana Lopez")
        self.window._save()
        self.store.save.assert_not_called()

    def test_a_failed_save_is_said_and_the_keys_stay_to_be_saved_again(self):
        self.start("learn", "Ana Lopez")
        for key, down, up in typed(tp.LEARN_BATCH, seed=8):
            self.press_and_release(key, down, up)
        self.store.save.side_effect = OSError("disk full")
        self.window._save()
        self.assertIn("Not saved: disk full", self.window.detail.configure.call_args.kwargs["text"])
        self.assertGreater(self.window._unsaved, 0)

    def test_the_status_names_the_profiles_shows_the_shares_and_what_was_left_out(self):
        self.records = [self.learned(self.ana, 400, seed=1), self.learned(self.bea, 400, seed=2)]
        self.start("identify")
        self.window._problems = ["Cal: damaged"]
        for key, down, up in typed(200, seed=1):
            self.press_and_release(key, down, up)
        self.window._show()
        text = self.window.status.configure.call_args.kwargs["text"]
        self.assertNotIn("ana)", text)
        detail = self.window.detail.configure.call_args.kwargs["text"]
        self.assertRegex(detail, r"(Ana Lopez|Bea Ruiz): \d+%")
        self.assertIn("left out: Cal: damaged", detail)

    def test_before_a_start_the_status_says_not_started_and_when_locked_says_why(self):
        self.window._show()
        self.assertEqual(self.window.status.configure.call_args.kwargs["text"], "Not started.")
        self.window._locked = "Unlock the biometrics keyring"
        self.window._show()
        self.assertIn("Keyring locked", self.window.status.configure.call_args.kwargs["text"])

    def test_the_tick_shows_and_schedules_itself_even_when_showing_fails(self):
        self.window._show = mock.Mock(side_effect=RuntimeError("x"))
        with self.assertRaises(RuntimeError):
            self.window._tick()
        self.window.after.assert_called_once_with(tw.TICK_MS, self.window._tick)

    def test_closing_pauses_saves_and_closes(self):
        self.window._save = mock.Mock()
        self.window._paused = False
        self.window.close()
        self.assertTrue(self.window._paused)
        self.window._save.assert_called_once()
        self.window.destroy.assert_called_once()

    def test_nothing_typed_is_kept_the_profile_holds_statistics_and_the_session_forgets_a_stretch(self):
        self.start("learn", "Ana Lopez")
        secret = "hunter2 the quick brown fox"
        rng = random.Random(9)
        now = 1000.0
        events = [(ch if ch != " " else "space", (now := now + rng.uniform(90, 200)), now + 90) for ch in secret * 6]
        for key, down, up in events:
            self.press_and_release(key, down, up)
        self.window._save()
        sealed = attachments.extract_attachment_bytes(self.store.save.call_args.args[0], tp.ATTACHMENT, KEY).decode("utf-8")
        for word in ("hunter2", "quick", "brown", "fox", "secret"):
            self.assertNotIn(word, sealed)
        self.assertEqual(self.window._session.events, [])                      # the keys of the last stretch are gone
        self.assertEqual(set(json.loads(sealed)), {"format", "features", "keys", "stretches", "updated"})


if __name__ == "__main__":
    unittest.main()
