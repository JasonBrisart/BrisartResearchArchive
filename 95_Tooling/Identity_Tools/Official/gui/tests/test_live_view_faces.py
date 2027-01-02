"""
File: gui/tests/test_live_view_faces.py

Purpose
-------
Checks how Live View finds the faces on its worker thread, on a window that was never opened: the search is made by one FaceDetector that
stays for as long as the picture keeps its size (so a full search is made now and then and the known faces are only followed in between), a
picture of another size starts a new one, the answer carries the eyes and box of each face and what was read on it, a frame with no colour
gives no faces at all (so the window falls back to the fixed box), a search that fails is no faces and never stops the worker, and the worker is
free for the next frame afterwards.

Contains 8 test case(s) across 1 TestCase class.

Communication / relationships
-----------------------------
Depends on: gui.widgets.live_view; gui.tests.test_live_view_hands (the bare window); biometrics.engine.face_detector, face_finder;
biometrics.tests.test_appearance (the drawn head).
Standard library: unittest, unittest.mock.

Settings / parameters
---------------------
- The picture is a drawn head, 640 x 480 unless a test says otherwise.

Edge cases
----------
- A frame that raises in the detector gives ([], []) rather than an exception: a bad frame is no faces.

Known limitations
-----------------
- Skips where tkinter cannot be imported. Nothing is drawn, no camera is read and no thread is started (KI-066).

Examples
--------
python -m unittest gui.tests.test_live_view_faces
"""
import unittest
from unittest import mock

try:
    from gui.tests.test_live_view_hands import _window
    from gui.widgets import live_view
except ImportError:                                         # no tkinter in this Python
    live_view = None

from biometrics.engine import face_detector
from biometrics.tests import test_appearance as ta


def head(d=80, cx=320, cy=230, width=640, height=480):
    return ta.head(d=d, cx=cx, cy=cy, width=width, height=height)


@unittest.skipIf(live_view is None, "requires tkinter")
class SearchTests(unittest.TestCase):
    def setUp(self):
        self.window = _window()
        self.window._face_detector, self.window._detector_size = face_detector.FaceDetector(), None
        self.window._faces_busy = True

    def test_the_answer_has_the_eyes_and_box_of_each_face_and_what_was_read_on_it(self):
        frame, eyes = head()
        self.window._search_faces(frame)
        people, marks, size = self.window._faces_found
        self.assertEqual(size, (640, 480))
        self.assertEqual(len(people), 1)
        self.assertLessEqual(max(abs(people[0]["eyes"][k][c] - eyes[k][c]) for k in (0, 1) for c in (0, 1)), 2)
        self.assertTrue({"eyes", "box", "d", "roll", "score", "cues"} <= set(people[0]))
        self.assertEqual(len(marks), 1)
        self.assertIn("pupils", marks[0])

    def test_the_worker_is_free_for_the_next_frame_afterwards(self):
        frame, _ = head()
        self.window._search_faces(frame)
        self.assertFalse(self.window._faces_busy)

    def test_the_same_detector_serves_every_frame_of_one_size_so_only_now_and_then_is_a_full_search(self):
        frame, _ = head()
        self.window._search_faces(frame)
        kept = self.window._face_detector
        with mock.patch.object(face_detector, "detect", wraps=face_detector.detect) as search, \
                mock.patch.object(face_detector, "track", wraps=face_detector.track) as follow:
            for _ in range(3):
                self.window._search_faces(frame)
        self.assertIs(self.window._face_detector, kept)
        self.assertEqual(search.call_count, 0)                   # the full search is a second away: these three only followed the face
        self.assertEqual(follow.call_count, 3)
        self.assertEqual(len(self.window._faces_found[0]), 1)

    def test_a_picture_of_another_size_starts_a_new_detector(self):
        self.window._search_faces(head()[0])
        first = self.window._face_detector
        self.window._search_faces(head(d=70, cx=280, cy=200, width=560, height=420)[0])
        self.assertIsNot(self.window._face_detector, first)
        self.assertEqual(self.window._detector_size, (560, 420))
        self.assertEqual(self.window._faces_found[2], (560, 420))

    def test_a_frame_with_no_colour_gives_no_people_at_all_so_the_fixed_box_is_used(self):
        frame = {"pixel_format": "gray8", "width": 64, "height": 48, "samples": bytes(64 * 48)}
        self.window._search_faces(frame)
        people, marks, size = self.window._faces_found
        self.assertIsNone(people)
        self.assertIsNone(marks)
        self.assertEqual(size, (64, 48))

    def test_a_search_that_fails_is_no_faces_and_does_not_stop_the_worker(self):
        frame, _ = head()
        with mock.patch.object(face_detector.FaceDetector, "update", side_effect=RuntimeError("bad frame")):
            self.window._search_faces(frame)
        self.assertEqual(self.window._faces_found[:2], ([], []))
        self.assertFalse(self.window._faces_busy)

    def test_an_empty_picture_has_no_faces_and_a_face_that_comes_back_is_found_again(self):
        frame, _ = head()
        empty = {"pixel_format": "bgra32", "width": 640, "height": 480,
                 "samples": bytes(bytes((ta.WALL[2], ta.WALL[1], ta.WALL[0], 255)) * (640 * 480))}
        self.window._search_faces(frame)
        self.window._search_faces(empty)
        self.assertEqual(self.window._faces_found[0], [])
        self.window._search_faces(frame)
        self.assertEqual(len(self.window._faces_found[0]), 1)

    def test_the_window_makes_its_detector_when_it_opens(self):
        import inspect
        source = inspect.getsource(live_view.LiveViewWindow.__init__)
        self.assertIn("face_detector.FaceDetector()", source)


if __name__ == "__main__":
    unittest.main()
