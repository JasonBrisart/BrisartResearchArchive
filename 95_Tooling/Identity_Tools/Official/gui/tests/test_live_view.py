"""
File: gui/tests/test_live_view.py

Purpose
-------
Checks the Live View window's display helpers: the preview image is a valid
binary PGM no wider than the preview, and every identification decision
reads as the right sentence.

Communication / relationships
-----------------------------
Depends on: gui.widgets.live_view. Standard library: unittest.

Settings / parameters
---------------------
None.

Edge cases
----------
Frames narrower than the preview, odd sizes, decisions with one result.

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


if __name__ == "__main__":
    unittest.main()
