"""
File: biometrics/tests/test_trait_history.py

Purpose
-------
Tests for biometrics/engine/trait_history.py: a history is sealed on a profile as one attachment and comes
back identical (and is not listed as a picture); an observation keeps only valid, confident readings and
refuses a value outside the trait's values, a boolean or NaN where a number goes, and a reading with no
value; the history is capped; what a person is told is checked and can be removed; the aggregate is the
value the evidence agrees on, with its support, count and (for a number) spread, counts recent
observations more for the traits that change and never for the ones that do not, and is replaced by
what the person said; a fresh look compares high with the person it is and low with another, skips what
either side lacks, gives a near colour part credit, and needs two traits; the cross-profile model
recovers a relationship between weight, height and face width from a population built to contain
one, learns the camera's height bias, gets better with more labelled profiles, refuses too few, and
says how wrong it expects to be, with an interval that holds about nine times in ten even when few profiles
taught it (Student's t, widened for a person unlike the fitted ones); the population prior is used until then
and says so; guesses are kept as a history that is not spammed and is reported against a told weight.

Contains 49 test case(s) across 8 TestCase classes.

Communication / relationships
-----------------------------
Depends on (project modules):
- biometrics.engine.trait_history, appearance, attachments, photo_library
- biometrics.identity.identity_record
Standard library: hashlib, math, random, unittest, unittest.mock.
Discovered and run by tests/run_tests.py; nothing imports it.

Settings / parameters
---------------------
- The same in-memory stand-in for sealing as test_photo_library.py (the real needs 97_Encryption); a fixed
  clock.
- The simulated population: height ~ N(172, 9) cm, face width ratio ~ N(2.4, 0.18), weight = 70 + 0.75 (height -
  172) + 22 (face width - 2.4) + N(0, 6) kg, and a camera that reads everyone 2.5 cm tall with 1 cm of noise.

Edge cases
----------
- A height told to the tool replaces the measured height in the aggregate, but the measured value is kept as
  ``measured`` so the camera's bias can still be learned from it.
- A set of profiles whose heights are all equal cannot be fitted and says so.

Known limitations
-----------------
- The population is built to contain the relationship the model then finds: these tests show the method is
  right and improves with data, not that a face's width says anything real about a person's weight (KI-064).

Examples
--------
::

    python -m unittest biometrics.tests.test_trait_history -v
"""

import hashlib
import math
import random
import unittest
from unittest import mock

from biometrics.engine import appearance, attachments, photo_library, trait_history as th
from biometrics.identity.identity_record import new_record

KEY = b"k" * 32
T0 = 1798800000
DAY = 86400


def _attach(record, filename, data, master_key):
    updated = dict(record)
    updated["attachments"] = dict(record.get("attachments", {}))
    updated["attachments"][filename] = {"payload": {"d": bytes(data).hex(), "k": master_key.hex()},
                                        "original_size_bytes": len(data), "sha256": hashlib.sha256(bytes(data)).hexdigest()}
    return updated


def _extract(record, filename, master_key):
    entry = (record.get("attachments") or {}).get(filename)
    if entry is None or entry["payload"]["k"] != master_key.hex():
        raise attachments.AttachmentError(f"attachment {filename!r} failed to authenticate.")
    return bytes.fromhex(entry["payload"]["d"])


class SealedCase(unittest.TestCase):
    def setUp(self):
        for name, fake in (("attach_bytes", _attach), ("extract_attachment_bytes", _extract)):
            patcher = mock.patch.object(attachments, name, fake)
            patcher.start()
            self.addCleanup(patcher.stop)
        self.record = new_record("ana-1", "Ana Lopez", "d")


def reading(value, confidence=0.8, **detail):
    return {"value": value, "confidence": confidence, "detail": detail}


def look(eye="brown", hair="black", length="short", height=176.0, sd=4.0, **more):
    traits = {"eye_colour": reading(eye), "hair_colour": reading(hair, 0.7), "hair_length": reading(length, 0.6),
              "height_cm": reading(height, 0.7, sd=sd)}
    traits.update(more)
    return traits


