"""
File: gui/tests/test_live_view_traits.py

Purpose
-------
Checks what Live View does with appearance traits, on a window that was never opened
(its canvas, log and tables are stand-ins): the display helpers give one line of what was
read of a face and the rows of the "Picking up" table, with how well the look fits the profile
the face matched; nothing is read unless the ``read_traits`` setting is on; a face's eyes go to
appearance.measure() with the camera calibration; the fit is against the profile the face matched
(or is tied to); while a vault is open each face's readings -- and those of hands that are its
owner's -- are added to that profile's sealed history at most every TRAIT_SECONDS, with a fresh
weight guess unless a weight was told; nothing is saved without a vault or without a profile; the
weight model across profiles is rebuilt only when some history changed; a trait problem is said
in the activity list and never stops the faces; and the checkbox writes the setting.

Contains 25 test case(s) across 3 TestCase classes.

Communication / relationships
-----------------------------
Depends on: gui.widgets.live_view; gui.tests.test_live_view_hands (the bare window and a drawn
hand); biometrics.engine.appearance, trait_history, attachments, profile_storage.
Standard library: hashlib, os, tempfile, unittest, unittest.mock.

Settings / parameters
---------------------
- The settings file is a temporary one (BRISART_AUTO_PROFILES_SETTINGS), so the user's own is never
  touched; the sealing is the in-memory stand-in also used by test_trait_history.py.

Edge cases
----------
- A face tied to a profile but not matched this time still has its fit worked out against that profile.

Known limitations
-----------------
- Skips where tkinter cannot be imported. Nothing is drawn or read from a real camera, and the seal is
  replaced (KI-063).

Examples
--------
python -m unittest gui.tests.test_live_view_traits
"""
import hashlib
import os
import tempfile
import unittest
from unittest import mock

try:
    from gui.tests.test_live_view_hands import _hand, _window
    from gui.widgets import live_view
except ImportError:                                         # no tkinter in this Python
    live_view = None

from biometrics.engine import appearance, attachments, profile_storage, trait_history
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


def reading(value, confidence=0.8, **detail):
    return {"value": value, "confidence": confidence, "detail": detail}


def measurement(**traits):
    return {"traits": traits, "unavailable": {}, "eye_distance": 80.0}


EYES = ((200.0, 200.0), (280.0, 200.0))


@unittest.skipIf(live_view is None, "requires tkinter")
class HelperTests(unittest.TestCase):
    def test_one_line_says_what_was_read_and_leaves_out_the_ordinary(self):
        found = measurement(eye_colour=reading("blue"), hair_colour=reading("dark_brown"), hair_length=reading("long"),
                            facial_hair=reading("none"), glasses=reading("no"), height_cm=reading(178.0, 0.7, sd=5.0))
        self.assertEqual(live_view.trait_summary(found), "eye blue, hair dark brown long, about 178 cm, give or take 5")
        busy = measurement(eye_colour=reading("brown"), facial_hair=reading("beard"), glasses=reading("yes"))
        self.assertEqual(live_view.trait_summary(busy), "eye brown, beard, glasses")
        self.assertEqual(live_view.trait_summary(measurement()), "")
        self.assertEqual(live_view.trait_summary(None), "")

    def test_the_table_lists_each_shown_reading_with_its_confidence_and_the_fit(self):
        found = measurement(eye_colour=reading("green", 0.85), glasses=reading("yes", 0.7), face_width_ratio=reading(2.4, 0.4))
        rows = live_view.trait_rows([(1, (0, 0, 9, 9)), (2, (0, 0, 9, 9))], {1: found},
                                    {1: {"label": "Ana Lopez", "score": 0.83, "used": 4}}, False)
        self.assertEqual(rows, [("person 1", "eye colour", "appearance", "green (85%)"),
                                ("person 1", "glasses", "appearance", "yes (70%)"),
                                ("person 1", "look vs profile", "appearance", "Ana Lopez: 83% over 4 traits")])

    def test_a_fit_that_could_not_be_worked_out_and_a_height_that_could_not_be_read_say_so(self):
        found = {"traits": {"eye_colour": reading("green")}, "unavailable": {"height_cm": "the camera's height, tilt and "
                                                                                       "field of view are not set"}}
        rows = live_view.trait_rows([(1, (0, 0, 9, 9))], {1: found}, {1: {"label": "Ana", "score": None, "used": 1}}, False)
        self.assertEqual([r[1] for r in rows], ["eye colour", "height"])
        self.assertIn("not set", rows[1][3])
        self.assertEqual(live_view.trait_rows([(1, (0, 0, 9, 9))], {}, {}, False), [])

    def test_the_readings_shown_are_known_traits_and_the_rest_are_kept_not_listed(self):
        self.assertTrue(set(live_view.TRAIT_SHOW) <= set(appearance.TRAITS))
        self.assertNotIn("face_width_ratio", live_view.TRAIT_SHOW)


