"""
File: gui/tests/test_overlay.py

Purpose
-------
Tests for gui/widgets/overlay.py, which needs no window: colours are lightened and
text is put on whichever of white and near-black reads better; text is measured and cut
with an ellipsis, never wrapped; every stroke is a dark halo under a colour; the corner
brackets are four L-shaped corners whose arms never pass the middle of a small box;
chips carry their caption and a confidence bar no longer than the chip; a column of
readings has a state dot and a line per row, and is outlined and striped in its owner's colour when it has one; rectangles are placed inside the picture
and clear of each other; and a whole scene obeys the layout rules the overlay was
redesigned for -- no text on a face, no two chips or columns overlapping each other or
a face, everything inside the picture, a face being checked or a hand being held drawn
grey and bare, colour meaning a state, and a crowd of faces still laid out.

Contains 41 test case(s) across 8 TestCase classes.

Communication / relationships
-----------------------------
Depends on: gui.widgets.overlay (no Tk). Standard library: math, unittest.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- Scenes are drawn on a 640 x 480 picture unless a test says otherwise; text is measured by the
  module's own estimate, and by a narrower and a wider stand-in where a test checks that the layout
  does not depend on it.

Edge cases
----------
- A box whose top is against the picture's top edge gets its chip below it; a box filling the picture gets
  its chip inside it (there is nowhere else).

Known limitations
-----------------
- Geometry only: these tests say nothing about how the overlay looks on a real display or over a real picture
  (KI-067); the previews made while developing it were looked at, not asserted.

Examples
--------
::

    python -m unittest gui.tests.test_overlay -v
"""

import math
import unittest

from gui.widgets import overlay

W, H = 640, 480


def person(box=(200, 120, 330, 300), colour="#1565c0", caption="Ana Lopez 87%", state="match", percent=87,
           checking=False, rings=(), lines=(), readings=(), id=1):
    return {"id": id, "box": box, "colour": colour, "caption": caption, "percent": percent, "state": state,
            "checking": checking, "rings": list(rings), "lines": list(lines), "readings": list(readings)}


def hand(box=(250, 320, 390, 460), colour="#6a1b9a", caption="Ana's hand 72%", state="match", percent=72, held=False,
         readings=()):
    return {"id": 1, "box": box, "colour": colour, "caption": caption, "percent": percent, "state": state,
            "centre": (320, 400), "radius": 34, "tips": [(270, 330), (300, 322), (335, 322), (368, 332), (262, 390)],
            "readings": list(readings), "held": held}


def scene(people=(), hands=(), status=None, width=W, height=H):
    return {"width": width, "height": height, "people": list(people), "hands": list(hands), "status": status}


def rows(*items):
    return [{"name": n, "text": t, "state": s} for n, t, s in items]


def rounds(commands):
    """The rounded rectangles (chips, columns, the status chip) as (left, top, right, bottom)."""
    return [tuple(c["box"]) for c in commands if c["op"] == "round"]


def texts(commands):
    return [c["text"] for c in commands if c["op"] == "text"]


def overlap(a, b, margin=0.5):
    return not (a[2] <= b[0] + margin or b[2] <= a[0] + margin or a[3] <= b[1] + margin or b[3] <= a[1] + margin)