class StorageTests(SealedCase):
    def test_a_history_is_sealed_as_one_attachment_and_comes_back_identical(self):
        doc = th.observe(th.new_doc(), look(), clock=lambda: T0)
        doc = th.set_known(doc, weight_kg=72.5)
        record = th.save(self.record, doc, KEY)
        self.assertEqual(list(record["attachments"]), [th.ATTACHMENT])
        self.assertEqual(th.load(record, KEY), doc)
        self.assertNotIn(th.ATTACHMENT, self.record.get("attachments", {}))        # the input record is not changed

    def test_a_profile_with_no_history_gets_a_new_one_and_the_pictures_never_see_it(self):
        self.assertEqual(th.load(self.record, KEY), th.new_doc())
        record = th.save(self.record, th.observe(th.new_doc(), look(), clock=lambda: T0), KEY)
        self.assertEqual(photo_library.list_parts(record), [])
        self.assertEqual(photo_library.count_pictures(record), 0)

    def test_the_wrong_key_or_a_damaged_history_is_an_error_not_an_empty_history(self):
        record = th.save(self.record, th.observe(th.new_doc(), look(), clock=lambda: T0), KEY)
        with self.assertRaises(th.TraitError):
            th.load(record, b"j" * 32)
        damaged = _attach(record, th.ATTACHMENT, b"{not json", KEY)
        with self.assertRaises(th.TraitError):
            th.load(damaged, KEY)
        other = _attach(record, th.ATTACHMENT, b'{"format": "something else"}', KEY)
        with self.assertRaises(th.TraitError):
            th.load(other, KEY)

    def test_saving_a_document_that_is_not_a_history_is_refused(self):
        for bad in ({}, {"format": th.FORMAT}, {"format": th.FORMAT, "observations": [], "known": [], "weight_guesses": []},
                    None):
            with self.subTest(bad=bad):
                with self.assertRaises(th.TraitError):
                    th.save(self.record, bad, KEY)

    def test_the_sealed_size_stays_small_at_the_cap(self):
        doc = th.new_doc()
        for i in range(th.MAX_OBSERVATIONS + 30):
            doc = th.observe(doc, look(height=170 + i % 7), clock=lambda i=i: T0 + i)
        self.assertEqual(len(doc["observations"]), th.MAX_OBSERVATIONS)
        size = len(th.save(self.record, doc, KEY)["attachments"][th.ATTACHMENT]["payload"]["d"]) // 2
        self.assertLess(size, 40000)


class ObserveTests(unittest.TestCase):
    def test_a_reading_is_kept_with_its_time_and_confidence(self):
        doc = th.observe(th.new_doc(), look(), clock=lambda: T0 + 0.9)
        (obs,) = doc["observations"]
        self.assertEqual(obs["t"], T0)
        self.assertEqual(obs["v"]["eye_colour"], "brown")
        self.assertEqual(obs["c"]["eye_colour"], 0.8)
        self.assertEqual(obs["v"]["height_sd"], 4.0)

    def test_readings_under_the_confidence_floor_are_dropped_and_an_empty_look_adds_nothing(self):
        doc = th.observe(th.new_doc(), {"eye_colour": reading("blue", 0.05), "glasses": reading("yes", 0.7)}, clock=lambda: T0)
        self.assertEqual(set(doc["observations"][0]["v"]), {"glasses"})
        self.assertEqual(th.observe(th.new_doc(), {"eye_colour": reading("blue", 0.05)})["observations"], [])
        self.assertEqual(th.observe(th.new_doc(), {})["observations"], [])

    def test_a_value_outside_the_trait_or_of_the_wrong_kind_is_refused(self):
        bad = [{"eye_colour": reading("purple")}, {"hair_length": reading("huge")}, {"glasses": reading(True)},
               {"height_cm": reading(1000.0)}, {"height_cm": reading("tall")}, {"height_cm": reading(True)},
               {"height_cm": reading(float("nan"))}, {"face_width_ratio": reading(float("inf"))},
               {"face_width_ratio": reading(True)}, {"teeth_visible": reading("yes")}, {"unknown_trait": reading("x")},
               {"eye_colour": {"confidence": 0.5}}, {"eye_colour": reading("blue", float("nan"))},
               {"eye_colour": reading("blue", True)}]
        for traits in bad:
            with self.subTest(traits=traits):
                with self.assertRaises(th.TraitError):
                    th.observe(th.new_doc(), traits)

    def test_the_history_keeps_only_the_newest_observations(self):
        doc = th.new_doc()
        for i in range(th.MAX_OBSERVATIONS + 5):
            doc = th.observe(doc, {"eye_colour": reading("brown")}, clock=lambda i=i: T0 + i)
        self.assertEqual(len(doc["observations"]), th.MAX_OBSERVATIONS)
        self.assertEqual(doc["observations"][0]["t"], T0 + 5)

    def test_observing_does_not_change_the_document_it_was_given(self):
        before = th.new_doc()
        th.observe(before, look(), clock=lambda: T0)
        self.assertEqual(before, th.new_doc())


