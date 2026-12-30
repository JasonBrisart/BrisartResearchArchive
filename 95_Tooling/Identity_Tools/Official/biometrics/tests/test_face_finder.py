"""
File: biometrics/tests/test_face_finder.py

Purpose
-------
Checks the face finder and tracker used by Live View: skin-coloured head
shapes are found wherever they are and however many there are, a box keeps
its person number as the face moves, and non-colour frames give None.

Communication / relationships
-----------------------------
Depends on: biometrics.engine.face_finder. Standard library: unittest.

Settings / parameters
---------------------
Pictures are drawn 640x360 BGRA: a blue-gray background darkening to the left with shaded skin-coloured
ellipses with dark eyes and mouth for faces, and flat skin-coloured walls.

Edge cases
----------
No faces; a long thin skin-coloured strip (an arm) is not a face; a flat
skin-coloured wall with face proportions is not a face; gray frames.

Known limitations
-----------------
- Drawn ellipses, not photographs of people.

Examples
--------
python -m unittest biometrics.tests.test_face_finder
"""
import unittest

from biometrics.engine import face_finder as ff

SKIN = (120, 150, 210)      # B, G, R
BACK = (140, 110, 90)


def picture(faces=(), strips=(), walls=(), width=640, height=360):
    row = b"".join(bytes(int(c * (0.35 + 0.65 * x / width)) for c in BACK) + b"\0" for x in range(width))
    raw = bytearray(row * height)                       # a dark-to-light background, so frames are not flat
    for cx, cy, rx, ry in faces:
        for y in range(max(0, cy - ry), min(height, cy + ry)):
            for x in range(max(0, cx - rx), min(width, cx + rx)):
                d = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                if d <= 1:
                    shade = 1.0 - 0.25 * d                  # rounded, lit from the front
                    colour = bytes(int(c * shade) for c in SKIN)
                    for fx, fy, frx, fry in ((cx - rx // 2.5, cy - ry // 4, rx // 5, ry // 10),
                                             (cx + rx // 2.5, cy - ry // 4, rx // 5, ry // 10),
                                             (cx, cy + ry // 2, rx // 3, ry // 12)):   # eyes and mouth
                        if ((x - fx) / max(1, frx)) ** 2 + ((y - fy) / max(1, fry)) ** 2 <= 1:
                            colour = bytes((40, 40, 50))
                    raw[(y * width + x) * 4:(y * width + x) * 4 + 3] = colour
    for x0, y0, x1, y1 in tuple(strips) + tuple(walls):
        for y in range(y0, y1):
            for x in range(x0, x1):
                raw[(y * width + x) * 4:(y * width + x) * 4 + 3] = bytes(SKIN)
    return {"pixel_format": "bgra32", "width": width, "height": height, "samples": bytes(raw)}


class FaceFinderTests(unittest.TestCase):
    def test_a_flat_skin_coloured_wall_is_not_a_face(self):
        boxes = ff.find_faces(picture([(330, 200, 40, 52)], walls=[(20, 20, 140, 170)]))
        self.assertEqual(len(boxes), 1)                              # the face, not the beige wall
        l, t, r, b = boxes[0]
        self.assertTrue(l <= 330 <= r and t <= 200 <= b)

    def test_every_face_is_found_anywhere(self):
        faces = [(80, 100, 35, 45), (330, 220, 40, 52), (560, 120, 30, 40), (200, 300, 25, 33)]
        boxes = ff.find_faces(picture(faces))
        self.assertEqual(len(boxes), 4)
        for cx, cy, _, _ in faces:
            self.assertTrue(any(l <= cx <= r and t <= cy <= b for l, t, r, b in boxes), (cx, cy))
        for left, top, right, bottom in boxes:
            self.assertTrue(0 <= left < right <= 640 and 0 <= top < bottom <= 360)

    def test_no_faces_and_not_faces(self):
        self.assertEqual(ff.find_faces(picture()), [])
        self.assertEqual(ff.find_faces(picture(strips=[(0, 170, 640, 182)])), [])     # an arm across
        self.assertIsNone(ff.find_faces({"pixel_format": "gray8", "width": 4, "height": 4, "samples": bytes(16)}))

    def test_checked_camera_frames_keep_their_colour(self):
        # 1.36.0 read the gray "samples" of a checked frame and found nothing
        from hardware.connectors import contracts
        frame = dict(picture([(320, 180, 40, 52)]), spectrum="visible", timestamp_us=1)
        checked = contracts.check_frame(frame)
        self.assertEqual(checked["bit_depth"], 8)
        self.assertEqual(len(ff.find_faces(checked)), 1)

    def test_yuy2_cameras(self):
        from hardware.connectors import contracts
        bgra = picture([(320, 180, 40, 52)])["samples"]
        out = bytearray()
        for i in range(0, len(bgra), 8):                 # two pixels -> Y0 U Y1 V
            ys, us, vs = [], [], []
            for b, g, r in (bgra[i:i + 3], bgra[i + 4:i + 7]):
                ys.append(16 + (66 * r + 129 * g + 25 * b + 128) // 256)
                us.append(128 + (-38 * r - 74 * g + 112 * b + 128) // 256)
                vs.append(128 + (112 * r - 94 * g - 18 * b + 128) // 256)
            out += bytes((ys[0], (us[0] + us[1]) // 2, ys[1], (vs[0] + vs[1]) // 2))
        frame = {"pixel_format": "yuy2", "width": 640, "height": 360, "samples": bytes(out),
                 "spectrum": "visible", "timestamp_us": 1}
        boxes = ff.find_faces(contracts.check_frame(frame))
        self.assertEqual(len(boxes), 1)
        left, top, right, bottom = boxes[0]
        self.assertTrue(left <= 320 <= right and top <= 180 <= bottom)

    def test_boxes_follow_their_person(self):
        tracker = ff.Tracker()
        first = dict(tracker.update(ff.find_faces(picture([(100, 180, 40, 52), (500, 180, 40, 52)]))))
        moved = dict(tracker.update(ff.find_faces(picture([(130, 185, 40, 52), (480, 170, 40, 52)]))))
        self.assertEqual(set(first), set(moved))                       # same two numbers
        for number in first:
            self.assertLess(abs(first[number][0] - moved[number][0]), 60)
        newcomer = dict(tracker.update(ff.find_faces(picture([(130, 185, 40, 52), (480, 170, 40, 52),
                                                              (320, 100, 30, 40)]))))
        self.assertEqual(len(set(newcomer) - set(first)), 1)            # a new face, a new number


if __name__ == "__main__":
    unittest.main()