class ColourAndTextTests(unittest.TestCase):
    def test_a_colour_is_lightened_towards_white_and_white_stays_white(self):
        self.assertEqual(overlay.bright("#ffffff"), "#ffffff")
        self.assertEqual(overlay.bright("#000000", 0.5), "#808080")
        self.assertEqual(overlay.bright("#2e7d32", 0.0), "#2e7d32")
        dark, light = overlay.bright("#1565c0", 0.2), overlay.bright("#1565c0", 0.6)
        for a, b in zip((int(dark[i:i + 2], 16) for i in (1, 3, 5)), (int(light[i:i + 2], 16) for i in (1, 3, 5))):
            self.assertLessEqual(a, b)

    def test_text_goes_white_on_dark_colours_and_dark_on_light_ones(self):
        for dark in ("#2e7d32", "#1565c0", "#d32f2f", "#475569", "#6a1b9a"):
            self.assertEqual(overlay.text_on(dark), overlay.WHITE, dark)
        for light in ("#fbbf24", "#ffffff", "#34d399", "#f1f5f9"):
            self.assertEqual(overlay.text_on(light), overlay.HALO, light)

    def test_the_width_estimate_grows_with_the_text_the_size_and_bold(self):
        base = overlay.estimate_width("Ana Lopez", 9)
        self.assertGreater(overlay.estimate_width("Ana Lopez 87%", 9), base)
        self.assertGreater(overlay.estimate_width("Ana Lopez", 11), base)
        self.assertGreater(overlay.estimate_width("Ana Lopez", 9, True), base)
        self.assertEqual(overlay.estimate_width("", 9), 0)

    def test_text_is_cut_with_an_ellipsis_never_wrapped_and_short_text_is_left_alone(self):
        self.assertEqual(overlay.fit("Ana", 200), "Ana")
        cut = overlay.fit("unknown - closest Profile 3 41% and then some more words", 120)
        self.assertTrue(cut.endswith("..."))
        self.assertLessEqual(overlay.estimate_width(cut, 9, False), 120 + overlay.estimate_width("...", 9))
        self.assertNotIn("\n", cut)
        self.assertTrue(overlay.fit("x" * 200, 1).endswith("..."))                 # even a limit too small for anything


class StrokeAndBracketTests(unittest.TestCase):
    def test_a_stroke_is_a_wider_dark_halo_under_the_colour(self):
        halo, colour = overlay.stroke([0, 0, 10, 10, 20, 5], "#34d399", 2.0, True)
        self.assertEqual((halo["fill"], colour["fill"]), (overlay.HALO, "#34d399"))
        self.assertGreater(halo["width"], colour["width"])
        self.assertEqual(halo["points"], colour["points"])
        self.assertTrue(halo["smooth"] and colour["smooth"])

    def test_a_line_of_one_point_draws_nothing(self):
        self.assertEqual(overlay.stroke([3, 4], "#fff"), [])
        self.assertEqual(overlay.stroke([], "#fff"), [])

    def test_brackets_are_four_corners_each_an_l_with_its_halo(self):
        commands = overlay.brackets((100, 50, 300, 250), "#fff")
        self.assertEqual(len(commands), 8)
        corners = set()
        for halo, colour in zip(commands[0::2], commands[1::2]):
            self.assertEqual(halo["fill"], overlay.HALO)
            (ax, ay, cx, cy, bx, by) = colour["points"]
            corners.add((cx, cy))
            self.assertTrue((ax == cx) != (ay == cy) and (bx == cx) != (by == cy))     # one arm along each edge
        self.assertEqual(corners, {(100, 50), (300, 50), (300, 250), (100, 250)})

    def test_the_arms_are_a_share_of_the_box_and_never_pass_the_middle_of_a_small_one(self):
        for box, arm in (((0, 0, 200, 200), 34), ((0, 0, 60, 60), 13.2), ((0, 0, 14, 14), 7)):
            commands = overlay.brackets(box, "#fff")
            (ax, ay, cx, cy, bx, by) = commands[1]["points"]
            length = math.hypot(ax - cx, ay - cy)
            self.assertAlmostEqual(length, arm, delta=0.01, msg=str(box))
            self.assertLessEqual(length, min(box[2], box[3]) / 2.0 + 1e-9)