class KnownTests(unittest.TestCase):
    def test_a_person_can_be_told_a_weight_a_height_and_a_trait(self):
        doc = th.set_known(th.new_doc(), weight_kg=70, height_cm=175.5, eye_colour="green", hair_length="long")
        self.assertEqual(doc["known"], {"weight_kg": 70.0, "height_cm": 175.5, "eye_colour": "green", "hair_length": "long"})

    def test_what_was_told_can_be_removed_and_a_bad_value_changes_nothing(self):
        doc = th.set_known(th.new_doc(), weight_kg=70, eye_colour="green")
        doc = th.set_known(doc, weight_kg=None)
        self.assertEqual(doc["known"], {"eye_colour": "green"})
        for bad in ({"weight_kg": 5}, {"weight_kg": 900}, {"weight_kg": True}, {"weight_kg": float("nan")},
                    {"height_cm": "tall"}, {"eye_colour": "purple"}, {"shoe_size": 42}, {"height_cm": 20}):
            with self.subTest(bad=bad):
                with self.assertRaises(th.TraitError):
                    th.set_known(doc, **bad)
        self.assertEqual(doc["known"], {"eye_colour": "green"})


class AggregateTests(unittest.TestCase):
    def test_the_value_the_evidence_agrees_on_wins_with_its_support_and_count(self):
        doc = th.new_doc()
        for i, hair in enumerate(("black", "black", "black", "brown")):
            doc = th.observe(doc, {"hair_colour": reading(hair, 0.8)}, clock=lambda i=i: T0 + i)
        row = th.aggregate(doc, now=T0 + 10)["hair_colour"]
        self.assertEqual((row["value"], row["n"]), ("black", 4))
        self.assertAlmostEqual(row["support"], 0.75, places=2)
        self.assertGreater(row["confidence"], 0.3)

    def test_a_number_is_a_median_with_a_robust_spread(self):
        doc = th.new_doc()
        for i, cm in enumerate((176, 177, 175, 176, 176, 190, 176)):                   # one wild reading
            doc = th.observe(doc, {"height_cm": reading(float(cm), 0.7, sd=4)}, clock=lambda i=i: T0 + i)
        row = th.aggregate(doc, now=T0 + 10)["height_cm"]
        self.assertEqual(row["value"], 176.0)
        self.assertLess(row["spread"], 2.0)

    def test_an_old_observation_of_a_changeable_trait_counts_less_and_of_a_stable_one_the_same(self):
        doc = th.new_doc()
        for i in range(4):                                                       # four sightings of black hair, months ago
            doc = th.observe(doc, {"hair_colour": reading("black", 0.8), "eye_colour": reading("brown", 0.8)},
                             clock=lambda i=i: T0 + i)
        for i in range(2):                                                       # two sightings of blond hair, just now
            doc = th.observe(doc, {"hair_colour": reading("blond", 0.8), "eye_colour": reading("blue", 0.8)},
                             clock=lambda i=i: T0 + 120 * DAY + i)
        agg = th.aggregate(doc, now=T0 + 120 * DAY + 10)
        self.assertEqual(agg["hair_colour"]["value"], "blond")                   # the dye has been seen: hair colour moves
        self.assertEqual(agg["eye_colour"]["value"], "brown")                    # eyes do not: four to two is four to two
        fresh = th.aggregate(doc, now=T0 + 10)
        self.assertEqual(fresh["hair_colour"]["value"], "black")                 # judged at the time, black still led

    def test_what_a_person_was_told_replaces_the_observations_and_keeps_the_camera_reading(self):
        doc = th.new_doc()
        for i in range(3):
            doc = th.observe(doc, {"height_cm": reading(179.0, 0.7, sd=4), "eye_colour": reading("green", 0.8)}, clock=lambda i=i: T0 + i)
        doc = th.set_known(doc, height_cm=175.0, eye_colour="hazel")
        agg = th.aggregate(doc, now=T0 + 5)
        self.assertEqual((agg["height_cm"]["value"], agg["height_cm"]["known"], agg["height_cm"]["measured"]), (175.0, True, 179.0))
        self.assertEqual((agg["eye_colour"]["value"], agg["eye_colour"]["confidence"]), ("hazel", 1.0))

    def test_a_profile_with_nothing_seen_has_an_empty_aggregate_and_a_told_trait_alone_still_shows(self):
        self.assertEqual(th.aggregate(th.new_doc()), {})
        agg = th.aggregate(th.set_known(th.new_doc(), hair_colour="red"))
        self.assertEqual(agg["hair_colour"]["value"], "red")
        self.assertEqual(agg["hair_colour"]["n"], 0)

    def test_teeth_showing_is_aggregated_like_any_other_value(self):
        doc = th.new_doc()
        for i, shown in enumerate((True, False, False)):
            doc = th.observe(doc, {"teeth_visible": reading(shown, 0.7)}, clock=lambda i=i: T0 + i)
        self.assertEqual(th.aggregate(doc, now=T0 + 5)["teeth_visible"]["value"], False)


