"""
File: biometrics/tests/test_face_landmarks.py

Purpose
-------
Checks that face_landmarks finds the nostrils, the line between the lips
and the pupils where they are drawn in a synthetic gray face, and follows
them when they move: a nose shifted sideways, a smile, an open mouth.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.face_landmarks. Run by tests/run_tests.py.

Settings / parameters
---------------------
- W, H = 640, 480; eyes at (280, 220) and (380, 220), so d = 100.

Edge cases
----------
- A face with no dark features below the eyes gives no nose and no mouth.

Known limitations
-----------------
- Synthetic faces only: a real camera's beard, shadow and light are not
  covered here.

Examples
--------
::

    python -m pytest biometrics/tests/test_face_landmarks.py
"""

import unittest

from biometrics.engine import face_landmarks as fl

W, H = 640, 480
EYES = ((280, 220), (380, 220))


def face(smile=0.0, nose_dx=0, open_gap=0, features=True, brow_y=180):
    g = bytearray([150]) * (W * H)

    def dot(x, y, r, v):
        for yy in range(y - r, y + r + 1):
            for xx in range(x - r, x + r + 1):
                if (xx - x) ** 2 + (yy - y) ** 2 <= r * r:
                    g[yy * W + xx] = v
    for e in (280, 380):
        dot(e + 3, 223, 8, 70)                        # iris
        dot(e + 3, 223, 3, 30)                        # pupil, darker in its middle
    if features:
        for e in (280, 380):                          # brows and upper lids
            for x in range(e - 22, e + 28):
                for k in range(3):
                    g[(brow_y + k) * W + x] = 55
                g[(214 - (abs(x - e - 3) // 8)) * W + x] = 45
        for nx in (315, 345):
            dot(nx + nose_dx, 295, 5, 50)
        for x in range(290, 371):
            y = int(330 - smile * ((x - 330) / 40) ** 2 * 12)
            for k in range(-1, 2 + open_gap):
                g[(y + k) * W + x] = 60
    return bytes(g)


class FaceLandmarkTests(unittest.TestCase):
    def test_nostrils_are_found_and_follow_the_nose(self):
        here = fl.find_nose(face(), W, H, EYES)
        moved = fl.find_nose(face(nose_dx=20), W, H, EYES)
        self.assertLess(abs(here["left"][0] - 315), 4)
        self.assertLess(abs(here["right"][0] - 345), 4)
        self.assertLess(abs(moved["left"][0] - here["left"][0] - 20), 4)

    def test_the_lip_line_is_followed_and_a_smile_lifts_the_corners(self):
        flat = fl.find_mouth(face(), W, H, EYES)
        smile = fl.find_mouth(face(smile=1.0), W, H, EYES)
        self.assertLess(abs(flat["left"][0] - 290), 4)
        self.assertLess(abs(flat["right"][0] - 370), 4)
        self.assertLess(abs(flat["middle"][1] - 330), 3)
        self.assertLess(smile["left"][1], flat["left"][1] - 8)
        self.assertLess(abs(smile["middle"][1] - flat["middle"][1]), 3)

    def test_an_open_mouth_is_measured(self):
        self.assertGreater(fl.find_mouth(face(open_gap=8), W, H, EYES)["open"],
                           fl.find_mouth(face(), W, H, EYES)["open"] + 5)

    def test_the_pupil_is_the_dark_centre(self):
        x, y = fl.find_pupil(face(), W, H, (280, 220), 100)
        self.assertLess(abs(x - 283) + abs(y - 223), 6)

    def test_nothing_is_guessed_on_a_plain_face(self):
        self.assertIsNone(fl.find_nose(face(features=False), W, H, EYES))
        self.assertIsNone(fl.find_mouth(face(features=False), W, H, EYES))

    def test_smooth_moves_half_way_and_restarts_on_a_new_shape(self):
        self.assertEqual(fl.smooth({"a": (0, 0)}, {"a": (10, 4)}), {"a": (5.0, 2.0)})
        self.assertEqual(fl.smooth([(0, 0)], [(1, 1), (2, 2)]), [(1, 1), (2, 2)])
        self.assertEqual(fl.smooth(None, {"a": (1, 1)}), {"a": (1, 1)})


class BrowAndLidTests(unittest.TestCase):
    def test_brows_are_found_and_follow_when_raised(self):
        low = fl.find_brow(face(), W, H, (283, 223), 100)
        high = fl.find_brow(face(brow_y=170), W, H, (283, 223), 100)
        self.assertLess(abs(low[len(low) // 2][1] - 181), 4)
        self.assertLess(high[len(high) // 2][1], low[len(low) // 2][1] - 7)

    def test_the_upper_lid_is_found_above_the_pupil(self):
        lid = fl.find_lid(face(), W, H, (283, 223), 100)
        self.assertIsNotNone(lid)
        self.assertTrue(all(205 <= y <= 221 for _, y in lid))

    def test_no_brow_on_a_plain_face(self):
        self.assertIsNone(fl.find_brow(face(features=False), W, H, (283, 223), 100))


if __name__ == "__main__":
    unittest.main()
