"""
File: gui/tests/test_live_view_hands.py

Purpose
-------
Checks what Live View does with hands, method by method, on a window that was
never opened (the window object is made without building its widgets and its
canvas, log and tables are stand-ins): hands are searched for only while a hand
part is ticked, on a worker thread whose answer is taken up by the next frame
and followed by number; a followed hand is drawn as a ring, a line to each
fingertip, a name tag and a line per reading; identification of hands runs after
the faces and never stops them; and saving follows the rules -- a hand never
starts a profile, a hand that matched a profile by its print adds every reading,
a hand only beside a face adds just the readings that profile lacks, a hand
whose print and face disagree or that is ambiguous adds nothing, and nothing is
saved at all when no vault is open.

Contains 24 test case(s) across 2 TestCase class(es).

Communication / relationships
-----------------------------
Depends on: gui.widgets.live_view; biometrics.engine.hand_finder, live_identify,
enrollment, attachments (replaced where they would seal or search).
Standard library: unittest, unittest.mock.

Settings / parameters
---------------------
- The window is made with ``LiveViewWindow.__new__`` and given just the
  attributes the methods under test read.
- threading.Thread is replaced by one that runs its target at once, so the
  worker thread's answer is there when the next frame looks for it.

Edge cases
----------
- A hand search that raises is no hands; a hand error during identification is
  said once and the faces' result stands.

Known limitations
-----------------
- Skips where tkinter cannot be imported. Nothing here draws on a real canvas or
  reads a real camera: the canvas is a recorder, so what is checked is which
  lines and tags were asked for, not how they look (KI-060).
- The sealing of pictures and templates is replaced; the real one needs
  97_Encryption.

Examples
--------
python -m unittest gui.tests.test_live_view_hands
"""
import unittest
from unittest import mock

try:
    from gui.widgets import live_view
except ImportError:                                         # no tkinter in this Python
    live_view = None


def _hand(x=300, y=200, palm=100, held=False):
    return {"box": (x - 90, y - 140, x + 90, y + 70), "centre": (x, y), "radius": palm / 2, "palm_width": palm,
            "angle": -1.5, "fingers": 4, "thumb": "left", "tips": [(x - 60, y - 120), (x - 20, y - 140),
                                                                 (x + 20, y - 135), (x + 60, y - 110)], "held": held}


class _Synchronous:
    """threading.Thread that runs its target when started."""

    def __init__(self, target=None, args=(), daemon=None):
        self.target, self.args = target, args

    def start(self):
        self.target(*self.args)


def _window(parts=("face", "hand_geometry", "palmprint"), can_save=True):
    window = live_view.LiveViewWindow.__new__(live_view.LiveViewWindow)
    from biometrics.engine import hand_finder
    window.canvas, window.activity = mock.Mock(), mock.Mock(**{"size.return_value": 0})
    window.decision, window.captures = mock.Mock(), mock.Mock()
    window.table, window.parts = mock.Mock(**{"get_children.return_value": ()}), mock.Mock(**{"get_children.return_value": ()})
    window.after = mock.Mock()
    window._scale = 1
    window._scan_parts = list(parts)
    window._tracked, window._tracker = [], mock.Mock()
    window._hand_tracker, window._hands = hand_finder.HandTracker(), []
    window._hand_results, window._hands_found, window._hands_busy, window._hands_at = {}, None, False, 0.0
    window._eyes, window._steady, window._marks, window._last_face = {}, {}, {}, {}
    window._trait_results, window._trait_fits, window._trait_times = {}, {}, {}
    window._trait_stamp, window._trait_fitted = None, None
    window._faces_found, window._faces_busy, window._found_at, window._tracked_size = None, False, -1e9, None
    window._results, window._owners, window._strengthened, window._counts = {}, {}, {}, {}
    window._photo_times, window._locked, window._identifying = [], None, False
    window._stop = mock.Mock(is_set=mock.Mock(return_value=False))
    window._said_locked = False
    window._last_identify = 0.0
    window.vault_unlocked = lambda: can_save
    return window