class ReadoutOwnerTests(unittest.TestCase):
    def test_a_readout_with_an_owner_is_outlined_and_striped_in_that_colour_and_without_one_it_is_as_before(self):
        plain, _ = overlay.readout(10, 10, rows(("face", "87%", "match")))
        owned, box = overlay.readout(10, 10, rows(("face", "87%", "match")), accent="#64b5f6")
        self.assertEqual([c for c in plain if c["op"] == "round"][0]["outline"], overlay.HALO)
        self.assertEqual([c for c in owned if c["op"] == "round"][0]["outline"], "#64b5f6")
        strips = [c for c in owned if c["op"] == "rect"]
        self.assertEqual(len(strips), 1)
        self.assertEqual(strips[0]["fill"], "#64b5f6")
        self.assertTrue(box[0] <= strips[0]["box"][0] and strips[0]["box"][2] <= box[2])      # the strip is inside the box
        self.assertFalse([c for c in plain if c["op"] == "rect"])

    def test_the_column_that_lands_in_the_gap_between_two_faces_carries_its_own_faces_colour(self):
        left = person(box=(60, 120, 190, 300), colour="#1565c0", caption="Ana 87%", id=1, readings=rows(("face", "87%", "match")))
        right = person(box=(400, 120, 520, 300), colour="#d32f2f", caption="unknown", state="unknown", id=2,
                       readings=rows(("face", "41%", "unknown"), ("irises", "no reading", "wait")))
        commands = overlay.build(scene([left, right], width=560))            # no room right of the second face: its column goes left
        columns = [c for c in commands if c["op"] == "round" and c["outline"] not in (overlay.HALO, None)]
        self.assertEqual({c["outline"] for c in columns}, {overlay.bright("#1565c0"), overlay.bright("#d32f2f")})
        second = next(c for c in columns if c["outline"] == overlay.bright("#d32f2f"))
        self.assertLess(second["box"][2], right["box"][0] + 1)               # it is left of its own face, in the gap
        self.assertGreater(second["box"][0], left["box"][2] - 1)             # and clear of the other face

    def test_a_live_hands_column_is_outlined_and_striped_in_the_hands_colour_and_a_held_hands_is_not_drawn(self):
        readings = rows(("hand shape", "60%", "match"), ("palm print", "no reading", "wait"))
        live = overlay.build(scene(hands=[hand(colour="#6a1b9a", readings=readings)]))
        columns = [c for c in live if c["op"] == "round" and c["outline"] not in (overlay.HALO, None)]
        self.assertEqual(len(columns), 1)
        self.assertEqual(columns[0]["outline"], overlay.bright("#6a1b9a"))
        strips = [c for c in live if c["op"] == "rect" and c.get("fill") == overlay.bright("#6a1b9a")]
        self.assertEqual(len(strips), 1)
        self.assertIn("hand shape 60%", texts(live))
        held = overlay.build(scene(hands=[hand(colour="#6a1b9a", held=True, readings=readings)]))
        self.assertFalse([c for c in held if c["op"] == "round" and c["outline"] == overlay.bright("#6a1b9a")])

    def test_a_face_being_checked_and_a_held_hand_have_no_column_and_so_no_owner_colour(self):
        commands = overlay.build(scene([person(checking=True, readings=rows(("face", "87%", "match")))],
                                       [hand(held=True, readings=rows(("hand shape", "60%", "match")))]))
        self.assertFalse([c for c in commands if c["op"] == "rect" and c.get("fill") not in (None, "")
                          and c["box"][3] - c["box"][1] <= 3])
        self.assertFalse([c for c in commands if c["op"] == "text" and c["text"] in ("face 87%", "hand shape 60%")])