def _agg(**traits):
    return {name: {"value": v, "confidence": 0.8, "spread": 0.0, "support": 1.0, "n": 5} for name, v in traits.items()}


class CompareTests(unittest.TestCase):
    def test_the_same_person_scores_high_and_a_different_person_low(self):
        mine = _agg(eye_colour="brown", hair_colour="black", height_cm=176.0, glasses="no")
        same = th.compare(look(height=177.0, glasses=reading("no")), mine)
        other = th.compare(look(eye="blue", hair="blond", height=160.0, glasses=reading("yes")), mine)
        self.assertGreater(same["score"], 0.9)
        self.assertLess(other["score"], 0.2)
        self.assertEqual(same["used"], 4)

    def test_a_number_is_judged_by_its_spread_and_the_readings_own_uncertainty(self):
        mine = {"height_cm": {"value": 176.0, "confidence": 0.8, "spread": 0.5, "support": 1.0, "n": 9},
                "eye_colour": _agg(eye_colour="brown")["eye_colour"]}
        near = th.compare({"height_cm": reading(180.0, 0.8, sd=8.0), "eye_colour": reading("brown")}, mine)
        sure = th.compare({"height_cm": reading(180.0, 0.8, sd=0.5), "eye_colour": reading("brown")}, mine)
        self.assertGreater(near["traits"]["height_cm"]["similarity"], sure["traits"]["height_cm"]["similarity"])

    def test_a_near_colour_and_a_near_length_get_partial_credit_and_a_far_one_none(self):
        mine = _agg(eye_colour="brown", hair_length="short", hair_colour="dark_brown")
        for trait, here, low, high in (("eye_colour", "hazel", 0.4, 0.6), ("eye_colour", "blue", 0.0, 0.01),
                                       ("hair_length", "medium", 0.4, 0.6), ("hair_length", "long", 0.05, 0.15),
                                       ("hair_colour", "black", 0.5, 0.7), ("hair_colour", "blond", 0.0, 0.01)):
            with self.subTest(trait=trait, here=here):
                got = th.compare({trait: reading(here), "glasses": reading("no")}, dict(mine, glasses=_agg(glasses="no")["glasses"]))
                self.assertTrue(low <= got["traits"][trait]["similarity"] <= high, got["traits"][trait])

    def test_only_traits_both_sides_have_are_compared_and_two_are_needed(self):
        mine = _agg(eye_colour="brown", hair_colour="black")
        self.assertIsNone(th.compare({"eye_colour": reading("brown")}, mine)["score"])
        self.assertIsNone(th.compare({"glasses": reading("no"), "nose_ring": reading("no")}, mine)["score"])
        self.assertIsNotNone(th.compare({"eye_colour": reading("brown"), "hair_colour": reading("black")}, mine)["score"])

    def test_a_smile_and_teeth_showing_are_never_compared(self):
        mine = _agg(eye_colour="brown", hair_colour="black", smile="smiling", teeth_visible=True)
        here = {"eye_colour": reading("brown"), "hair_colour": reading("black"), "smile": reading("neutral"),
                "teeth_visible": reading(False)}
        got = th.compare(here, mine)
        self.assertNotIn("smile", got["traits"])
        self.assertNotIn("teeth_visible", got["traits"])
        self.assertEqual(got["score"], 1.0)

    def test_the_stable_traits_count_for_more_than_the_ones_that_change(self):
        mine = _agg(eye_colour="brown", hair_colour="black", height_cm=176.0, glasses="no")
        eye_wrong = th.compare(look(eye="blue", hair="black", height=176.0, glasses=reading("no")), mine)["score"]
        glasses_wrong = th.compare(look(eye="brown", hair="black", height=176.0, glasses=reading("yes")), mine)["score"]
        self.assertLess(eye_wrong, glasses_wrong)

    def test_a_doubtful_reading_counts_for_less(self):
        mine = _agg(eye_colour="brown", hair_colour="black")
        sure = th.compare({"eye_colour": reading("blue", 0.9), "hair_colour": reading("black", 0.9)}, mine)["score"]
        doubtful = th.compare({"eye_colour": reading("blue", 0.1), "hair_colour": reading("black", 0.9)}, mine)["score"]
        self.assertGreater(doubtful, sure)

    def test_rank_orders_the_profiles_best_first_and_leaves_out_those_it_cannot_compare(self):
        aggs = {"ana": _agg(eye_colour="brown", hair_colour="black"), "bea": _agg(eye_colour="blue", hair_colour="blond"),
                "cal": _agg(glasses="no")}
        ranked = th.rank({"eye_colour": reading("brown"), "hair_colour": reading("black")}, aggs)
        self.assertEqual([who for who, _s in ranked], ["ana", "bea"])
        self.assertGreater(ranked[0][1], ranked[1][1])