@unittest.skipIf(live_view is None, "requires tkinter")
class FollowingAndDrawingTests(unittest.TestCase):
    def setUp(self):
        patcher = mock.patch.object(live_view.threading, "Thread", _Synchronous)
        patcher.start()
        self.addCleanup(patcher.stop)

    def frame(self):
        return {"width": 640, "height": 480}

    def test_a_search_is_started_only_while_a_hand_part_is_ticked(self):
        for parts, searches in ((("face", "ear"), 0), (("face", "palmprint"), 1), (("hand_geometry",), 1)):
            with self.subTest(parts=parts):
                window = _window(parts)
                with mock.patch("biometrics.engine.hand_finder.find_hands", return_value=[]) as find:
                    window._follow_hands(self.frame())
                self.assertEqual(find.call_count, searches)

    def test_the_answer_is_taken_up_by_the_next_frame_and_followed_by_number(self):
        window = _window()
        with mock.patch("biometrics.engine.hand_finder.find_hands", return_value=[_hand(300), _hand(500)]) as find:
            window._follow_hands(self.frame())
            self.assertEqual(window._hands, [])                       # the search has only just finished
            window._hands_at = -1e9                                   # (pretend HAND_SECONDS passed)
            window._follow_hands(self.frame())
        self.assertEqual([n for n, _h in window._hands], [1, 2])
        self.assertEqual(find.call_count, 2)

    def test_the_faces_followed_are_handed_to_the_search_to_be_left_out(self):
        window = _window()
        window._tracked = [(1, (10, 20, 110, 180)), (2, (300, 20, 400, 180))]
        with mock.patch("biometrics.engine.hand_finder.find_hands", return_value=[]) as find:
            window._follow_hands(self.frame())
        self.assertEqual(find.call_args.args[1], [(10, 20, 110, 180), (300, 20, 400, 180)])

    def test_searches_are_not_started_on_top_of_each_other_or_too_often(self):
        window = _window()
        window._hands_busy = True
        with mock.patch("biometrics.engine.hand_finder.find_hands", return_value=[]) as find:
            window._follow_hands(self.frame())
            window._hands_busy, window._hands_at = False, live_view.time.monotonic()
            window._follow_hands(self.frame())
        self.assertEqual(find.call_count, 0)

    def test_a_frame_with_no_colour_or_a_search_that_fails_is_no_hands(self):
        for outcome in ({"return_value": None}, {"side_effect": ValueError("bad frame")}):
            with self.subTest(outcome=outcome):
                window = _window()
                with mock.patch("biometrics.engine.hand_finder.find_hands", **outcome):
                    window._follow_hands(self.frame())
                    window._hands_at = -1e9
                    window._follow_hands(self.frame())
                self.assertEqual(window._hands, [])
                self.assertFalse(window._hands_busy)

    def test_unticking_the_hand_parts_clears_the_hands_and_their_answers(self):
        window = _window()
        window._hands, window._hand_results = [(1, _hand())], {1: {"decision": "match"}}
        window._scan_parts = ["face"]
        window._follow_hands(self.frame())
        self.assertEqual((window._hands, window._hand_results), ([], {}))

    def test_the_answer_for_a_hand_that_left_is_dropped(self):
        window = _window()
        window._hand_tracker.update([_hand(300)])
        window._hands = window._hand_tracker.update([_hand(300)])
        window._hand_results = {1: {"decision": "match"}, 9: {"decision": "match"}}
        window._hands_found = [_hand(302)]
        window._hands_busy = True                                     # no new search this time
        window._follow_hands(self.frame())
        self.assertEqual(sorted(window._hand_results), [1])

    def test_a_hand_is_described_for_drawing_with_its_palm_fingertips_caption_and_readings(self):
        result = {"decision": "match", "owner": "id-a", "by": "print", "conflict": False, "slot": None,
                  "best": {"identity_id": "id-a", "label": "Ana Lopez", "percent": 72},
                  "results": [{"identity_id": "id-a", "label": "Ana Lopez"}], "reasons": {},
                  "regions": [{"region": "hand shape", "modality": "hand_geometry", "decision": "match",
                               "best": {"label": "Ana", "percent": 60}},
                              {"region": "palm print", "modality": "palmprint", "decision": "no_reading", "best": None,
                               "reason": "come closer"}]}
        scene = live_view.hand_scene(1, _hand(), result, False, 2.0)
        self.assertEqual((scene["caption"], scene["state"], scene["percent"]), ("Ana Lopez's hand 72%", "match", 72))
        self.assertEqual(scene["colour"], live_view.colour_for("id-a"))
        self.assertEqual(len(scene["tips"]), 4)
        self.assertEqual(scene["centre"], (150.0, 100.0))                  # frame pixels over the scale
        self.assertEqual(scene["radius"], 25.0)
        self.assertEqual([(r["name"], r["text"], r["state"]) for r in scene["readings"]],
                         [("hand shape", "Ana 60%", "match"), ("palm print", "come closer", "wait")])
        commands = live_view.overlay.build({"width": 400, "height": 300, "people": [], "hands": [scene], "status": None})
        texts = [c["text"] for c in commands if c["op"] == "text"]
        self.assertIn("Ana Lopez's hand 72%", texts)
        self.assertIn("palm print come closer", texts)

    def test_a_hand_not_yet_read_is_described_grey_with_what_it_waits_for(self):
        scene = live_view.hand_scene(2, _hand(), None, False, 1.0)
        self.assertEqual((scene["caption"], scene["state"], scene["colour"]), ("hand 2 -- identifying...", "wait", live_view.HAND_GREY))
        self.assertIsNone(scene["percent"])

    def test_a_hand_named_by_position_has_no_percentage_bar(self):
        result = {"decision": "no_match", "owner": "id-a", "by": "position", "best": {"identity_id": "id-a", "label": "Ana", "percent": 20},
                  "results": [{"identity_id": "id-a", "label": "Ana"}], "regions": [], "reasons": {}, "conflict": False, "slot": 1}
        scene = live_view.hand_scene(1, _hand(), result, False, 1.0)
        self.assertEqual(scene["caption"], "Ana's hand (by position)")
        self.assertIsNone(scene["percent"])

    def test_painting_replays_every_kind_of_command_on_the_canvas(self):
        window = _window()
        window._paint([{"op": "line", "points": [0, 0, 5, 5], "fill": "#fff", "width": 2, "smooth": False},
                       {"op": "round", "box": [0, 0, 20, 10], "radius": 4, "fill": "#123456", "outline": "#000"},
                       {"op": "rect", "box": [0, 0, 5, 5], "fill": "#111", "outline": None},
                       {"op": "oval", "box": [0, 0, 5, 5], "fill": "#222", "outline": None, "width": 0},
                       {"op": "text", "xy": (3, 4), "text": "hi", "fill": "#fff", "size": 9, "bold": True, "anchor": "w"}])
        canvas = window.canvas
        self.assertEqual(canvas.create_line.call_count, 1)
        self.assertEqual(canvas.create_polygon.call_args.kwargs["smooth"], True)
        self.assertEqual(len(canvas.create_polygon.call_args.args[0]), 24)
        self.assertEqual(canvas.create_text.call_args.kwargs["font"], ("TkDefaultFont", 9, "bold"))
        self.assertEqual(canvas.create_rectangle.call_count + canvas.create_oval.call_count, 2)

    def test_the_two_tables_get_the_hand_rows_after_the_faces(self):
        window = _window()
        window._hands = [(1, _hand())]
        window._refresh_tables({"width": 640, "height": 480})
        first = [call.kwargs["values"] for call in window.table.insert.call_args_list]
        self.assertEqual(first[-1][:2], ("hand 1", "-"))
        window.parts.insert.assert_called()