class ChipAndReadoutTests(unittest.TestCase):
    def test_a_chip_carries_its_text_on_its_colour_and_grows_with_it(self):
        short, box_short = overlay.chip(10, 10, "Ana", "#1565c0")
        long_, box_long = overlay.chip(10, 10, "Ana Lopez 87%", "#1565c0")
        self.assertEqual(texts(short), ["Ana"])
        self.assertGreater(box_long[2], box_short[2])
        self.assertEqual(box_long[3] - box_long[1], overlay.CHIP_HEIGHT)
        text = next(c for c in long_ if c["op"] == "text")
        self.assertEqual((text["fill"], text["bold"], text["anchor"]), (overlay.WHITE, True, "w"))

    def test_the_bar_along_a_chip_is_a_share_of_its_width_and_never_wider_than_it(self):
        for percent, share in ((50, 0.5), (100, 1.0), (150, 1.0)):
            commands, box = overlay.chip(0, 0, "Ana Lopez 87%", "#1565c0", percent=percent)
            bar = commands[-1]
            self.assertEqual(bar["op"], "line")
            inner = box[2] - box[0] - 14
            self.assertAlmostEqual(bar["points"][2] - bar["points"][0], share * inner, delta=0.01)
            self.assertLessEqual(bar["points"][2], box[2])
        self.assertNotIn("line", [c["op"] for c in overlay.chip(0, 0, "Ana", "#1565c0", percent=None)[0]])
        self.assertNotIn("line", [c["op"] for c in overlay.chip(0, 0, "Ana", "#1565c0", percent=0)[0]])

    def test_a_chip_too_long_for_the_limit_is_cut_and_stays_inside_it(self):
        commands, box = overlay.chip(0, 0, "unknown - closest " + "x" * 200, "#d32f2f", limit=200)
        self.assertLessEqual(box[2] - box[0], 200 + 1)
        self.assertTrue(texts(commands)[0].endswith("..."))

    def test_a_column_has_a_state_dot_and_a_line_of_text_per_row(self):
        commands, box = overlay.readout(10, 20, rows(("irises", "71%", "match"), ("ears", "30%", "unknown"),
                                                     ("brows", "none enrolled", "wait")))
        dots = [c["fill"] for c in commands if c["op"] == "oval"]
        self.assertEqual(dots, [overlay.STATE_COLOURS["match"], overlay.STATE_COLOURS["unknown"], overlay.STATE_COLOURS["wait"]])
        self.assertEqual(texts(commands), ["irises 71%", "ears 30%", "brows none enrolled"])
        self.assertEqual(box[3] - box[1], 3 * overlay.ROW_HEIGHT + 4)

    def test_a_column_is_as_wide_as_its_longest_row_and_has_at_most_six_rows(self):
        narrow = overlay.readout(0, 0, rows(("a", "1%", "match")))[1]
        wide = overlay.readout(0, 0, rows(("a", "1%", "match"), ("a much longer name", "100% and more", "match")))[1]
        self.assertGreater(wide[2], narrow[2])
        many = overlay.readout(0, 0, rows(*[("row", str(i), "match") for i in range(20)]))
        self.assertEqual(len(texts(many[0])), overlay.MAX_READINGS)

    def test_an_empty_column_draws_nothing(self):
        self.assertEqual(overlay.readout(5, 5, []), ([], (5, 5, 5, 5)))


class PlacerTests(unittest.TestCase):
    def test_a_rectangle_fits_inside_the_picture_and_clear_of_what_is_taken(self):
        placer = overlay.Placer(200, 100)
        self.assertTrue(placer.fits((10, 10, 50, 30)))
        self.assertFalse(placer.fits((-5, 10, 30, 30)))
        self.assertFalse(placer.fits((150, 10, 210, 30)))
        self.assertFalse(placer.fits((10, 90, 50, 110)))
        placer.take((10, 10, 60, 40))
        self.assertFalse(placer.fits((30, 20, 70, 50)))
        self.assertFalse(placer.fits((61, 10, 100, 40)))                      # closer than the margin
        self.assertTrue(placer.fits((70, 10, 110, 40)))

    def test_the_first_candidate_that_fits_wins_and_none_when_none_do(self):
        placer = overlay.Placer(200, 100)
        placer.take((0, 0, 120, 100))
        self.assertEqual(placer.place(40, 20, [(10, 10), (130, 10), (140, 60)]), (130, 10))
        self.assertIsNone(placer.place(90, 20, [(10, 10), (130, 10)]))

    def test_with_overlap_allowed_the_least_bad_spot_is_moved_inside_the_picture(self):
        placer = overlay.Placer(200, 100)
        placer.take((0, 0, 200, 50))
        x, y = placer.place(60, 20, [(-30, 10), (150, 60), (180, 80)], allow_overlap=True)
        self.assertTrue(2 <= x <= 200 - 60 - 2 and 2 <= y <= 100 - 20 - 2)
        self.assertGreaterEqual(y, 50)                                          # below what was taken, where it costs nothing


