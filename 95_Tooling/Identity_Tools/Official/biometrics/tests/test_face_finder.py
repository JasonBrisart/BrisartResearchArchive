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
skin-coloured wall with face proportions is not a face; a face on cream
quilted pillows is boxed alone; person numbers stay small and a face
that returns gets its number back; skin with no pair of eyes is not a
face; eyes are found where drawn and face parts are placed on them; gray
frames.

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


def picture(faces=(), strips=(), walls=(), pillows=(), width=640, height=360):
    row = b"".join(bytes(int(c * (0.35 + 0.65 * x / width)) for c in BACK) + b"\0" for x in range(width))
    raw = bytearray(row * height)                       # a dark-to-light background, so frames are not flat
    for x0, y0, x1, y1 in pillows:                     # cream bedding with a quilted pattern
        for y in range(y0, y1):
            for x in range(x0, x1):
                shade = 1.0 - 0.15 * (((x // 12) + (y // 12)) % 2)
                raw[(y * width + x) * 4:(y * width + x) * 4 + 3] = bytes(int(c * shade) for c in (196, 230, 244))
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
    def test_a_shadow_at_the_edge_of_the_face_is_not_taken_for_an_eye(self):
        # 1.44.0 took the darkest spot in each half of the face; a shadow or hair
        # down one side won, making the box too big and too low
        cx, cy, rx, ry = 320, 180, 60, 78
        frame = picture([(cx, cy, rx, ry)])
        raw = bytearray(frame["samples"])
        for y in range(cy - 50, cy + 10):                             # a dark band along the left cheek
            for x in range(cx - rx + 4, cx - rx + 14):
                raw[(y * 640 + x) * 4:(y * 640 + x) * 4 + 3] = bytes((30, 30, 40))
        frame["samples"] = bytes(raw)
        (lx, ly), (rx2, _) = ff.find_eyes(frame, (cx - rx - 30, cy - ry - 30, cx + rx + 30, cy + ry + 30))
        self.assertLess(abs(lx - (cx - rx / 2.5)), 8)
        self.assertLess(abs(rx2 - (cx + rx / 2.5)), 8)

    def test_steady_eyes_keep_a_still_face_box_still(self):
        import random
        rng = random.Random(7)
        steady, raw_sizes, steady_sizes = ff.SteadyEyes(), [], []
        for _ in range(40):                                          # noisy readings of a still face
            j = lambda: rng.randint(-6, 6)
            reading = ((280 + j(), 160 + j()), (360 + j(), 160 + j()))
            raw_sizes.append(ff.face_from_eyes(reading, 640, 480)[2] - ff.face_from_eyes(reading, 640, 480)[0])
            box = ff.face_from_eyes(steady.update(reading), 640, 480)
            steady_sizes.append(box[2] - box[0])
        spread = lambda v: max(v[10:]) - min(v[10:])
        self.assertLess(spread(steady_sizes), spread(raw_sizes) / 2)  # at least twice as steady

    def test_steady_eyes_ignore_one_wild_reading_but_follow_a_real_move(self):
        steady = ff.SteadyEyes()
        still = ((280, 160), (360, 160))
        steady.update(still)
        self.assertEqual(steady.update(((50, 300), (90, 300))), still)       # a shadow taken for eyes
        moved = ((400, 200), (480, 200))
        for _ in range(ff.STEADY_TRUST - 1):
            self.assertEqual(steady.update(moved), still)
        self.assertEqual(steady.update(moved), moved)                       # it kept saying so: follow

    def test_nose_and_mouth_sit_below_the_eyes(self):
        from biometrics.engine import live_identify
        marks = dict(live_identify.landmark_boxes(((280, 160), (360, 160)), 640, 480))
        self.assertTrue(marks["nose"][0] < 320 < marks["nose"][2] and 160 < marks["nose"][1])
        self.assertLess(marks["nose"][3], marks["mouth"][3])

    def test_eyes_are_found_where_they_are_drawn_and_the_box_is_built_on_them(self):
        cx, cy, rx, ry = 320, 180, 55, 72
        frame = picture([(cx, cy, rx, ry)])
        box = ff.find_faces(frame)[0]
        (lx, ly), (rx2, ry2) = ff.find_eyes(frame, box)
        eye_y = cy - ry // 4
        self.assertLess(abs(lx - (cx - rx / 2.5)), 8)
        self.assertLess(abs(rx2 - (cx + rx / 2.5)), 8)
        self.assertLess(abs(ly - eye_y), 8)
        self.assertLess(abs(ry2 - eye_y), 8)
        l, t, r, b = box                                             # centred on the eyes, eyes in the upper half
        self.assertLess(abs((l + r) / 2 - cx), 8)
        self.assertTrue(t < eye_y < (t + b) / 2)

    def test_skin_without_eyes_is_not_a_face(self):
        # a fist or a forearm: skin-coloured and textured, but no pair of eyes
        self.assertEqual(ff.find_faces(picture(strips=[(500, 150, 600, 260)])), [])

    def test_face_parts_sit_on_the_eyes(self):
        from biometrics.engine import live_identify
        eyes = ((280, 160), (360, 160))
        parts = {name: box for name, _, box in live_identify.region_boxes((240, 100, 400, 300), 640, 360, eyes)}
        for name, (x, y) in (("left iris", eyes[0]), ("right iris", eyes[1])):
            l, t, r, b = parts[name]
            self.assertTrue(l < x < r and t < y < b, name)
        self.assertLess(parts["left ear"][2], parts["eyes"][0])          # ears beside the face, not on it
        self.assertGreater(parts["right ear"][0], parts["eyes"][2])

    def test_a_face_on_cream_pillows_is_one_box_on_the_face(self):
        # 1.40.0 joined pale skin and cream pillows into one area and boxed both
        boxes = ff.find_faces(picture([(330, 170, 55, 72)], pillows=[(0, 60, 640, 300)]))
        self.assertEqual(len(boxes), 1)
        l, t, r, b = boxes[0]
        self.assertTrue(260 <= l and r <= 400, boxes[0])              # the face, not the pillows

    def test_person_numbers_stay_small_and_come_back(self):
        tracker = ff.Tracker()
        face = (100, 100, 180, 200)
        first = tracker.update([face])[0][0]
        for _ in range(ff.KEEP_FRAMES + 1):
            tracker.update([])                                       # walks out of view
        self.assertEqual(tracker.update([face])[0][0], first)         # back where they were: same number
        for i in range(60):                                          # many short visits elsewhere
            tracker.update([(300 + i % 5, 100, 380, 200)])
            for _ in range(ff.KEEP_FRAMES + 1):
                tracker.update([])
        self.assertLessEqual(max(n for n, _ in tracker.update([(500, 50, 580, 150)])), 4 * ff.MAX_FACES)

    def test_one_person_with_neck_shoulders_and_hair_is_one_tight_box(self):
        # a face, a neck and bare shoulders joined into one skin area, and a
        # loose skin patch (an ear through the hair) beside the face
        frame = picture([(320, 150, 50, 65)], strips=[(300, 200, 340, 260), (200, 255, 440, 360),
                                                      (255, 70, 265, 95)])
        boxes = ff.find_faces(frame)
        self.assertEqual(len(boxes), 1)
        l, t, r, b = boxes[0]
        self.assertLess(r - l, 140)                                  # head width, not the shoulders' 240
        self.assertLess(b, 255)                                      # stops above the shoulders
        self.assertTrue(l <= 320 <= r and t <= 150 <= b)

    def test_pieces_inside_or_beside_a_face_merge_into_it(self):
        face = (100, 100, 200, 230)
        self.assertEqual(ff.one_box_per_face([face, (110, 110, 150, 140), (205, 150, 225, 180)]), [face])
        other = (300, 100, 390, 220)                                 # a second person stays
        self.assertEqual(len(ff.one_box_per_face([face, other])), 2)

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

    def test_a_missed_search_does_not_make_a_box_blink(self):
        tracker = ff.Tracker()
        seen = dict(tracker.update(ff.find_faces(picture([(320, 180, 40, 52)]))))
        for _ in range(ff.KEEP_FRAMES):
            self.assertEqual(dict(tracker.update([])), seen)           # held where it was last seen
        self.assertEqual(tracker.update([]), [])                       # then it is gone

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