@unittest.skipIf(live_view is None, "requires tkinter")
class IdentifyingAndSavingTests(unittest.TestCase):
    ANA = {"identity_id": "ana", "label": "Ana Lopez", "templates": {"palmprint": {}}}

    def entry(self, decision="match", owner="ana", by="print", conflict=False, crops=("palmprint", "hand_geometry")):
        return {"hand": 1, "decision": decision, "owner": owner, "by": by, "conflict": conflict,
                "_crops": {m: (4, 4, bytes(16)) for m in crops}}

    def save(self, entry, record=None, parts=("palmprint", "hand_geometry"), window=None):
        window = window or _window()
        record = dict(record or self.ANA)
        records = [record]
        store = mock.Mock()
        window._store_for = lambda who, st: st
        calls = {"enrol": [], "add": []}

        def enroll(rec, modality, paths, key, **kw):
            calls["enrol"].append(modality)
            return dict(rec, templates=dict(rec["templates"], **{modality: {}}))

        def add(rec, modality, paths, key, **kw):
            calls["add"].append((modality, kw.get("margin")))
            return rec, 1, []

        with mock.patch("biometrics.engine.enrollment.enroll_modality", enroll), \
                mock.patch("biometrics.engine.enrollment.add_captures", add), \
                mock.patch("biometrics.engine.enrollment.capture_count", return_value=2), \
                mock.patch.object(window, "_keep_photo", lambda rec, part, data, key, att: rec):
            lines = window._enrol_hands([entry], records, b"k" * 32, store, list(parts))
        return lines, calls, store, records

    def test_a_hand_that_matched_by_its_print_adds_every_reading_it_can(self):
        lines, calls, store, _ = self.save(self.entry())
        self.assertEqual(calls["add"], [("palmprint", 0.0)])          # the profile has a palm print: a further capture
        self.assertEqual(calls["enrol"], ["hand_geometry"])           # it has no hand shape: the first
        store.save.assert_called_once()
        self.assertIn("by its print", lines[0])
        self.assertIn("Ana Lopez's hand", lines[0])

    def test_a_hand_only_beside_a_face_adds_only_what_the_profile_lacks(self):
        lines, calls, store, _ = self.save(self.entry(decision="no_match", by="position"))
        self.assertEqual((calls["add"], calls["enrol"]), ([], ["hand_geometry"]))
        self.assertIn("beside the face", lines[0])

    def test_a_hand_only_beside_a_face_adds_nothing_when_the_profile_has_every_reading(self):
        full = dict(self.ANA, templates={"palmprint": {}, "hand_geometry": {}})
        lines, calls, store, _ = self.save(self.entry(decision="no_match", by="position"), record=full)
        self.assertEqual((lines, calls, store.save.called), ([], {"enrol": [], "add": []}, False))

    def test_a_hand_never_starts_a_profile(self):
        lines, calls, store, records = self.save(self.entry(owner="nobody-we-know"))
        self.assertEqual((lines, calls, store.save.called), ([], {"enrol": [], "add": []}, False))
        self.assertEqual(len(records), 1)
        lines, calls, store, _ = self.save(self.entry(owner=None, by=None, decision="no_match"))
        self.assertEqual(lines, [])

    def test_a_flagged_or_ambiguous_hand_saves_nothing(self):
        for entry in (self.entry(conflict=True), self.entry(decision="ambiguous", owner=None, by=None)):
            with self.subTest(entry=entry["decision"], conflict=entry["conflict"]):
                lines, calls, store, _ = self.save(entry)
                self.assertEqual((lines, store.save.called), ([], False))

    def test_only_the_ticked_parts_are_saved(self):
        lines, calls, _store, _ = self.save(self.entry(), parts=("hand_geometry",))
        self.assertEqual((calls["add"], calls["enrol"]), ([], ["hand_geometry"]))

    def test_a_profile_is_grown_at_most_every_grow_seconds(self):
        window = _window()
        self.save(self.entry(), window=window)
        lines, calls, store, _ = self.save(self.entry(), window=window)
        self.assertEqual((lines, store.save.called), ([], False))
        window._strengthened[("ana", "hand")] -= live_view.GROW_SECONDS + 1
        lines, _calls, store, _ = self.save(self.entry(), window=window)
        self.assertTrue(lines)

    def test_the_capture_counts_for_the_note_keep_the_faces_counts(self):
        window = _window()
        window._counts["ana"] = ("Ana Lopez", {"face": 5})
        self.save(self.entry(), window=window)
        self.assertEqual(window._counts["ana"][1], {"face": 5, "palmprint": 2, "hand_geometry": 2})

    def test_hands_are_identified_after_the_faces_and_saved_only_with_a_vault(self):
        for can_save in (False, True):
            with self.subTest(can_save=can_save):
                window = _window()
                result = {"people": [], "made": []}
                entry = self.entry()
                with mock.patch("biometrics.engine.live_identify.identify_hands", return_value=[entry]) as identify, \
                        mock.patch.object(window, "_enrol_hands", return_value=["saved a hand"]) as enrol:
                    found = window._identify_hands({}, [(1, (0, 0, 9, 9))], ["palmprint"], [(1, _hand())],
                                                   [self.ANA], b"k", mock.Mock(), result, can_save)
                self.assertEqual(found, [entry])
                self.assertEqual(enrol.called, can_save)
                self.assertEqual(result["made"], ["saved a hand"] if can_save else [])
                self.assertEqual(identify.call_args.kwargs["faces"], [(1, (0, 0, 9, 9))])

    def test_hands_are_not_identified_when_there_are_none_or_no_hand_part_is_ticked(self):
        window = _window()
        with mock.patch("biometrics.engine.live_identify.identify_hands") as identify:
            self.assertEqual(window._identify_hands({}, [], ["palmprint"], [], [], b"k", None, {"people": []}, True), [])
            self.assertEqual(window._identify_hands({}, [], ["face"], [(1, _hand())], [], b"k", None, {"people": []}, True), [])
        identify.assert_not_called()

    def test_a_hand_error_is_said_and_does_not_stop_the_faces(self):
        window = _window()
        result = {"people": [], "made": []}
        with mock.patch("biometrics.engine.live_identify.identify_hands", side_effect=ValueError("reader broke")):
            found = window._identify_hands({}, [], ["palmprint"], [(1, _hand())], [self.ANA], b"k", None, result, True)
        self.assertEqual(found, [])
        self.assertEqual(result["hand_errors"], ["hands: reader broke"])

    def test_the_results_are_shown_for_hands_still_followed_and_said_in_the_decision_line(self):
        window = _window()
        window._hands = [(1, _hand())]
        entry = dict(self.entry(), slot=None, best={"identity_id": "ana", "label": "Ana Lopez", "percent": 70},
                     results=[], regions=[], reasons={})
        gone = dict(entry, hand=7)
        window._show_result({"people": [], "made": [], "hands": [entry, gone]})
        self.assertEqual(sorted(window._hand_results), [1])
        self.assertIn("Ana Lopez's hand 70%", window.decision.configure.call_args.kwargs["text"])

    def test_a_hand_error_is_logged_once(self):
        window = _window()
        window._show_result({"people": [], "made": [], "hands": [], "hand_errors": ["hands: reader broke"]})
        window._show_result({"people": [], "made": [], "hands": [], "hand_errors": ["hands: reader broke"]})
        logged = [c.args[1] for c in window.activity.insert.call_args_list if "reader broke" in c.args[1]]
        self.assertEqual(len(logged), 1)

    def test_identification_is_given_the_hands_seen_this_time_not_the_held_ones(self):
        window = _window()
        window._reader = mock.Mock(latest=({"width": 640, "height": 480}, 1))
        window._hands = [(1, _hand()), (2, _hand(held=True))]
        started = []
        with mock.patch.object(live_view.threading, "Thread", lambda target=None, args=(), daemon=None:
                               mock.Mock(start=lambda: started.append(args))), \
                mock.patch.object(window, "_follow", return_value=[]), mock.patch.object(window, "save_allowed", return_value=True):
            window.identify_now()
        self.assertEqual([n for n, _h in started[0][4]], [1])


if __name__ == "__main__":
    unittest.main()