class SceneLayoutTests(unittest.TestCase):
    def check_clear(self, commands, faces):
        """Words never sit on a face, and no two rounded rectangles overlap each other or a face box."""
        boxes = rounds(commands)
        for i, a in enumerate(boxes):
            for b in boxes[i + 1:]:
                self.assertFalse(overlap(a, b), (a, b))
            for face in faces:
                self.assertFalse(overlap(a, face), (a, face))
            self.assertTrue(-0.5 <= a[0] and -0.5 <= a[1] and a[2] <= W + 0.5 and a[3] <= H + 0.5, a)

    def test_a_face_with_readings_has_brackets_a_chip_a_column_and_nothing_on_the_face(self):
        face = (200, 120, 330, 300)
        commands = overlay.build(scene([person(box=face, readings=rows(("irises", "71%", "match"), ("ears", "30%", "unknown")))]))
        self.assertEqual(sum(1 for c in commands if c["op"] == "line" and c["width"] == overlay.BRACKET_WIDTH), 4)
        self.assertIn("Ana Lopez 87%", texts(commands))
        self.assertIn("irises 71%", texts(commands))
        self.check_clear(commands, [face])
        for c in commands:
            if c["op"] == "text":
                self.assertFalse(face[0] < c["xy"][0] < face[2] and face[1] < c["xy"][1] < face[3], c["text"])

    def test_the_layout_does_not_depend_on_how_wide_the_text_is_measured(self):
        face = (200, 120, 330, 300)
        for factor in (0.7, 1.0, 1.4):
            measure = lambda t, size=9, bold=False, f=factor: overlay.estimate_width(t, size, bold) * f
            commands = overlay.build(scene([person(box=face, readings=rows(("irises", "71%", "match")))]), measure)
            self.check_clear(commands, [face])

    def test_several_faces_and_a_hand_are_laid_out_without_overlap(self):
        faces = [(40, 100, 170, 280), (240, 90, 370, 270), (440, 110, 570, 290)]
        people = [person(box=b, id=i, caption=f"Person {i} 8{i}%",
                         readings=rows(("irises", "71%", "match"), ("ears", "none enrolled", "wait"))) for i, b in enumerate(faces)]
        commands = overlay.build(scene(people, [hand(box=(250, 330, 390, 470), readings=rows(("hand shape", "60%", "match")))]))
        self.check_clear(commands, faces + [(250, 330, 390, 470)])

    def test_a_face_against_the_top_edge_gets_its_chip_below_it(self):
        face = (200, 0, 330, 180)
        commands = overlay.build(scene([person(box=face)]))
        chip = rounds(commands)[0]
        self.assertGreaterEqual(chip[1], face[3])

    def test_a_face_filling_the_picture_still_gets_a_chip_inside_the_picture(self):
        commands = overlay.build(scene([person(box=(0, 0, W, H))]))
        chip = rounds(commands)[0]
        self.assertTrue(chip[0] >= 0 and chip[1] >= 0 and chip[2] <= W and chip[3] <= H)

    def test_the_readings_go_left_when_there_is_no_room_on_the_right(self):
        face = (470, 120, 620, 300)
        commands = overlay.build(scene([person(box=face, readings=rows(("irises", "71%", "match")))]))
        column = [b for b in rounds(commands) if b[3] - b[1] == overlay.ROW_HEIGHT + 4][0]
        self.assertLessEqual(column[2], face[0])

    def test_with_no_room_anywhere_the_readings_are_left_out_not_drawn_over_another_face(self):
        faces = [(0, 0, 320, 480), (320, 0, 640, 480)]
        commands = overlay.build(scene([person(box=faces[0], id=1), person(box=faces[1], id=2,
                                       readings=rows(("irises", "71%", "match")))]))
        columns = [b for b in rounds(commands) if b[3] - b[1] == overlay.ROW_HEIGHT + 4]
        for column in columns:
            self.assertFalse(overlap(column, faces[0]), column)

    def test_a_crowd_of_faces_is_laid_out_inside_the_picture(self):
        people = [person(box=(10 + 60 * i, 100, 60 + 60 * i, 200), id=i, caption=f"Person {i} 90%",
                         readings=rows(("irises", "70%", "match"))) for i in range(10)]
        commands = overlay.build(scene(people))
        for box in rounds(commands):
            self.assertTrue(box[0] >= 0 and box[1] >= 0 and box[2] <= W and box[3] <= H, box)
        self.assertEqual(sum(1 for c in commands if c["op"] == "text" and c["bold"]), 10)

    def test_building_is_deterministic(self):
        s = scene([person(readings=rows(("irises", "71%", "match")))], [hand()], {"text": "vault open", "state": "ok"})
        self.assertEqual(overlay.build(s), overlay.build(s))