def _bare():
    window = _window()
    window._trait_results, window._trait_fits = {}, {}
    window._trait_times, window._trait_stamp, window._trait_fitted = {}, None, None
    window._owners = {}
    window._traits_var = mock.Mock()
    return window


@unittest.skipIf(live_view is None, "requires tkinter")
class ReadingTests(unittest.TestCase):
    def setUp(self):
        for name, fake in (("attach_bytes", _attach), ("extract_attachment_bytes", _extract)):
            patcher = mock.patch.object(attachments, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = mock.patch.dict(os.environ, {"BRISART_AUTO_PROFILES_SETTINGS": os.path.join(tmp.name, "s.json")})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.window = _bare()
        self.ana = new_record("ana", "Ana Lopez", "d")
        doc = trait_history.new_doc()
        for i in range(5):
            doc = trait_history.observe(doc, {"eye_colour": reading("brown"), "hair_colour": reading("black"),
                                              "height_cm": reading(176.0, 0.7, sd=4.0)}, clock=lambda i=i: 1798800000 + i)
        self.ana = trait_history.save(self.ana, doc, KEY)
        self.records = [self.ana]
        self.store = mock.Mock()
        self.window._store_for = lambda who, st: st
        self.person = {"slot": 1, "decision": "match", "best": {"identity_id": "ana", "label": "Ana Lopez"}}

    def on(self, **more):
        profile_storage.update(read_traits=True, **more)

    def run_read(self, can_save=False, hands=(), hand_results=(), looks=((1, EYES),), measured=None):
        result = {"people": [self.person], "made": [], "hands": list(hand_results)}
        measured = measured or measurement(eye_colour=reading("brown"), hair_colour=reading("black"),
                                           height_cm=reading(177.0, 0.7, sd=4.0))
        with mock.patch.object(appearance, "measure", return_value=measured) as measure, \
                mock.patch.object(appearance, "measure_hand", return_value={"traits": {"nail_length": reading("short", 0.3)},
                                                                            "unavailable": {}}) as hand:
            self.window._read_traits({}, list(looks), list(hands), self.records, KEY, self.store, result, can_save)
        return result, measure, hand

    def test_nothing_is_read_until_the_setting_is_turned_on(self):
        result, measure, hand = self.run_read()
        self.assertNotIn("traits", result)
        measure.assert_not_called()
        hand.assert_not_called()

    def test_the_eyes_and_the_cameras_calibration_go_to_the_reader(self):
        self.on(camera_height_cm=150, camera_pitch_deg=8, camera_vfov_deg=50)
        result, measure, _hand_call = self.run_read()
        self.assertEqual(measure.call_args.args[1], EYES)
        self.assertEqual(measure.call_args.kwargs["calibration"], {"camera_height_cm": 150.0, "camera_pitch_deg": 8.0,
                                                                   "camera_vfov_deg": 50.0})
        self.assertEqual(set(result["traits"]), {1})

    def test_without_a_calibration_the_reader_is_told_there_is_none(self):
        self.on()
        _result, measure, _h = self.run_read()
        self.assertIsNone(measure.call_args.kwargs["calibration"])

    def test_the_look_is_compared_with_the_profile_the_face_matched(self):
        self.on()
        result, _m, _h = self.run_read()
        fit = result["trait_fits"][1]
        self.assertEqual(fit["label"], "Ana Lopez")
        self.assertGreater(fit["score"], 0.9)
        other = measurement(eye_colour=reading("blue"), hair_colour=reading("blond"), height_cm=reading(155.0, 0.7, sd=4.0))
        result, _m, _h = self.run_read(measured=other)
        self.assertLess(result["trait_fits"][1]["score"], 0.2)

    def test_a_face_tied_to_a_profile_but_not_matched_is_compared_with_that_profile(self):
        self.on()
        self.person = {"slot": 1, "decision": "no_match", "best": {"identity_id": "bea", "label": "Bea"}}
        self.window._owners[1] = "ana"
        result, _m, _h = self.run_read()
        self.assertEqual(result["trait_fits"][1]["label"], "Ana Lopez")

    def test_a_face_with_no_profile_to_compare_with_has_a_reading_and_no_fit(self):
        self.on()
        self.person = {"slot": 1, "decision": "no_match", "best": None}
        result, _m, _h = self.run_read()
        self.assertIn(1, result["traits"])
        self.assertEqual(result["trait_fits"], {})

    def test_nothing_is_saved_without_a_vault(self):
        self.on()
        self.window._owners[1] = "ana"
        result, _m, _h = self.run_read(can_save=False)
        self.store.save.assert_not_called()
        self.assertEqual(result["made"], [])

    def test_with_a_vault_the_readings_are_added_to_the_tied_profiles_history(self):
        self.on()
        self.window._owners[1] = "ana"
        result, _m, _h = self.run_read(can_save=True)
        self.store.save.assert_called_once()
        saved = self.store.save.call_args.args[0]
        doc = trait_history.load(saved, KEY)
        self.assertEqual(len(doc["observations"]), 6)
        self.assertIn("appearance reading(s) noted", result["made"][0])
        self.assertIs(self.records[0], saved)                        # the list Live View keeps now holds the new record

    def test_a_face_tied_to_no_profile_saves_nothing(self):
        self.on()
        result, _m, _h = self.run_read(can_save=True)
        self.store.save.assert_not_called()
        self.assertEqual(result["made"], [])

    def test_a_profile_is_added_to_at_most_every_trait_seconds(self):
        self.on()
        self.window._owners[1] = "ana"
        self.run_read(can_save=True)
        self.store.save.reset_mock()
        self.run_read(can_save=True)
        self.store.save.assert_not_called()
        self.window._trait_times["ana"] -= live_view.TRAIT_SECONDS + 1
        self.run_read(can_save=True)
        self.store.save.assert_called_once()

    def test_a_hand_that_is_the_owners_adds_its_nails_and_one_that_is_not_or_disagrees_does_not(self):
        self.on()
        self.window._owners[1] = "ana"
        for entry, kept in (({"hand": 1, "owner": "ana", "conflict": False}, True), ({"hand": 1, "owner": "bea", "conflict": False}, False),
                            ({"hand": 1, "owner": "ana", "conflict": True}, False)):
            with self.subTest(entry=entry):
                self.window._trait_times.clear()
                self.store.save.reset_mock()
                self.run_read(can_save=True, hands=[(1, _hand())], hand_results=[entry])
                obs = trait_history.load(self.store.save.call_args.args[0], KEY)["observations"][-1]["v"]
                self.assertEqual("nail_length" in obs, kept)
                self.records[0] = self.ana                           # start each case from the same history

    def test_a_weight_guess_is_recorded_from_the_height_unless_a_weight_was_told(self):
        self.on()
        self.window._owners[1] = "ana"
        self.run_read(can_save=True)
        doc = trait_history.load(self.store.save.call_args.args[0], KEY)
        self.assertEqual(len(doc["weight_guesses"]), 1)
        self.assertIn("population guess", doc["weight_guesses"][0]["basis"])
        told = trait_history.set_known(trait_history.load(self.ana, KEY), weight_kg=81.0)
        self.records[0] = trait_history.save(self.ana, told, KEY)
        self.window._trait_times.clear()
        self.run_read(can_save=True)
        self.assertEqual(trait_history.load(self.store.save.call_args.args[0], KEY)["weight_guesses"], [])

    def test_a_problem_is_said_and_the_faces_still_stand(self):
        self.on()
        result = {"people": [self.person], "made": [], "hands": []}
        with mock.patch.object(appearance, "measure", side_effect=ValueError("reader broke")):
            self.window._read_traits({}, [(1, EYES)], [], self.records, KEY, self.store, result, True)
        self.assertEqual(result["hand_errors"], ["appearance: reader broke"])
        self.assertEqual(result["people"], [self.person])

    def test_a_damaged_history_is_said_not_fatal(self):
        self.on()
        self.records[0] = _attach(self.ana, trait_history.ATTACHMENT, b"{broken", KEY)
        result = {"people": [self.person], "made": [], "hands": []}
        with mock.patch.object(appearance, "measure", return_value=measurement(eye_colour=reading("brown"))):
            self.window._read_traits({}, [(1, EYES)], [], self.records, KEY, self.store, result, False)
        self.assertIn("appearance:", result["hand_errors"][0])

    def test_no_looks_means_no_work(self):
        self.on()
        result, measure, _h = self.run_read(looks=())
        measure.assert_not_called()
        self.assertNotIn("traits", result)


@unittest.skipIf(live_view is None, "requires tkinter")
class ModelAndShowingTests(unittest.TestCase):
    def setUp(self):
        for name, fake in (("attach_bytes", _attach), ("extract_attachment_bytes", _extract)):
            patcher = mock.patch.object(attachments, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        patcher = mock.patch.dict(os.environ, {"BRISART_AUTO_PROFILES_SETTINGS": os.path.join(tmp.name, "s.json")})
        patcher.start()
        self.addCleanup(patcher.stop)
        self.window = _bare()

    def labelled(self, count):
        records = []
        for i in range(count):
            doc = trait_history.new_doc()
            for k in range(3):
                doc = trait_history.observe(doc, {"height_cm": reading(160.0 + 3 * i, 0.7, sd=4),
                                                  "face_width_ratio": reading(2.2 + 0.03 * i, 0.4)}, clock=lambda k=k: 1798800000 + k)
            doc = trait_history.set_known(doc, weight_kg=55.0 + 2.5 * i, height_cm=160.0 + 3 * i)
            records.append(trait_history.save(new_record(f"p{i}", f"P{i}", "d"), doc, KEY))
        return records

    def test_the_model_is_rebuilt_only_when_a_history_changes(self):
        records = self.labelled(10)
        with mock.patch.object(trait_history, "fit_model", wraps=trait_history.fit_model) as fit:
            first = self.window._trait_model(records, KEY)
            self.window._trait_model(records, KEY)
            self.assertEqual(fit.call_count, 1)
            self.assertIn("coef", first)
            doc = trait_history.observe(trait_history.load(records[0], KEY), {"glasses": reading("yes", 0.7)})
            records[0] = trait_history.save(records[0], doc, KEY)
            self.window._trait_model(records, KEY)
            self.assertEqual(fit.call_count, 2)

    def test_too_few_labelled_profiles_give_no_model_and_a_damaged_one_is_skipped(self):
        records = self.labelled(3)
        records.append(_attach(new_record("bad", "Bad", "d"), trait_history.ATTACHMENT, b"{broken", KEY))
        model = self.window._trait_model(records, KEY)
        self.assertTrue(model is None or "coef" not in model)

    def test_the_results_are_kept_for_faces_still_followed_and_said_in_the_decision_line(self):
        window = self.window
        window._tracked = [(1, (0, 0, 9, 9))]
        window._results = {}
        found = measurement(eye_colour=reading("blue"), hair_colour=reading("black"), hair_length=reading("short"))
        window._show_result({"people": [], "made": [], "hands": [], "traits": {1: found, 7: found},
                             "trait_fits": {1: {"label": "Ana", "score": 0.9, "used": 3}, 7: {"label": "Bea", "score": 0.5, "used": 2}}})
        self.assertEqual(sorted(window._trait_results), [1])
        self.assertEqual(sorted(window._trait_fits), [1])
        self.assertIn("person 1: eye blue, hair black short", window.decision.configure.call_args.kwargs["text"])

    def test_the_answers_for_a_face_that_left_are_dropped(self):
        window = self.window
        window._tracked = [(1, (0, 0, 9, 9))]
        window._trait_results, window._trait_fits = {1: measurement(), 2: measurement()}, {2: {"label": "x", "score": 1.0, "used": 2}}
        window._show_result({"people": [], "made": [], "hands": []})
        self.assertEqual((sorted(window._trait_results), window._trait_fits), ([1], {}))

    def test_the_checkbox_writes_the_setting_and_says_so(self):
        window = self.window
        for state in (True, False):
            window._traits_var.get.return_value = state
            window._traits_changed()
            self.assertIs(profile_storage.load()["read_traits"], state)
        self.assertIn("are not read", window.activity.insert.call_args.args[1])

    def test_identification_is_given_the_eyes_of_the_faces_followed(self):
        window = self.window
        window._reader = mock.Mock(latest=({"width": 640, "height": 480}, 1))
        window._eyes = {1: EYES, 2: None}
        started = []
        with mock.patch.object(live_view.threading, "Thread", lambda target=None, args=(), daemon=None:
                               mock.Mock(start=lambda: started.append(args))), \
                mock.patch.object(window, "_follow", return_value=[]), mock.patch.object(window, "save_allowed", return_value=True):
            window.identify_now()
        self.assertEqual(started[0][5], [(1, EYES)])


if __name__ == "__main__":
    unittest.main()
