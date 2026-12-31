"""
File: gui/tests/test_live_view.py

Purpose
-------
Checks the Live View window's display helpers: the preview image is a valid
binary PGM no wider than the preview, every identification decision reads
as the right sentence, each profile always gets the same box colour, and
unknown, unsure and repeated faces get their own colours and captions.

Communication / relationships
-----------------------------
Depends on: gui.widgets.live_view. Standard library: unittest.

Settings / parameters
---------------------
None.

Edge cases
----------
Frames narrower than the preview, odd sizes, decisions with one result, a
flagged photo/screen.

Known limitations
-----------------
- Skips where tkinter cannot be imported; the window itself needs a display
  and is not opened here.

Examples
--------
python -m unittest gui.tests.test_live_view
"""
import unittest

try:
    from gui.widgets import live_view
except ImportError:                                         # no tkinter in this Python
    live_view = None


@unittest.skipIf(live_view is None, "requires tkinter")
class LiveViewHelperTests(unittest.TestCase):
    def test_preview_is_a_pgm_within_the_width(self):
        for w, h in ((1280, 720), (481, 3), (200, 100)):
            out_w, out_h, data = live_view.preview_ppm(w, h, bytes(w * h))
            self.assertLessEqual(out_w, live_view.PREVIEW_WIDTH)
            header = b"P5\n%d %d\n255\n" % (out_w, out_h)
            self.assertTrue(data.startswith(header))
            self.assertEqual(len(data), len(header) + out_w * out_h)

    def test_colour_preview_and_region_captions(self):
        frame = {"pixel_format": "bgra32", "width": 4, "height": 2, "samples": bytes([10, 20, 30, 0]) * 8}
        w, h, data = live_view.colour_ppm(frame, 2)
        self.assertEqual((w, h), (2, 1))
        self.assertEqual(data, b"P6\n2 1\n255\n" + bytes([30, 20, 10]) * 2)          # BGRA -> RGB
        self.assertIsNone(live_view.colour_ppm({"pixel_format": "yuy2", "width": 4, "height": 2, "samples": b""}))
        jason = {"identity_id": "j", "label": "Jason", "percent": 80}
        self.assertEqual(live_view.region_caption({"region": "brows & eyelids", "decision": "match", "best": jason}),
                         "brows & eyelids: Jason 80%")
        self.assertEqual(live_view.region_caption({"region": "left iris", "decision": "no_reading", "best": None}),
                         "left iris: no reading")

    def test_decision_lines(self):
        ana = {"label": "Ana", "percent": 91}
        ben = {"label": "Ben", "percent": 90}
        self.assertEqual(live_view.decision_line({"decision": "match", "best": ana, "results": [ana]}),
                         "Identified: Ana (91% match)")
        self.assertIn("Ana and Ben", live_view.decision_line({"decision": "ambiguous", "best": ana,
                                                               "results": [ana, ben]}))
        self.assertIn("closest: Ana, 91%", live_view.decision_line({"decision": "no_match", "best": ana,
                                                                    "results": [ana]}))
        self.assertIn("No identity", live_view.decision_line({"decision": "no_faces_enrolled", "best": None,
                                                              "results": []}))



@unittest.skipIf(live_view is None, "requires tkinter")
class RightHandTablesTests(unittest.TestCase):
    TRACKED = [(1, (100, 100, 200, 220)), (2, (400, 100, 500, 220))]
    KNOWN = {"slot": 1, "decision": "match", "regions": [],
             "best": {"identity_id": "id-a", "label": "Jason", "percent": 87, "score": 0.9, "threshold": 0.8}}

    def test_every_face_followed_gets_a_row_even_with_the_keyring_locked(self):
        rows = live_view.people_rows(self.TRACKED, {}, "Unlock the biometrics keyring on the Biometrics tab")
        self.assertEqual([r[:4] for r in rows], [("person 1", "-", "-", "keyring locked"),
                                                 ("person 2", "-", "-", "keyring locked")])
        self.assertNotEqual(rows[0][4], rows[1][4])                    # each person their own colour

    def test_an_identified_face_shows_its_profile_and_likelihood(self):
        rows = live_view.people_rows(self.TRACKED, {1: self.KNOWN}, False)
        self.assertEqual(rows[0][:4], ("person 1", "Jason", "87%", "match"))
        self.assertEqual(rows[1][3], "identifying...")

    def test_picking_up_lists_the_face_and_each_part(self):
        rows = live_view.parts_rows(self.TRACKED[:1], {1: self.KNOWN}, 640, 480, False)
        self.assertEqual(rows[0], ("person 1", "face", "face", "Jason 87%"))
        self.assertEqual(rows[1:], [])                                  # no part read: none listed
        seen = dict(self.KNOWN, regions=[
            {"region": "brows & eyelids", "modality": "periocular", "decision": "match", "best": {"label": "Jason", "percent": 80}},
            {"region": "left ear", "modality": "ear", "decision": "no_reading", "best": None},
            {"region": "left iris", "modality": "iris", "decision": "not_enrolled", "best": None}])
        rows = live_view.parts_rows(self.TRACKED[:1], {1: seen}, 640, 480, False)
        self.assertEqual([r[1:] for r in rows[1:]], [("brows & eyelids", "periocular", "Jason 80%"),
                                                    ("left iris", "iris", "none enrolled")])
        self.assertEqual(live_view.part_caption(seen["regions"][0]), "brows & eyelids: Jason 80%")

    def test_waiting_captions(self):
        self.assertEqual(live_view.waiting_caption(3, False), "person 3 -- identifying...")
        self.assertEqual(live_view.waiting_caption(3, "keyring is locked"), "person 3 -- face found, keyring locked")
        self.assertEqual(live_view.waiting_caption(3, "disk error"), "person 3 -- face found, cannot identify")