class StateAndStyleTests(unittest.TestCase):
    def test_every_command_is_well_formed_with_finite_numbers(self):
        s = scene([person(rings=[{"cx": 250, "cy": 180, "r": 8, "state": "match"}],
                          lines=[{"points": [220, 200, 240, 205, 260, 200], "state": "tracking"}],
                          readings=rows(("irises", "71%", "match")))], [hand(readings=rows(("palm print", "come closer", "wait")))],
                  {"text": "keyring locked", "state": "warn"})
        for command in overlay.build(s):
            self.assertIn(command["op"], {"line", "rect", "round", "oval", "text"})
            numbers = list(command.get("points", [])) + list(command.get("box", [])) + list(command.get("xy", []))
            self.assertTrue(all(math.isfinite(v) for v in numbers), command)
            if command["op"] == "line":
                self.assertGreater(command["width"], 0)

    def test_every_coloured_line_has_its_halo_immediately_under_it(self):
        commands = overlay.build(scene([person(lines=[{"points": [220, 200, 240, 205, 260, 200], "state": "unknown"}])]))
        for index, command in enumerate(commands):
            if command["op"] == "line" and command["fill"] == overlay.HALO:
                nxt = commands[index + 1]
                self.assertEqual((nxt["op"], nxt["points"]), ("line", command["points"]))
                self.assertLess(nxt["width"], command["width"])

    def test_colour_means_a_state_for_rings_and_lines_and_dots(self):
        for state in ("match", "unknown", "unsure", "wait"):
            commands = overlay.build(scene([person(rings=[{"cx": 250, "cy": 180, "r": 8, "state": state}])]))
            ring = [c for c in commands if c["op"] == "line" and c["fill"] == overlay.STATE_COLOURS[state] and c["smooth"]]
            self.assertTrue(ring, state)
        tracking = overlay.build(scene([person(lines=[{"points": [220, 200, 240, 205, 260, 200], "state": "tracking"}])]))
        self.assertTrue([c for c in tracking if c["op"] == "line" and c["fill"] == overlay.STATE_COLOURS["tracking"]])

    def test_the_brackets_use_the_profiles_colour_lightened_so_it_shows_on_a_dark_room(self):
        commands = overlay.build(scene([person(colour="#2e7d32")]))
        bracket = [c for c in commands if c["op"] == "line" and c["width"] == overlay.BRACKET_WIDTH][0]
        self.assertEqual(bracket["fill"], overlay.bright("#2e7d32"))
        chip = rounds(commands)
        self.assertEqual([c["fill"] for c in commands if c["op"] == "round"][0], "#2e7d32")     # the chip keeps the true colour

    def test_a_face_still_being_checked_is_grey_with_a_small_chip_and_no_readings(self):
        commands = overlay.build(scene([person(checking=True, caption="person 1 -- identifying...", state="wait",
                                               readings=rows(("irises", "71%", "match")))]))
        self.assertEqual(texts(commands), ["checking..."])
        brackets = [c for c in commands if c["op"] == "line" and c["width"] == 2]
        self.assertTrue(brackets and all(c["fill"] in (overlay.HALO, overlay.STATE_COLOURS["wait"]) for c in brackets))
        self.assertEqual([c["fill"] for c in commands if c["op"] == "round"], ["#475569"])

    def test_a_held_hand_is_grey_and_bare_and_a_live_one_has_its_fingers_and_palm(self):
        live = overlay.build(scene(hands=[hand()]))
        held = overlay.build(scene(hands=[hand(held=True, caption="hand 1 -- out of view", readings=rows(("palm print", "70%", "match")))]))
        self.assertEqual(sum(1 for c in live if c["op"] == "oval"), 5)                 # a dot on every fingertip
        self.assertEqual(sum(1 for c in held if c["op"] == "oval"), 0)
        self.assertNotIn("palm print 70%", texts(held))
        self.assertEqual(texts(held), ["hand 1 -- out of view"])

    def test_each_finger_runs_from_the_palms_edge_to_its_tip(self):
        commands = overlay.build(scene(hands=[hand()]))
        fingers = [c for c in commands if c["op"] == "line" and c["fill"] != overlay.HALO and not c["smooth"] and len(c["points"]) == 4
                   and c["width"] == 2.0]
        self.assertEqual(len(fingers), 5)
        for finger in fingers:
            x0, y0, x1, y1 = finger["points"]
            self.assertAlmostEqual(math.hypot(x0 - 320, y0 - 400), 34, delta=0.01)        # starts on the palm's ring
            self.assertGreater(math.hypot(x1 - 320, y1 - 400), 34)                         # and ends outside it

    def test_the_status_chip_is_in_the_corner_and_clear_of_everything(self):
        face = (20, 20, 150, 200)
        commands = overlay.build(scene([person(box=face)], status={"text": "vault open - saving", "state": "ok"}))
        self.assertIn("vault open - saving", texts(commands))
        status = rounds(commands)[0]
        self.assertEqual((status[0], status[1]), (6, 6))
        for box in rounds(commands)[1:]:
            self.assertFalse(overlap(status, box), (status, box))

    def test_no_status_means_no_chip_and_an_empty_scene_means_no_commands(self):
        self.assertEqual(overlay.build(scene()), [])
        self.assertEqual(overlay.build(scene(status={"text": "", "state": "ok"})), [])


class CaptionTests(unittest.TestCase):
    def test_a_long_caption_is_cut_to_the_chip_limit(self):
        caption = "unknown - closest " + "Profile With A Very Long Name " * 10
        commands = overlay.build(scene([person(caption=caption, state="unknown")]))
        chip = rounds(commands)[0]
        self.assertLessEqual(chip[2] - chip[0], overlay.MAX_CHIP + 1)
        self.assertTrue(texts(commands)[0].endswith("..."))

    def test_the_caption_is_on_the_chip_in_the_persons_own_colour_with_a_bar_for_the_percentage(self):
        commands = overlay.build(scene([person(caption="Ana Lopez 87%", percent=87)]))
        bars = [c for c in commands if c["op"] == "line" and not c["smooth"] and c["width"] == 1.6]
        self.assertEqual(len(bars), 1)
        self.assertEqual(overlay.build(scene([person(percent=None)])).count(bars[0]), 0)


if __name__ == "__main__":
    unittest.main()