# ------------------------------------------------------------------ learning across profiles
def population(count, seed=11, camera_bias=2.5, rng=None):
    rng = rng or random.Random(seed)
    people = []
    for _ in range(count):
        height = rng.gauss(172, 9)
        width = rng.gauss(2.4, 0.18)
        weight = 70 + 0.75 * (height - 172) + 22 * (width - 2.4) + rng.gauss(0, 6)
        people.append({"weight_kg": weight, "height_cm": height, "known_height_cm": height,
                       "measured_height_cm": height + camera_bias + rng.gauss(0, 1.0), "face_width_ratio": width})
    return people


def guess(person, model):
    return th.estimate_weight({"height_cm": th.correct_height(person["measured_height_cm"], model),
                               "face_width_ratio": person["face_width_ratio"]}, model)


class ModelTests(unittest.TestCase):
    def test_a_profile_with_a_told_weight_offers_a_sample_and_one_without_does_not(self):
        doc = th.new_doc()
        for i in range(3):
            doc = th.observe(doc, {"height_cm": reading(178.0, 0.7, sd=4), "face_width_ratio": reading(2.4, 0.4)}, clock=lambda i=i: T0 + i)
        self.assertIsNone(th.labelled_sample(doc, now=T0 + 5))
        sample = th.labelled_sample(th.set_known(doc, weight_kg=80), now=T0 + 5)
        self.assertEqual((sample["weight_kg"], sample["height_cm"], sample["measured_height_cm"]), (80.0, 178.0, 178.0))
        told = th.labelled_sample(th.set_known(doc, weight_kg=80, height_cm=175), now=T0 + 5)
        self.assertEqual((told["height_cm"], told["known_height_cm"], told["measured_height_cm"]), (175.0, 175, 178.0))

    def test_the_model_recovers_the_relationship_the_population_contains(self):
        model = th.fit_model(population(60))
        self.assertEqual(model["n"], 60)
        errors = [guess(p, model)["kg"] - p["weight_kg"] for p in population(40, seed=99)]
        self.assertLess(sum(abs(e) for e in errors) / len(errors), 6.0)           # the noise in weight alone is 6 kg
        self.assertLess(abs(sum(errors) / len(errors)), 2.0)
        self.assertAlmostEqual(model["loo_mae"], 4.8, delta=1.5)

    def test_it_learns_the_cameras_height_bias_and_corrects_for_it(self):
        model = th.fit_model(population(30, camera_bias=2.5))
        self.assertAlmostEqual(model["height_bias_cm"], 2.5, delta=0.5)
        self.assertEqual(model["height_bias_n"], 30)
        self.assertAlmostEqual(th.correct_height(180.0, model), 177.5, delta=0.5)
        self.assertEqual(th.correct_height(180.0, None), 180.0)
        self.assertEqual(th.correct_height(180.0, {}), 180.0)

    def test_more_labelled_profiles_give_a_better_and_an_honestly_wider_or_narrower_interval(self):
        test = population(60, seed=5)

        def mean_error(model):
            return sum(abs((guess(p, model) if model else th.estimate_weight({"height_cm": p["measured_height_cm"]}, None))["kg"]
                           - p["weight_kg"]) for p in test) / len(test)

        prior = mean_error(None)
        eight = mean_error(th.fit_model(population(8, seed=21)))
        sixty = mean_error(th.fit_model(population(60, seed=22)))
        self.assertLess(eight, prior)
        self.assertLess(sixty, eight + 0.5)
        self.assertLess(sixty, prior * 0.75)

    def test_the_stated_interval_is_about_right(self):
        model = th.fit_model(population(40, seed=3))
        test = population(200, seed=8)
        inside = sum(1 for p in test if guess(p, model)["low"] <= p["weight_kg"] <= guess(p, model)["high"])
        self.assertTrue(0.8 <= inside / len(test) <= 0.98, inside / len(test))          # 90 percent is stated

    def test_the_interval_is_calibrated_on_average_even_when_only_eight_profiles_taught_it(self):
        rng = random.Random(77)
        inside = total = 0
        for _ in range(60):                                                  # sixty different sets of eight profiles
            model = th.fit_model(population(8, rng=rng))
            for p in population(60, rng=rng):
                est = guess(p, model)
                inside += est["low"] <= p["weight_kg"] <= est["high"]
                total += 1
        self.assertTrue(0.84 <= inside / total <= 0.95, inside / total)        # a fixed 1.645 without leverage gives 0.79

    def test_the_student_t_reach_is_wider_for_fewer_degrees_of_freedom_and_tends_to_the_normal(self):
        self.assertAlmostEqual(th._t95(5), 2.015, delta=0.02)
        self.assertAlmostEqual(th._t95(9), 1.833, delta=0.02)
        self.assertAlmostEqual(th._t95(40), 1.684, delta=0.01)
        self.assertAlmostEqual(th._t95(10000), 1.645, delta=0.002)
        self.assertGreater(th._t95(5), th._t95(9))
        self.assertGreater(th._t95(9), th._t95(40))
        self.assertEqual(th._t95(0), th._t95(3))                              # never fewer than three degrees of freedom

    def test_a_person_unlike_the_fitted_ones_gets_a_wider_interval_and_so_does_a_smaller_fit(self):
        model = th.fit_model(population(20, seed=4))
        typical = th.estimate_weight({"height_cm": 172.0, "face_width_ratio": 2.4}, model)
        strange = th.estimate_weight({"height_cm": 215.0, "face_width_ratio": 3.4}, model)
        self.assertGreater(strange["sd"], typical["sd"] * 1.5)
        eight = th.estimate_weight({"height_cm": 172.0, "face_width_ratio": 2.4}, th.fit_model(population(8, seed=4)))
        eighty = th.estimate_weight({"height_cm": 172.0, "face_width_ratio": 2.4}, th.fit_model(population(80, seed=4)))
        self.assertGreater(eight["high"] - eight["low"], eighty["high"] - eighty["low"])

    def test_the_leave_one_out_error_is_worse_than_the_fit_to_the_data_it_learned_from(self):
        samples = population(8, seed=31)
        model = th.fit_model(samples)
        in_sample = []
        for p in samples:
            z = [(p[name] - model["mean"][j]) / model["scale"][j] for j, name in enumerate(model["features"])]
            in_sample.append(p["weight_kg"] - (model["intercept"] + sum(c * v for c, v in zip(model["coef"], z))))
        rms = math.sqrt(sum(e * e for e in in_sample) / len(in_sample))
        self.assertGreater(model["loo_sd"], 1.1 * rms)                      # predicting a stranger is harder than fitting a friend

    def test_heights_and_face_widths_that_move_in_lockstep_still_fit(self):
        lockstep = [dict(p, face_width_ratio=p["height_cm"] * 0.014) for p in population(10, seed=41)]
        model = th.fit_model(lockstep)
        self.assertIn("coef", model)                                        # a ridge fit is solvable where a plain one is not
        self.assertTrue(all(math.isfinite(c) for c in model["coef"]))

    def test_a_small_fit_is_pulled_towards_the_average_rather_than_believed(self):
        exact = []
        for i in range(8):
            h, w = 160 + 4 * i, 2.2 + 0.05 * ((i * 3) % 8)
            exact.append({"weight_kg": 70 + 0.75 * (h - 172) + 22 * (w - 2.4), "height_cm": float(h), "known_height_cm": float(h),
                          "measured_height_cm": float(h), "face_width_ratio": w})
        model = th.fit_model(exact)
        tall = th.estimate_weight({"height_cm": 190.0, "face_width_ratio": 2.4}, model)["kg"]
        truth = 70 + 0.75 * 18
        mean_weight = sum(p["weight_kg"] for p in exact) / len(exact)
        self.assertLess(tall, truth - 0.3)                                  # shrunk: not the exact answer
        self.assertGreater(tall, mean_weight)                               # but still taller means heavier

    def test_too_few_labelled_profiles_give_no_model_but_the_height_bias_is_still_learned(self):
        self.assertIsNone(th.fit_model(population(th.MIN_LABELLED - 1)[:3]))
        few = th.fit_model(population(6))
        self.assertNotIn("coef", few)
        self.assertEqual(few["height_bias_n"], 6)
        self.assertIsNone(th.fit_model([]))
        self.assertIsNone(th.fit_model([None, {"weight_kg": None}]))

    def test_heights_that_are_all_equal_cannot_be_fitted(self):
        same = [dict(p, height_cm=170.0) for p in population(12)]
        with self.assertRaises(th.TraitError):
            th.fit_model(same)

    def test_without_a_model_the_weight_is_a_population_guess_from_the_height_and_says_so(self):
        est = th.estimate_weight({"height_cm": 175.0}, None)
        self.assertAlmostEqual(est["kg"], 26.5 * 1.75 ** 2, delta=0.1)
        self.assertAlmostEqual(est["sd"], 5.0 * 1.75 ** 2, delta=0.1)
        self.assertAlmostEqual(est["high"] - est["kg"], 1.645 * est["sd"], delta=0.2)
        self.assertIn("population guess", est["basis"])
        self.assertEqual(est["n"], 0)
        self.assertGreater(th.estimate_weight({"height_cm": 190.0}, None)["kg"], th.estimate_weight({"height_cm": 160.0}, None)["kg"])

    def test_a_fitted_model_names_how_many_profiles_it_learned_from_and_its_error(self):
        model = th.fit_model(population(20))
        est = th.estimate_weight({"height_cm": 172.0, "face_width_ratio": 2.4}, model)
        self.assertIn("fitted on 20 profiles", est["basis"])
        self.assertIn("kg", est["basis"])
        self.assertEqual(est["n"], 20)
        self.assertAlmostEqual(est["kg"], 70.0, delta=4.0)

    def test_a_model_without_the_face_width_falls_back_to_the_prior(self):
        model = th.fit_model(population(20))
        est = th.estimate_weight({"height_cm": 172.0}, model)
        self.assertIn("population guess", est["basis"])

    def test_no_height_no_guess(self):
        self.assertIsNone(th.estimate_weight({}, None))
        self.assertIsNone(th.estimate_weight({"face_width_ratio": 2.4}, th.fit_model(population(20))))

    def test_the_weight_estimate_rises_with_height_and_with_face_width(self):
        model = th.fit_model(population(60))
        base = th.estimate_weight({"height_cm": 172.0, "face_width_ratio": 2.4}, model)["kg"]
        self.assertGreater(th.estimate_weight({"height_cm": 185.0, "face_width_ratio": 2.4}, model)["kg"], base)
        self.assertGreater(th.estimate_weight({"height_cm": 172.0, "face_width_ratio": 2.7}, model)["kg"], base)