@unittest.skipIf(live_view is None, "requires tkinter")
class SavingNeedsAVaultTests(unittest.TestCase):
    def window(self, unlocked):
        view = live_view.LiveViewWindow.__new__(live_view.LiveViewWindow)
        view.vault_unlocked = lambda: unlocked
        return view

    def test_saving_only_with_a_vault_open(self):
        self.assertTrue(self.window(True).save_allowed())
        self.assertFalse(self.window(False).save_allowed())           # vault locked: shown, not saved

    def test_identify_without_a_vault_saves_nothing(self):
        from unittest import mock
        view = self.window(False)
        view.identity_source = lambda: ([], b"k" * 32, None)
        view.main_store, view._owners = None, {}
        shown = []
        view.after = lambda delay, call: call()
        view._show_result = shown.append
        person = {"slot": 0, "box": (0, 0, 4, 4), "decision": "no_match", "best": None, "results": []}
        with mock.patch.object(live_view.live_identify, "identify_people",
                               return_value={"people": [person], "empty": []}) as identify, \
                mock.patch.object(live_view.LiveViewWindow, "_enrol") as enrol:
            view._identify({"width": 4, "height": 4}, [], ["face"], can_save=False)
        enrol.assert_not_called()
        self.assertEqual(shown[0]["made"], [])
        self.assertEqual(identify.call_args.kwargs["parts"], ["face"])  # still identified and shown

    def test_a_close_profile_takes_the_face_instead_of_a_new_profile(self):
        from unittest import mock
        view = self.window(True)
        view._owners = {}
        best = {"identity_id": "auto-0001", "score": 0.80, "threshold": 0.90}
        person = {"slot": 3, "box": (0, 0, 4, 4), "decision": "no_match", "best": best, "results": []}
        with mock.patch.object(live_view.LiveViewWindow, "_grow", return_value=["grown"]) as grow:
            lines = view._enrol({}, person, [{"identity_id": "auto-0001"}], b"k", None, ["face"])
        self.assertEqual((lines, view._owners), (["grown"], {3: "auto-0001"}))
        self.assertFalse(grow.call_args.args[-1])                       # not a match: continuity margin

    def test_a_tied_automatic_profile_is_merged_when_the_face_matches_another(self):
        from unittest import mock
        view = self.window(True)
        view._owners = {1: "auto-0004"}
        person = {"slot": 1, "box": (0, 0, 4, 4), "decision": "match", "results": [],
                  "best": {"identity_id": "jason", "score": 0.95, "threshold": 0.9}}
        records = [{"identity_id": "auto-0004"}, {"identity_id": "jason"}]
        with mock.patch.object(live_view.LiveViewWindow, "_grow", return_value=[]), \
                mock.patch.object(live_view.LiveViewWindow, "_merge", return_value=["merged"]) as merge:
            lines = view._enrol({}, person, records, b"k", None, ["face"])
        merge.assert_called_once_with("auto-0004", "jason", records, b"k", None)
        self.assertEqual((lines, view._owners[1]), (["merged"], "jason"))


@unittest.skipIf(live_view is None, "requires tkinter")
class FaceBoxLimitTests(unittest.TestCase):
    def test_a_tall_skin_box_is_cut_to_a_face_shape(self):
        self.assertEqual(live_view.face_box_limit((100, 50, 300, 600)), (100, 50, 300, 50 + 260))
        self.assertEqual(live_view.face_box_limit((0, 0, 100, 90)), (0, 0, 100, 90))


if __name__ == "__main__":
    unittest.main()


@unittest.skipIf(live_view is None, "requires tkinter")
class BoxStyleTests(unittest.TestCase):
    def person(self, decision, who="auto-0001", percent=92, **extra):
        best = {"identity_id": who, "label": "Profile 1", "percent": percent}
        return dict({"decision": decision, "best": best, "results": [best]}, **extra)

    def test_each_profile_keeps_its_colour(self):
        colour, caption = live_view.box_style(self.person("match"))
        self.assertEqual(colour, live_view.colour_for("auto-0001"))
        self.assertIn(colour, live_view.PALETTE)
        self.assertEqual(caption, "Profile 1 92%")
        colours = {live_view.colour_for(f"auto-{n:04d}") for n in range(1, 40)}
        self.assertGreater(len(colours), 5)
        self.assertFalse(colours & {live_view.UNKNOWN, live_view.UNSURE, live_view.EMPTY})

    def test_unknown_unsure_and_repeated(self):
        self.assertEqual(live_view.box_style(self.person("no_match", percent=40)), (live_view.UNKNOWN, "unknown - closest Profile 1 40%"))
        self.assertEqual(live_view.box_style({"decision": "no_faces_enrolled", "best": None, "results": []}),
                         (live_view.UNKNOWN, "unknown"))
        self.assertEqual(live_view.box_style(self.person("ambiguous"))[0], live_view.UNSURE)
        self.assertEqual(live_view.box_style(self.person("duplicate")), (live_view.UNSURE, "same as Profile 1"))
        flagged = self.person("no_match")
        flagged["results"][0]["presentation_attack"] = {"is_attack": True}
        self.assertEqual(live_view.box_style(flagged), (live_view.UNKNOWN, "photo/screen?"))
        self.assertIn("another box", live_view.decision_line(self.person("duplicate")))