class GuessHistoryTests(SealedCase):
    def estimate(self, kg):
        return {"kg": kg, "sd": 5.0, "low": kg - 8, "high": kg + 8, "basis": "population guess", "n": 0}

    def test_a_guess_is_kept_and_a_repeat_is_not(self):
        doc = th.record_guess(th.new_doc(), self.estimate(80.0), clock=lambda: T0)
        doc = th.record_guess(doc, self.estimate(80.5), clock=lambda: T0 + 60)            # a minute later, half a kilo off
        self.assertEqual(len(doc["weight_guesses"]), 1)
        doc = th.record_guess(doc, self.estimate(83.0), clock=lambda: T0 + 120)          # moved by 2 kg or more
        self.assertEqual(len(doc["weight_guesses"]), 2)
        doc = th.record_guess(doc, self.estimate(83.2), clock=lambda: T0 + 120 + th.GUESS_GAP_SECONDS + 1)     # an hour later
        self.assertEqual(len(doc["weight_guesses"]), 3)

    def test_the_guess_history_is_capped_and_none_adds_nothing(self):
        doc = th.new_doc()
        for i in range(th.MAX_GUESSES + 10):
            doc = th.record_guess(doc, self.estimate(60.0 + 3 * i), clock=lambda i=i: T0 + i)
        self.assertEqual(len(doc["weight_guesses"]), th.MAX_GUESSES)
        self.assertEqual(th.record_guess(doc, None), doc)

    def test_a_told_weight_shows_how_far_out_the_guesses_were(self):
        doc = th.new_doc()
        for i, kg in enumerate((90.0, 84.0, 78.0)):
            doc = th.record_guess(doc, self.estimate(kg), clock=lambda i=i: T0 + i * 7200)
        self.assertIsNone(th.guess_report(doc))
        report = th.guess_report(th.set_known(doc, weight_kg=80))
        self.assertEqual((report["guesses"], report["latest_error_kg"], report["best_error_kg"]), (3, -2.0, -2.0))
        self.assertAlmostEqual(report["mean_abs_error_kg"], (10 + 4 + 2) / 3, places=1)
        self.assertEqual(report["inside_interval"], 3 - 1)                               # 90 is 10 out, the interval is 8.2
        self.assertIsNone(th.guess_report(th.set_known(th.new_doc(), weight_kg=80)))

    def test_the_summary_lists_what_was_seen_what_was_told_and_the_guess(self):
        doc = th.new_doc()
        for i in range(5):
            doc = th.observe(doc, look(height=176.0), clock=lambda i=i: T0 + i)
        lines = th.summary_lines(doc, now=T0 + 10)
        text = "\n".join(lines)
        for wanted in ("5 observation(s)", "eye_colour: brown", "hair_colour: black", "height_cm: 176.0", "weight guess: about",
                       "population guess"):
            self.assertIn(wanted, text)
        told = "\n".join(th.summary_lines(th.set_known(doc, weight_kg=75, height_cm=174), now=T0 + 10))
        self.assertIn("weight: 75.0 kg (told)", told)
        self.assertIn("told; camera read 176.0", told)
        self.assertNotIn("weight guess", told)

    def test_the_summary_of_a_new_profile_is_one_line(self):
        self.assertEqual(th.summary_lines(th.new_doc()), ["0 observation(s)"])


if __name__ == "__main__":
    unittest.main()
