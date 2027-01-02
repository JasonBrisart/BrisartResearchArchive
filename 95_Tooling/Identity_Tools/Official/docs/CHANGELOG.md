# Changelog

All notable changes to BrisartIdentityTools are recorded here.

---

## [1.58.0] - 2027-01-02 - Official Faces Found by Their Eyes, a Rebuilt Live View Overlay and a Free-Typing Profile

This release changes three things in Live View and the command line. Faces are now found by their eyes, not by a fixed skin-colour range, so every skin tone is found on every backdrop the drawn tests used; what Live View draws over the picture is rebuilt so that no word is written on a face and colour means a state; and a person can be recognised by how they type whatever they type, learned a few hundred keystrokes at a time from a window of this program or from a lab's recording. Nothing here has been run on a real camera, a real display or a real typist (KI-066, KI-067, KI-068): the detector was developed and measured on drawn faces, the overlay on rasterised previews and geometry tests, the typing profile on simulated typists.

The face detector finds more faces and puts the eyes on the irises more exactly, and it costs something: it reports more wrong boxes. On 150 drawn people (eight backdrops, eight hair colours, beards, glasses, bald heads, two people side by side, 1280-wide pictures) 1.57.0 found 66 (44%) with the eyes 2.3 px out on average and gave 15 extra boxes; 1.58.0 found 100 (67%) with the eyes 1.3 px out and gave 80 extra boxes, 76 of them a wrong pair (the edge of the hair, a glasses frame, the nostrils) on a face it had missed. A wrong box is identified like a face, and with a vault open Live View starts an automatic profile for a face nobody matches, so wrong boxes can make phantom profiles: watch the Automatic Profiles window when this is first tried on people. Glasses are the weak case (12 of 43 faces wearing them were found; 1.57.0: 20).

`verify`, `enroll`, every template, threshold, the keyring and the record format are unchanged. The typing profile is one more sealed attachment, `typing-profile.json`, which an older version lists as an ordinary attachment and the picture library ignores. The settings file is unchanged. The typing window reads the keys of its own text box only, by design: it is not a keyboard hook and does not see other programs, and a whole-computer watcher was not built. The biometrics Live View reads from the camera are the same six as in 1.57.0 (face, brows and eyelids, iris, ear, palm print, hand shape); the other selectable biometrics are still read from files or devices, and typing is now learned and recognised from free text as well as from a fixed phrase.

### Added
- `biometrics/engine/face_detector.py`: `detect(frame, max_faces)` returns `{box, eyes, score, colour, level, contrast, iris}` for each face, `track(frame, face)` follows a known face into a new frame in a few milliseconds (each eye found again within 0.35 of the eye spacing, kept only if still level, about as far apart, at least `TRACK_KEEP` (0.5) as dark and still skin coloured), and `FaceDetector` searches in full about every `SEARCH_SECONDS` (0.8 s) and follows between, searching again at once when a face is lost. It looks for two iris-sized spots on one level at four pyramid scales, scores each pair by what a face has round it (contrast, texture, cheeks and forehead of one brightness, a bridge about the skin's own brightness, brows, mouth), checks colour only on the candidate's own forehead and cheeks (skin-like, redder than yellow, one chromaticity, the ellipse at least `COVERAGE_MIN` of it), checks the ring round each eye is skin or the white of the eye, and puts each eye on its iris at full resolution. Choosing among the pairs one face makes is `_dedupe`: a wide pair enclosing a centred narrow one is the hair (`_encloses_a_pair`), a small pair inside a strong bigger one is a glasses frame (`_feature_of_a_bigger_face`, trade-off recorded in KI-066), and where pairs share a feature the one whose two refined irises are real and alike wins (`_arbitrate`).
- `biometrics/engine/face_finder.py`: `find_people(frame, max_faces)` (the detector's faces with their eyes and scores), `as_people(found)`.
- `gui/widgets/overlay.py`: `build(scene, measure)` works out what Live View draws as plain data with no window: corner brackets on each face and hand, one name chip attached to each (with a bar for the percentage), a short column of readings outside the face, small unlabelled markers on the parts read, and a status chip. Every stroke has a dark halo under a lightened colour; colour means a state (green matched, red matched nobody, amber too close to call, grey not read); a column carries an outline and a strip in its owner's colour so one in the gap between two faces is still its own face's; `Placer` keeps every chip and column off every face and every other chip. `LiveViewWindow._paint` replays the commands on the canvas.
- `biometrics/engine/typing_profile.py`: `learn`, `compare`, `identify`, `Evidence`, `Session`, `parse_csv`, `summarise`, `load`, `save` and `summary_lines`. A profile keeps running statistics, never the text or the order of keys, of how long each key is held, how long it takes to get from one key to the next (the commonest letter pairs and every pair of fingers on a QWERTY keyboard), the overall speed and how often the person corrects. Each stretch of `BATCH_KEYS` (100) keystrokes is compared with every profile and the evidence adds up, older stretches counting a little less; the answer is "probably X", "unsure" or "not like any profile"; if the last three stretches name a different profile with at least `CHANGE_CONFIDENCE` (99 percent), the old evidence is replaced by theirs. A profile can be recognised after `IDENTIFY_KEYS` (300) keystrokes and learned from as few as `MIN_KEYS` (60).
- `gui/widgets/typing_window.py`: the Typing profile window (Live View > Typing profile...). Learn adds to a chosen profile or makes one from a name and saves as it goes and when paused; Identify says whose typing it is as the evidence builds. It records the keys of its own text box only, says so on screen, and keeps no text.
- `biometrics/app.py`: `typing learn ID_OR_NAME FILE`, `typing identify FILE`, `typing show ID_OR_NAME` (a `key,down_ms,up_ms` file; all ask for the passphrase).
- `docs/KNOWN_ISSUES.md`: KI-066 (the face detector has only ever seen drawn faces, and reports a wrong box on some faces it misses), KI-067 (the overlay has only been drawn in previews and tested for geometry), KI-068 (the typing profile has only been tried on simulated typists). `biometrics/README.md`: "Finding faces by their eyes" and "Typing profile: whose typing is this, whatever they type".

### Changed
- `biometrics/engine/face_finder.py`: `find_faces()` keeps its signature and result (boxes, largest first, None for a frame with no colour) and keeps each face's eyes on the frame for `eyes_near()`, but finds the faces with `face_detector` instead of skin-colour blobs. `Tracker`, `SteadyEyes`, `one_box_per_face`, `face_from_eyes` and `rgb_window` are unchanged, and `skin_pixel` (the test the hand finder uses) behaves as before, with its note corrected to say faces no longer use it.
- `biometrics/engine/face_finder.py`: `find_eyes(frame, box)`, which `live_identify` uses to place the eye regions inside a box it is given, now scores each dark spot relative to the brightness round it, so dim light and dark skin count the same.
- `gui/widgets/live_view.py`: the face search runs on a worker thread (`_search_faces`) through one `FaceDetector`, so the preview is not held up and a new picture size starts a new detector; what is drawn is `overlay.build` of a scene from `person_scene` and `hand_scene`, replayed by `_paint`, and the caption written over every part (`_draw_person`, `_draw_hand`, `_line`) is gone. The tables, the decision line, enrolment and every saving rule are unchanged.
- `gui/tests/test_live_view_hands.py`: the two tests that counted the canvas calls of the old hand drawing are replaced by tests of the hand's scene and of the commands the overlay builds from it.
- `version.py`: 1.57.0 to 1.58.0.

### Removed
- `biometrics/engine/face_finder.py`: the skin-colour blob search `find_faces` used (`_looks_like_a_face`, `_blobs`, `_row_run`, `_face_extent`, `MIN_AREA`), which found none of the two darkest drawn skin tones and lost faces against wood- or sand-coloured backdrops (KI-053). Nothing else in the tree called them.

### Tests
- `biometrics/tests/test_face_detector.py` (60, new; 59 pass and 1 is an expected failure): on drawn heads, each face is found with both eyes within two pixels of the irises whatever its skin tone (six, pale to very dark), hair, backdrop (five, including a wood-coloured one), size (24 to 150 px between the eyes), light (dim, bright, warm, cool), glasses, beard or bald head; two people are two faces; a face at the edge of the picture is found while there is enough of it; a wall, a skin-coloured door, a flat skin oval, cream bedding and noise are not faces; a gray frame gives None; the pyramid, eye filter, colour check, iris refinement, the rules that choose among the pairs one face makes, and `track()` / `FaceDetector` (followed between searches, given up when gone, searched in full again at once when one of two is lost) are each tested. `EachRuleDecidesAloneTests` (15) decides each gate and rule alone with the others stubbed to pass -- the colour check and its coverage, the ring round each eye, the eye contrast, the bridge of the nose, the share of the face inside the picture, the hair pairs, iris alikeness, overlapping boxes, and each rule of `track()` -- using fixed values, so a rule cannot be removed without a test failing. The expected failure records that a drawn, textured hand is called a face (KI-066).
- `biometrics/tests/test_typing_profile.py` (44, new): what is kept is statistics and never text or key order; the evidence builds with the keystrokes, says "probably", "unsure" or "not like any profile", follows a change of typist, and does not flip for the same typist; sealing, a damaged or foreign profile, bad events and limits. `biometrics/tests/test_typing_command.py` (15, new): `typing learn`, `identify` and `show`, the file parser, the passphrase, and every refusal.
- `gui/tests/test_overlay.py` (41, new): no text on a face, no two chips, columns or brackets overlapping, everything inside the picture, a crowd still laid out, the same layout whatever the text measures, every command well formed with finite numbers, every stroke under its halo, colour meaning a state, a column outlined and striped in its owner's colour (a face's and a live hand's), a face being checked and a held hand having no column.
- `gui/tests/test_live_view_faces.py` (8, new), `gui/tests/test_typing_window.py` (29, new) and `gui/tests/test_live_view_hands.py` (4 added, 2 replaced): the worker thread's face search and detector, painting, the scenes built for the overlay, and the typing window's Learn, Identify and saving. These need Tk and skip here; run against a stand-in for Tk, all 154 tests of the six Live View and overlay test files pass.
- Deliberate breaks: 35 were made to the source, 34 caught and 1 not (it changes nothing a face can see: a failed colour verdict always carries zero coverage, so the coverage check already refuses the same candidates) -- 19 of 20 in `face_detector.py`, 7 in `typing_profile.py`, 1 in `typing_window.py`, 4 in `overlay.py`, 3 in `live_view.py`. Not every line was broken: the typing commands in `app.py`, `find_people` and most of Live View's new code were not.
- Faces, 150 drawn people (six skin tones, five hair colours, five backdrops, eyes 40 to 130 px apart; the set the detector was developed on): 1.57.0 found 77 with the eyes 2.1 px out on average and none of the 50 faces of the two darkest tones; 1.58.0 found 146 with the eyes 0.8 px out, 4 extra boxes, and all six tones found on all five backdrops. On a held-out set of 150 drawn people (eight backdrops, eight hair colours including platinum and white, random skin tones, beards, glasses, bald heads, earrings, 1280 x 720 pictures, two people side by side): 1.57.0 found 66 (44%) with 15 extra boxes; 1.58.0 found 100 (67%) with the eyes 1.3 px out and 80 extra boxes (76 of them on a face it had missed); glasses 12 of 43 (1.57.0: 20); eyes 40 px apart or less 13 of 22; the two darkest skin-tone bins 13 of 19 (1.57.0: 1 of 19).
- Speed of the face search in pure Python on one core, with a large face in the picture: about 200 ms at 640 x 480, 350 ms at 1280 x 720, 700 ms at 1920 x 1080 (70 to 100 ms on an empty picture); following the known eyes 7 to 44 ms.
- Typing, simulated typists (each with their own speed, hold times, per-key and per-pair habits and noise; four and eight enrolled on 1,500 keys each): the answer was right for 96 to 100 percent of stretches of 100 to 1,600 keystrokes; "probably" was said for 75 to 83 percent of 100-key stretches and 92 to 100 percent from 200, and was right every time but once (96 percent with four typists at 400 keys); a stranger was named in 0 percent of tries up to 800 keys and 17 percent at 1,600.
- Overlay: rasterised previews of drawn faces and a hand, looked at, not asserted; the layout is tested for geometry only.
- Fast suite, this tree outside its `95_Tooling` archive, run beside the untouched 1.57.0 tree: 1,682 tests (1,483 before), 5 failures, 201 errors, 178 skips (139 before) and 1 expected failure. The failing and erroring tests are the identical list in both runs and all need the linked `97_Encryption/v4`; no test changed state. Of the 201 added tests 159 pass, 1 is the expected failure and 41 need Tk and skip. Two 1.57.0 tests that counted the canvas calls of the old hand drawing are replaced, not lost.
- Not run: the desktop on a display, so the new overlay, the face search thread, the Typing profile window and its saving are exercised only against a stand-in for Tk and the overlay only in rasterised previews (KI-067); a real camera, real light, a real face, a real hand or a real typist (KI-066, KI-068), so how often the detector misses a face or invents one, and how often the typing profile names the wrong person, is unmeasured; anything that needs `97_Encryption/v4`, including real sealed typing profiles; Python 3.14. The suite was run on Python 3.12.

---

## [1.57.0] - 2027-01-01 - Official Appearance Traits, Height and a Cross-Profile Weight Guess in Live View

This release lets Live View read a person's look from the camera -- eye colour, hair colour and length, facial hair, glasses, a smile and whether teeth show, earrings, a nose ring, freckles, the width of the face, and nail length and palm ink from a hand -- and, once the camera's height, tilt and field of view are set, how tall a standing person is. Each reading carries a confidence and goes into a sealed per-profile history, from which Live View shows how well a face's look fits the profile it matched and a weight guess. The guess is learned across profiles: the profiles that have been told a real weight teach a regression, and those told a real height teach how far the camera's height readings run from the truth.

These are soft biometrics and are used to describe, never to decide: no identification, threshold or lockout depends on them. They are read only while the new `read_traits` setting is on (it is off until a lab turns it on), every reading is placed from the two eyes Live View already follows, and a trait the face is too small for is "unavailable" with the reason, not guessed. Nothing was measured on a real camera or a real person (KI-063): the readings were made and tested on drawn heads and hands, with added noise, colour casts, brightness changes and blur.

What this release does not do: it does not read breasts, buttocks, the abdomen or any bare body area, and the source says so; it does not wire the file-based eyebrow-shape, tattoo-and-marks, body-shape, posture or knuckle biometrics to the camera; it does not change `verify`, `enroll`, any template, threshold or the keyring. The record format is unchanged: the history is one more sealed attachment, `appearance-traits.json`, which an older version lists as an ordinary attachment and the picture library ignores. The settings file gains `read_traits` and three camera numbers, which an older version ignores and, if it saves the settings, drops. Nothing is migrated.

### Added
- `biometrics/engine/appearance.py`: `measure(frame, eyes, calibration, parts)` reads `eye_colour`, `hair_colour`, `hair_length`, `facial_hair`, `glasses`, `smile`, `teeth_visible`, `teeth_shade`, `earrings`, `nose_ring`, `skin_marks`, `face_width_ratio` and `height_cm`, each `{value, confidence, detail}` or unavailable with a reason; `measure_hand(frame, hand)` reads `nail_length` and `ink`; `estimate_height()`, `classify_eye()`, `classify_hair()`, `describe()` and the `VALUES` table. Regions are the proportions of the face in units of the distance between the pupils; the skin reference is the person's own forehead and cheeks; the white of the eye sets the white balance and exposure before any colour is named; the mouth is read on a 3 x 3 smoothed copy, and earrings and a nose ring need a cluster of pixels none of which is the colour of the person's hair. Height is the eyes' height from a pinhole model plus 11.5 cm, with a stated uncertainty that combines the typical eye gap, where the eyes were found (`EYE_LOCATION_SD_PX`), the eye-to-top constant, a degree of tilt and 1.5 cm of camera height.
- `biometrics/engine/trait_history.py`: the sealed history (`load`, `save`, `observe`, `set_known`), the `aggregate` (value, support, count, spread; recent observations count more for traits that change, half-life 30 days), `compare` and `rank` (stable traits count most, changeable ones little, a smile and teeth showing nothing), and the cross-profile learning (`labelled_sample`, `fit_model`, `correct_height`, `estimate_weight`, `record_guess`, `guess_report`, `summary_lines`). The weight guess is a population prior from the height (26.5 kg/m2, sd 5) until eight profiles are told a weight, then a ridge regression on height and face width whose leave-one-out error is the interval's sd, widened by the leverage of the person being guessed (`own`) and cut with Student's t for `n - 3` degrees of freedom (`_t95`); five profiles told a height give the camera's height correction.
- `biometrics/engine/face_finder.py`: `rgb_window(frame, box)`, the pixels of one box at full resolution, read row by row from packed colour frames (about 0.5 ms for a 160 x 200 window).
- `biometrics/app.py`: `traits calibrate --camera-height-cm H --pitch-deg P --vfov-deg F | --clear`, `traits read on|off`, `traits show ID_OR_NAME`, `traits tell ID_OR_NAME [--weight-kg N] [--height-cm N] [--trait NAME=VALUE ...] [--forget NAME ...]`, `traits learn`. `calibrate` and `read` change settings and do not ask for the passphrase; the others do, because the history is sealed on the profile.
- `biometrics/engine/profile_storage.py`: `read_traits` (false until turned on), `camera_height_cm`, `camera_pitch_deg`, `camera_vfov_deg` (all three or none), `CALIBRATION`, `calibration(values)`.
- `gui/widgets/live_view.py`: the "Read appearance" box, `trait_summary()` and `trait_rows()`, a "look vs profile" row beside a matched face, and while a vault is open the readings (and the nail length and ink of hands that are the face's owner's) added to that profile's history at most every `TRAIT_SECONDS` (10) with a fresh weight guess unless a weight was told.
- `docs/KNOWN_ISSUES.md`: KI-063 (the appearance readings have only ever seen drawn heads), KI-064 (the weight guess is a statement about people in general until profiles teach it otherwise), KI-065 (height needs a calibrated camera, a standing person facing it and enough pixels between the eyes). `biometrics/README.md`: "Appearance traits, height and a weight guess".

### Changed
- `biometrics/engine/profile_storage.py`: `FLAGS` gains `read_traits`; a calibration with any of its three numbers missing, out of range, boolean or not finite is dropped whole.
- `biometrics/app.py`: the `traits` command group is registered; the command list in the module header and `gui/README.md` describe it.
- `version.py`: 1.56.0 to 1.57.0.

### Tests
- `biometrics/tests/test_appearance.py` (54, new): on drawn heads with every feature switchable, each reading matches what was drawn across three skin tones and every colour (five eye colours, seven hair colours, three lengths, a bald head, facial hair, glasses at three frame radii, a smile with and without teeth and their shade, earrings none/one/both including against red hair, an ear hidden by hair, a nose ring, freckles, face width); a reading is unavailable with a reason when the face is too small, the eyes are missing or the frame has no colour; readings survive sensor noise, a warm and a cool cast, dim and bright light and heavy noise on the mouth, and one odd pixel is not an earring; hair the colour of the wall lowers hair length's confidence to a quarter; height is exact against a pinhole camera at two resolutions and for a level, a tilted and a low camera, is refused with a reason when the camera is not calibrated, the eyes are under 24 px apart or the answer is impossible, states an uncertainty that combines its four sources and grows with distance, and a tilt a degree out falls inside it; nails and ink are read from a hand; `rgb_window()` returns exactly the pixels asked for in four packed formats, clamps, and honours a stride.
- `biometrics/tests/test_trait_history.py` (49, new): a history is sealed as one attachment, comes back identical and is ignored by the picture library; a wrong key or damaged history is an error; observations refuse a value outside the trait, a boolean, NaN or a missing value, drop readings under the confidence floor and are capped; what a person is told is validated and can be removed; the aggregate gives the value the evidence agrees on with its support, count and spread, counts recent observations more for traits that change and never for ones that do not, and is replaced by what was told; a fresh look compares high with the same person and low with another, gives near colours partial credit, needs two traits and never compares a smile or teeth; the weight model recovers a relationship the simulated population contains, learns the camera's height bias, improves with more profiles, refuses too few or all-equal heights, falls back to the prior and says so, is pulled towards the average by a small fit, and gives an interval that is wider for a person unlike the fitted ones and for a smaller fit, uses Student's t, and holds between 84 and 95 percent on average over sixty different sets of eight profiles; guesses are kept without repeats, capped and reported against a told weight.
- `biometrics/tests/test_traits_command.py` (20, new): `calibrate` saves all three numbers or none and refuses a missing or out-of-range one, `read` switches the setting without the passphrase, `show` finds a profile by id or name in either store with a weight guess and its basis, `tell` seals a weight, height or trait and refuses a bad value, `learn` reports the profiles and fits the model from ten, a damaged history is skipped, and the parser accepts every form.
- `biometrics/tests/test_profile_storage.py` (3 added, 10): `read_traits` is off by default and the camera is uncalibrated, a calibration is kept or dropped whole, and a hand-edited settings file cannot inject one.
- `gui/tests/test_live_view_traits.py` (25, new): the window object made without building its widgets -- nothing is read until the setting is on, the eyes and calibration reach the reader, the fit is against the profile the face matched or is tied to, nothing is saved without a vault or without a tied profile, a profile is added to at most every `TRAIT_SECONDS`, a hand adds its nails only when it is the owner's and agrees with the face, a weight guess is recorded unless a weight was told, the model is rebuilt only when a history changed, a problem is said and never stops the faces, and the checkbox writes the setting. These need Tk and skip without it; run against a stand-in for Tk all 25 pass.
- Deliberate breaks: 66 were made to the source and each caught by the tests (18 in `appearance.py`, 1 in `face_finder.py`, 25 in `trait_history.py`, 6 in `app.py`, 1 in `profile_storage.py`, 15 in `live_view.py`), among them the white balance, the cluster rule for earrings, the height geometry and each source of its stated uncertainty, the leave-one-out leverage, the ridge, the height bias, Student's t and the leverage widening of the weight interval, every Live View saving rule, and the calibration checks.
- Drawn-head accuracy: across 315 combinations of eye colour, hair colour, hair length and skin tone, eye colour and hair colour were right 315 times each, and the 30 wrong hair lengths were all gray hair against a gray wall, flagged with confidence 0.16. Twelve scenes at each of three face sizes (eyes 90, 55 and 42 px apart) under nine conditions: every trait right under noise of 16 levels, a warm and a cool cast and dim and bright light; a 3 x 3 blur removed the nose ring at all three sizes, and at 42 px earrings and freckles; noise plus blur also removed earrings at 55 px. With the real `find_faces()` and `eyes_near()` on four drawn heads, the eyes of three were found to within 1 to 3 px and the readings were right; no face was found on the darkest-skinned head.
- Height against a pinhole camera: 0.000 cm with exact inputs; with an eye gap of N(6.3, 0.35) cm and 0.7 px of error in finding each eye, a spread of 1.1 cm, inside the stated uncertainty (mean 3.8 cm at 1280 x 720, 4.5 cm at 1920 x 1080) in 98 to 99 percent of readings; 431 of 600 random positions 1.5 to 3.5 m away were refused at 1280 x 720 and 130 of 600 at 1920 x 1080.
- Weight on a simulated population (200 independent training sets, each tested on 100 strangers): mean error 5.9, 5.6, 5.2, 5.1 and 4.9 kg with 8, 12, 20, 40 and 80 profiles against 9.4 to 9.6 kg for the prior; the stated 90 percent interval held 89, 89, 90, 90 and 90 percent on average, and 71, 77, 81, 83 and 85 percent in the worst tenth of training sets. The interval it replaces held 79 percent at 8 profiles.
- Fast suite, this tree outside its `95_Tooling` archive, run beside the untouched 1.56.0 tree: 1,483 tests (1,332 before), 5 failures, 201 errors and 139 skips (114 before). The failing and erroring tests are the identical list in both runs and all need the linked `97_Encryption/v4`; no test changed state, and the 151 added tests pass or, for the 25 that need Tk, skip.
- Not run: the desktop on a display, so the "Read appearance" box, the new rows and the history saving are exercised only against a stand-in for Tk; a real camera, real light or a real person (KI-063), and so how often any reading, the height or the weight guess is wrong on real video or real people; anything that needs `97_Encryption/v4`, including real sealed histories; a calibration taken from a real camera; Python 3.14. The suite was run on Python 3.12.

---

## [1.56.0] - 2027-01-01 - Official Hands Found and Read in Live View, and Live View No Longer Refuses a Still Subject's Next Frame

This release lets Live View find hands in the camera picture, number and follow them, read each as a hand shape and a palm print against the enrolled profiles, and say whose it is. Until now Live View read only the face, brows and eyelids, irises and ears; the hand readers could be used from files and the command line but were never fed from a camera. A hand is drawn as a thin ring on the palm and a line to each fingertip with a name tag -- "Ana Lopez's hand 72%", red "unknown", amber "not sure", or grey with the reason it cannot be read -- and listed in both right-hand tables.

The finder is skin colour plus geometry, in the same spirit as the face finder: a skin region with a palm and at least three separate fingers on one side, with the followed faces left out first. It is not a trained detector and has been run only on drawn hands (KI-060); nothing about real cameras, real light or real skin is measured. `verify`, `enroll`, the record and attachment formats, every template, every threshold and the keyring are unchanged; Hand shape and Palm print are now ticked under Scan for like the rest. The settings file is unchanged. LTS-2028 is not affected.

Two behaviour changes for existing use. Live View no longer treats a face part whose features are very close to, but not exactly, the stored capture's as a replay: 1.54.0 applied `verify`'s 0.998 line to Live View, and one periocular frame of a still subject scored 0.9977 against the last, so a steady face could be refused frame after frame. And the hand-shape reader now asks for the fingers to be separate a few rows above the palm top instead of on the single row above it; every template the synthetic samples make is unchanged.

### Added
- `biometrics/engine/hand_finder.py`: `find_hands(frame, faces, max_hands)`, `HandTracker`, `associate(hands, faces)`, `hand_crops(frame, hand)`, `silhouette(frame, hand)`, `palm_crop(frame, hand)`. The fingers' direction (thumb excluded by its gap at one end of the fan) is the hand's axis, so a hand is found at any turn; the palm's centre is rebuilt from the fingers; the silhouette is drawn upright from the frame's own pixels at full resolution and mirrored when the thumb is on the right; the palm print is a 96-pixel square of the camera's gray picture at the palm's centre. A hand that cannot be read says why ("come closer", "spread the hand open", "thumb not showing").
- `biometrics/engine/live_identify.py`: `identify_hands(frame, hands, records, master_key, parts, faces, people)`. Each hand's readings go through `verification.verify_modality`, are combined per profile by `fusion.fuse`, and give `match`, `ambiguous`, `no_match`, `not_enrolled` or `no_reading`, with `owner` and `by` ("print", or "position" when the hand matched nobody but is beside a face that matched a profile) and a `conflict` flag when the hand's print and the face beside it disagree. Hands are never checked for replays. `HAND_REGIONS`, `HAND_AMBIGUITY`, and two colours in `PART_COLOURS`.
- `biometrics/engine/face_finder.py`: `skin_mask(frame, work_width)`, `skin_pixel(r, g, b)` (the same test for one pixel, checked against the mask on a grid of colours) and `full_rgb(frame)` (every pixel, kept on the frame).
- `gui/widgets/live_view.py`: hands followed on a worker thread (`HAND_SECONDS`, 0.3 s, only while a hand part is ticked), drawn (`_draw_hand`), identified after the faces without stopping them (`_identify_hands`), saved (`_enrol_hands`), and listed (`hand_style`, `hand_caption`, `hand_people_rows`, `hand_parts_rows`, `hand_face_pairs`, `HAND_PARTS`, `HAND_GREY`).
- `docs/KNOWN_ISSUES.md`: KI-060 (the hand finder has only ever seen drawn hands), KI-061 (a palm print is cut from whichever side of the hand faces the camera), KI-062 (palm prints read from the camera were compared only with each other). `biometrics/README.md`: "Hands in Live View".

### Changed
- `biometrics/engine/verification.py`: `verify_modality()` takes `near_copies` (default `True`). With `reject_replays`, `near_copies=False` refuses only a probe whose features equal a stored capture's; `is_replay()` takes the same argument. The defaults, the command line and the desktop's Verify are unchanged.
- `biometrics/engine/live_identify.py`: `_identify_crop()` asks `verify_modality()` for `near_copies=False`, and takes `replays="none"` for hands. A face part scoring 0.9985 against the stored capture now matches in Live View; a frame whose features are exactly the stored capture's is still refused.
- `biometrics/features/hand_geometry_features.py`: the fingers must be separate `GAP_TOLERANCE` (0.03) of the palm width above the palm top, at least one row, where they had to be separate on the row directly above it. A silhouette whose gaps close on rows a little apart used to read as two or three fingers. Forty-eight templates from twelve synthetic hands at four captures each are identical before and after.
- `biometrics/engine/catalogue.py`: Palm print and Hand shape are marked as read from the camera, so "only what this camera reads" lists them and Live View's Scan for reads them.
- `version.py`: 1.55.0 to 1.56.0.

### Fixed
- Live View refused a still subject's next frame as a replay. 1.54.0 made any probe scoring 0.998 or more against a stored capture a replay, and Live View inherited it; one periocular frame of a still subject scored 0.9977 against the last, 0.0003 under the line, and a steadier subject or a quieter camera would have crossed it. Live View now refuses only a frame whose features equal the stored capture's.
- The hand-shape reader counted a hand whose finger gaps close on rows a little apart, as they do in a silhouette cut from a camera picture, as having two or three fingers and refused it: three of the four drawn hands tried could not be read. It now looks a few rows above the palm top (`GAP_TOLERANCE`).

### Tests
- `biometrics/tests/test_hand_finder.py` (44, new): drawn hands turned five ways are found with their fingers, thumb side, direction (within 3 degrees) and palm size right; left and right hands; two hands largest first; a hand beside a face and a hand whose fingers touch one; no hands in an empty picture, a face alone, a fist on an arm, a skin-coloured block, a gray frame, a hand too small, or one with two fingers showing (three are enough); both crops, the sizes and shape the readers expect, and a reason in words when one is missing; the same drawn hand at three turns, places and distances reads as itself and different hands do not; the tracker keeps numbers, holds and lets go of hands and turns the short way round; `associate()` gives a hand to the face it is clearly nearest and to none when two are about equally near; the reader's new tolerance leaves every synthetic hand's template as it was (forty-eight checked by script before and after, four pinned in the test) and reads a silhouette whose gaps close two rows early, and still refuses fingers fused for thirty rows; the one-pixel skin test agrees with the mask on a grid of colours.
- `biometrics/tests/test_live_hands.py` (24, new): `identify_hands()` with the crops and the per-crop identification replaced -- a match by print, a clearly wrong reading on either side outweighing a good one, a profile with one reader enrolled, two profiles about equally close, a hand beside a matched face owned by position and one beside the wrong face flagged, a face that did not match giving no owner, ticked parts only, held hands skipped, and no hand ever checked for replays; and what live identification asks of `verify_modality()` (a near copy matches, an exact copy is refused, the command line still refuses a near copy).
- `gui/tests/test_live_view_hands.py` (24, new) and `gui/tests/test_live_view.py` (11 added): the window object made without building its widgets, with the canvas, log and tables replaced -- searches only while a hand part is ticked, on a worker thread taken up by the next frame; the drawing asks for a ring, a line to each tip, a tag and a line per reading; hands never stop the faces; a hand never starts a profile, adds every reading by print and only the missing ones by position, saves nothing when flagged, ambiguous or with no vault open, and is throttled. These need Tk and skip without it; run against a stand-in for Tk all 49 of the two files pass.
- `biometrics/tests/test_live_identify.py` (1 added, stand-ins updated), `biometrics/tests/test_unknown_faces.py` (stand-in updated), `biometrics/tests/test_experimental_modalities.py` (six readers are camera-readable, 44 need a device): the existing stand-ins for `verify_modality()` now accept `near_copies`, and one test asserts Live View passes `near_copies=False`.
- Deliberate breaks: twelve of `hand_finder.py`, nine caught. The three that survived were a silhouette cut below the palm (redundant: the canvas already ends just past it), a palm crop mirrored every time (a crop mirrored the same way each time matches itself: KI-062), and the levelled webbing between the fingers, which was then measured and removed because it lowered the hand-shape score (same hand matched 23 of 30 with it, 30 of 30 without). Of eight breaks of `identify_hands()` and its replay rule one was missed at first (using only one of a profile's two readings) and a test was added; seven breaks of the Live View hand logic were all caught.
- Drawn-hand trial (ten people, three turns, places and distances each, fixed seed): all 30 pictures read; the fingers' direction was within 1 degree (mean 0.44); palm print matched the same hand in 29 of 30 comparisons and a different hand in 3 of 405; hand shape 30 of 30 and none of 405; the two combined by `fusion.fuse`, as Live View decides, 29 of 30 and none of 405. A face and a hand in one picture: the real `find_faces()` box was left out, the hand was found and given to the single face beside it, given to nobody when between two faces, and a face alone gave no hand.
- Fast suite, this tree outside its `95_Tooling` archive, run beside an untouched 1.55.0 tree: 1,332 tests ran (1,228 before): 5 failures, 201 errors and 114 skips (79 before). The failing and erroring tests are the identical list in both runs and all need the linked `97_Encryption/v4` or the tree inside its archive. Of the 104 added tests, 69 run here and pass; the other 35 are the Live View tests above, which need Tk and skip. A first run of this tree found ten existing tests in `test_live_identify.py` and `test_unknown_faces.py` erroring, because their stand-ins for `verify_modality()` did not accept the new argument, and one catalogue count and one misplaced test decorator of my own; those were fixed and the suite run again.
- Not run: the desktop on a display, so the hand overlay, the worker thread's effect on the preview rate, the tables and the picture-keeping step of hand enrolment are exercised only against a stand-in for Tk; a real camera, a real hand, real light or a moving hand (KI-060); anything that needs `97_Encryption/v4`, including real sealed hand templates and pictures; a palm print enrolled from a scanner and read by the camera (KI-062); Python 3.14. The suite was run on Python 3.12.

---

## [1.55.0] - 2027-01-01 - Official Sealed Pictures on Profiles, a Photos Window with Numbered Folders, and `photos` Commands

This release lets a profile keep the pictures behind its templates, encrypted, and shows them back as one folder per part with the pictures numbered in the order they were taken -- `ear-1`, `ear-2`, `ear-3` -- under the profile's name. A picture is sealed with the keyring's master key as an attachment on the profile's own record, exactly as a template is, and the original file is never moved, changed or deleted. Double-clicking a profile, on the Biometrics tab or in the Automatic Profiles window, opens its Photos window; `photos list` and `photos export` do the same from the command line.

Keeping pictures is off until a lab turns it on, like every other automatic-profile switch: the new `keep_pictures` setting, the "Keep a sealed (encrypted) copy of each photo" box in the Automatic Profiles window, or `--keep-pictures` for one `enroll` or `auto-profiles`. With it off, `enroll`, automatic profiles and every stored format behave exactly as in 1.54.0. Live View keeps the crops of the faces it follows as it always has.

The record format, the attachment format, templates, thresholds, readers and the keyring are unchanged. Pictures are ordinary attachments named `pic-<part>-<date>-<time>-<n>.<ext>`, so an older version opens a record that holds them and lists them as attachments; nothing is migrated. The settings file gains one key, `keep_pictures`; an older version ignores it and, if it saves the settings, drops it. Exporting is the one time a picture is written unencrypted, and the files say so. This release does not move pictures out of the record file (KI-058), does not change how Live View names or keeps its own pictures (KI-059), and does not add deleting or moving single pictures.

One behaviour changes for existing users: double-clicking an identity on the Biometrics tab now opens its Photos window instead of the Inspect summary. Inspect is still its own button.

### Added
- `biometrics/engine/photo_library.py`: the picture library. `keep_picture()`, `keep_files()` and `keep_sources()` seal pictures onto a profile; `list_parts()`, `find_picture()`, `count_pictures()` and `library_bytes()` read it; `open_picture()`, `preview_pgm()` and `export()` open pictures; `tree_rows()`, `parse_row_id()`, `part_of()`, `summary_lines()` and `export_notice()` serve the window and the commands. A part keeps its newest `PHOTOS_PER_PART` (40) pictures, a picture above `MAX_PICTURE_BYTES` (2 MiB) is not kept, a profile holds at most `MAX_LIBRARY_BYTES` (64 MiB), the same picture is never kept twice for a part, and only `PICTURE_EXTENSIONS` are listed or written. Labels are worked out from capture order each time, so nothing is renamed or re-sealed when a picture is removed.
- `biometrics/app.py`: `photos list [ID_OR_NAME]` and `photos export ID_OR_NAME OUTPUT_DIR [--part PART ...]`, for enrolled identities and automatic profiles, found by id or exact name. Export writes `<folder>/<profile name>/<part>/<part>-<n>.<ext>`, refuses a folder that already holds the profile's folder with something in it, and writes nothing besides the pictures. `enroll` and `auto-profiles` gain `--keep-pictures` and `--no-keep-pictures` (not together).
- `gui/widgets/photo_library_window.py`: `PhotoLibraryWindow` and `open_photos()`. Folders per part with counts, pictures under them, a preview of the selected picture (decoded by this tool and handed to Tk as a grey PGM), Export All, Export This Folder, Refresh.
- `biometrics/engine/profile_storage.py`: the `keep_pictures` setting (`DEFAULTS`, `FLAGS`), false until turned on.
- `gui/tabs/tab_biometrics.py`: `unlocked_key()`, the Photos... button, and the picture-keeping step of Enroll when the setting is on. `gui/widgets/auto_profiles_window.py`: the `keep_pictures` checkbox, a double-click on a profile, and a Photos... button.
- `docs/KNOWN_ISSUES.md`: KI-058 (a profile's pictures live inside its record file) and KI-059 (camera pictures from before 1.55.0 are not in exact capture order). `biometrics/README.md`: "Pictures on a profile".

### Changed
- `biometrics/engine/auto_profiles.py`: `apply()` takes `keep_pictures` (default `False`). With it, each photo among a person's files is also sealed onto the profile it is filed under, whether the profile is new or existing; a paused profile keeps nothing; a picture left out is reported in the returned lines. `profile_storage.apply_sync()` passes the setting through (`False` when absent). With `keep_pictures` false the report lines and saved records are exactly as before.
- `biometrics/app.py`: `enroll` and `auto-profiles` seal pictures when `--keep-pictures` is given or the setting is on, and not when `--no-keep-pictures` is given; with neither flag and the setting off they are unchanged.
- `gui/tabs/tab_biometrics.py`: double-clicking an identity opens the Photos window (it opened Inspect); Inspect remains a button.
- `biometrics/tests/test_profile_storage.py`: the `apply()` call it pins now includes `keep_pictures` (`False`).
- `version.py`: 1.54.0 to 1.55.0.

### Tests
- `biometrics/tests/test_photo_library.py` (62 tests, 2 of which need the real encryption library and are skipped without it): stored names are read and made as defined, including the `merged-` prefix and only picture extensions; pictures are numbered per part in capture order whatever order they were kept in; the same picture is not kept twice; a part keeps its newest 40; an oversized picture, a non-picture and a profile over its byte limit are refused; files that are not pictures are skipped without a note however large, and a missing, unreadable or oversized picture is noted while the rest carry on; camera pictures from before 1.55.0 list first and are numbered with the rest; unrelated attachments are never listed; a picture opens only under its own name, profile and key; a merge of two profiles keeps every picture in time order and a shared name survives as `merged-`; an export writes exactly `<name>/<part>/<part>-<n>.<ext>` and nothing else, owner-only, refuses a non-empty folder and a wrong key, turns a device name, a slash or an empty name into a safe folder name, and cannot write outside its folder; previews shrink by whole steps and refuse what cannot be decoded; tree rows come out parents first and read back as a part or a picture; and `auto_profiles.apply()` and `profile_storage.apply_sync()` keep photos only when asked, never for a paused profile and never twice, with the report lines unchanged when off. Everything but the two skipped tests runs against an in-memory stand-in for the sealing that binds each picture to its profile, name and key.
- `biometrics/tests/test_photos_command.py` (20 tests, new): `photos list` and `photos export` through the command functions with the keyring, stores and sealing stood in -- lookup by id or exact name in either store, an unknown or shared name refused in words, the exported tree and files, the "not encrypted" notice, each refusal as a plain error; `enroll` keeps nothing by default, keeps with `--keep-pictures` or the setting, and `--no-keep-pictures` overrides the setting; the originals are untouched; the parser accepts the new commands and refuses both keep flags together.
- `biometrics/tests/test_profile_storage.py` (7, one updated): it still requires every setting to be off until turned on, and now pins `keep_pictures` to `False` in the `apply()` call.
- Six deliberate breaks of `photo_library.py` (no time ordering, no duplicate check, no per-part limit, export into a non-empty folder, an unrestricted extension, no device-name guard) were each caught by the tests.
- Fast suite, this tree outside its `95_Tooling` archive, run beside an untouched 1.54.0 tree: 1,228 tests (1,146 before), 5 failures, 201 errors and 79 skips (77 before). The failing and erroring tests are the identical list in both runs and all need the linked `97_Encryption/v4`; the 82 added tests pass, apart from the 2 skips.
- The Photos window class was also driven against a stand-in for Tk: its title carries the profile's name, folders list with numbered pictures, a selected picture becomes a PGM preview, a locked keyring and a Tk image error each show a message, export of everything or one folder writes the expected tree, a taken folder shows the refusal, and Refresh picks up new pictures. The three changed desktop modules import, and the tab's `unlocked_key()` and `_open_photos()` and the Automatic Profiles window's `_open_photos()` behave as described. These were not kept as tests: the stand-in is not Tk.
- Not run: the desktop on a real display, so the Photos window's layout, the double-click that opens it, the Photos... buttons, the preview of a PGM through Tk's `PhotoImage`, the checkbox and the picture-keeping step of Enroll are unverified; anything that needs `97_Encryption/v4`, including the real sealing of pictures, the two skipped tests, record sizes and timings with real sealed pictures, and a merge through real sealed templates; `auto-profiles --keep-pictures` through the command (its `apply()` is tested); Live View, whose picture naming is unchanged; Python 3.14. The suite was run on Python 3.12.

---

## [1.54.0] - 2027-01-01 - Official Hardened Verification, Replay and Attack-Screen Checks, and Spoof Trials for Every Biometric

This release closes the ways the verification path could be made to accept more attempts, or a copied capture, than it should, and adds a command that tries those tricks on every biometric, in Official only.

Records, templates, thresholds, readers, capture plans and stored data formats are unchanged, and existing identities open as before. `data/verification_attempts.json` keeps its format: a file written by 1.53.1 is read as it was. What changes is behaviour at the edges. A verification is now counted before it is judged, so the desktop's Verify also locks an identity out after five attempts without a match. A probe that scores 0.998 or more against a stored capture is refused as a replay with `--reject-replays` (always on above `standard` clearance), where 1.53.1 refused only one whose features were exactly equal. Above `standard` clearance, `--allow-static`, `--skip-attack-check` and a threshold below a modality's default are refused. A comparison score that is not a number from 0 to 1 is refused, where a NaN score used to count as a perfect match in a combined decision.

No encryption, key or storage format is touched. LTS-2028 is not affected.

### Added
- `biometrics/engine/spoof_trials.py`: `run(modality_names, people, captures, seed, workers)` and `summary_lines(report)`. For each of the fifty biometrics it makes synthetic people and tries the enrolled capture again; copies altered a little more each time (brightness steps and noise for pictures and video, nudged samples and gain for audio, nudged numbers for tables); a blend of two people against each of them; an empty probe; a capture of another modality with the same file type; for the eight screened camera modalities a screen replay, a halftone print, a wide-spacing grid and a grid over a quarter of an enlarged picture; and the comparison itself (range, self-score, symmetry). Findings that must never succeed are defects; the rest, such as the zero-effort false-accept rate, morphs above the threshold and the smallest alteration that passes as a fresh capture, are measurements.
- `biometrics/app.py`: `spoof-trials [--modalities NAME ...] [--people N] [--captures N] [--seed S] [--workers W] [--report-json PATH]`; exit code 1 if there is any defect.
- `biometrics/engine/verification.py`: `verify_guarded(guard, record, probe_sources, master_key, **options)`, the one entry point the command line and the desktop verify through; `is_replay()`, `REPLAY_SCORE` (0.998) and `NEAR_COPY_EXEMPT` (face and finger vein), beside the existing `REPLAY_EXEMPT`.
- `biometrics/engine/attempt_guard.py`: `AttemptGuard.begin()` and `finish()`, `LOCK_WAIT_SECONDS`, `STALE_LOCK_SECONDS`.
- `biometrics/config/settings.py`: `ATTEMPT_FILE_NAME`, the attempt record's name, shared by the command line and the desktop.
- `docs/KNOWN_ISSUES.md`: KI-055 (the replay check catches a stored capture and slightly altered copies only), KI-056 (the spoof trials use synthetic people and synthetic attacks only) and KI-057 (the attack screen misses faint patterns and covers eight modalities only).

### Changed
- `biometrics/engine/attempt_guard.py`: an attempt is charged before it is judged. `begin()` takes the lock file beside the state file, refuses a locked identity and writes the attempt down as a failure in one step; `finish()` erases it when the attempt matched. `record()` is removed; its callers use `begin()` and `finish()`. A state entry holding a lockout time or failure time that is not a finite number, a count that is not a small whole number, or a shape that is not the expected one, locks that identity with `seconds_left` None instead of raising or being ignored. A lock that cannot be taken within 10 seconds refuses the attempt; one older than 30 seconds, left by a killed process, is removed. The state file's format string and entry layout are unchanged.
- `biometrics/engine/verification.py`: `verify_modality()` refuses a comparison score that is not a number from 0 to 1 (`VerificationError`). `reject_replays` refuses a probe whose features equal a stored capture's or that scores 0.998 or more against it, not only an exact match; DNA stays exempt, and face and finger vein are refused for an exact copy only, because their genuine recaptures scored up to 0.99987 and 0.9976 in the trials, too close to an altered copy for any line to separate them (KI-055). `verify_identity()` above `standard` clearance raises `VerificationError` for `allow_static`, `skip_attack_check`, or a threshold below the default or not finite; a higher threshold is always allowed.
- `biometrics/engine/fusion.py`: `fuse()` raises `FusionError` for a result whose score is not a number from 0 to 1 or whose threshold is not above 0 and at most 1. `margin()` still clamps for direct callers.
- `biometrics/features/presentation_attack.py`: spacings of 2 to 16 pixels are searched (was 2 to 8), and a picture larger than `MAX_SIDE` is assessed on its centre and its four corners, at full resolution, keeping the highest score (was the centre only). `PATTERN_THRESHOLD` (0.45), the eight `CHECKED_MODALITIES` and the scoring of a single 192-pixel square are unchanged.
- `biometrics/app.py`: `verify` goes through `verify_guarded()`; the warning before a lockout and the lockout message are unchanged, and `REPLAYED` wording now says a stored capture or a copy altered too little to be a new one.
- `gui/tabs/tab_biometrics.py`: Verify goes through `verify_guarded()` on the same attempt record as the command line. It still verifies at `standard` clearance with replay refusal off (KI-031, KI-034).
- `docs/KNOWN_ISSUES.md`: KI-034 is narrowed to the replay refusal the desktop still lacks. `biometrics/README.md`: the repeated-attempts section is rewritten and a "Trying to fool the readers" section is added.
- `version.py`: 1.53.1 to 1.54.0.

### Fixed
- Attempts started together all passed the lockout check before any was counted, so any number of verifications could run against one identity at once. They are now charged one at a time; sixty started at once let exactly five through.
- A verification that was stopped after it had produced its score was never counted, which let an attacker read scores without limit. An attempt that never reaches `finish()` now stays counted.
- A NaN score counted as a perfect match in a combined decision (`margin()` returned 1.0 for it); an infinite or out-of-range score was silently clamped. Both are refused.
- A stored capture with a few samples nudged, or every number in a table nudged in its last digit, scored 1.0 or close to it against the enrolment and passed `--reject-replays`, because only exact equality of the features was refused. With the 1.53.1 rule restored, the new trials report such copies of heart sound and saliva as matched and not refused; they are refused now. Face and finger vein remain exact-copy-only (KI-055).
- A grid at a spacing above 8 pixels, and a grid over only part of a picture larger than 192 pixels, scored as if it were not there and passed the attack screen.
- `--allow-static`, `--skip-attack-check` and a lowered `--threshold` were accepted with `--clearance elevated` and `high`, which removed the checks those levels rely on.

### Tests
- `biometrics/tests/test_attempt_guard.py` (9 to 38): a fake clock for lockout timing; sixty threads starting an attempt at once let exactly five through; an attempt that never finishes stays counted; a damaged file, a non-numeric or non-finite time, a count out of range, a wrong shape and a lock that cannot be taken each refuse instead of resetting, and one damaged entry does not lock others; a stale lock is removed; a state file in the 1.53.1 layout is still read; the replay line sits between genuine recaptures and altered copies and is a boundary; face and finger vein are exact-copy-only; NaN, infinite, out-of-range, boolean and `None` scores are refused by `verify_modality()` and `fuse()`; above `standard` clearance the liveness gate, attack screen and default thresholds cannot be loosened; `verify_guarded()` counts a miss, clears on a match, locks after five, counts a `VerificationError`, costs nothing for an unreadable probe and refuses a repeated file.
- `biometrics/tests/test_verify_command.py` (8, new): the `verify` command's exit codes, the two-attempts-left and one-attempt-left warnings, the lockout message, a match resetting the count, a repeated file refused as `REPLAYED PROBE`, replay refusal switched on above `standard` clearance, the clearance refusals, and an unreadable probe costing no attempt, with the sealed store, keyring and report folder replaced.
- `biometrics/tests/test_spoof_trials.py` (28, new): a run over tables, audio, pictures, video and DNA finds no defects and repeats from its seed; the trials catch an exact-only replay rule, a replay line that refuses genuine recaptures, a reader that accepts an empty or foreign file, a score out of range, a capture that does not match itself, and an attack screen that misses; bad parameters are refused before anything is made; every modality and file type has alterations and a foreign probe; a table's measurement numbers are nudged and its labels and flags are not; the command prints, exits 1 on a defect and writes its report.
- `biometrics/tests/test_presentation_attack.py` (6 to 10): grids at spacings 9, 10 and 12 are flagged for all eight screened modalities; a grid over a quarter of an enlarged picture is flagged and a clean enlarged picture is not; a grid over either half of a large picture is flagged; the score is the highest over the squares looked at.
- `spoof-trials --people 6 --captures 3` over all fifty biometrics: 4,529 trials, 0 defects. Across them no empty or foreign probe matched; no genuine recapture was refused as a replay; the eight screened modalities flagged none of their 48 genuine pictures and caught all 120 attacks (lowest pattern score 0.568, threshold 0.45); the smallest alteration of a stored capture scored at least 0.9990 and was refused for every modality the replay check applies to; the highest score between two captures of one person was 0.9949 outside face (0.99987) and finger vein (0.9976). Measurements, not defects: a copy altered more than the smallest step still passed as a new capture for 21 of the 49 modalities the replay check applies to (KI-055); a blend of two people scored above the threshold against both for 14 modalities, for palmprint and knuckle in all six trials (KI-056); ten modalities let through 2 to 19 of 60 zero-effort impostor attempts, eye movement 19 (KI-054).
- A first full run with the replay line at 0.998 for every reader refused 2 of 12 genuine face recaptures as replays and reported four tables whose "smallest alteration" had moved wavelengths, positions and button states instead of measurements. Face and finger vein were made exact-copy-only and the alteration now moves only measurement numbers; a second run over those modalities and the other tables, 8 people x 4 captures, found 0 defects.
- Fast suite with this tree outside its `95_Tooling` archive: 1,146 tests ran (1,077 before), with the same 5 failures, 201 errors and 77 skips as before the change; every failure and error is a test that needs the linked `97_Encryption/v4` or the tree inside its archive, and the list of failing tests is identical. The 69 added tests pass.
- Not run: the desktop tests and the Verify dialog itself, which need a display (`gui/tabs/tab_biometrics.py` compiles and shares `verify_guarded()` with the tested command line); any test that needs `97_Encryption/v4`, including a real enrolment and verification through the sealed store; any reader on a physical camera, scanner, microphone or sensor (KI-036); real screen replays, prints, masks or morphs; Python 3.14; the suite was run on Python 3.12.

---

## [1.53.1] - 2026-12-30 - Official Chewing Reader Claim Corrected and Process-Independent Trial Tests

This release corrects what the tests claim about the chewing pattern and makes the connection-trial tests independent of how a Python starts worker processes, in Official only.

1.52.0 and 1.53.0 listed the chewing pattern among the readers that keep synthetic people fully apart. That came from a small sample. With the people the pipeline tests use, two of them scored 0.895 against each other, above the reader's 0.86 threshold, and the full test suite with the linked encryption library failed on it. The reader, its templates and its threshold are unchanged; what changes is the claim. Measured on 16 synthetic people with 2 captures each, chewing made no false rejects in 16 genuine comparisons and 28 false accepts in 480 impostor comparisons (5.8%) at 0.86, and other draws of people gave 0% to 13% false accepts, so it separates people most of the time, not always. It stays experimental with its small fusion weight.

Records, templates, thresholds, capture plans and the other readers are unchanged. LTS-2028 is not affected.

### Changed
- `biometrics/tests/test_experimental_modalities.py`: chewing is no longer in `CLEAN`, the readers that must keep every synthetic person apart. It is in the new `APART_MOSTLY` group and checked by `test_chewing_error_rates_stay_bounded`: over 16 people with 2 captures each, at most 15% false rejects and 10% false accepts at its threshold, and genuine scores averaging at least 0.15 above impostor scores.
- `biometrics/tests/test_connection_trials.py`: the test of `run_many()` no longer starts a process pool, because the default start method differs between Python versions and systems. It checks that a seeded run repeats, that parts of a run merge to the right totals, and that `run_many()` runs several biometrics in order with one worker.
- `biometrics/capture/connection_trials.py`: `run_many()` with `workers` above 1 always uses the `spawn` start method, so `connection-trials --workers N` behaves the same on every system and Python version.

### Tests
- The fast suite with the linked `97_Encryption/v4` ran 1,105 tests before this change with one failure, the chewing check above, and 76 skips (desktop tests that need a display). After it the chewing, experimental-modality and connection-trial tests pass; `connection-trials --workers 2` was run on voice and face (2,000 trials each, no wrong outcome).
- Not run: the desktop tests that need a display (`test_capture_dialog`, `test_tab_hardware` and the other Tk tests) and Python 3.14; the suite was run on Python 3.12.

---

## [1.53.0] - 2026-12-30 - Official Connection Trials for Every Biometric, Stricter Sensor Lines, and Plain Row Names

This release measures how reliably each biometric's connection code delivers data, fixes the two ways the sensor-lines driver could accept bad data that the measurement found, and removes the asterisk from experimental rows, in Official only.

Records, templates, thresholds, readers and capture plans are unchanged. The sensor-lines driver now refuses two inputs it used to accept: a scan that stops before its `end` line, and a line whose number of values differs from the first line's. Instruments that send no end line use the new `until=quiet`. LTS-2028 is not affected.

### Added
- `biometrics/capture/connection_trials.py`: `run(modality, trials, seed)` sends mock device sessions through the driver each biometric's plan uses, with the same boundary checks as a capture: camera pictures and clips as Brisart Stream frame records, the OpenBCI Cyton driver, the sensor-lines driver, the microphone driver (its winmm or ALSA call replaced by the mock device), touch as Brisart Stream recordings, the on-screen mouse, signature and typing recorders, and the DNA reader's text parser. 90% of trials (`CORRECT_SHARE`) are correct links with everyday noise -- data in random-sized pieces, start-up banners, CR, LF and CRLF line ends, mixed separators, auto-repeated keys, out-of-order pointer events -- and must deliver exactly the data sent. The rest are broken links -- a cable pulled mid-record, a bad or wrong record type, a silent, frozen or garbled device, a camera of the wrong spectrum, a lossy EEG link, a line with the wrong number of values, a muted microphone, too few pointer events, a corrupt DNA export -- and must be refused. Results give the share that connected, the share of correct links delivered, broken links refused, wrong outcomes and silent corruption. `run_many()` spreads trials over processes.
- `biometrics/app.py`: `connection-trials [--modality NAME ...] [--trials N] [--workers W] [--seed S] [--min-rate R] [--report-json PATH]`; exit code 1 if a biometric connects in less than R (default 0.8) of its trials or has any wrong outcome.
- `hardware/sensors/sensor_lines.py`: `until=quiet`, the earlier end-of-scan behaviour, for instruments that send no end line.

### Changed
- `hardware/sensors/sensor_lines.py`: with `until=end`, a scan that goes quiet before its `end` line is refused ("stopped ... without its end line") instead of being kept as if complete. The first line of numbers now fixes how many values each line carries; a later line with one value too many was read as a device timestamp and accepted, and is now refused with its line number.
- `gui/widgets/catalogue_filter.py`: `row_label()` returns the plain name; `EXPERIMENTAL_MARK` and `EXPERIMENTAL_NOTE` are removed. Live View's "Scan for", the Biometrics enroll and verify dialog and the Capture Biometric window list every biometric without an asterisk or note; "Show: Experimental readers" still lists the experimental ones.
- `docs/KNOWN_ISSUES.md` (KI-054), `biometrics/README.md`, `hardware/README.md`: updated for the above.

### Tests
- `biometrics/tests/test_connection_trials.py` (3): 300 trials for each of the 50 biometrics, each connecting in at least 80% with every correct link delivered and no wrong outcome; a seed repeats; work split over two processes adds up; a driver made to round its values is caught as silent corruption.
- `biometrics/tests/test_acquire.py`: every plan's suggested connector is now built; the 34 that search this computer for a camera or stream report that none is attached.
- Before the fixes, 2,000-trial runs found broken links accepted for bioimpedance, saliva and skin spectrum (scans cut short) and for pulse wave, ECG, grip pressure, breath and body odour (a line with one value too many). After them, a run of 1,400,000 trials -- 100,000 each for bioimpedance, blink pattern, body odour, body proportions and brainwaves, 20,000 each for the other 45 biometrics -- had every biometric connecting in 89.53% (tongue_print) to 90.32% (palmprint) of trials, every correct link delivered, every broken link refused, and no wrong outcome or silent corruption.
- Full suite under pytest: 807 passed, 77 skipped, 693 subtests passed. Every one of the 239 failures and 40 setup errors stops at the missing `97_Encryption/v4` or, for 3 link tests, at the tree not sitting inside its `95_Tooling` archive folder.
- Not run: 1,000,000 trials per biometric (about 50 million in all, several hours on one core here; `connection-trials --trials 1000000 --workers N` runs it); any driver against a physical device; the desktop window on a display.

---

## [1.52.0] - 2026-12-30 - Official Capture Plans and Brisart Drivers for Every Biometric, and the Chewing Pattern

This release gives every biometric a way to be captured from its device, in Official only. Each of the fifty biometrics now has a capture plan -- what the person does, the device, the connector Identity Tools drives, and what the capture must contain -- and one command and one desktop window run it. Brisart's own drivers are added for the devices that had none: an OpenBCI Cyton EEG board, sensors that send lines of numbers over a serial port or the network, and the computer's microphone. Mouse movement, signatures and typing rhythm are recorded by Identity Tools itself. The chewing pattern, read from a clip of someone eating, is added as the thirty-first experimental biometric.

Records, templates, thresholds and the readers of the forty-nine existing biometrics are unchanged, and existing identities open as before. An identity enrolled with the chewing pattern cannot be opened by an older release (KI-023). The `record` command keeps its options and now captures any biometric, not only CSV recordings; `--stream` and `--connector` are no longer required, and without them the plan's own connector is used. Its output line is worded differently. LTS-2028 is not affected.

### Added
- `biometrics/capture/plans.py`: `PLANS`, one capture plan per catalogue entry (the module refuses to import if they differ), with method (`picture`, `clip`, `recording`, `sweep`, `sound`, `on_screen` or `import`), the steps the person and operator follow, the suggested connector and its settings, the spectrum a camera must have (near-infrared for the four vein biometrics, thermal for the face heat map), seconds, frames a second, least sample rate and CSV columns. `how()` prints a plan; `connector_text()` gives its connector as one editable line.
- `biometrics/capture/acquire.py`: `acquire(modality, connector, output)` runs a plan. Pictures keep the sharpest of several frames (reduced to at most 1280 pixels a side); clips keep the camera's timestamps; recordings are checked for modality, columns and sample rate and written with the plan's column names; sounds become 16-bit WAV at the rate their timestamps give. Every item passes `BoundaryGuard` first, and the capture is kept only if the modality's reader and `capture_quality.assess()` accept it; otherwise nothing is left at the output path. `connector_for()` builds the plan's connector, gives the sensor drivers the plan's length, and applies overrides.
- `biometrics/capture/behaviour_recorder.py`: `PointerRecorder` (mouse movement as `t_ms,x,y,buttons`; signature as pen-down strokes with `pressure` 1 and 0 at each lift), `KeystrokeRecorder` (`key,down_ms,up_ms`, ignoring auto-repeat and keys released without a press), `key_name()`, `TARGETS` and `PHRASE`. Each save is checked by the reader and deleted if refused.
- `hardware/sensors/openbci_cyton.py`: `CytonSampleSource` (built-in connector `openbci-cyton`) opens the dongle's port at 115200 baud, stops any running stream, starts streaming with `b`, decodes the 33-byte packets (`decode_packets()`: header 0xA0, sample number, eight 24-bit channels, footer 0xCn), converts counts to microvolts at the default gain of 24, keeps the chosen channels (`parse_channels()`), places each sample by its sample number so dropped packets keep their real spacing, refuses a recording with more than 5% lost, and sends `s` on close.
- `hardware/sensors/sensor_lines.py`: `SensorLineSampleSource` (built-in `sensor-lines`) reads lines of numbers from a serial port or `tcp://HOST:PORT`, skips banner lines, adds time from `rate` or the computer's clock when the device sends none, converts device milliseconds, stops after `seconds` or, for sweeps, at an `end` line or when the device goes quiet, sends optional `start` and `stop` commands, and refuses a line with the wrong number of values by its line number. `parse_line()` is public.
- `hardware/audio/sound_card.py`: `MicrophoneSampleSource` (built-in `microphone`) records 16-bit mono through winmm on Windows or ALSA on Linux, for voice, heart sounds and the ear-canal echo, playing `click_train()` through the sound output for the echo. Silence is refused; other systems are told to import a WAV file.
- `hardware/connectors/serial_port.py`: `open_port(port, baud, writable)` gives drivers a raw port with timed reads and writes; the Windows port can be opened for writing and its `read()` takes a timeout.
- `gui/widgets/capture_dialog.py`: the **Capture Biometric...** window on the Hardware tab: the fifty biometrics under the Show / Area / Sort / Search bar, the chosen one's plan, an editable Connector box, a save folder, and Capture (from the device, on a background thread), Start Recording (a pad with ten targets to click, a box to sign in with a Done button, or the phrase to type) or Import File... (DNA). Files are named `<biometric>-<n>` and never overwrite.
- The chewing pattern: `experimental_signal_features.extract_chewing()` reads the left and right halves of the jaw band of a BRVID clip and describes the chewing rate and the shape of one chew (`periodic_profile`, 0.5-3 Hz), which side moves more, how regular the chews are, and the share of the clip spent pausing; `experimental_samples.write_chewing()` makes synthetic eaters with their own pace, favoured side and swallowing pauses. It is registered in the catalogue (Face & head, video, camera), the identity record, capture-quality video checks, fusion (weight 0.25, face group), folder-name hints (`chewing`, `chew`, `eating`) and `--chewing` for `enroll`, `verify` and `quality`. Threshold 0.86, at the equal-error point on 8 synthetic people x 3 captures.
- `hardware/connectors/loader.py`: built-in names `openbci-cyton`, `sensor-lines` and `microphone`; `columns`, `start`, `stop`, `channels`, `device`, `modality`, `until` and `time_unit` always stay text.

### Changed
- `biometrics/app.py`: `record OUTPUT --modality NAME` captures any biometric through `acquire`; without `--stream` or `--connector` it uses the plan's connector with `--connector-arg` overriding its settings, and `--how` prints the plan. A refused capture leaves no file and exits with code 2.
- `gui/tabs/tab_hardware.py`: a Capture Biometric... button opens the new window on the last save folder and remembers where captures are saved.
- `biometrics/README.md` and `hardware/README.md`: the experimental biometrics, capture plans and sensor drivers are described.

### Tests
- `hardware/tests/test_sensors.py` (12): Cyton packets built byte by byte, with junk, a bad footer and split packets; microvolt scaling and sign; channel choices; a five-second recording through a stand-in port and the boundary, with the start and stop commands; a two-sample gap kept and a large loss refused; a silent board reported; sensor lines with banner lines, rate-added time, device milliseconds, an `end`-terminated sweep, a wrong value count, bad settings, and a sensor on a loopback TCP socket.
- `hardware/tests/test_sound_card.py` (5): the click train, 16-bit conversion, the WAVEFORMATEX and WAVEHDR layouts, argument limits, the recording's shape with the platform call replaced, and silence refused.
- `biometrics/tests/test_acquire.py` (10): every biometric has a plan whose method matches its catalogue kind and whose connector is built in; plan columns match the readers' files; the suggested connectors build. Stand-in devices capture face, toe print, palm vein (near-infrared) and face heat map (thermal) pictures; chewing, blink and lip-movement clips; pulse, bioimpedance, skin spectrum, grip, body odour and ECG recordings; EEG through the Cyton driver end to end; and voice, heart-sound and ear-echo sounds -- each accepted by its reader. A visible frame for a near-infrared plan, the wrong modality, a 50 Hz ECG and a 16 x 16 face are refused and leave no file.
- `biometrics/tests/test_behaviour_recorder.py` (4): mouse movement, signature and typing saves are read by their readers; merging, time order, auto-repeat and stray releases.
- `gui/tests/test_capture_dialog.py` (3): skipped where Tk has no display, as here. Against a stand-in tkinter the window listed 50 biometrics, showed the EEG plan, saved a pulse recording from the synthetic recorder, refused a wrong modality and a malformed Connector box, and saved typing, signature and mouse-movement recordings from generated events.
- `test_experimental_modalities.py`: 50 entries, 31 experimental, 46 that need their own device; chewing joins the readers that keep the synthetic people fully apart. `test_new_modalities_119.py`: 50 names.
- Chewing on 6 synthetic people not used to set the threshold, 2 captures each: no false rejects in 6, no false accepts in 60. Synthetic only.
- Full suite under pytest: 804 passed, 71 skipped, 604 subtests passed. Every one of the 239 failures and 40 setup errors stops at the missing `97_Encryption/v4` or, for 3 link tests, at the tree not sitting inside its `95_Tooling` archive folder.
- Not run: any driver against a physical device -- no Cyton board, serial sensor, sound card, near-infrared or thermal camera was connected; the winmm and ALSA calls; the desktop window on a display; the chewing pattern on real people.

---

## [1.51.0] - 2026-12-30 - Official Thirty Experimental Biometrics and a Filterable Catalogue

This release gives the thirty planned identifiers working readers and replaces the long single list of biometrics with one catalogue that can be filtered and sorted, in Official only.

Each of the thirty can now be enrolled, verified, fused, sample-generated and quality-checked like the nineteen established modalities, from a picture, WAV recording, BRVID clip or CSV recording. They are marked experimental: their thresholds were set on synthetic people, not measured on real captures, and their combined-score weights are kept small. Fourteen separate the synthetic people completely; eye movement does not separate them at all (KI-054). Live View still reads only the face, brows and eyelids, iris and pupil, and ears from the camera; the other forty-five are read from files on the Biometrics tab.

Records, templates and thresholds of the nineteen established modalities are unchanged, and existing identities open as before. An identity enrolled with an experimental modality cannot be opened by an older release (KI-023). LTS-2028 is not affected.

### Added
- `biometrics/engine/catalogue.py`: one entry per biometric (49) with its label, body area (`CATEGORIES`: Face & head, Eyes, Hands & fingers, Feet, Veins & blood flow, Body, Body signals, Chemistry, Voice & behaviour), file kind, what it reads, the device that captures it, whether it is established or experimental, and whether Live View reads it from the camera. `view(show, category, sort, text)` filters and orders the list; `grouped()` puts it under headings. The engine registry, identity record, preferences, file pickers, folder sorting and both desktop lists take their names from here, and `modalities.py` refuses to import if its registry and the catalogue disagree.
- `biometrics/features/experimental_image_features.py`: a texture reader (soft gradient-direction histograms over a grid of cells plus a coarse brightness grid, after local normalisation) for toe prints, footprints, lip and tongue prints, nail beds, back-of-hand, wrist, retina and eye-white veins, eyebrow shape, face heat maps, skin texture, teeth, and scars, marks and tattoos; and a silhouette reader (body width and centre in 32 bands, divided by height) for body proportions and posture.
- `biometrics/features/experimental_signal_features.py`: readers for blink pattern, eye movement, lip movement and face pulse (BRVID clips); heart sounds and ear-canal echo (WAV); and pulse wave, EEG, grip pressure, bioimpedance, skin spectrum, mouse movement and touch (CSV). `periodic_profile()` describes a repeating signal by its rate and the size and phase of each harmonic relative to the first, so the shape of a beat is compared whatever moment the recording started; `welch_bands()` gives averaged band powers for EEG and grip tremor. Body odour uses the existing electronic-nose reader (`breath_features`). `COLUMNS` lists each CSV's expected header. Every comparer is wrapped by `guarded()`: templates of different lengths, non-numbers, non-finite or overflowing values score 0.0 and scores stay in [0, 1].
- `biometrics/samples/experimental_samples.py`: deterministic synthetic captures for all thirty, added to `sample_generator.SAMPLE_FILES` and `CAPTURE_FILES`, so `make-samples`, `make-dataset`, `benchmark` and `evaluate` cover them.
- `biometrics/engine/modalities.py`: `is_experimental()`. Thirty thresholds, each set on 8 synthetic people x 3 captures at the midpoint between the lowest genuine and highest impostor score where they separate, otherwise at the equal-error point.
- `gui/widgets/catalogue_filter.py`: a filter bar -- Show (everything, read from this camera, needs its own device or file, established, experimental, or one file kind), Area, Sort (by body area, by name, by file kind, established first), Search and Clear, with a "showing N of 49" count -- and `place_rows()`, which lays rows out under headings and hides filtered rows without losing their ticks or chosen files. Experimental readers carry an asterisk and a note.
- `biometrics/app.py`: thirty `--<modality>` options for `enroll` and `verify`, with help naming each file format.
- `gui/core/constants.py`: `KIND_FILETYPES`, file-picker filters by kind for modalities with no entry of their own.
- `docs/KNOWN_ISSUES.md`: KI-054.

### Changed
- `gui/widgets/live_view.py`: "Scan for" lists all 49 under the filter bar, grouped by body area, with "Tick shown" and "Untick shown". The "Planned" panel is gone. Captions and the capture line take labels from the catalogue.
- `gui/widgets/dialogs.py`: `ModalityPathDialog` (Biometrics enroll and verify) puts the 49 file rows in a scrolling list under the same filter bar and headings. A file chosen in a row the filter hides is still used, and the dialog says so.
- `biometrics/engine/fusion.py`: weights of 0.25 for the experimental modalities (eye movement 0.1). Eyebrow shape, face heat, face pulse, blinks, lip and eye movement join the face source group; back-of-hand veins and nail beds join the hand group; body proportions and posture form a body-silhouette group, so readings from one capture are not counted as independent evidence.
- `biometrics/features/capture_quality.py`: the experimental picture, sound and clip modalities get the image, audio and video checks. Ear-canal echo needs 0.05 s of sound, not 0.5 s (`SHORT_AUDIO_SECONDS`).
- `biometrics/engine/auto_profiles.py`: folder and file names choose the experimental modalities ("toe prints", "eeg", "teeth", "tattoo", "mouse", ...), checked before the general words so "toe print" is not read as a fingerprint and "lips" in a clip is lip movement.
- `gui/core/preferences.py`: `SCAN_PARTS` follows the catalogue's body-area order. A saved "Scan for" choice from an earlier release keeps its ticks; the thirty new entries start unticked there until ticked.
- `biometrics/identity/identity_record.py`: `SUPPORTED_MODALITIES` names all 49.

### Removed
- `modalities.PLANNED`; the thirty identifiers are registered modalities now.

### Tests
- `biometrics/tests/test_experimental_modalities.py` (14): the catalogue names the registry's 49 and filters, sorts, groups and refuses unknown choices; every experimental template has its registered length and matches itself; re-captures of each synthetic person score above other people on average for every reader but eye movement; the fourteen clean readers keep 3 new synthetic people fully apart with every genuine score at or above the threshold and every impostor score below it; the quality checks accept every picture, sound and clip; flat and tiny pictures, non-numeric, short, backwards and empty CSVs and too-short clips are refused; folder names choose the right modality. The enrol-verify-reject test of the fourteen through the real pipeline is skipped where the 97_Encryption folder is absent, as it was here.
- Updated for 49 modalities: `test_new_modalities_119.py`, `test_new_modalities_flow.py`, `test_capture_quality.py` (CSV modalities from the catalogue; an unknown modality is now `wing_print`), `test_recognition_accuracy.py`, `gui/tests/test_preferences.py` (body-area order). `test_fuzzing.py` now covers the thirty comparers and passes.
- Full suite (`tests/run_tests.py`) without the linked 97_Encryption folder: 1,071 tests, 757 passed, 68 skipped. All 246 that did not pass need that folder: 241 stop with `EncryptionNotFoundError`, and 5 in `crypto/tests/test_encryption_link.py` check its layout. No other test fails.
- Held-out check on 6 synthetic people not used to set thresholds, 2 captures each (6 genuine and 60 impostor comparisons per reader): 20 of the 30 readers made no errors. False rejects / false accepts: blink pattern 1/11, body odour 0/3, body proportions 0/9, brainwaves 2/11, eye movement 3/16, face heat map 0/4, heart sounds 0/8, lip movement 2/6, mouse movement 1/0, skin texture 0/4, toe prints 0/2.
- The same suite under pytest: 773 passed, 68 skipped, 513 subtests passed; every one of the 238 failures and 40 setup errors stops at the missing `97_Encryption/v4` or, for 3 link tests, at the tree not sitting inside its `95_Tooling` archive folder.
- Against a stand-in tkinter the filter bar was driven through Live View and the enroll dialog: 49 rows, "Read from this camera" shows 4, Feet by name shows 2, a search with no match shows "Nothing matches.", Tick/Untick shown changes only the rows shown, and a file in a hidden row is still returned.
- Not run: the desktop window on a display; any real capture device for the thirty new modalities; the enrol-verify test above.

---

## [1.50.0] - 2026-12-30 - Official Thin Live Lines, Brows and Eyelids Followed, and 30 Planned Identifiers

This release turns Live View's overlay into thin lines drawn only through what is found on the face each frame, follows the eyebrows and upper eyelids, names the periocular part "Brows & eyelids", and lists 30 more ways to identify someone as planned identifiers, in Official only.

It includes 1.49.0 (nose, lips and pupils found on the face), which had not yet been applied to the source tree. The stored modality id stays `periocular`, so existing profiles and templates keep working; only the name shown changes. Records, thresholds and the matcher are unchanged. The 30 planned identifiers have no readers: they cannot be enrolled or matched, and the window says so. LTS-2028 is not affected.

### Added
- `biometrics/engine/face_landmarks.py`: `find_brow()` and `find_lid()` follow each eyebrow and each upper eyelid across the eye, so a raised brow or a squint moves its line. `_dark_line()` is the shared line follower now also used by `find_mouth()`. `BROW_REACH` and `LID_REACH` set how far across the eye they look.
- `biometrics/engine/modalities.py`: `PLANNED`, 30 identifiers with what each reads and what captures it, from toe prints, footprints, lip and tongue prints, nail beds, hand, wrist and eye-white veins, retina, eye movement, blinks, face heat and face pulse, through body odour, skin spectrum and texture, heart sounds, pulse wave, brainwaves and bioimpedance, to teeth, ear-canal echo, lip movement, mouse, touch and grip, body proportions, posture, and scars, marks and tattoos. Each moves into the registered modalities once its extractor is written.
- `gui/widgets/live_view.py`: a "Planned" panel under "Scan for" lists them, greyed out.
- `biometrics/engine/live_identify.py`: `oval_points()` (all or part of an ellipse, used for the face and the outer curve of each ear), `nose_lines()` and `lip_lines()` (open lines in place of closed outlines).

### Changed
- `gui/widgets/live_view.py`: `_draw_person()` draws every part as a 1-pixel line. The face is a fine oval with a small name tag; the brows and lids, the iris rings and pupil dots, the ear curves, the nose bridge and nostril curve, and the lip line with both lip edges are drawn only where they were found this frame. The thick almonds, closed outlines and large captions are gone; one small caption is shown per kind of part. `_find_marks()` also finds the brows and lids.
- The periocular part is shown as "Brows & eyelids" (was "Eye area") in "Scan for", captions, the "Picking up" table and saved picture names (`live-brows_&_eyelids-NN.pgm`).

### Removed
- `live_identify.shape_points()`, `PART_SHAPES`, `eye_outlines()`, `nose_outline()` and `lip_outline()`, replaced by the line functions above.

### Tests
- `biometrics/tests/test_face_landmarks.py`: `BrowAndLidTests` (3): a brow found and followed when raised 10 pixels, the upper lid found above the pupil, no brow on a plain face; 9 pass in all.
- `biometrics/tests/test_live_identify.py`: ovals and ear arcs stay on their ellipse; the nose and lip lines follow what was found.
- Against a stand-in tkinter the 14 Live View tests pass. A drawing run found the pupils, brows, lids, nose and mouth and drew 13 lines, all 1 pixel wide. Finding them took about 30 ms per face per search.
- Not run: a real camera, the desktop window. Brows, lids, nostrils and the lip line are found by darkness; a beard, glasses, fringe or poor light on a real face can hide them, and then no line is drawn.

---

## [1.49.0] - 2026-12-30 - Official Nose, Lips and Pupils Found on the Face

This release makes Live View's nose and lip outlines follow the person's real nose and mouth instead of sitting where a fixed face proportion puts them, marks each pupil, and renames the eye-area part, in Official only.

In 1.48.0 the nose and mouth outlines were placed from the eyes alone, so a face turned to one side, a smile or an open mouth left them where an average face would have them. They are now drawn through what is found in each frame. Records, templates, thresholds and the matcher are unchanged; the nose, lips and pupils are drawn, not identified. LTS-2028 is not affected.

### Added
- `biometrics/engine/face_landmarks.py`: `find_pupil()` (the darkest small spot near each eye), `find_nose()` (the two nostrils, clearly darker than the area round them, and the tip above them), `find_mouth()` (the dark line between the lips followed column by column, its corners, its middle and how far the lips are apart), and `smooth()`. Nothing is returned for a nose or mouth that cannot be seen, so nothing is guessed.
- `biometrics/engine/live_identify.py`: `nose_outline()` (bridge to tip and round each nostril) and `lip_outline()` (upper lip with its bow along the found line, lower lip dropped by the opening; the corners are the line's own ends, so a smile lifts them).
- `gui/widgets/live_view.py`: `_find_marks()` finds the landmarks for each face at each search and moves the drawn ones half way to them. `_draw()` draws the nose and lip outlines from them, the line between the lips itself, and a dot on each pupil inside its iris circle.
- `biometrics/tests/test_face_landmarks.py` (6 tests).

### Changed
- The periocular part is named "eye area" (was "eyes") in captions, the "Picking up" table and saved picture names (`live-eye_area-NN.pgm`); "Scan for" shows "Iris & pupil".

### Removed
- `live_identify.landmark_boxes()`, `lip_waves()`, `mouth_motion()` and `SPEAKING_CHANGE`, and `live_view._watch_mouth()`: the fixed nose and mouth placement and the drawn waves are replaced by the found lip line.
- `gui/widgets/auto_profiles_window.py` and `gui/tests/test_auto_profiles_window.py`, again present in the source tree.

### Tests
- `biometrics/tests/test_face_landmarks.py`: nostrils found and followed when the nose moves 20 pixels, the lip line followed with a smile lifting the corners by about 10 pixels, an open mouth measured, the pupil found at the dark centre, nothing found on a plain face, smoothing.
- `biometrics/tests/test_live_identify.py`: the nose and lip outlines move with what was found; the old wave and mouth-motion test is removed. `test_face_finder.py` drops the fixed nose-and-mouth test.
- Against a stand-in tkinter the 14 Live View tests pass. A drawing run produced the nose and lip outlines, the lip line and both pupil dots. Finding the landmarks took about 20 ms per face per search.
- Not run: a real camera, the desktop window. The synthetic faces have clean features; a beard, moustache or poor light on a real face can hide the lip line or nostrils.

---

## [1.48.0] - 2026-12-30 - Official Multiple Devices, Every Biometric under Scan For, Outlines Instead of Boxes, and Capture Counts

This release lets the Hardware tab keep many devices connected under a limit you set, lists every biometric under Live View's "Scan for", draws parts as outlines with moving lines on the lips while someone talks, shows how many captures each part holds and how many pictures are being taken, and removes the camera still-capture button, in Official only.

Saving still needs an unlocked vault. Records, templates, thresholds and the matcher are unchanged. The command line's frame capture is unchanged. Percentages are matcher scores, not probabilities. LTS-2028 is not affected.

### Added
- `gui/tabs/tab_hardware.py`: Connect works on every selected device (Ctrl- or Shift-click) and the new Connect All on every device found, one after another, up to the device limit. "Device limit" (a number box, 1 to 9999) and "Unlimited" sit beside the options and are remembered as `device_limit` in `gui/core/preferences.py` (`MAX_DEVICE_LIMIT`; 0 means unlimited; 100 by default). `device_limit_from()` clamps what is typed. Reaching the limit is written to the activity list. Disconnect closes every selected device.
- `gui/widgets/live_view.py`: "Scan for" lists all 19 biometrics (`SCAN_LABELS`) in a grid; `gui/core/preferences.py` `SCAN_PARTS` now holds every modality. Face, Eye area, Iris and Ears (`CAMERA_PARTS`) are read from the camera picture; the others are kept for their own devices, and the panel says so.
- `biometrics/engine/live_identify.py`: `PART_SHAPES`, `shape_points()` (oval, almond, nose and lips outlines), `eye_outlines()`, `lip_waves()`, `mouth_motion()` and `SPEAKING_CHANGE`.
- `gui/widgets/live_view.py`: `_watch_mouth()` compares a 16x8 sample of the mouth between searches; while it changes, wavy lines run across the lips.
- `biometrics/engine/enrollment.py`: `capture_count()`. `gui/widgets/live_view.py` shows, under the decision line, pictures saved per second over `PHOTO_WINDOW` (10 s) and each profile's captures per part ("Face 3 of 5"), with `CAPTURE_NOTE` explaining that a part joins a profile from its first readable picture and holds up to 5 captures.

### Changed
- `gui/widgets/live_view.py` `_draw()`: the face is an oval, each eye an almond, each iris a circle, the ears ovals, and the nose and lips their own outlines, in place of rectangles. Only the name tag above the face keeps a filled background. Nose and mouth are drawn only when Face is ticked.

### Removed
- `gui/tabs/tab_hardware.py`: the camera still-capture button. The read button is hidden while a camera is selected and still serves scanners, card readers and instruments.
- `gui/widgets/auto_profiles_window.py` and `gui/tests/test_auto_profiles_window.py`, which were still present in the source tree after 1.47.0 removed them.

### Tests
- `biometrics/tests/test_live_identify.py`: outlines stay inside their box, lip waves move with the phase, mouth motion measures change, each eye gets its own outline (3 new; 18 pass).
- `biometrics/tests/test_add_captures.py`: `CaptureCountTests` (1). `gui/tests/test_tab_hardware.py`: `DeviceLimitTests`, and the read-button tests updated for cameras.
- GUI tests skip here without tkinter. Run against a stand-in tkinter: the 14 Live View tests pass. A drawing run produced the outlines and lip lines, the mouth sample switched to moving only when the picture changed, and Connect All stopped at a limit of 3 and connected all 5 when unlimited.
- Full suite: 753 passed, 66 skipped. Every other failure and error traces to `97_Encryption` not being in the tested tree. Not run: a real camera, the desktop window, or several real devices at once.

---

## [1.47.0] - 2026-12-30 - Official Always-On Live Enrolment, Profile Merging, and Scan For

This release makes Live View enrol automatically with no switch, merges one person's two profiles into one, keeps every picture it takes, adds "Scan for" choices, and removes the Automatic Profiles window and the Restart Camera button, in Official only.

Saving still needs an unlocked vault; with it locked, Live View identifies and draws everything and saves nothing. The record format, matcher and thresholds are unchanged. The `biometrics auto-profiles` command stays for importing folders and for `--purge`. Percentages are matcher scores, not probabilities. LTS-2028 is not affected.

### Added
- `gui/widgets/live_view.py`: `_enrol()` runs for every followed face while a vault is open. A matching face goes into its profile; a face whose closest profile is within `MERGE_MARGIN` (0.15) of its threshold goes into that profile as another view; a face still tied to a profile stays with it; any other unrecognised face starts a new "Profile N" from one capture. This replaces the three-agreeing-captures collector that kept reporting "they do not agree yet".
- `biometrics/engine/enrollment.py`: `merge_identities(target, source, master_key)` folds one profile's templates and attachments into another, re-sealing each for the target's id. A shared modality keeps the target's first capture as its anchor. `gui/widgets/live_view.py` `_merge()` uses it when a face tied to an automatic profile matches a different profile, then deletes the automatic one. Enrolled identities are never deleted by a merge.
- `gui/widgets/live_view.py`: "Scan for" ticks (Face, Eye area, Iris, Ears) choose which parts are identified, drawn and enrolled; remembered as `scan_parts` in `gui/core/preferences.py` (`SCAN_PARTS`, all on by default).
- `gui/widgets/live_view.py`: `face_box_limit()` and `FACE_TALL` (1.3). A face box with no eyes found keeps the last eye-placed box for that person, or is cut to a face's shape, so it no longer stretches over the neck, shoulders or pillow.

### Changed
- `gui/widgets/live_view.py`: `_grow()` saves every picture it takes (face and each ticked part) as a sealed `live-<part>-<n>.pgm` attachment whether or not it improved a template; `PHOTOS_PER_PART` is 40 (was 12). A new profile from which nothing could be enrolled is not kept.
- `biometrics/engine/live_identify.py`: `identify_people()` and `identify_regions()` take `parts` to limit which modalities are identified.
- `biometrics/app.py`: `auto-profiles --sync` is removed with the linked-folder settings it relied on.

### Removed
- `gui/widgets/auto_profiles_window.py` and `gui/tests/test_auto_profiles_window.py`; the "Automatic Profiles..." button, `_auto_profiles()` and `_after_unlock()` in `gui/tabs/tab_biometrics.py`.
- From `gui/widgets/live_view.py`: the Restart Camera button, the automatic-profiles checkbox, the ask-before-saving question (`_ask_to_save`), `_switch_auto`, the unknown-face collectors and `NOT_NOW_SECONDS`. Apply under Camera picture reopens the camera.

### Tests
- New: `MergeIdentitiesTests` in `biometrics/tests/test_add_captures.py` (2), `ScanPartsTests` in `gui/tests/test_preferences.py` (1), and in `gui/tests/test_live_view.py` a close profile taking the face, a tied automatic profile being merged, nothing saved without a vault, and `face_box_limit` (4).
- `gui/tests/test_live_view.py`: 14 pass when run against a stand-in tkinter; skipped under the real runner here because tkinter was unavailable.
- Full suite: 749 passed, 66 skipped. All 278 failures and errors trace to `97_Encryption` not being in the tested tree. Not run: a real camera, the desktop window, and automatic enrolment and merging against real sealed records.

---

## [1.46.0] - 2026-12-30 - Official Live View Auto-Enrolment, Per-Part Boxes, and Video Clip Removal

This release makes Live View enrol every part it reads into the followed person's profile, draws each face part in its own colour only when it was actually read, and removes the video clip recorder, in Official only.

Saving still happens only while a vault is open; with it locked, Live View shows everything and saves nothing. Profile storage, the record format, attachments and the matcher are unchanged. The match percentages are matcher scores, not calibrated probabilities. LTS-2028 is not affected.

### Added
- `gui/widgets/live_view.py`: `_grow()` now enrols the face, the eye area, each iris and each ear of a face tied to a profile, every `GROW_SECONDS`. A part the profile does not have is enrolled with `enrollment.enroll_modality`; a part it has gains a capture through `enrollment.add_captures`, with `CONTINUITY_MARGIN` only while the face is followed but not matched. It now also runs for recognised faces when "Strengthen profiles" is on, replacing the separate `_strengthen()` path.
- `gui/widgets/live_view.py`: `_keep_photo()` seals each added capture's picture onto the profile as `live-<part>-<n>.pgm` through `attachments.attach_bytes`, keeping `PHOTOS_PER_PART` (12) per part and replacing the oldest.
- `biometrics/engine/live_identify.py`: `PART_COLOURS` (eye area lime, irises yellow, ears orange, nose cyan, mouth magenta) and `part_found()`, which asks the part's own reader whether a crop can be read.

### Changed
- `biometrics/engine/live_identify.py`: `eye_region_boxes()` and `landmark_boxes()` boxes are about a third smaller and centred on the part. `identify_regions()` places no parts when the eyes are not found, and a part nobody has enrolled is `not_enrolled` only when its reader can read it, otherwise `no_reading`.
- `gui/widgets/live_view.py`: parts are drawn from the eyes found in the current frame, so they move with the face, and only when read; each carries its name and score (`part_caption()`, for example `eyes: Jason 80%`). `parts_rows()` lists only parts that were read, not every place a part could be.

### Removed
- The "Video clip" length, "Record clip" button and their worker (`toggle_clip`, `_clip_offer`, `_clip_worker`, `CLIP_LENGTHS`, `CLIP_QUEUE`), and `live_identify.ClipSummary`, `clip_lines` and `CLIP_EVERY_SECONDS`, with their test. `STRENGTHEN_SECONDS`, `STRENGTHEN_MARGIN` and `SAME_VIEW_PERCENT` went with `_strengthen()`.

### Tests
- `biometrics/tests/test_live_identify.py`: 15 pass, including new tests that no part is placed without eyes, that an unenrolled part is shown only when read, and that iris boxes are small and centred on the eye.
- `gui/tests/test_live_view.py`: updated for read-only part rows and named part captions; skipped here because tkinter was unavailable.
- Full suite: 387 passed. All 77 failures and errors were `EncryptionNotFoundError` because `97_Encryption` was not in the tested tree, and the run was stopped by a time limit before it finished. Not run: a real camera, the desktop window, and `_grow()` against real enrolment.

---

## [1.45.0] - 2026-12-30 - Official Eyes Found on the Eyes, One Profile per Person, and Clearer Live View Status

This release puts Live View's boxes on the face, keeps one person in one automatic profile, and says why a followed face was not read, in Official only.

In 1.44.0 the eye finder took the darkest patch in each half of the face. On a Surface camera that was often the shadow or hair down one side of the face, so the eye distance came out about 40% too wide. Every box is built from that distance, so the face box ran to the bottom of the picture and the mouth box sat on the chin. An eye is now a dark, iris-sized spot that is brighter on both sides and below. Of the eight strongest such spots, the pair taken is the one that is level, a face's width apart, and centred on the face. A shadow at the edge of the face is bright on one side only and does not qualify. On a frame from the reported screenshot, the eyes were found within 5 px in five searches with boxes from tight to oversized.

A new automatic profile is made from one capture. In 1.44.0, the same person's next frames scored just under the match threshold. They counted as unrecognised, so the collector began building a second person ("collecting the unrecognised face: 1 of 3" right after "new profile auto-0001"). A face that made or matched a profile is now tied to that profile for as long as it is followed. Its near-miss captures go into that profile, at most one every 3 seconds, until it recognises the person outright. A capture must still come within 0.15 of the profile's first capture, so a different face is refused. The tie ends when the face leaves the picture.

When faces are followed but none could be read, the top line says so and suggests facing the camera, coming closer or adding light, instead of "No face in view."

Saved files, vault and template formats, preferences and the command line are unchanged.

### Added

- **`biometrics/engine/enrollment.py`:** `CONTINUITY_MARGIN = 0.15` and `add_captures(margin=)`, from 0 to `CONTINUITY_MARGIN`, which lowers the match a capture needs. Any other value raises `EnrollmentError`.
- **`gui/widgets/live_view.py`:** `_owners` (face number to profile), `_grow()` and `GROW_SECONDS = 3`.
- **Tests:** `biometrics/tests/test_face_finder.py` gains a test that a dark band down one cheek is not taken for an eye. `biometrics/tests/test_add_captures.py` gains 2 tests: a capture 0.05 under the threshold is refused normally and accepted with the continuity margin, one 0.2 under is refused either way, a margin above the limit raises, and another person's face is still refused with the margin.

### Changed

- **`biometrics/engine/face_finder.py`:** `find_eyes()` scores centre-surround darkness, taking the eight strongest spots in the band from 15% to 60% of the face's height. It picks the pair within 12% of level and 25-60% of the face width apart, preferring level and centred. `_gray()` is now public as `gray_picture()`.
- **`biometrics/engine/live_identify.py`:** the mouth outline is placed 0.85-1.25 eye distances below the eyes (was 0.95-1.4).
- **`gui/widgets/live_view.py`:** `_identify()` ties a face to the profile it made or matched, and sends its near misses to `_grow()` instead of the unknown-face collector. The decision line reports faces that were followed but not read.
- **Documentation:** headers of `face_finder.py`, `enrollment.py` and `live_view.py`.

### Tests

The face finder (18), live identification, unknown-face, add-captures (6) and automatic profile tests pass; the 11 Live View window tests that need tkinter were skipped. Live View's `_identify()` ran against a stand-in matcher and store four times on one followed face. The first pass made Profile 1 (auto-0001); the next three each added a capture to auto-0001 with the continuity margin, and no second profile was made. On a frame from the reported Surface screenshot, `find_faces()` gave one box at (249, 86)-(498, 421) and `find_eyes()` found the eyes at (320, 217) and (428, 217); the eyes are at about (316, 215) and (425, 213).

Not run: the full suite with `97_Encryption` present; the desktop tests (no tkinter here); Live View live on the Surface camera; profile growth with real captures and the real face matcher.

---

## [1.44.0] - 2026-12-30 - Official Live Faces No Longer Called Photos, Boxes That Hold Their Size, and a Video Clip Mode

This release fixes live webcam faces being labelled "photo/screen?", stops face boxes from growing and shrinking, and adds a video clip mode to Live View, in Official only.

Every face probe is screened for the regular pattern a phone screen or a print leaves. The result is attached to every face check, flagged or not. Live View's box caption, automatic profiles' unknown-face collector, and face unlock all treated the result's presence as a flag. So every live face counted as a photo: the box read "photo/screen?", unknown faces were never collected into automatic profiles, and face unlock reset on every frame. All three now act only when the screen reports `is_attack`. The screen itself is unchanged.

In 1.43.0 the steady eyes still moved a little toward every reading, so small errors made the boxes breathe. They now follow the median of the last three readings, and hold still while that median stays within 6% of an eye distance in position and in spacing. Past that, they move 70% of the way. A reading is set aside if its centre jumps more than 1.0 eye distance (was 0.6) or its spacing changes by more than 30%.

Video mode: the Camera picture panel has "Video clip" with a length from 10 seconds to 10 minutes, and "Record clip". While recording, one frame a second is identified in the background. The activity list then shows who appeared, in how many frames, how often they matched, and their typical and best percentage. Frames are dropped once checked, so a long clip uses no more memory than a short one. Nothing from the clip is saved. The existing video modality (BRVID enrolment and verification, AVI import) is unchanged.

Saved files, vault and template formats, preferences and the command line are unchanged.

### Added

- **`biometrics/engine/live_identify.py`:** `ClipSummary(records, key)` -- `add(frame, seconds)` and `summary()`. Each frame is searched with `face_finder`; only faces seen in that frame are identified, numbered by the clip's own `Tracker`; one entry per profile, "unknown person N" otherwise. `clip_lines(summary)` and `CLIP_EVERY_SECONDS = 1.0`.
- **`gui/widgets/live_view.py`:** `CLIP_LENGTHS`, `CLIP_QUEUE = 5`, `toggle_clip()`, `_clip_offer()` and `_clip_worker()`. A frame that arrives while five are waiting is skipped and counted, not stored.
- **`biometrics/engine/face_finder.py`:** `STEADY_WINDOW = 3`, `STEADY_STILL = 0.06` and `STEADY_SIZE_STILL = 0.06`.
- **Tests:** `biometrics/tests/test_live_identify.py` gains 2 tests. A face whose screen came back clean is a match with no `presentation_attack` mark. A two-minute clip, one frame a second, with a stranger in every other frame gives Ana once (120 seen, 120 matched) and "unknown person 2" once (60 seen).

### Changed

- **`biometrics/engine/live_identify.py`:** `_identify_crop()` attaches `presentation_attack` only when `is_attack` is true.
- **`gui/widgets/live_view.py`:** `box_style()` shows "photo/screen?" only for a flagged result.
- **`biometrics/engine/auto_profiles.py`:** `UnknownFaceCollector.offer()` refuses a face only for a flagged screen.
- **`biometrics/engine/biometric_unlock.py`:** the face unlock tracker resets only for a flagged screen.
- **`biometrics/engine/face_finder.py`:** `SteadyEyes.update()` follows the median of recent readings with the hold-still band. `STEADY_MOVE` is 0.7 (was 0.5) and `STEADY_JUMP` 1.0 (was 0.6). Readings that disagree with each other no longer add up to a move.
- **`biometrics/tests/test_live_identify.py`:** the stand-in screen result uses the real `is_attack` field.
- **Documentation:** headers of `face_finder.py`, `live_identify.py` and `live_view.py`.

### Tests

The face finder (17), unknown-face (7), live identification (14), automatic profiles, face unlock and presentation attack tests pass; the 14 Live View and face unlock window tests that need tkinter were skipped. Live View's drawing ran against a stub screen. On 20 noisy frames of a still drawn face, the face box width stayed between 100 and 104 px (98-108 in 1.43.0; 83-122 boxed straight from each frame). On a face moving 8 px per frame, the box followed about 13 px behind at a constant 101 px width. A 10-second clip recorded through `toggle_clip()` with a stand-in matcher checked 10 frames and reported Ana in all 10 at 86%. `presentation_attack.py` was checked against the 1.43.0 file by hash and is unchanged.

Not run: the full suite with `97_Encryption` present; the desktop tests (no tkinter here); Live View, clip mode and face unlock live on the Surface camera; real clips of several minutes. How many seconds are skipped depends on how long each check takes on the machine and the number of enrolled profiles.

---

## [1.43.0] - 2026-12-30 - Official Live View Boxes Hold Still on the Face, With Nose and Mouth

This release stops Live View's boxes from zooming in and out and jumping around a face, in Official only. In 1.42.0 every box was rebuilt from each new eye reading. Readings move a few pixels from frame to frame on a live camera, and an occasional shadow is taken for an eye. Because a face box's size is about 2.3 times the distance between the eyes, those small errors made the box grow and shrink, and one bad reading threw every part box across the face.

Each followed face now keeps steady eyes. A new reading moves them half way to where it is, and their spacing, which sets the size of every box, follows by only 15%. A reading far from the last one is set aside: a centre more than 0.6 eye distances away, or a spacing more than 30% different. It is used only when three readings in a row agree, which means the face really moved. The face box is rebuilt from the steady eyes as well, so the face and its parts move together. Nose and mouth outlines are drawn from the same eyes.

Saved files, vault and template formats, preferences and the command line are unchanged.

### Added

- **`biometrics/engine/face_finder.py`:** `SteadyEyes` with `STEADY_MOVE` 0.5, `STEADY_SCALE` 0.15, `STEADY_JUMP` 0.6, `STEADY_STRETCH` 0.3 and `STEADY_TRUST` 3. `eyes_near(frame, box)` returns the eyes `find_faces()` found for the face nearest a box, so each face's eyes are searched once per frame.
- **`biometrics/engine/live_identify.py`:** `landmark_boxes(eyes, width, height)` places the nose and mouth from the eyes. They are drawn only; nothing is identified from them.
- **Tests:** `biometrics/tests/test_face_finder.py` gains 3 tests. On 40 readings of a still face jittered by up to 6 px, the steadied box width varies less than half as much as the raw width. One wild reading is ignored, and a move repeated `STEADY_TRUST` times is followed. The nose sits below the eyes and above the mouth.

### Changed

- **`biometrics/engine/face_finder.py`:** `find_faces()` keeps the eyes it found on the frame (`_eyes_found`) for `eyes_near()`.
- **`gui/widgets/live_view.py`:** `_follow()` keeps one `SteadyEyes` per person in `_steady` and replaces each face box with `face_from_eyes()` of the steady eyes. `_draw()` adds dotted nose and mouth outlines.
- **Documentation:** headers of `face_finder.py`, `live_identify.py` and `live_view.py`.

### Tests

The face finder (17) and live identification tests pass. Live View's drawing ran against a stub screen on 20 frames of a still drawn face, each with random noise of up to 14 levels per pixel. The face box width stayed between 98 and 108 px and its left edge between 265 and 275. Boxed directly from each frame's eyes, as in 1.42.0, the same frames gave widths of 83-122 px and left edges of 259-280.

Not run: the full suite with `97_Encryption` present; the desktop tests (no tkinter here); Live View live on the Surface camera; fast head turns, where the boxes wait up to three searches (about half a second at 5 fps) before following a big jump.

---

## [1.42.0] - 2026-12-30 - Official Live View Boxes Built on the Eyes, Parts on the Eyes, and No Boxes on Hands

This release makes Live View's boxes sit on the face, in Official only. In 1.41.0 a face's box was the head's skin area. On a webcam it ran from the hair down past the beard to the bottom of the picture. The eye, iris and ear boxes were placed by fixed proportions of that box, so they missed the eyes and stacked overlapping captions over the face. A raised hand also got its own "unknown" box.

Live View now finds the eyes: the two clearly darker, iris-sized spots at the same height in the upper part of a skin area. The face box is built from them. It is about 2.3 eye-distances wide and runs from 1.2 eye-distances above the eyes to 1.9 below. A skin area without a pair of eyes, such as a hand, an arm or a cushion, is not a face. Each iris box is centred on its eye, the eye-area box spans both eyes, and the ear boxes sit beside the face at eye level. Boxes now move 85% of the way to a face's new position on each search instead of 60%, so they lag less.

A face part gets a caption only once it has a result, and the caption is short: the name and percentage on a match, else just the percentage. Parts with nothing enrolled are drawn as outlines without text. The "Picking up" table still says why.

Saved files, vault and template formats, preferences and the command line are unchanged.

### Added

- **`biometrics/engine/face_finder.py`:** `find_eyes(frame, box)` searches each half of the face's band from 20% to 60% of its height with a summed-area table for its darkest patch, 8% x 5% of the face width. Both patches must be 25 levels or more darker than the band, and the eyes must be 25-75% of the face width apart and level to within a quarter of that distance. `face_from_eyes()` builds the face box from them. `_gray()` gives one 8-bit gray picture per frame: the checked frame's own, or made from its colour samples.
- **`biometrics/engine/live_identify.py`:** `eye_region_boxes(eyes, width, height)`.
- **`gui/widgets/live_view.py`:** `part_caption()`. The eyes of each followed face are kept in `_eyes`.
- **Tests:** `biometrics/tests/test_face_finder.py` gains 3 tests. Eyes are found within 8 px of where they are drawn, and the box is centred on them with the eyes in its upper half. Skin with no eyes gives no box. Iris boxes contain their eyes and ear boxes sit outside the eye area.

### Changed

- **`biometrics/engine/face_finder.py`:** `find_faces()` keeps only skin areas where `find_eyes()` finds eyes, and returns `face_from_eyes()` boxes. `SMOOTHING` is 0.85 (was 0.6).
- **`biometrics/engine/live_identify.py`:** `region_boxes()` takes `eyes=None` and places parts on the eyes when given. `identify_regions()` finds the eyes itself, so what is identified is what is drawn.
- **`gui/widgets/live_view.py`:** face parts are drawn from the eyes, and parts with nothing enrolled or no reading are uncaptioned outlines.
- **Documentation:** headers of `face_finder.py`, `live_identify.py`, `live_view.py` and the face finder tests.

### Tests

The face finder (14), unknown-face (7) and live identification tests pass. Live View's drawing ran against a stub screen on a drawn face spanning 265-375 x 108-252, with a skin patch with no eyes beside it. One person was boxed, at 268-369 x 105-241. The eyes were found at (297, 158) and (341, 158), against drawn centres of (298, 162) and (342, 162). The iris boxes were centred on them, and only the face had a caption. On a frame from the reported Surface screenshot, the left eye was found on the eye. The right eye was pulled toward a grey part box that 1.41.0 had drawn on the screenshot, which is not in a live frame; the hand got no box.

Not run: the full suite with `97_Encryption` present; the desktop tests (no tkinter here); Live View live on the Surface camera; glasses, closed eyes, faces turned to the side, and dim light, where `find_eyes` may find no eyes and the face then gets no box.

---

## [1.41.0] - 2026-12-30 - Official Live View Tells Skin From Cream Pillows, and Person Numbers That Stay Put

This release stops Live View from treating bedding as a face and stops the person numbers from counting up, in Official only. On a Surface camera, cream pillows and pale, brightly lit skin both passed 1.40.0's skin check. The face and the pillows became one area, so the box sat half on the pillow beside the face, and a patch of pillow got its own person. Each search that missed a face also gave it a new number when it came back, so numbers reached the nineties in a few minutes.

Skin is now told apart from cream, beige and wood by tint: skin is redder than it is yellow, and bedding and walls are yellower. Each row of the head is measured by its widest stretch of skin, so stray skin at the side does not widen the box. On a frame taken from the reported Surface screenshot, 1.40.0 found nothing and 1.41.0 finds one box on the face.

Person numbers are now the lowest free number. A face that leaves and comes back to the same place gets its number back.

Saved files, vault and template formats, preferences and the command line are unchanged.

### Added

- **`biometrics/engine/face_finder.py`:** `_row_run()` -- the widest run of skin in a row, bridging gaps of up to 3 cells. `Tracker.lost` and `Tracker._free_number()` -- the last box of each person who left, and the lowest number not on screen or just left. Up to `4 * MAX_FACES` numbers are remembered; after that the oldest is reused.
- **Tests:** `biometrics/tests/test_face_finder.py` gains 2 tests. A face on cream quilted pillows gives one box, and it is on the face. A person who leaves and returns keeps their number, and 60 short visits elsewhere never push numbers past `4 * MAX_FACES`. The test picture can draw pillows.

### Changed

- **`biometrics/engine/face_finder.py`:** `_skin_mask()` also requires `(Cr - 128) * 5 >= (128 - Cb) * 4`. `_face_extent()` measures rows by `_row_run()`, takes the head width at the 80th percentile of the upper rows, starts at the first row at least 40% of that width, and runs 1.35 widths down. `find_faces()` checks shape, fill and features on the head instead of the whole skin area. `_looks_like_a_face()` counts cells more than 35 levels darker than the skin, whether or not they are skin-coloured; dark eyes and beards can pass the colour check. `MATCH_DISTANCE` is 1.0 (was 0.75), so a face that moves quickly keeps its box.
- **Documentation:** headers of `face_finder.py` and its tests.

### Tests

The face finder (11), unknown-face (7) and live identification tests pass. The reported Surface screenshot was cropped to the camera picture, scaled to 640x480 and run through `find_faces()` outside the suite; the image is not stored in the repository. 1.40.0 found no face in it. 1.41.0 found one, at (216, 168)-(460, 420) on a face spanning about 215-470 across, with nothing on the pillows. The screenshot includes 1.40.0's drawn boxes, which are not in a live frame.

Not run: the full suite with `97_Encryption` present; the desktop tests (no tkinter here); Live View live on the Surface camera; darker skin tones and coloured light with the new tint rule (KI-053).

---

## [1.40.0] - 2026-12-30 - Official Live View One Person One Box, Boxes on the Face, and Profiles That Grow From New Angles

This release stops Live View from splitting one person into several, and puts the face box on the face itself, in Official only. In 1.39.0 one face with bare shoulders showed three people: a large box covering the head, neck and shoulders, and two smaller boxes for skin seen through the hair and beside an ear. The head, neck and shoulders formed one skin area, and the box was sized from that whole area and centred on it.

The face box now covers the head only. It runs from the top of the skin area down about 1.3 head widths, and its width is the head's, not the shoulders'. A small skin piece inside a face's box, or next to a face at least four times its size, belongs to that face. A box held from an earlier search is dropped as soon as a face that is seen now overlaps it. Two people side by side keep separate boxes.

Each person's face and parts are grouped under one row in "Picking up". A clearly recognised profile now takes a live capture up to every 5 seconds instead of 30. It skips views it already matches at 97% or more, so turning your head, or changing light or expression, adds new views to the profile.

Saved files, vault and template formats, preferences and the command line are unchanged.

### Added

- **`biometrics/engine/face_finder.py`:** `one_box_per_face()` -- largest box first; a box with 30% or more of its area inside a larger box is dropped. So is one a quarter or less of a box's size with half its area within half a box-width of it. `_face_extent()` -- the head's rows and width inside a skin area. `_area()`, `_overlap()`.
- **`gui/widgets/live_view.py`:** `SAME_VIEW_PERCENT = 97`. The "Picking up" table shows a "person N -- all parts" row with that person's face and parts beneath it.
- **Tests:** `biometrics/tests/test_face_finder.py` gains 2 tests. A face joined to a neck and shoulders, with a loose skin piece by the hair, gives one box narrower than 140 px (the shoulders are 240) that ends above the shoulders. Pieces inside or beside a face merge into it, while a second face of similar size stays separate.

### Changed

- **`biometrics/engine/face_finder.py`:** `find_faces()` boxes the head from `_face_extent()` without the 1.05x/1.1x margin or centring on the whole area, and returns boxes after `one_box_per_face()`. `Tracker.update()` drops a held box that now overlaps a face seen in this search by 30% or more.
- **`gui/widgets/live_view.py`:** `STRENGTHEN_SECONDS` is 5 (was 30). `_strengthen()` skips matches at `SAME_VIEW_PERCENT` or more.
- **Documentation:** headers of `face_finder.py`, `live_view.py` and the face finder tests.

### Tests

The face finder (9), unknown-face (7), live identification and Live View tests pass; the 11 Live View tests that need tkinter were skipped here. Live View's own drawing and table code ran against a stub screen on a drawn face joined to a neck and shoulders, with a skin piece by the hair. Over four searches it followed one person. The box was 272-372 x 88-220 around a face drawn at 270-370 x 85-215. "Profiles in view" had one row, and "Picking up" had one person row with six parts under it.

Not run: the full suite with `97_Encryption` present; the window on a real display; Live View on the Surface camera with real faces, hair and lighting; profiles strengthened from real head turns. The percentage is the matcher's similarity to the profile, not a calibrated probability.

---

## [1.39.0] - 2026-12-30 - Official Live View Boxes That Stay On, Every Profile in View, and What Each Box Is Picking Up

This release keeps Live View's boxes on screen and labelled while their faces move, in Official only. In 1.38.0 a face's box only showed during face-finder searches that found the face. One missed search, or a locked biometrics keyring, made the box blink or disappear, and the results tables went empty. Live View also logged "Unlock the biometrics keyring" every two seconds.

Each face now keeps its box, its colour and its last identification while it is followed. The profile name and likelihood percentage sit on top of the rectangle. The eye, iris and ear boxes are always drawn on each face and move with it. With the keyring locked, faces and parts are still found and followed and say so on the box. Only names and percentages wait for the keyring.

The right side now has two tables. "Profiles in view" has one row per person on screen: profile, likelihood and result, in that person's box colour. "Picking up" lists each face and face part with its modality and what was found there.

Saved files, vault and template formats, preferences and the command line are unchanged.

### Added

- **`gui/widgets/live_view.py`:** the "Picking up" table (`self.parts`) under "Profiles in view". `people_rows()` and `parts_rows()` build the two tables' rows from the faces currently followed; `_refresh_tables()` refreshes them every `TABLE_SECONDS` (0.5). `track_colour()` gives each unidentified person their own colour. `waiting_caption()` and `blocked_text()` label boxes not yet identified: "person N -- identifying..." or "person N -- face found, keyring locked".
- **`biometrics/engine/face_finder.py`:** `SMOOTHING = 0.6` -- a followed box moves 60% of the way to the face's new position on each search, so it glides instead of jumping.
- **Tests:** `gui/tests/test_live_view.py` gains 4 tests: every followed face gets a row with the keyring locked, each person with their own colour; an identified face shows its profile and likelihood; "Picking up" lists the face and all five parts; the waiting captions. `biometrics/tests/test_face_finder.py` gains a test that a face missed by up to `KEEP_FRAMES` searches keeps its box and then loses it.

### Changed

- **`biometrics/engine/face_finder.py`:** `Tracker.update()` returns every face still followed, including ones missed by this search; before, it returned only faces found this time. `KEEP_FRAMES` is 10 (one second in Live View; was 5).
- **`gui/widgets/live_view.py`:** each person's identification is kept in `_results` until the next identification or until their face leaves; before, it was replaced wholesale and cleared on any error. Boxes waiting for identification are solid and in the person's colour, with the caption on top; they were grey and dashed. Part boxes are drawn on every face; before, only after the parts were identified. A failed identification is logged once, not every attempt, and the decision line says how many faces are being followed. "No face in any box." reads "No face in view.". The Result table is now "Profiles in view", with columns Person, Profile, Likelihood and Result.
- **Documentation:** headers of `live_view.py`, `face_finder.py` and both test files.

### Tests

The face finder (7), unknown-face (7), preferences, Live View, face unlock and Hardware tab tests pass. tkinter is unavailable here, so the Live View tests ran against a stub tkinter. The window's own `_draw()` and `_show_result()` ran against a stub canvas and tables on a drawn two-face picture. Both faces were boxed and numbered. Three keyring-locked results logged the message once. Both table rows read "keyring locked" and parts were listed. A match then put "Jason 87%" on top of person 1's box and in the table, while person 2 stayed "identifying...". Three searches that missed both faces kept both boxes and person 1's result.

Not run: the full suite with `97_Encryption` present; the desktop window on a real display; Live View on the Surface camera with real faces. The percentage is the matcher's similarity to the profile, not a calibrated probability.

---

## [1.38.0] - 2026-12-30 - Official Live View Ignores Skin-Coloured Walls, Gets Its Camera Picture Back, and Drops Demo Mode

This release stops Live View from boxing walls and doors, brings back the resolution and frame-rate controls, and removes Demo mode, in Official only. The face finder in 1.37.0 accepted any face-sized area of skin colour, so a beige wall behind a person got its own "checking..." box. A candidate now has to look like a face: visible texture across the skin, and darker eye, brow and mouth areas inside its upper three quarters. Flat areas of skin colour are rejected.

Live View no longer has a separate Demo mode. Every box, percentage and result is always shown. Data is saved only while a vault is unlocked on the Vault tab, and nothing is saved otherwise. Restart Camera, Automatic profiles and the restored Camera picture panel are on the right side with the results. When identification fails because the biometrics keyring is locked, the box says so instead of staying on "checking...".

Saved files, vault and template formats, and the command line are unchanged. Preference files from 1.37.0 load as they are. The camera opens at its best mode until a resolution or frame rate is chosen.

### Added

- **`gui/widgets/live_view.py`:** the Camera picture panel (`_build_camera_settings()`), on the right side: Resolution (Camera best or one of `system_cameras.STANDARD_SIZES`), Frames/s (Camera best, 5, 10, 15, 24, 30, 60) and Apply. `apply_camera_settings()` saves the choice, calls `system_cameras.set_mode()`, releases the camera, opens a new `FrameReader` at the chosen rate, and resets face tracking.
- **`biometrics/engine/face_finder.py`:** `_looks_like_a_face()` -- a candidate needs a brightness spread of at least 9 across its skin, and at least 2% of the pixels in its upper three quarters must be darker non-skin features, ignoring the outer eighth on each side. `_skin_mask()` now keeps the brightness of the sampled pixels for this check.
- **Tests:** `biometrics/tests/test_face_finder.py` gains a test showing that a flat, face-proportioned skin-coloured wall beside a face is not boxed, while the face is. Its test faces are now shaded and have dark eyes and a mouth. `gui/tests/test_preferences.py` checks that the camera width, height and frame rate survive a restart, and that out-of-range values or half-specified sizes fall back to the camera's best.

### Changed

- **`gui/widgets/live_view.py`:** `save_allowed()` depends only on whether a vault is unlocked. Restart Camera and Automatic profiles moved to the right-side pane. A face whose identification returns an error is labelled `face -- unlock the keyring`.
- **`gui/core/preferences.py`:** `camera_width`, `camera_height` and `camera_fps` are saved again and validated. Sizes up to 16384, frame rates up to 240, and a size must have both width and height. Otherwise the camera's best is used.
- **`gui/tabs/tab_hardware.py`:** applies the saved camera mode when the Hardware tab starts. A mode the camera layer rejects is ignored.
- **`gui/tests/test_live_view.py`:** saving tests no longer use Demo mode. A locked vault shows everything and saves nothing.
- **Documentation:** headers of every touched file.

### Removed

- **`gui/widgets/live_view.py`:** Demo mode and its switch.

### Tests

The fast suite ran 1022 tests without `97_Encryption` beside `95_Tooling`. 65 were skipped because tkinter is unavailable here, so the desktop tests did not run. The errors and the `test_encryption_link` failures all came from the missing `97_Encryption` folder. The face finder tests (6) and the unknown-faces tests (7) pass when run on their own. `apply_camera_settings()` was also checked with stub tkinter and a mocked camera. It saved 1280x720 at 30 frames per second, set the camera mode, released camera 0 and reopened the reader at 30 frames per second.

Not run: the full suite with `97_Encryption` present; the desktop tests; Live View on the Surface camera or a real display; face finding on real faces, lighting and backgrounds (KI-053). The test faces are drawn ellipses, not photographs.

---

## [1.37.0] - 2026-12-30 - Official Live View Boxes on the Faces Themselves, Colour From Every Camera, and No Settings

This release fixes why Live View still showed three fixed "checking..." boxes on a colour webcam, and makes Live View fully automatic, in Official only. A camera frame, once checked, keeps its colour picture in `raw_samples` and a gray copy in `samples`; 1.36.0's face finder and colour preview read `samples`, saw no colour, and fell back to the three fixed boxes and a gray picture on every camera. Both now read the camera's own colour samples, for RGB, BGRA and YUV (YUY2, YUYV, UYVY, NV12, NV21) cameras, so faces are found and followed and the preview is in colour.

Each face box now sits on the face itself instead of a wider portrait box, and the eye, iris and ear boxes are placed from it. Every caption -- name and percentage -- is on top of its rectangle, including the face parts. Cameras that send no colour (gray, infrared, depth, MJPEG) are checked in the middle of the picture only, and nothing is drawn until a face is identified there; the fixed three boxes are gone everywhere.

Live View has no settings any more: identification always runs, the eye, iris and ear checks always run, the camera opens at its best picture, and the preview is up to 640 pixels wide. Demo mode, Automatic profiles and Restart Camera remain. Templates, keyring, vault, record and BRVID formats are unchanged. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`hardware/connectors/pixel_formats.py`:** `sample_rgb(frame, step)` and `COLOUR_FORMATS` -- every step-th pixel of a colour frame as RGB, from `raw_samples` when present, honouring `stride` and `yuv_range`; None for frames without colour.
- **`gui/widgets/live_view.py`:** `GRAY_SLOT` -- the single middle box tried on cameras without colour.
- **Tests:** `biometrics/tests/test_face_finder.py` gains 2 (a face in a checked BGRA frame is found -- the 1.36.0 failure; a face in a YUY2 frame is found where it is). `gui/tests/test_preferences.py`: the vault file is remembered and the removed Live View settings are dropped from old files.

### Changed

- **`biometrics/engine/face_finder.py`:** reads colour through `pixel_formats.sample_rgb`; face boxes are 1.05x the face's width and 1.1x its height (were 1.3x and 1.25x, for ears and hair).
- **`gui/widgets/live_view.py`:** `colour_ppm()` uses `pixel_formats.sample_rgb`; face-part captions are drawn above their boxes; identification runs every `IDENTIFY_SECONDS` without a switch; `PREVIEW_WIDTH` 640 (1.36.0's header said 640 while the constant stayed 480); `FrameReader` is created without a rate cap.
- **`gui/core/preferences.py`:** `live_continuous`, `live_face_only`, `camera_width`, `camera_height`, `camera_fps` and `preview_width` are removed; files holding them load without them.
- **`gui/tabs/tab_hardware.py`:** no longer applies a saved camera mode; cameras open at their best. `system_cameras.set_mode()` stays for programs that want a fixed mode.
- **`docs/KNOWN_ISSUES.md`:** KI-053 describes cameras without colour.
- **Documentation:** headers of every touched file.

### Removed

- **`gui/widgets/live_view.py`:** "Identify continuously", Identify Now, "Face only", and the Camera picture panel (resolution, frames per second, preview width, Apply) with `apply_camera_settings()`; the three fixed boxes as a fallback.

### Tests

The fast suite ran 984 tests without `97_Encryption` beside `95_Tooling`: 713 passed, 65 were skipped (desktop tests, because tkinter is unavailable here), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.36.0. None is in the changed modules. The Live View, Automatic Profiles window and Hardware tab tests were also run against stand-in tkinter modules and passed, as did a run of Live View on a checked colour frame: one face found and boxed on the face, a colour preview, the name and percentage drawn above the face box and above the eye box; on a gray frame nothing was drawn.

Not run: Live View on the Surface camera or a real display; face finding on real faces and light (KI-053); anything that seals templates for real, because `97_Encryption` was not available here.

---

## [1.36.0] - 2026-12-30 - Official Live View Finds and Follows Every Face, Starts Profiles From the First Capture, and Scrolls

This release reworks Live View around finding people instead of asking them to stand in boxes, in Official only. Live View now looks for every face in the picture, wherever it is and however many there are (up to ten), and each face's box -- with the eye, iris and ear boxes inside it -- moves with that face from frame to frame and keeps its person number. "Look for up to three people" is gone. Checking the eyes, iris and ears is now part of every identification; a new "Face only" box turns it off. Faces are found by skin colour in pure Python (KI-053); gray, infrared and depth cameras fall back to the three fixed boxes of earlier releases.

While no profile has a face enrolled, the first readable capture of an unrecognised face starts Profile 1 at once instead of waiting for three agreeing captures, and every profile made or strengthened from the camera skips the capture-quality check, so rough captures start a profile and later ones build it up. The photo/screen check, the match to a profile's first capture, the automatic-profile switches, Demo mode and the vault requirement are unchanged.

The Live View window is rearranged: the picture and controls column scrolls (scroll bar, mouse wheel, or dragging an empty spot), and the dividers between that column and the results, and between the result line, the table and the activity list, can be dragged. Check-box labels wrap instead of being cut off. Templates, keyring, vault, record and BRVID formats are unchanged. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`biometrics/engine/face_finder.py`:** `find_faces(frame)` (YCbCr skin mask on a copy about `WORK_WIDTH = 160` pixels wide, joined into blobs, head-shaped blobs widened into portrait boxes, largest first, at most `MAX_FACES = 10`; None for frames that are not 8-bit colour) and `Tracker` (a box within `MATCH_DISTANCE = 0.75` box widths of a face's last box keeps its number; a face unseen for `KEEP_FRAMES = 5` searches loses it). About 17 ms for a 1080p frame here.
- **`biometrics/engine/live_identify.py`:** `identify_people(..., boxes=None)` -- `[(person number, box)]` from the face finder; the number becomes the result's `slot`.
- **`biometrics/engine/auto_profiles.py`:** `apply(..., relaxed=False)` -- passes `allow_low_quality` to `enroll_identity`, `enroll_modality` and `add_captures`; Live View uses `relaxed=True`. `UnknownFaceCollector.offer()` returns a plan from the first capture when the result is `no_faces_enrolled`.
- **`gui/widgets/live_view.py`:** `_follow()` (faces found at most every `FIND_SECONDS = 0.1`, fixed boxes for frames the finder cannot search), boxes and part boxes drawn where each face is now with the last result for that person, a grey "checking..." box for a face not yet identified, `SlotNames` ("person N"), `_scrolling_column()`, `_check()` (wrapping check boxes), the "Face only" box, scroll bars on the table and the activity list. Live captures added by strengthening also skip the quality check.
- **`gui/core/preferences.py`:** `live_face_only` (default `False`).
- **Tests:** `biometrics/tests/test_face_finder.py` (3): four faces anywhere are found and boxed inside the picture; no faces, an arm-like strip and a gray frame; boxes keep their numbers as faces move, and a newcomer gets a new one. `biometrics/tests/test_unknown_faces.py` gains 1: with no face enrolled the first capture starts Profile 1 and is enrolled with the quality check skipped; the other tests there now enrol one unrelated person first, so they still cover the three-capture path.

### Changed

- **`gui/widgets/live_view.py`:** the layout is two draggable panes; Demo mode, Face only and Automatic profiles are wrapping check boxes; `POLL_MS` is now 15 as 1.34.0 described (1.34.0 changed only the documentation; the constant stayed 80).
- **`gui/core/preferences.py`:** `live_several` and `live_regions` are removed; a saved file holding them loads without them.
- **Tests:** `biometrics/tests/test_auto_profiles.py`, `biometrics/tests/test_unknown_faces.py` and `gui/tests/test_preferences.py` follow the new arguments and settings.
- **`docs/KNOWN_ISSUES.md`:** KI-053 (faces are found by skin colour).
- **Documentation:** headers of every touched file.

### Removed

- **`gui/widgets/live_view.py`:** "Look for up to three people", "Also check eyes, iris and ears" and `SLOT_NAMES`.

### Tests

The fast suite ran 982 tests without `97_Encryption` beside `95_Tooling`: 711 passed, 65 were skipped (desktop tests, because tkinter is unavailable here), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.35.0. None is in the changed modules. The Live View and Automatic Profiles window tests were also run against stand-in tkinter modules and passed, as did a run of Live View itself on drawn pictures: two faces found and numbered, both passed to identification with the part checks on, and after one face moved its box, name, percentage and eye box were drawn at the new place while the other face showed "checking...".

Not run: face finding on a real camera, real faces or real light (KI-053); Live View on a real display; anything that seals templates for real, because `97_Encryption` was not available here.

---

## [1.35.0] - 2026-12-30 - Official Live View Demo Mode, and Saving Profiles Only With a Vault Unlocked

This release separates looking from keeping, in Official only. Live View gains a Demo mode that shows everything Identity Tools can see -- up to three people, the eye, iris and ear boxes, names and match percentages, identified continuously -- and saves nothing: no automatic profiles, no strengthening, no faces collected toward a new profile. Demo mode is off whenever Live View opens and is not remembered.

Outside demo mode, automatic profiles are now created and strengthened only while a vault is unlocked on the Vault tab. With the vault locked, Live View still identifies and shows percentages, and says once in its activity list that nothing is being saved; a "create this profile?" question answered after the vault was locked saves nothing. Linked-folder syncs (Sync Now and sync after unlocking the keyring) also need an open vault. The vault only gates saving: profiles are still stored in the automatic-profile folder and the identity store, sealed under the biometrics keyring as before, not inside the vault file. Manual enrolment, Capture Still and the `biometrics/app.py auto-profiles` command are unchanged. Templates, keyring, vault, record and BRVID formats are unchanged. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`gui/widgets/live_view.py`:** the "Demo mode (show everything, save nothing)" switch; `save_allowed()` (not demo, and `vault_unlocked()` is True); `LiveViewWindow(..., vault_unlocked=None)` -- without the callable nothing is saved. In demo mode identification runs continuously with three boxes and the face-part boxes regardless of the other switches.
- **`gui/tabs/tab_vault.py`:** `VaultTab.is_unlocked()`.
- **`gui/tabs/tab_biometrics.py`:** `BiometricsTab.vault_unlocked()` (False until `app.py` connects it to the Vault tab).
- **`gui/widgets/auto_profiles_window.py`:** `VAULT_NEEDED`; `run_sync()` stops before reading any file when no vault is unlocked (silently for the after-unlock sync).
- **Tests:** `gui/tests/test_live_view.py` gains 2 (saving only outside demo with a vault open; identification without permission saves and collects nothing but still asks for every region); `gui/tests/test_auto_profiles_window.py` gains 1 (a sync with no open vault reads and saves nothing).

### Changed

- **`gui/widgets/live_view.py`:** `_identify()` takes `can_save`; when it is False the automatic-profile settings are not used for that pass. `_ask_to_save()` checks `save_allowed()` again after the answer.
- **`app.py`:** passes the Vault tab's `is_unlocked` to the Biometrics and Hardware tabs; `gui/tabs/tab_hardware.py` passes it to Live View.
- **Documentation:** headers of every touched file.

### Tests

The fast suite ran 978 tests without `97_Encryption` beside `95_Tooling`: 707 passed, 65 were skipped (desktop tests, because tkinter is unavailable here), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.34.0. None is in the changed modules. The Live View and Automatic Profiles window tests, including the 3 new ones, were also run against stand-in tkinter modules and passed, as did a run of Live View itself: with the vault locked it identifies one box and saves nothing, in demo mode it identifies three boxes with face parts and saves nothing, and with a vault open saving is allowed.

Not run: Live View, demo mode and the vault gate on a real display, camera or vault, because tkinter and `97_Encryption` are not available here.

---

## [1.34.0] - 2026-12-30 - Official Everything Off at First Launch, Eye, Iris and Ear Boxes in Live View, and Camera Resolution and Frame Rate

This release changes what Identity Tools does on its own and what Live View shows, in Official only. On first launch every automatic behaviour is off: automatic profiles, asking or saving, strengthening, folder grouping, syncing on unlock, continuous identification, the three-person boxes and the new face-part boxes. Turning automatic profiles on now asks which way to work -- ask before each new profile, or save new profiles automatically -- and that choice can be changed later. Settings files written by earlier releases keep their saved values.

Live View can now also identify the eye region (periocular), each iris and each ear of every face it checks, each in its own smaller box with the profile name and match percentage, in the same identification pass as the face. A part nobody has enrolled reads "none enrolled", and a part the reader cannot use reads "no reading"; at laptop-webcam resolution that is usually the case for iris (KI-051). Nose and pupils are not separate modalities in Identity Tools.

The camera picture is now shown in colour at the camera's own resolution by default. A Camera picture panel chooses the resolution (camera best, 640x480 up to 3840x2160), the frame rate (camera best, or up to 60) and the preview width (320-1920 pixels); Apply reopens the camera in that mode, and the choices are remembered. Templates, keyring, vault, record and BRVID formats are unchanged. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`hardware/cameras/system_cameras.py`:** `set_mode(width, height, fps)`, `get_mode()` and `pick_mode(offered, wanted)` (exact size if offered, else nearest by area; "best" is the largest size at the rate nearest 30 fps); `STANDARD_SIZES`. Windows lists the camera's own types (`_native_types`), sets the chosen one (`_choose_native`) and keeps its size through the RGB32 conversion; Linux requests the size and sets the rate with `VIDIOC_S_PARM`; macOS uses the 2160p/1080p/720p/480p presets. Cameras report `fps` and `modes` through `CameraFrameSource.describe()`.
- **`biometrics/engine/live_identify.py`:** `REGIONS` (eyes, left and right iris, left and right ear as fractions of the face box), `region_boxes()` and `identify_regions()`; `identify_people(..., regions=True)` adds each person's regions. `_identify_crop()` takes the modality to verify.
- **`gui/widgets/live_view.py`:** the "Also check eyes, iris and ears" switch; region boxes and labels on the picture and region rows in the table; `colour_ppm()` (colour preview from BGRA/RGBA/RGB/BGR frames); `region_caption()`; the Camera picture panel and `apply_camera_settings()`; `FrameReader(max_fps=)` caps the read rate; the status line shows the rate actually drawn.
- **`gui/core/preferences.py`:** `live_regions`, `camera_width`, `camera_height`, `camera_fps` and `preview_width`, range-checked. `gui/tabs/tab_hardware.py` applies the saved camera mode on start.
- **Tests:** `biometrics/tests/test_live_identify.py` gains 2 (each region verified with its own modality against profiles that enrolled it; unreadable regions and the switch being off); `hardware/tests/test_system_cameras.py` gains 2 (mode choice; mode checks); `gui/tests/test_preferences.py` (switches off at first launch, camera settings remembered and range-checked); `gui/tests/test_auto_profiles_window.py` (the ask-or-automatic choice).
- **`docs/KNOWN_ISSUES.md`:** KI-051 (face-part boxes are placed by proportion; iris rarely reads from a webcam) and KI-052 (resolution and frame-rate choices not run on physical cameras).

### Changed

- **`biometrics/engine/profile_storage.py`:** `DEFAULTS` -- `ask_each`, `strengthen` and `by_folder` are now `False`, like every other switch; `plan_sync()` and `apply_sync()` default to not grouping by folder and not strengthening when a value is missing.
- **`gui/widgets/auto_profiles_window.py`:** `ask_to_enable()` asks "ask me first" or "automatically" each time automatic profiles are turned on.
- **`gui/core/preferences.py`:** `live_continuous` and `live_several` default to `False`.
- **`gui/widgets/live_view.py`:** `POLL_MS` 80 -> 15 and each new frame is drawn once, so the preview rate follows the camera instead of a fixed 12.5 per second; the preview width comes from the remembered setting instead of `PREVIEW_WIDTH`.
- **`hardware/cameras/system_cameras.py`:** `REQUESTED_SIZE` (Linux, when no size is chosen) 1280x720 -> 1920x1080.
- **Documentation:** headers of every touched file.

### Tests

The targeted tests ran: 47 in `test_live_identify`, `test_system_cameras`, `test_profile_storage`, `test_preferences` and `test_unknown_faces`, all passing (the desktop tests skip here because tkinter is unavailable). Live View was also run against stand-in tkinter modules: defaults all off, colour preview, face and region labels, the activity list, and Apply setting the camera mode and remembering it. Running the desktop tests against stand-in tkinter modules also showed that 1.33.0 had left `gui/tests/test_live_view.py` expecting the old "unknown (N%)" caption; the test now expects "unknown - closest *name* N%", and gains a test of the colour preview and region captions. The fast suite ran 974 tests without `97_Encryption` beside `95_Tooling`: 707 passed, 61 were skipped (desktop tests), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.33.0. None is in the changed modules.

Not run: any of this on a real camera or display (KI-051, KI-052); anything that seals templates for real, because `97_Encryption` was not available here.

---

## [1.33.0] - 2026-12-30 - Official Automatic Profiles That Explain Themselves, Live Strengthening, Remembered Choices and BRVID003

This release works on why automatic profiles appeared not to work from the camera, and extends BRVID for colour, HDR and very large pictures, in Official only. In 1.32.0 Live View made a profile only when three crops in a row agreed, so one blurred or turned-away crop started the count again, and the reason nothing was made was shown for about two seconds before the next identification replaced it. Live View now keeps the newest five crops and makes a profile when three of them agree, and an activity list keeps every profile made, strengthened or refused and what each box is waiting for. Folder syncs that strengthened an enrolled identity saved a second copy of it in the automatic-profile store, after which that person could show as too close to call against themselves; existing people are now saved back to the store they came from, and a stray copy left by 1.31.0 or 1.32.0 is ignored.

With automatic profiles and "Strengthen profiles" on, Live View also adds one live face capture to a clearly recognised, unpaused profile at most every 30 seconds, through the same checks as any other added capture. Live View's two switches and the vault file chosen on the Vault tab are now remembered between runs, as the Hardware tab's choices and the automatic-profile settings already were.

BRVID gains a third version, BRVID003: gray, RGB or RGBA at 8, 10, 12 or 16 bits, colour primaries, SDR/sRGB/linear/PQ/HLG transfer and HDR mastering metadata, up to 32768 pixels a side, written and read one frame at a time. BRVID001 and BRVID002 files are read and written as before, and every reader that takes video receives 8-bit gray frames from any version. BRVID003 does not decode other video formats (KI-049). Templates, keyring, vault and record formats are unchanged. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`biometrics/codecs/video.py`:** BRVID003 -- `BrvidWriter` (`add_frame()`, `close()` fills in the frame count), `BrvidReader` (`frames()`, `gray_frames()`), `write_video_v3()` (a refused write leaves no half file), `display_table()` (PQ decoded to nits per SMPTE ST 2084 with a soft roll-off above 100 nits; HLG and linear brought to SDR gamma) and `to_gray8()` (Rec. 709 luma). Each frame carries its timestamp, length and CRC-32; 10- and 12-bit samples above their range are refused. `read_video()` and `probe()` recognise BRVID003; `read_video()` refuses a clip whose gray frames exceed 512 MiB in total and points to `BrvidReader`.
- **`biometrics/engine/profile_storage.py`:** `combined_records(main_store, auto_store)` -- enrolled identities then automatic profiles, one record per id, the enrolled copy winning. Used by the Biometrics tab's `identity_source()` and `biometrics/app.py auto-profiles`.
- **`gui/widgets/live_view.py`:** the activity list (last 200 lines); `_strengthen()` adds a live crop with `enrollment.add_captures` when the best match clears the face threshold by `STRENGTHEN_MARGIN = 0.02`, at most every `STRENGTHEN_SECONDS = 30` per profile, and saves it to the store it came from; `LiveViewWindow` takes `main_store`, passed from `app.py` through `HardwareTab`.
- **`gui/core/preferences.py`:** `live_continuous`, `live_several` and `vault_path`; `gui/tabs/tab_vault.py` opens the remembered vault file.
- **Tests:** `biometrics/tests/test_brvid3.py` (6): every channel layout and bit depth round-trips compressed and uncompressed; PQ/HLG headers and HDR metadata; tone-mapping fixed points; 8K, 12K and 16K sizes accepted and one 16K frame written and read; damaged, truncated, unclosed and out-of-range files refused; BRVID001/002 still read. `biometrics/tests/test_unknown_faces.py` gains 2: one stray crop no longer restarts the count and the status says why; strengthening an enrolled identity saves it to its own store only. `biometrics/tests/test_profile_storage.py` gains 2: one record per id; settings survive close and reopen. `gui/tests/test_preferences.py` gains 1: Live View switches and the vault file survive a restart.
- **`docs/KNOWN_ISSUES.md`:** KI-049 (BRVID003 does not import other video files; large frames are slow in pure Python) and KI-050 (automatic profiles and live strengthening were not run on a real camera).

### Changed

- **`biometrics/engine/auto_profiles.py`:** `UnknownFaceCollector` keeps the newest `WINDOW = 5` crops and returns a plan when `PROFILE_CAPTURES = 3` of them group as one person; `.status` describes progress or the reason for waiting. `apply()` takes `main_store` and saves an existing profile back to it when its id is there; when records hold two copies of one id, the first is used.
- **`biometrics/engine/profile_storage.py`:** `apply_sync()` takes `main_store`; `gui/widgets/auto_profiles_window.py` and `biometrics/app.py auto-profiles --sync` pass the enrolled-identities store.
- **`gui/widgets/live_view.py`:** an unrecognised box reads "unknown - closest *name* *N*%"; "Identify continuously" and "Look for up to three people" are remembered.
- **Documentation:** headers of every touched file.

### Fixed

- Strengthening an enrolled identity from a folder sync no longer writes a second copy of it into the automatic-profile store.
- A single disagreeing crop no longer stops an automatic profile from being made in Live View.
- Reasons a profile was not made or strengthened are no longer lost when the next identification runs.

### Tests

The targeted tests for codecs, automatic profiles, profile storage, preferences and Live View ran: 84 tests, 60 passed and 24 skipped (desktop tests, because tkinter is unavailable here). The fast suite ran 970 tests without `97_Encryption` beside `95_Tooling`: 703 passed, 61 were skipped (desktop tests), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.32.0. None is in the changed modules.

Not run: Live View, automatic profiles and live strengthening on a real camera or display (KI-050); anything that seals templates for real, because `97_Encryption` was not available here; BRVID003 reading speed on lab machines.

---

## [1.32.0] - 2026-12-29 - Official Vault Face Unlock

This release lets a vault be opened by looking at the camera, in Official only. Face Unlock Setup... on the Vault tab, with the vault unlocked by its passphrase, picks one enrolled person and has them confirm at the camera; from then on Unlock with Face opens that vault when the camera sees that person three times in a row. The biometrics keyring must be unlocked for both, because the copy of the vault key face unlock uses is sealed under the biometrics master key. A face is not a secret -- a good photo or video of the person can pass the camera checks -- so face unlock saves typing the vault passphrase and does not replace it; the passphrase and recovery code keep working, and running Face Unlock Setup... again turns face unlock off.

Vault, keyring, record, template and BRVID formats are unchanged; vaults without face unlock behave exactly as before. Face unlock entries are kept in `data/face_unlock.json`, outside the vault file. `VaultTab` takes an optional `identity_source`, and Live View's camera reader is now `FrameReader`, shared with the face-unlock window. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`biometrics/engine/biometric_unlock.py`:** `enable()` seals the vault master key under the biometrics master key with `face_unlock_context(vault_id, identity_id)`, so it opens only for that vault and that person, and writes it owner-only to `data/face_unlock.json` (or `BRISART_FACE_UNLOCK`); `status()`, `disable()`, `open_key()` and `vault_id()`. `FaceCheck` passes after `REQUIRED_MATCHES = 3` checks in a row in which the expected person is the match, clears the face threshold by `UNLOCK_MARGIN = 0.02`, and the face crop changed by at least `MIN_CHANGE = 0.5` grey levels on average since the last check; anyone else, a too-close-to-call face, a photo/screen flag, a weak match or an unchanging picture starts it again.
- **`crypto/keyring.py`:** `Keyring.unlock_with_master_key(key)` accepts a master key held elsewhere after checking it against the keyring's check value; no KDF runs. **`crypto/context.py`:** `face_unlock_context()`.
- **`vault/store/vault_service.py`:** `VaultService.unlock_with_master_key(key, how="face")` honours the attempt lock-out, records "unlocked (face)" in the audit log, and does not count a key that is not the vault's as a failed guess (it means the setup is out of date); `VaultService.master_key`.
- **`gui/widgets/face_unlock.py`:** the camera window (preview, guide box, "Recognised Jason (2 of 3)...", the reason a check was reset, gives up after 25 seconds), `choose_identity()` (enrolled people with a face) and `camera_source()` (the remembered camera, else the first one).
- **`gui/tabs/tab_vault.py`:** Unlock with Face and Face Unlock Setup... (turn off; or pick a person, read the notice that a photo or video could also pass, confirm at the camera). **`app.py`** passes the Biometrics tab's `identity_source` to the Vault tab.
- **Tests:** `biometrics/tests/test_biometric_unlock.py` (4): the key opens only for its vault and biometrics keyring and is bound to the person and vault; turning off and a damaged file; three agreeing checks from a changing picture unlock; someone else, unsure, not recognised, photo/screen, weak and unchanging each start again. `gui/tests/test_face_unlock.py` (3; skip without tkinter): three checks of the right person call `on_pass` once with the key; someone else never does; a locked keyring unlocks nothing. `vault/tests/test_unlock_throttle.py` gains 2 (slow, real KDF): unlocking with the vault's master key works and another key is refused without counting as a failed attempt; the lock-out applies.
- **`docs/KNOWN_ISSUES.md`:** KI-047 (face unlock can be passed with a photo or video of the person) and KI-048 (face unlock was not run with the encryption library or on a display).

### Changed

- **`gui/widgets/live_view.py`:** the camera reader moved into `FrameReader` (`start()`, `stop()`, `.latest`, `.error`), which Live View and the face-unlock window both use; Live View behaves as before.
- **Documentation:** `biometrics/README.md` ("Face unlock for the vault"), `vault/README.md` ("Face unlock"), `gui/README.md`, and the headers of every touched file.

### Tests

The fast suite ran 959 tests without `97_Encryption` beside `95_Tooling`: 692 passed, 61 were skipped (desktop tests, because tkinter is unavailable), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.31.0. None is in the new modules. The face-unlock window tests and the 1.31.0 desktop tests were also run against stand-in tkinter modules and passed, and the desktop, Vault tab, face-unlock window and Biometrics tab import cleanly against them.

Not run: the two new vault tests and anything that seals or opens the vault key for real, since `97_Encryption` was not available here (KI-048); face unlock on a real display or camera; any photo or video attack (KI-047); the slow real-KDF suite.

---

## [1.31.0] - 2026-12-29 - Official Automatic Profiles: Several People at Once, Every Biometric, Linked Folders and Storage Controls

This release extends automatic profiles, in Official only. Live View now identifies up to three people at once, each in their own box drawn in their profile's colour with name and match percentage. Automatic profiles take in every biometric Identity Tools reads, not only face, voice and video; folders can be linked and synced so new files are sorted as they arrive; and profiles grow stronger as more of a person's captures are taken in. Automatic profiles are off until turned on after a storage notice, can ask before saving anything, are kept in a storage folder of the user's choosing, and can be turned off for everyone or for one person without anything being deleted.

Templates, keyring, vault, record, BRVID and Brisart Stream formats are unchanged; a strengthened template is an ordinary template with more captures, verified as before. New automatic profiles are kept in their own store (`data/auto_profiles/profiles` unless another folder is chosen); automatic profiles made by 1.30.0 stay in the enrolled-identities store, are still recognised, and are listed and deletable in the new window. `UnknownFaceCollector.offer()` now returns a plan instead of saving, and `BiometricsTab.identity_source()` returns the enrolled identities followed by the automatic profiles, with the automatic-profile store as the third value. The `auto-profiles` command saves new profiles in the automatic-profile store. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`biometrics/engine/live_identify.py`:** `slots()` gives up to three boxes across the frame -- the guide box and one of the same size either side on a wide frame, or three smaller 3:4 boxes on a 4:3 frame. `has_face()` asks the face extractor whether a crop shows face-like detail. `identify_people()` identifies each box that has a face on its own, leaves empty boxes out, and when one profile best matches two boxes keeps it only in the higher-scoring box and marks the other `duplicate`. `MAX_PEOPLE = 3`.
- **`biometrics/engine/enrollment.py`:** `add_captures(record, modality, paths, master_key)` strengthens an enrolled template. Each capture passes the enrolment checks (quality, photo/screen, video liveness) and must match the template's first capture at the modality's threshold; comparing with the first capture, never one added later, keeps the template anchored to the person who enrolled. The first capture always stays and the newest others fill the remaining places up to five. A template from an older feature version is refused.
- **`biometrics/engine/auto_profiles.py`:** `modality_for()` reads a modality word from the file name or the two folders above it (`iris`/`eyes`, `fingerprints`, `palm vein`, `keystroke`, `ecg`, ...), ignoring a word that names a different kind of file, so all 19 modalities can be taken in; CSV recordings need the word. `person_folder()` treats modality sub-folders (`Ana/iris`, `Ana/voice`) as the person's folder. `apply()` gains `strengthen` (matched files are added through `add_captures`) and `paused` (those profiles get nothing).
- **`biometrics/engine/profile_storage.py`:** the automatic-profile settings -- on/off, the notice accepted, ask before saving, strengthen, one folder per person, sync on unlock, storage folder, linked folders, profiles with storing off -- in `~/.brisart/identity_tools/auto_profiles.json` (or `BRISART_AUTO_PROFILES_SETTINGS`), checked on load and save and written owner-only. `open_store()`, `linked_files()`, `new_files()`, `plan_sync()`, `apply_sync()`, `set_paused()` and `forget_files()`. A sync reads only linked files whose contents were not taken in before, recognised by SHA-256 in `<storage>/ingested.json`; unsure, unmatched, unreadable and conflicting files are read again next time.
- **`gui/widgets/auto_profiles_window.py`:** the Automatic Profiles window, opened from Biometrics > Automatic Profiles.... Switches for the settings above; turning automatic profiles on the first time shows the storage notice and asks where to store them; turning them off says how many profiles stay and that nothing was deleted. The storage folder with Change...; linked folders with Add Folder..., Remove and Sync Now (the plan is shown, and saved on Yes while asking is on); and every automatic profile with its biometrics, where it is kept and whether storing is on, with Storing On/Off, Rename..., Delete and Delete All Automatic.
- **`gui/widgets/live_view.py`:** one box per person in that profile's colour (ten colours, each profile always the same one), unknown red, unsure or repeated amber, empty boxes a grey dashed outline; a Box / Profile / Match / Result row per person; "Look for up to three people"; the automatic-profiles switch, shared with the window. When an unknown face is steady in a box, Live View asks "Create Profile N for them?", naming the storage folder; No leaves that box alone for 60 seconds. With asking off, the profile is saved and announced.
- **`biometrics/app.py`:** `auto-profiles --strengthen` and `--sync`; `--purge` empties both stores and forgets the taken-in files. The plan's modality column is wider, for names such as `hand_geometry`.
- **Tests:** `biometrics/tests/test_add_captures.py` (4): the same person is added with the first capture kept and at most five in all; someone else is refused with the score; nothing added leaves the record alone; an old template or a missing modality is refused. `biometrics/tests/test_profile_storage.py` (5): everything off until turned on; bad settings dropped; storing off for one profile; only new files read, a renamed copy skipped, an edited file read, unfiled files read again, `forget_files()`; turning off deletes nothing. `biometrics/tests/test_auto_profiles.py` gains 5 (12 in all): strengthening only when asked; a paused profile untouched; modality names; person folders; three people's face, iris and fingerprint folders linked into three profiles with nobody mixed. `biometrics/tests/test_unknown_faces.py` gains 2 (4 in all), with the real face extractor and matcher: two people and an empty box in one frame identified as their own profiles; the same person in two boxes counted once beside a stranger; two strangers side by side becoming two profiles at once and recognised afterwards. `biometrics/tests/test_live_identify.py` gains 2 (9 in all): box geometry on wide, 4:3 and tiny frames; empty boxes never identified. `gui/tests/test_live_view.py` gains 2 (4 in all; skip without tkinter): profile colours and the unknown, unsure, repeated and photo/screen captions. `gui/tests/test_auto_profiles_window.py` (5; skip without tkinter): the notice declined, accepted with a chosen folder and not shown again, a cancelled folder picker, the turning-off message, and the plan text.
- **`docs/KNOWN_ISSUES.md`:** KI-045 (Live View boxes are fixed) and KI-046 (encryption migration does not cover the automatic-profile store).

### Changed

- **`biometrics/engine/auto_profiles.py`:** `UnknownFaceCollector.offer(frame, result, existing_ids, box=None)` returns a one-person plan once an unknown face is steady and saves nothing; the caller asks or saves. It crops the box it is given and removes crops as they drop out of the last three.
- **`gui/tabs/tab_biometrics.py`:** Auto Profiles... and Delete Auto Profiles are replaced by Automatic Profiles...; `identity_source()` includes the automatic profiles; `main_store()` and `refresh_list()` are public for the window; after an unlock, new files in the linked folders are sorted when "Check linked folders each time the keyring is unlocked" is on.
- **Documentation:** `biometrics/README.md` ("Live identification" and "Automatic profiles"), `gui/README.md`, `hardware/README.md` ("After connecting: Live View"), KI-043 and KI-044, and the headers of every touched file.

### Removed

- **Live View's per-window "Make profiles for unknown faces"**, replaced by the shared automatic-profiles switch.
- **`BiometricsTab._purge_auto_profiles()`** and the one-off folder flow in `BiometricsTab._auto_profiles()`; Delete All Automatic and linked folders replace them.

### Tests

The fast suite ran 952 tests without `97_Encryption` beside `95_Tooling`: 688 passed, 58 were skipped (desktop tests, because tkinter is unavailable), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.30.0. None is in the new or changed modules. The desktop tests that skip here were also run against stand-in tkinter modules and passed. Live View was run against stand-in widgets with synthetic faces drawn into the boxes: two strangers side by side were asked about one at a time; No saved nothing and left that box alone; Yes saved Profile 1 and Profile 2, which were then shown in two colours at 97% and 98% with the empty middle box dashed grey; with asking off a third person was saved without a question; with automatic profiles off nothing was saved; no crops were left in the temporary folder. The Automatic Profiles window was run the same way on a linked folder of two people with face and iris sub-folders: Sync Now made two profiles, each with face and iris; a second sync found no new files; Storing On/Off, Rename, turning off (both profiles kept) and Delete All Automatic worked.

Not run: Live View with real people or on a real display (KI-043, KI-045); automatic profiles and strengthening on real captures (KI-044); sealing, opening and saving with the encryption library present, since `97_Encryption` was not available here -- `add_captures()` was tested with stand-in sealing; the CLI `auto-profiles` command beyond `--help`, for the same reason; the slow real-KDF suite.

---

## [1.30.0] - 2026-12-29 - Official Automatic Profiles: Sorting Unlabelled Photos, Voice and Video into People

This release adds automatic profiles, in Official only. Given a pile of unlabelled photos, WAV recordings and video clips, Identity Tools works out which ones show the same person, files each under the enrolled profile it matches, and -- when automatic profile making is on -- starts a new numbered profile ("Profile 1", "Profile 2", ...) for each person nobody has enrolled. The same works from the camera: with "Make profiles for unknown faces" on in Live View, a face that matches nobody becomes a profile after three agreeing crops and is recognised from then on. Automatic profile making is off unless chosen, a plan is shown before anything is saved, and every automatic profile can be deleted in one step.

Templates, keyring, vault, record, BRVID and Brisart Stream formats are unchanged; automatic profiles are ordinary identities whose ids start with `auto-`. `BiometricsTab.identity_source()` now returns the identity store as a third value. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`biometrics/engine/auto_profiles.py`.** `plan()` reads each file by suffix (photos as `image_modality`, default face; `.wav` voice; `.brvid` and `.avi` video), then, per modality, joins files and enrolled profiles while their average similarity -- every member against every member -- stays at or above `cluster_threshold()`; enrolled profiles are never joined together. With `group_by_folder`, a folder's files are one person, which links photo, voice and video. Each file is reported as matched, new, unmatched (making off), unsure (within 0.03 of two profiles), conflict (a folder matching two profiles) or unreadable, with a percentage. `apply()` enrols new profiles (`auto-NNNN`, numbered after the highest existing one, up to five captures per modality, through the normal capture checks, keeping the modalities that pass), adds a modality an existing profile lacks, and never changes an existing template. `known_profiles()` opens enrolled templates for comparison. `UnknownFaceCollector` keeps crops of an unrecognised camera face in an owner-only temporary folder and makes a profile once the last three group as one person; a recognised or too-close-to-call face clears them, and a photo/screen flag is never kept. `CLUSTER_THRESHOLDS = {"face": 0.85}`.
- **`biometrics/app.py`:** `auto-profiles PATH...` (files or folders) with `--create`, `--by-folder`, `--image-modality`, `--dry-run` and `--purge`.
- **`gui/tabs/tab_biometrics.py`:** Auto Profiles... (choose a folder; answer whether to make new profiles and whether each sub-folder is one person; the plan is shown; save on OK) and Delete Auto Profiles.
- **`gui/widgets/live_view.py`:** "Make profiles for unknown faces", off each time the window opens; a new profile is announced under the decision line.
- **Tests:** `biometrics/tests/test_auto_profiles.py` (7), with unlabelled, shuffled files of four people (face, voice) and three (video), three captures each: one profile per person per modality with none split and none mixed; folders linking face, voice and video into one profile per person; enrolled people filed under their profiles and strangers numbered after `auto-0007`; automatic making off leaving strangers unmatched; a folder matching two profiles as a conflict; unreadable files; `apply()` capping captures at five, adding a missing modality and leaving the existing template alone. `biometrics/tests/test_unknown_faces.py` (2), with the real face extractor and matcher on faces drawn into camera frames: two strangers in turn become Profile 1 and Profile 2, are each recognised afterwards and told apart, a third person matches neither, and no crops are left behind; a known face clears collected crops and a photo/screen flag is never kept.
- **`docs/KNOWN_ISSUES.md`:** KI-044 (automatic profile grouping is calibrated on synthetic people only).

### Changed

- **Documentation:** `biometrics/README.md` gains "Automatic profiles", including when to use them; `gui/README.md` describes Auto Profiles and the Live View option; the headers of every touched file.

### Tests

The fast suite ran 927 tests without `97_Encryption` beside `95_Tooling`: 670 passed, 51 were skipped (desktop tests, because tkinter is unavailable), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.29.0. None is in the new modules. Before the grouping rule was chosen, single-best-pair grouping was measured on the same synthetic people: it split some faces and voices and mixed people in video; average grouping split and mixed nobody across 8 people (face, voice, video) and 10 further people (face at 0.82 and 0.85). Run against stand-in tkinter widgets: Auto Profiles... on a folder of two people's photos and recordings planned and saved "Profile 1" and "Profile 2", each with 3 face and 3 voice, and Delete Auto Profiles removed both; Live View still identified and showed the locked-keyring message. The suite now takes about three minutes here, a minute of it the automatic profile tests.

Not run: automatic profiles on real people (KI-044); Live View on a real display (KI-043); sealing and saving with the encryption library present, since `97_Encryption` was not available here; the slow real-KDF suite.

---

## [1.29.0] - 2026-12-29 - Official Live View: Camera Picture, Face Guide Box and Match Percentages

This release answers what happens after a camera connects, in Official only. Live View, opened from the Hardware tab for a connected camera, shows the camera picture with a face guide box, and beside it every enrolled identity with its face match as a percentage, best first, under one decision line: who it is, that nobody matches, or that two profiles are too close to tell apart. It also fixes the first real-camera report: on a Surface laptop the front camera was found and opened, but Connect failed because the first picture was flat.

Templates, keyring, vault, record, BRVID and Brisart Stream formats are unchanged, and no re-enrolment is needed; faces enrolled from files still verify as before. For Live View, faces should be enrolled with the Camera button, which now saves the guide-box crop for the face modality. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`biometrics/engine/live_identify.py`.** `guide_box()` (a centred 3:4 box), `crop()`, `face_crop()`, `percent()` and `identify(frame, records, master_key)`, which writes the crop to an owner-only temporary folder for the length of the call and scores it against every enrolled face with `verification.verify_modality` (replays refused, photo/screen screen on). Results are sorted best first; the decision is `match`, `ambiguous` (two passing scores within 0.03), `no_match` or `no_faces_enrolled`; records without a face or whose template cannot be opened are listed in `skipped`.
- **`gui/widgets/live_view.py`.** The Live View window: preview at up to 480 pixels wide with the guide box drawn in amber, then green with the name and percentage on a match or red on no match; an Identity / Match / Result table; Identify continuously (every 2 seconds), Identify Now and Restart Camera. Frames are read on one background thread and identification runs on another; dark frames are skipped; a locked keyring or a stopped camera is shown in the window.
- **`gui/tabs/tab_hardware.py`:** a Live View button, enabled for a connected frame device. **`gui/tabs/tab_biometrics.py`:** `identity_source()` returns the enrolled records and the unlocked key, or says to unlock the keyring; **`app.py`** passes it to the Hardware tab.
- **`hardware/cameras/system_cameras.py`:** `picture_spread()` and a warm-up in `hold()`: an opened camera is read for up to 3 seconds until a picture is not flat. `CameraFrameSource.describe()` now also gives the camera's name, pixel format and size, so connection reports show what was opened.
- **`hardware/connectors/auto_detector.py`:** `capture_still(..., face_box=True)` saves only the guide box; the Enroll/Verify Camera button uses it for the face modality.
- **Tests:** `biometrics/tests/test_live_identify.py` (7): guide box and crop geometry for wide, narrow and 1x1 frames; ranking, skipped records and all four decisions; a presentation attack never matching; no probe left behind, also on a write error; percentage clamping. `gui/tests/test_live_view.py` (2; skip without tkinter): the preview is a valid PGM within the width, and the decision lines. `hardware/tests/test_system_cameras.py` gains 2 (14 in all): a face still is exactly the guide box; a camera whose first three pictures are black now connects (this test fails with the warm-up turned off, reproducing the Surface report).
- **`docs/KNOWN_ISSUES.md`:** KI-043 (Live View has no face finder and was not run on a display); KI-042 records the Surface report.

### Changed

- **Documentation:** `hardware/README.md` gains "After connecting: Live View" and what a blank-frame report means; `biometrics/README.md` gains "Live identification"; `gui/README.md` lists `live_view.py`; the headers of every touched file.

### Fixed

- **A webcam failed Connect with "the frame is blank or nearly uniform"** when its first pictures were dark while exposure settled, as on a Surface laptop's front camera. Opening a camera now waits up to 3 seconds for a picture that is not flat; a camera that stays flat still fails, with the same message.

### Tests

The fast suite ran 918 tests without `97_Encryption` beside `95_Tooling`: 661 passed, 51 were skipped (desktop tests and the two Live View helper tests, because tkinter is unavailable), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.28.0. None is in `hardware`, `gui` or the new modules. The Live View helper tests and the window itself were also run against stand-in tkinter widgets with a stand-in camera and a stand-in matcher: the camera thread delivered frames, the preview was drawn, identification ranked Ana (88%, passes) above Ben (30%, below threshold) with the decision "Identified: Ana (88% match)", and with a locked keyring the window showed the unlock message.

Not run: Live View on a real display or with real faces (KI-043), so real match percentages are unknown; the warm-up fix on the Surface camera (KI-042); the macOS and Linux camera code with a camera; the slow real-KDF suite.

---

## [1.28.0] - 2026-12-29 - Scan on Request, Remembered Choices and Camera Access

The Hardware tab no longer scans on its own; it scans when Scan for Devices is pressed. Its options, the devices added by address, the folder stills were last saved to and the camera last connected are now remembered between runs. The review also found that a connected camera was readable by any program on the computer, that a camera shared by one program could not be used from another, and three Hardware tab faults; all are fixed below.

Brisart Stream records, discovery entries, templates, keyring, vault, record and BRVID formats are unchanged, and no re-enrolment is needed. `camera:N`, `--stream auto`, `devices --detect`, `--cameras` and `--serve-camera` work as in 1.27.0. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`gui/core/preferences.py`.** `load()`, `save()` and `update()` keep Include network, Connect automatically, devices added by address (up to 50), the last save folder and the last connected camera in `~/.brisart/identity_tools/desktop.json` (or `BRISART_IDENTITY_PREFERENCES`), written atomically and owner-only. Unknown keys, wrong types, over-long text and malformed device entries are dropped on load and save. Nothing secret is stored.
- **`gui/tabs/tab_hardware.py`:** Forget Device removes a device, including a remembered address.
- **`hardware/cameras/system_cameras.py`:** `hold()`, `held()` and `CameraFrameSource`, the frame connector for `camera:N`, which reads the camera directly and leaves it open until `release()`.
- **`hardware/connectors/auto_detector.py`:** `camera_or_none(source)`, so the Camera button falls back to the first camera when the remembered one is gone.
- **Tests:** `gui/tests/test_preferences.py` (4): choices survive a restart with owner-only permissions; a missing, damaged or hand-edited file gives clean values; an unwritable location is not fatal. `hardware/tests/test_system_cameras.py` gains 3 (12 in all): a connected camera opens no port and announces nothing; a camera shared by another program is read through its stream, including by `auto`; a remembered camera that is gone falls back. `gui/tests/test_tab_hardware.py` gains 2 (5 in all; skip without a display): nothing is scanned when the tab opens and remembered choices come back; Forget Device removes a remembered device.

### Changed

- **`gui/tabs/tab_hardware.py`:** the "Scan automatically" option and its 5-second timer are removed; a scan runs only from Scan for Devices. Include network and Connect automatically are restored from, and saved to, the preferences; the save dialog opens in the last save folder; connecting a camera remembers it for the Camera button. Closing the tab closes every camera it opened.
- **`gui/widgets/dialogs.py`:** the Camera button uses the camera last connected in the Hardware tab, else the first camera.
- **Documentation:** `hardware/README.md` (scan on request, direct camera reading, remembered choices, `--detect`, and the architecture tree, which now lists `system_cameras.py` and `test_system_cameras.py`), `gui/README.md` (`preferences.py`; the stray Hardware paragraph under "Attachment list" is folded into the sections it belongs to), the headers of every touched file, and KI-041.

### Fixed

- **A connected camera was readable by other programs.** Since 1.25.0, Connect, `--stream camera:N` and the Camera button served the camera as a Brisart Stream on a local TCP port with a registry entry, so any program or user on the computer could read the webcam while it was connected. Identity Tools now reads its cameras directly through `CameraFrameSource` (`hardware/connectors/loader.py`); no port is opened and nothing is announced. Sharing a camera is only done on request with `devices --serve-camera`.
- **A camera shared by one program could not be used from another.** `auto_detector.find()` hid the sharing program's stream and listed the camera itself, so `--stream auto` in a second window tried to open a camera already in use. Another program's share is now listed as its stream instead of the camera; the sharing program still lists the camera.
- **Connect automatically connected only the first new device** of each scan; it now connects each one in turn.
- **A lost device stayed lost** after it came back; a later scan now marks it connected again.
- **Two actions could run at once** when a button was pressed during a scan, connection or read; buttons are now ignored while work is running.

### Removed

- **"Scan automatically"** and `AUTO_SCAN_MS` in `gui/tabs/tab_hardware.py`.
- **Leftover files from earlier releases:** `hardware/connectors/frame_stream.py`, `hardware/tests/test_frame_stream.py` (replaced in 1.23.0) and `hardware/connectors/stream_session.py` (renamed to `auto_detector.py` in 1.27.0). They were still in the tree because extracting an update does not delete files; nothing imported them.

### Tests

The fast suite ran 907 tests without `97_Encryption` beside `95_Tooling`: 652 passed, 49 were skipped (desktop tests, because Tk is unavailable), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.27.0. None is in `hardware` or `gui`. The Hardware tab's code was also run against stand-in widgets with a stand-in camera: opening it scanned nothing; Scan found the camera and Connect automatically connected it; Capture Still... wrote a PGM and remembered the folder; Disconnect and Forget Device closed the camera; no error was shown. `devices --detect` and `devices --cameras` ran and found nothing, as this environment has no devices. Every file compiles, and no module outside the standard library is imported apart from the encryption library.

Not run: any physical camera; the Windows and macOS camera code (KI-042); the Hardware tab in a real window (KI-041); the slow real-KDF suite.

---

## [1.27.0] - 2026-12-29 - Official Brisart Auto Detector

This release puts all device finding under one name and one module, the Brisart Auto Detector, in Official only. Scan for Devices in the Hardware tab, `devices --detect` and every `--stream auto` now ask the same detector, which gathers this computer's cameras, Brisart Stream devices and serial ports in a single list. Until now `--stream auto` looked only for bridged devices, so on a laptop it never found the webcam; it now does, and `capture OUT --stream auto` takes a picture from the webcam when it is the only camera.

Brisart Stream records, discovery entries, templates, keyring, vault, record and BRVID formats are unchanged, and no re-enrolment is needed. `devices --discover` still works and is the same as `--detect`. Two names are gone: the module `hardware/connectors/stream_session.py` is now `hardware/connectors/auto_detector.py`, and the connector name `frame-stream` is removed -- use `brisart-stream`, which reads frames and every other kind. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`hardware/connectors/auto_detector.py`:** `resolve(source, kind, seconds)` turns `auto`, `auto:NAME`, `auto-network` and `auto-network:NAME` into the one detected device of that kind, cameras included (`camera:N`); none or several give a `ConnectorError` listing what was found and any reason cameras could not be listed.
- **`biometrics/app.py`:** `devices --detect` prints every detected device with the source to use (`camera:0`, `tcp://...`, `serial:...`).
- **`gui/tabs/tab_hardware.py`:** a "Brisart Auto Detector" heading above the device list.
- **Tests:** `hardware/tests/test_system_cameras.py` gains 1 (9 in all): `auto` picks the webcam, matches it by name and reads it through the loader, refuses it for cards, and asks for a name when a bridged camera is also found.

### Changed

- **`hardware/connectors/stream_session.py` renamed to `auto_detector.py`**, with its header describing it as the Brisart Auto Detector; `gui/tabs/tab_hardware.py`, `gui/widgets/dialogs.py`, the tests and the headers that named it follow.
- **`hardware/connectors/loader.py`:** `auto` sources are resolved by `auto_detector.resolve()` instead of `stream_discovery.resolve()`, which still exists for stream-only lookups.
- **`devices --discover`** is now `--detect` (the old flag still works) and lists cameras, stream devices and serial ports as one list.
- **Documentation:** `hardware/README.md` gains "The Brisart Auto Detector"; references to the 1.22.0 Brisart Frame Stream name are removed from `brisart_stream.py` and `hardware/README.md`.

### Removed

- **The `frame-stream` connector name** in `hardware/connectors/loader.py`. `--connector frame-stream` must become `--connector brisart-stream`.

### Tests

The fast suite ran 898 tests without `97_Encryption` beside `95_Tooling`: 645 passed, 47 were skipped (desktop tests, because Tk is unavailable), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.26.0. None is in `hardware` or `gui`. `devices --detect` ran and reported no devices, as this environment has none.

Not run: any physical camera; the Windows and macOS camera code (KI-042); the Hardware tab in a real window (KI-041); the slow real-KDF suite.

---

## [1.26.0] - 2026-12-29 - Official Camera Detection on Windows, macOS and Linux, and Camera Capture in Enroll and Verify

This release makes Scan find cameras on whichever system the lab uses, in Official only. 1.25.0 read cameras on Windows and Linux; macOS now joins them through AVFoundation, so a Mac's FaceTime camera, USB webcams, Continuity Camera and capture devices are listed as `camera:N` on the first scan, like everywhere else. Cameras whose Windows driver refuses 32-bit pictures are now read in their own format, and Linux cameras that do not offer YUYV are tried in five more formats. Connecting, capturing and reading work the same on every system, and the Enroll and Verify dialogs can take a still straight from the camera.

Brisart Stream records, discovery entries, templates, keyring, vault, record and BRVID formats are unchanged, and no re-enrolment is needed. `camera:N`, `devices --cameras` and `devices --serve-camera` work as in 1.25.0. Systems other than Windows, macOS and Linux still need a bridge. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`hardware/cameras/system_cameras.py`, macOS:** cameras are listed with `AVCaptureDevice devicesWithMediaType:` and read through an `AVCaptureSession` with an `AVCaptureVideoDataOutput` asking for 32-bit BGRA at 1280x720 where offered; pictures arrive through a delegate class registered at run time with the Objective-C runtime, all through `ctypes`. Camera access turned off in System Settings raises `CameraError` saying where to allow it; a first-time access prompt that is not yet answered makes `read_frame()` say so after 5 seconds.
- **`hardware/connectors/stream_session.py`:** `capture_still(path, source=None)` saves one still from a camera (the first one when none is named) and frees the camera afterwards unless it was already connected.
- **`gui/widgets/dialogs.py`:** a Camera button beside Browse... for every image modality in the Enroll and Verify dialogs; the still goes to a private temporary folder and its path fills the field.
- **Tests:** `hardware/tests/test_system_cameras.py` gains 2 (8 in all): a still from the first camera that is then freed while a connected camera stays connected, and a still refused when there is no camera.

### Changed

- **`hardware/cameras/system_cameras.py`, Windows:** when the camera's driver refuses BGRX through video processing, the camera's own formats are tried and NV12, YUY2 or MJPG is served as `nv12`, `yuy2` or `mjpeg`; a camera offering none of them is refused with the formats it offered.
- **`hardware/cameras/system_cameras.py`, Linux:** after YUYV, MJPG, GREY, UYVY, NV12 and RGB3 are asked for in turn; JPEG, YU12, BGR3 and Y16 are also accepted when a driver picks them.
- **Documentation:** `hardware/README.md` covers all three systems, the Camera button, and what to check on Windows and macOS when no camera connects; `gui/README.md` mentions both; KI-042 now covers the macOS path.

### Tests

The fast suite ran 897 tests without `97_Encryption` beside `95_Tooling`: 644 passed, 47 were skipped (desktop tests, because Tk is unavailable), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.25.0. None is in `hardware` or `gui`. The 8 camera tests passed with a stand-in camera. The Windows and macOS code was only parsed, as it cannot run here.

Not run: any physical camera; the Windows and macOS camera code at all (KI-042); the Hardware tab and dialogs in a real window (KI-041); the slow real-KDF suite.

---

## [1.25.0] - 2026-12-29 - Official Built-in Camera Detection: Webcams Found Without a Bridge

This release makes Scan for Devices find the computer's own cameras, in Official only. Until now the Hardware tab and `--stream auto` listed only devices whose bridge program was running, so a laptop webcam never appeared. Identity Tools now asks the operating system for its cameras -- Windows Media Foundation, or Video4Linux2 on Linux -- through the Python standard library, lists each as `camera:N`, and on Connect serves it as a Brisart Stream on this computer. From there it is read exactly like any bridged device, with the same boundary checks, decoding and matching.

Brisart Stream records, discovery entries, templates, keyring, vault, record and BRVID formats are unchanged, and no re-enrolment is needed. Existing `--stream` addresses and connectors work as before. The leftover `hardware/connectors/frame_stream.py` and `hardware/tests/test_frame_stream.py` from 1.22.0 are removed; `frame-stream` remains a name for the frame reader. macOS cameras still need a bridge. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`hardware/cameras/system_cameras.py`.** `list_cameras()` returns each camera's index, name, device and backend. On Windows it enumerates video capture devices with `MFEnumDeviceSources` and reads them through a source reader with video processing on, so NV12, YUY2 and MJPG webcams all deliver 32-bit BGRX pictures, served as `bgra32` (bottom-up pictures are turned upright). On Linux it lists `/dev/video*` nodes that report video capture and streaming (skipping metadata nodes) and reads them through memory-mapped buffers, requesting YUYV at 1280x720 and serving MJPEG or GREY when that is what the driver gives. `serve(index)` starts one `StreamBridge` per camera and reuses it; `release()` and `release_all()` stop it and free the camera. A camera in use by another program, blocked by privacy settings, unplugged or silent for 5 seconds raises `CameraError` with the reason.
- **`hardware/connectors/stream_session.py`:** `find()` lists cameras first (`via` "system"), hides a served camera's own stream entry so it is listed once, and leaves anything that stopped cameras from being listed in `last_notes`; `release(source)` frees a camera.
- **`hardware/connectors/loader.py`:** `brisart-stream` accepts `camera:N`, so every `--stream` option takes it; a camera asked for a non-frame kind is refused.
- **`biometrics/app.py`:** `devices --cameras` and `devices --serve-camera N` (with `--network`, served to the network); `devices` and `devices --discover` also list cameras.
- **Tests:** `hardware/tests/test_system_cameras.py` (6): a webcam listed with no bridge running; connect, read and release with one camera opened and reused, and its stream listed once; `--stream camera:N` through the loader; bad sources and a missing camera; a camera-list failure reported in `last_notes`; the Video4Linux2 request numbers.
- **`docs/KNOWN_ISSUES.md`:** KI-042 (built-in camera access was not run on a physical camera).

### Changed

- **`gui/tabs/tab_hardware.py`:** cameras appear on the first scan; the scan writes `last_notes` to the activity log; Disconnect, a failed connection and a failed action free the camera so its light goes off.
- **Documentation:** `hardware/README.md` gains "This computer's cameras", including what to check when none is listed; the loader and tab headers describe camera sources.

### Removed

- **`hardware/connectors/frame_stream.py`** and **`hardware/tests/test_frame_stream.py`**, replaced in 1.23.0 by `brisart_stream.py` and `test_brisart_stream.py` and no longer imported.

### Tests

The fast suite ran 895 tests without `97_Encryption` beside `95_Tooling`: 642 passed, 47 were skipped (desktop tests, because Tk is unavailable), and the 206 failures and errors are in `biometrics`, `crypto`, `packages` and `vault` -- the same count, with the same encryption-not-found cause, as 1.24.0. None is in `hardware` or `gui`. The 6 new camera tests and the existing stream, discovery, connector and camera tests (44 in all) passed. `devices --cameras` ran and reported no cameras, as this environment has none.

Not run: any physical camera; the Windows Media Foundation path at all (KI-042); the Hardware tab in a real window (KI-041); the slow real-KDF suite.

---

## [1.24.0] - 2026-12-29 - Official Hardware Tab, Automatic Device Discovery and a Ready Stream Bridge

This release makes Brisart Stream devices find and connect themselves, in Official only. A device's bridge program now announces itself -- to this computer through a small registry entry, and to the local network on request -- and Identity Tools finds it. The desktop gains a **Hardware** tab that scans for devices every few seconds, connects to them after the connection checks pass, and reads a still, a scan, a card or a recording with one click. On the command line, `devices --discover` lists what is found and `--stream auto` connects to it. A ready bridge, `hardware/connectors/stream_bridge.py`, turns one function that reads a device into a discoverable Brisart Stream device; the discovery rules are documented so bridges in other languages can follow them.

Brisart Stream records, templates, keyring, vault, record and BRVID formats are unchanged, and no re-enrolment is needed. Existing `--stream` addresses, Python connectors and built-in connectors work as before. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`hardware/connectors/stream_discovery.py`.** `discover(seconds, network, folder)` reads registry entries (`~/.brisart/streams`, or `BRISART_STREAM_REGISTRY`) refreshed in the last 10 seconds, and with `network=True` sends a `BRSQ1` query with 16 random bytes to multicast group `239.255.47.81`, port `47810`, accepting only `BRSA1` answers that echo those bytes. An answer's host is the address it came from, never one named inside it. Entries are JSON with a name, a kind, a port and optional vendor, model and serial (up to 80 printable characters each, 2,048 bytes in all); damaged, stale and out-of-range entries are skipped. A bridge on this computer that also answers the network is listed once. `choose()` and `resolve()` turn `auto`, `auto:NAME`, `auto-network` and `auto-network:NAME` into a `tcp://` address, refusing with the devices found when none or several fit; plain `auto` never uses the network.
- **`hardware/connectors/stream_bridge.py`.** `StreamBridge(name, kind, read, ...)` serves Brisart Stream records over TCP from `read()`, keeps an owner-only registry entry refreshed every 3 seconds and removes it on `stop()`, answers network queries with `network=True`, and signs frames, cards and recordings with `tag_key`. `start()`, `stop()`, `serve_forever()` and use as a context manager. `network=True` on a loopback address is refused.
- **`hardware/connectors/stream_session.py`.** `find()` (discovered devices plus serial ports as scanners), `check()` (the connector checks), `read_one()`, `save()` and `describe()` -- the Hardware tab's steps, runnable without a window.
- **`gui/tabs/tab_hardware.py`.** The Hardware tab: Scan for Devices, Connect, Disconnect, Connect by Address..., and a read button labelled by the selected device's kind (Capture Still..., Read Scan, Read Card, Record...); Scan automatically (every 5 s, on by default), Include network, Connect automatically; a device list with kind, product, address and status (found, connected, failed, lost) and an activity log. `app.py` adds it after Packages.
- **`biometrics/app.py`:** `devices --discover`, `--network` and `--seconds`; every `--stream` option accepts `auto`, `auto:NAME`, `auto-network` and `auto-network:NAME`, resolved in `hardware/connectors/loader.py`.
- **Tests:** `hardware/tests/test_stream_discovery.py` (6): a bridge found and read through `auto`; all four kinds through `find`, `check`, `read_one` and `save`; `auto` with none, two and a named device; stopped, stale and damaged entries skipped; entry validation on both sides; network discovery answered with the sender's address (skipped where multicast is blocked). `gui/tests/test_tab_hardware.py` (3; skip without a display): the device list, the read button following kind and connection, and disconnect.
- **`docs/KNOWN_ISSUES.md`:** KI-040 (device discovery is not authenticated) and KI-041 (the Hardware tab was not run on a display).

### Changed

- **Documentation:** `hardware/README.md` describes automatic discovery, the Hardware tab, the ready bridge and the two rules a bridge in another language follows; `docs/README.md` and `gui/README.md` mention the Hardware tab; KI-037 notes what the desktop now covers. `gui/core/busy.py` and `gui/widgets/dialogs.py` list the new tab among their users.

### Tests

The fast suite ran 889 tests without `97_Encryption` beside `95_Tooling`: 636 passed, 47 were skipped (44 desktop tests and the 3 new ones, because Tk is unavailable), and the 206 failures and errors are the same tests, with the same encryption-not-found cause, as in a run of the unchanged 1.22.0 tree. The multicast network test ran and passed here. From the command line, a running bridge serving BGR frames on the network was listed by `devices --discover` and `devices --network`, and `capture --stream auto` and `capture --stream "auto-network:lab ir camera"` both saved stills from it; `scan --stream auto` refused with the devices found, as there was no scanner. The Hardware tab's code was run against stand-in widgets with two live bridges: a scan found both and connected one automatically, Connect and the read buttons saved a frame and showed a card, disconnect turned the read button off, and a stopped bridge was marked lost.

Not run: the Hardware tab in a real window (KI-041); any physical device; network discovery across two computers; the slow real-KDF suite.

---

## [1.23.0] - 2026-12-29 - Official Brisart Stream: One Connection for Every Device

This release makes the Brisart Stream the base connection for research labs, in Official only. The lab's own program, built on its device's SDK in any language, writes Brisart Stream records, and every Identity Tools command that reads a device takes them with `--stream`. 1.22.0's frame records are joined by three more record types, so cameras, barcode and QR scanners, smart-card, NFC and RFID readers, and signature pads, keyboard capture, electronic noses, ECG, DNA and saliva instruments all connect the same way. Nothing of Identity Tools runs in the lab's program, and nothing of the lab's program runs in Identity Tools; once a record is read, the same boundary checks, tags, replay checks, decoding and matching apply as before.

Frame records are byte-for-byte the 1.22.0 Brisart Frame Stream, so existing frame writers need no change, and `frame-stream` still names the frame reader. Python connectors (`--connector`) and the built-in `http-camera`, `keyboard` and `serial` connectors work as before. Templates, keyring, vault, record and BRVID formats are unchanged, and no re-enrolment is needed. Code that imported `hardware.connectors.frame_stream` must import `hardware.connectors.brisart_stream`: `FrameStreamSource` is `StreamFrameSource`, `FrameStreamError` is `StreamError`, and `decode_header()` is `decode_frame_header()`. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`hardware/connectors/brisart_stream.py`** (replaces `frame_stream.py`). Record types `BRF1` frame (unchanged), `BRL1` line (12-byte header, then 1 to 4,096 scan bytes; no tags), `BRC1` card (12-byte header with UID and technology lengths, optional 32-byte tag, then UID, technology and up to 65,536 data bytes) and `BRS1` samples (12-byte header, optional tag, then up to 16 MiB of UTF-8 text: `modality=NAME`, the CSV header and the rows, as in that modality's files). Writers `encode_frame()`, `encode_line()`, `encode_card()`, `encode_recording()`; readers `StreamFrameSource`, `StreamLineSource`, `StreamCardSource`, `StreamSampleSource`, sharing one source handler for files, named pipes, `-`, `tcp://HOST:PORT` and loopback-only `listen://HOST:PORT`; `for_kind()`. A record of another type than the command reads is refused with both types named. Tags on frames, cards and recordings are checked against `contracts.canonical_bytes()`, as for Python connectors.
- **`hardware/connectors/loader.py`:** built-in `brisart-stream`, which serves every kind -- the command's kind picks the record type, or `kind=frame|line|card|samples` for `connector-check`. `kind` is passed as text.
- **`biometrics/app.py`:** `--stream SOURCE` on `scan`, `read-card` and `record` (where it replaces the required `--connector` as one of two choices); `badge link ID --stream SOURCE` and `--card-stream SOURCE`; `verify --badge-stream SOURCE` and `--badge-card-stream SOURCE`. `capture --stream` now reads through `brisart-stream`. `devices` lists every `--stream` use.
- **Tests:** `hardware/tests/test_brisart_stream.py` (13; replaces `test_frame_stream.py`'s 8): the 1.22.0 frame tests, plus line, card and recording round trips including keystroke rows that start with a key name, tags on cards and recordings and a changed card refused, the wrong record type named, short-record refusals, and 2,000 randomly damaged streams of each new record type.

### Changed

- **Documentation:** `hardware/README.md` leads with the Brisart Stream -- which record each device sends, which command reads it, and every record layout -- with the connector contracts and built-in connectors after it. `docs/README.md`, `biometrics/README.md` and `docs/KNOWN_ISSUES.md` (KI-036) describe the stream as the base connection.

### Removed

- `hardware/connectors/frame_stream.py` and `hardware/tests/test_frame_stream.py`, replaced by the files above.

### Tests

The fast suite ran 880 tests without `97_Encryption` beside `95_Tooling`: 630 passed, 44 were skipped because Tk is unavailable, and the 206 failures and errors are the same tests, with the same encryption-not-found cause, as in a run of the unchanged 1.22.0 tree. From the command line, Brisart Stream files were read by `scan` (a Code 128 scan with its AIM identifier), `read-card` (an ISO14443A UID), `record --modality breath` (a 60-row recording, then accepted by the breath reader) and `capture` (a still after skipping two frames); `connector-check brisart-stream` passed with `kind=card`, `connector-check frame-stream` passed, and `scan` given a card stream stopped with the wrong-type message. `badge link` and `verify` with the new stream options were checked for argument handling only.

Not run: any physical device or a stream writer in another language (KI-036); `badge link` and `verify` reading a stream end to end; the slow real-KDF suite; and desktop tests, which need Tk.

---

## [1.22.0] - 2026-12-29 - Official Any-Camera Frame Boundary, Brisart Frame Stream, and More Accurate PNG, BMP and TIFF Readers

This release makes the camera boundary simple and complete, in Official only. A camera connects in one of two ways, both on the lab's side: a Python connector that hands over the SDK's buffer unchanged, or the lab's own capture program, in any language, writing Brisart Frame Stream records that a new built-in `frame-stream` connector reads from a file, pipe, standard input or local socket. Either way the frame may arrive in the camera's own pixel format -- RGB/BGR orders, 16-bit little- or big-endian, YUV 4:2:2 and 4:2:0, raw Bayer, or a finished JPEG, PNG, BMP, TIFF or Netpbm picture -- and Brisart code converts it. The unused device-driver layer that predated the connector contracts (ONVIF and PC/SC protocol code, binding interfaces, placeholders, the device registry and manager) is removed, so the four contracts are the only way in.

The image readers now read interlaced PNG, RLE BMP, and tiled, separate-plane and CMYK TIFF, and turn TIFF scans upright from their orientation tag. Readers are also more exact: 16-bit PNG samples are rounded rather than truncated, 16-bit BMP channels are scaled with rounding, and transparent pixels in PNG and TIFF are shown over white instead of as whatever colour sat under the transparency. Opaque 8-bit images give exactly the pixels they gave before.

Templates, keyring, vault, record and BRVID formats are unchanged, and no re-enrolment is required. Templates enrolled from PNG or TIFF files with transparency, or from 16-bit PNG files, were made from slightly different pixels than 1.22.0 now produces; enrolling those again uses the corrected pixels. Code that imported anything under `hardware/base/`, `hardware/card_readers/`, `hardware/biometric/`, `hardware/drivers/`, `hardware.cameras.onvif_camera`, `hardware.cameras.placeholder_camera`, `hardware.hardware_manager` or `hardware.registry`, or `hardware.exceptions.UnsupportedDeviceError`, must use the connector contracts instead. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`hardware/connectors/pixel_formats.py`.** `to_gray(item)` converts the buffer a connector names with `pixel_format` into the frame contract's grayscale: `gray8`, `gray16be`, `gray16le`; `rgb24`, `bgr24`, `rgba32`, `bgra32`, `argb32`, `abgr32` (BT.601 luma); `rgb48be`, `rgb48le` (16-bit luma); `yuyv`/`yuy2`, `uyvy`, `nv12`, `nv21`, `i420`, `yv12` (the Y plane, expanded from video range 16-235 unless `yuv_range` is `full`); `bayer_rggb8`, `bayer_bggr8`, `bayer_grbg8`, `bayer_gbrg8` and their `16le` forms (BT.601 luma of each 2x2 window, which always holds one red, two green and one blue site, averaged over the windows that contain each pixel so the result is centred); and `jpeg`, `mjpeg`, `png`, `bmp`, `tiff`, `netpbm`, `encoded` (decoded by the Identity Tools readers). `stride` handles padded rows. Short buffers, bad strides, odd sizes for 4:2:0, unknown formats and encoded pictures whose size disagrees with the given width and height are refused with `ConnectorError`.
- **`hardware/connectors/frame_stream.py`.** The Brisart Frame Stream: a 48-byte big-endian record header (`BRF1`, pixel format name, spectrum, flags, width, height, stride, timestamp, payload length), an optional 32-byte HMAC tag, then the camera's buffer. `encode_frame()` and `decode_header()`; `FrameStreamSource`, built-in name `frame-stream`, reads from a file or named pipe, `-` (standard input), `tcp://HOST:PORT` or `listen://HOST:PORT` (loopback addresses only), with a socket `timeout` (default 10 s). Bad magic, reserved bytes, unknown flags, formats or spectrum codes, payloads over 256 MiB and records cut short are refused with `FrameStreamError`.
- **`biometrics/app.py`:** `capture OUT --stream SOURCE`, short for the `frame-stream` connector; `devices` explains it.
- **`biometrics/codecs/image_tools.py`:** `orient(width, height, pixels, orientation)`, the EXIF/TIFF orientation transform, now shared by the JPEG and TIFF readers.
- **Tests:** `hardware/tests/test_pixel_formats.py` (12: every channel order, 16-bit byte orders, strides, YUV luma and range, all four Bayer phases at 8 and 16 bits, encoded pictures, refusals, and tags covering the delivered buffer); `hardware/tests/test_frame_stream.py` (8: header round trip, damaged headers, 2,000 randomly damaged streams, file streams, a cut-off payload, tagged frames over TCP, a local `listen://` writer, refused sources); `biometrics/tests/test_image_readers.py` (12: interlaced PNG at five sizes, PNG alpha and tRNS, 16-bit rounding, RLE8 and RLE4 with deltas and early ends, tiled TIFF with cropped edges, separate and tiled planes, CMYK and alpha, all eight orientations, loader routing, bad tiles).

### Changed

- **`hardware/connectors/contracts.py`:** `check_frame()` accepts a `pixel_format` instead of `bit_depth` and keeps the delivered buffer in `raw_samples`; `canonical_bytes()` tags such a frame over the raw buffer, the format, the width and height (except for encoded pictures), the stride and the YUV range, so a connector can tag what it received without reproducing Brisart's conversion. Frames without `pixel_format` are checked and tagged exactly as before.
- **`biometrics/codecs/png.py`:** Adam7-interlaced files are read, each pass unfiltered on its own; tRNS and alpha are composited over white; 16-bit samples round to the nearest 8-bit value. The decompression-size cap now also covers the seven passes.
- **`biometrics/codecs/bmp.py`:** RLE8 and RLE4 files are read, including delta moves and an early end of bitmap (skipped pixels are palette entry 0); BITFIELDS channels narrower than 8 bits are scaled with rounding. JPEG- and PNG-in-BMP are still refused.
- **`biometrics/codecs/tiff.py`:** tiles (multiples of 16, edge tiles cropped), separate planes (`PlanarConfiguration` 2, also tiled), CMYK (`InkSet` 1, 8 or 16 bits) and associated or unassociated alpha (`ExtraSamples`) are read; the predictor is undone per strip or tile row; the orientation tag is applied and returned as `orientation`. YCbCr and CIELab are refused with their names.
- **`biometrics/codecs/jpeg.py`:** uses `image_tools.orient()`; pixels are unchanged.
- **`hardware/infrared/infrared_scanner.py`:** `InfraredScanner` no longer derives from the removed `CameraBase`; its methods are unchanged.
- **`hardware/exceptions.py`:** keeps `HardwareError` and `DeviceConnectionError`.
- **`biometrics/tests/test_photo_formats.py`:** a fully transparent RGBA pixel is now expected to read as white, and a JPEG-in-BMP file is checked as refused. **`biometrics/tests/test_reader_accuracy_121.py`:** the TIFF refusal case uses YCbCr, since CMYK is now read.
- **Documentation:** `hardware/README.md` describes the two ways a camera connects, every pixel format, and the frame stream record layout, and drops the removed layer; `biometrics/README.md`, `docs/README.md`, `docs/BSR2_INTEGRATION.md` and `docs/KNOWN_ISSUES.md` (KI-035, KI-036) are updated to match.

### Removed

- `hardware/base/` (`device_base.py`, `camera_base.py`, `reader_base.py`, `biometric_base.py`, `onvif_transport.py`, `pcsc_binding.py`, `biometric_binding.py`), `hardware/cameras/onvif_camera.py`, `hardware/cameras/placeholder_camera.py`, `hardware/card_readers/`, `hardware/biometric/`, `hardware/drivers/`, `hardware/hardware_manager.py` and `hardware/registry.py`. None was imported by any command or covered by any test; cameras, card readers and scanners connect through the connector contracts.
- `UnsupportedDeviceError` from `hardware/exceptions.py`, which only the removed layer used.

### Tests

The fast suite ran 875 tests without `97_Encryption` beside `95_Tooling`: 625 passed, 44 were skipped because Tk is unavailable, and the 206 failures and errors are the same tests, with the same encryption-not-found cause, as in the 1.21.0 run. During development the readers were compared with an independent image library on generated files: 70 PNG files (every colour type, 16-bit, palette, alpha, interlaced and not, sizes from 1x1) matched exactly; 1,920 TIFF files (four modes plus 16-bit gray, four compressions, strips and tiles, chunky and separate planes, predictor on and off, four orientations) and 20 BMP files (RLE8, 24-bit, RGB565, RGB555) matched to within one grey level. Bayer luma on a smooth synthetic scene was within 0.31 grey levels of the true luma on average, against 2.98 for an uncentred 2x2 estimate. A Brisart Frame Stream of BGR frames was captured to a still and a four-frame clip with `capture --stream`, and `connector-check frame-stream` passed. Fuzzing: 120,000 damaged PNG, BMP and TIFF files through `image_loader.decode_image()`, 60,000 PNG files damaged with valid checksums, and 50,000 malformed frames through `check_frame()`; every one either decoded or was refused with the reader's or the boundary's own error, and in the 120,000-file run none took over 2 seconds.

Not run: any physical camera, capture card, frame-stream writer in another language, network camera, serial scanner or card reader (KI-036); files from real scanners; the slow real-KDF suite; and desktop tests, which need Tk.

---

## [1.21.0] - 2026-12-28 - Official TIFF and Colour PPM Readers, Sharper Face Matching, Drift-Corrected Breath

This release improves the image readers and the face and breath matchers, in Official only. TIFF scans and colour PPM images now load in pure Python, and the JPEG decoder skips zero coefficients when it rebuilds each block. Face templates are built from an area-averaged crop with each edge direction shared between two histogram bins, and are compared with shifts searched both ways. Breath recordings have each sensor's straight-line drift removed before the pattern is taken, and a recording that is only drift is refused.

Face and breath templates change meaning: both are now template version 2, and verifying against a face or breath template enrolled by 1.20.x or earlier stops with a message to enrol that modality again. Every other template, the keyring, vault, record and BRVID formats are unchanged. On held-out synthetic people, face false accepts fell from 88 of 3,120 attempts to 0 with no false rejects, and breath false accepts fell from 103 to 20 while false rejects rose from 0 to 1 of 80. These are synthetic results only. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`biometrics/codecs/tiff.py`.** `decode()` reads the first image of a little- or big-endian strip TIFF: uncompressed, PackBits, LZW and Deflate; bilevel (either white value), grayscale, palette, RGB and RGBA; 8 or 16 bits per sample (16-bit scaled to 8); and the horizontal predictor. Tiled, JPEG-compressed and CMYK files, strips outside the file and oversized images are refused with `TiffError`. The orientation tag is not applied (KI-035).
- **`biometrics/codecs/pgm.py`:** P3 (text) and P6 (binary) colour PPM, converted to grayscale with the BT.601 weights already used for other colour formats.
- **`biometrics/features/breath_features.py`:** `_fitted_responses()` fits every sensor's response to one shared exposure curve plus a straight line in time and keeps only the exposure part; `_line_share()` and `MAX_LINE_SHARE` (0.98) refuse a recording whose shared curve is itself a straight line, because that is drift and not an exhalation.
- **`biometrics/features/gradient_histograms.py`:** `gradient_field(..., soft=True)` splits each pixel's weight between the two nearest direction bins; `cell_histograms()` accepts both forms. Callers that do not ask for it are unchanged.
- **Tests:** `biometrics/tests/test_reader_accuracy_121.py` (10): TIFF built byte by byte for every compression, strips, predictor, 16-bit big-endian, palette and bilevel, plus refusals; colour PPM; soft binning; symmetric face scores; breath drift removal; a drift-only recording refused; and 75 generated exhalations all accepted.

### Changed

- **`biometrics/features/face_features.py`:** the crop is shrunk by area averaging, descriptors use soft direction bins, and each region's best shift is searched from both templates, so `compare(a, b)` equals `compare(b, a)`.
- **`biometrics/engine/modalities.py`:** face threshold 0.78 → 0.93 and breath 0.80 → 0.88, chosen on synthetic set `seed121a` and measured on `seed121b`; face and breath template versions 1 → 2.
- **`biometrics/codecs/jpeg.py`:** `_idct_into()` skips zero coefficients. Pixels are unchanged on the generated test photos; a smooth 640x480 photo decoded about 20% faster and a noisy one about the same.
- **`biometrics/codecs/image_loader.py`:** TIFF is recognised by content, and `.ppm`, `.tif` and `.tiff` are accepted; `gui/core/constants.py` adds them to the desktop's image picker.
- **`biometrics/tests/test_face_features.py`:** the pinned face template hash is the 1.21.0 one (`test_the_template_is_unchanged_since_1_21_0`). **`biometrics/tests/test_recognition_accuracy.py`:** expects face and breath version 2.
- **Documentation:** `biometrics/README.md` lists the new formats and the face and breath changes; `docs/KNOWN_ISSUES.md` KI-035 is now "HEIC, WebP and some TIFF photos are not read", and KI-025 gives the new breath numbers.

### Tests

The fast suite ran 843 tests without `97_Encryption` beside `95_Tooling`: 593 passed, 44 were skipped because Tk is unavailable, and the 206 failures and errors are the same tests, with the same encryption-not-found cause, as in the 1.20.1 run. Held-out benchmark (`seed121b`, 40 synthetic people, 3 captures each, 80 genuine and 3,120 impostor attempts), 1.20.1 against 1.21.0 at each release's own threshold:

| Modality | 1.20.1 false accepts | 1.20.1 false rejects | 1.21.0 false accepts | 1.21.0 false rejects |
| --- | --- | --- | --- | --- |
| Face | 88 (2.82%) | 0 | 0 | 0 |
| Breath | 103 (3.30%) | 0 | 20 (0.64%) | 1 (1.25%) |

Face genuine scores were all at least 0.939 and impostor scores at most 0.911. Breath genuine and impostor scores still overlap (genuine as low as 0.875, impostor as high as 0.948), so no breath threshold separates them. A TIFF and a colour PPM of the same face went through `import-image` and gave byte-identical PGM files. Fuzzing fed 339,668 damaged TIFF files to the TIFF reader; every one either decoded or was refused with `TiffError`.

Not run: TIFF files from real scanners, any real face or breath data, the slow real-KDF suite, and desktop tests, which need Tk.

---

## [1.20.0] - 2026-12-28 - Official All-Brisart Device Connections: Network Cameras, MJPEG AVI Import and Direct Windows Serial

This release removes the last connector that depended on an outside program, in Official only. Every connection Identity Tools makes is now its own Python code: nothing outside Python is installed, imported or run. Network cameras are read by a new built-in `http-camera` connector with its own HTTP client and the existing image readers. Video files become BRVID002 through a new Motion-JPEG AVI reader, or from a folder of numbered images. The serial connector now configures Windows COM ports through the Windows serial API directly instead of running the `mode` command, and the desktop no longer runs an outside program to show a folder.

Templates, keyring, vault, record and BRVID formats are unchanged, so no re-enrolment is needed. What a lab loses: `--camera` now takes only an `http://` snapshot or MJPEG URL, not a webcam name, `/dev/videoN`, RTSP stream or video file; USB webcams and infrared cameras need a lab connector. `import-video` reads Motion-JPEG AVI files and image folders, not MP4, MOV or other H.264/H.265 files. `import-image` no longer falls back to another program for TIFF, WebP or HEIC. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`hardware/connectors/http_camera.py`.** `HttpCameraFrameSource` (built-in name `http-camera`; `capture --camera URL` is short for it) reads a camera's `http://` snapshot URL, requested again for every frame, or a `multipart/x-mixed-replace` Motion-JPEG stream, kept open and read part by part; the mode comes from the camera's first response. It writes its own HTTP/1.1 requests over a TCP socket, reads Content-Length, chunked and close-delimited bodies, parts with or without Content-Length, and boundaries declared with or without the leading `--`, and decodes each picture with `image_loader.decode_image()` before shrinking it to `max_side`. Arguments: `url`, `user` and `password` (HTTP Basic), `spectrum`, `max_side` (1024), `timeout` (10 s). Refused: HTTPS and other schemes, a user name or password inside the URL, redirects, non-200 statuses (named with their code), cameras that ask only for Digest sign-in, headers over 64 KiB or 100 lines, pictures over 16 MiB, and broken or cut-off streams. `describe()` never shows the password.
- **`biometrics/codecs/avi_mjpeg.py`.** `read_info()` and `read_frames()` walk a RIFF AVI, take the first video stream, find frame chunks also inside `rec ` lists, repeat the previous frame for an empty chunk, and decode each frame with `jpeg.py`. Frames that carry no Huffman tables, as many MJPEG recorders write them, get the standard tables of ITU-T T.81 Annex K.3 (`STANDARD_DHT`, `with_standard_tables()`). Other codecs are refused with their FourCC named; files over 4 GiB, frames over 16 MiB and more than 1,000,000 frames are refused.
- **`hardware/connectors/serial_port.py`:** `DCB`, `COMMTIMEOUTS` and `windows_settings(baud)`. On Windows the port is opened with `CreateFileW`, set to 8-N-1 with no flow control and DTR/RTS on with `SetCommState`, and read with `ReadFile` in one-second waits so Ctrl+C still stops a read.
- **`hardware/connectors/loader.py` `TEXT_KEYS`:** `url`, `user`, `password`, `port`, `path`, `source`, `uids` and `codes` always reach the connector as typed, so a password such as `1e5` or `0042` is not turned into a number.
- **Tests:** `biometrics/tests/test_avi_mjpeg.py` (7: AVI files written byte by byte, every frame compared with recorded reference pixels, and `import-video` from an AVI and from a folder); `hardware/tests/test_cameras.py` rewritten (11: the network camera against a local test server covering snapshot, stream, chunked, Basic sign-in, every refusal above and infrared capture; frame rates; folder watching); `test_windows_settings_match_the_windows_layouts` in `test_scanners.py` (28-byte DCB and 20-byte COMMTIMEOUTS with Windows field offsets).

### Changed

- **`biometrics/app.py`:** `import-video INPUT OUTPUT` reads a Motion-JPEG AVI, sampled at `--fps` from the file's own rate, or a folder of JPEG, PNG, BMP or Netpbm images taken in numeric filename order (`f2` before `f10`); frames must end up the same size. `--fps`, `--seconds` and `--max-side` are range-checked. `devices` lists the built-in connectors and serial ports. `import-image` reports the reader's error directly. `capture --camera` and `--spectrum` now go to `http-camera`, with `--max-side` passed to it.
- **`hardware/connectors/serial_port.py`** moved from `hardware/connectors/optional/`, which is gone; the built-in name `serial` and `--port` are unchanged.
- **`biometrics/codecs/jpeg.py`:** a progressive JPEG now reports `source_format` `jpeg_progressive_gray` or `jpeg_progressive_colour`; 1.19.0 called it `jpeg_baseline_...`. Pixels are unchanged.
- **`gui/tabs/tab_packages.py`:** after the saved demo, Windows still offers to open the folder in Explorer (`os.startfile`); macOS and Linux show the folder path instead of running an outside program.
- **Documentation:** `hardware/README.md`, `biometrics/README.md` and `docs/README.md` describe the built-in connectors and say plainly what needs a lab connector; none of them mentions an outside video program. `docs/KNOWN_ISSUES.md`: KI-035 is now "HEIC, WebP and TIFF photos are not read", and KI-036 names the network camera and the Windows serial API calls.

### Fixed

Fuzzing the new network camera connector before release found one fault, fixed here: a Content-Length containing a superscript digit such as `²` passed Python's `isdigit()` and then raised `ValueError` instead of `HttpCameraError`. Content-Length must now be plain ASCII digits; `test_refused_responses` covers it.

### Removed

- **The outside-program camera connector** (`hardware/connectors/optional/`) and its built-in connector name. Scripts that loaded it get the list of built-in names instead.
- The `import-image` fallback to an outside program for formats the built-in readers refuse, and the camera listing in `devices`.

### Tests

The fast suite ran 833 tests without `97_Encryption` beside `95_Tooling`: 583 passed, 44 were skipped because Tk is unavailable, and the 206 failures and errors are the same tests, with the same encryption-not-found cause, as in the 1.19.0 run. Command-line smoke runs against a local HTTP server that served a new picture on every request captured a still, a two-frame near-infrared clip from a snapshot URL and a three-frame clip from an MJPEG stream; `connector-check http-camera` passed; `--camera https://...` and the removed connector name were refused with clear messages; `import-video` converted an MJPEG AVI and a folder of PNG frames; and a 640x480 progressive photo was imported. A server returning the identical file on every request was refused by the existing repeated-frame check (KI-039), as designed. Fuzzing fed 357,547 damaged camera responses (status lines, headers, chunked bodies and MJPEG streams, delivered in random-sized pieces) to the network camera connector after the fix above, and 37,145 damaged AVI files to the AVI reader; every one either decoded or was refused with the module's own error, and the slowest AVI took 0.04 seconds.

Not run: any physical network camera, serial scanner or card reader (KI-036); the Windows serial path, whose structure layouts were tested but whose API calls were not; MJPEG AVI files from real recorders; the slow real-KDF suite; and desktop tests, which need Tk.

---

## [1.19.0] - 2026-12-28 - Official Lab Connectors, Knuckle and ECG Modalities, Progressive JPEG, Sharper Ear and Periocular Matching

This release draws a clear line between Identity Tools and a lab's hardware, in Official only. Identity Tools now defines four small connector contracts -- frames, scan lines, cards and recordings -- and a lab connects any camera, scanner, card reader or sensor by writing a short class around its device's SDK and passing it with `--connector`. Everything past that line (validation, decoding, quality and attack checks, matching) is Identity Tools code. `connector-check` tests a lab's connector before it is used. Camera and serial-port support stay, now as two optional built-in connectors; nothing in enrolment or verification needs them.

Two modalities are added: knuckle print (the crease pattern on the back of a finger joint) and single-lead ECG (the shape of the heartbeat). Ear and periocular templates are now built from an area-averaged crop, which on held-out synthetic people cut ear false accepts from 33 to 4 in 3,120 attempts and periocular from 117 to 5, with no rise in false rejects. Progressive JPEG photos now load in pure Python.

Ear and periocular templates change meaning: they are now template version 2, and verifying against an ear or periocular template enrolled by 1.18.0 or earlier stops with a message to enrol that modality again. Every other template, the keyring, vault and record formats are unchanged. An identity holding a knuckle or ECG template cannot be opened by 1.18.0 or earlier (KI-023). Code that imported the old camera module in `hardware.cameras`, `hardware.barcode.serial_port`, `BarcodeScanner`, `InfraredBinding` or `ScannerBase` must move to the connector modules listed below. LTS-2028 1.3.x and 1.4.x are unchanged.

### Added

- **`hardware/connectors/contracts.py`.** `FrameSource`, `LineSource`, `CardSource` and `SampleSource`, each with `open()`, `close()`, `describe()` and one read method. `check_frame()`, `check_line()`, `check_card()` and `check_recording()` refuse wrong shapes and values at the boundary: frames up to 8192 pixels a side, 8- or 16-bit, in one of `visible`, `near_infrared`, `thermal_infrared` or `depth`, and not blank; scan lines without control characters; recordings of finite numbers in named columns. `BoundaryGuard` adds per-session checks: timestamps must rise, an item byte-identical to the one before is refused, and with `--tag-key-file` every frame, card or recording must carry a matching HMAC-SHA256 tag (`canonical_bytes()`, `tag_item()`). Scan lines cannot carry tags.
- **`hardware/connectors/loader.py`.** `load(spec, args, kind)` builds a connector from a built-in name, `path/to/file.py:Class` or `package.module:Class`; `parse_args()` turns `--connector-arg key=value` into numbers, booleans or text, keeping values with a leading zero such as `04` as text.
- **`hardware/connectors/reference.py`.** `KeyboardLineSource` for keyboard-mode scanners, and `synthetic-camera`, `synthetic-scanner`, `synthetic-card` and `synthetic-recorder` fakes that produce sample-generator data, so every command can be tried before a lab's own connector exists.
- **`hardware/connectors/conformance.py`.** The checks behind `connector-check`: the class implements one contract, opens, describes itself, returns valid and distinct items, closes, and (with a key) tags correctly.
- **New commands in `biometrics/app.py`:** `read-card`, `record` (saves a recording from a sample connector and runs that modality's reader on it, deleting a file the reader refuses) and `connector-check`. `capture` and `scan` take `--connector` and `--connector-arg`; `badge link` and `verify` take `--connector`/`--badge-connector` and `--card-connector`/`--badge-card-connector`, where a card's UID becomes the badge code.
- **`biometrics/features/knuckle_features.py`.** Knuckle-print templates: the competitive orientation code and mask palmprint uses, on a crop 1 to 2.2 times wider than tall. Default threshold 0.43; fusion weight 1.5; counted in the `hand` source group; screened for screen and print patterns; image capture checks apply.
- **`biometrics/features/ecg_features.py`.** Single-lead ECG templates from a `time_s,ecg_mv` CSV at 100 to 2000 Hz, 6 to 300 seconds. Noise smoothing and baseline removal, an energy-based R-peak detector, beats from 250 ms before to 450 ms after each R peak resampled to 70 points, beats that disagree with the median beat dropped, and the average beat scaled to unit spread. `compare()` aligns the P wave, QRS complex and T wave separately (up to 30, 10 and 80 ms) because the T wave moves with heart rate. Default threshold 0.82; fusion weight 1.0.
- **`biometrics/samples/body_samples.py` `generate_knuckle_pixels()`/`write_knuckle_sample()`** and **`biometrics/samples/record_samples.py` `generate_ecg_trace()`/`write_ecg_sample()`**, registered in `SAMPLE_FILES` and `CAPTURE_FILES`, so `make-samples`, `make-dataset` and `benchmark` cover all nineteen modalities.
- **`biometrics/codecs/jpeg.py`:** progressive JPEG -- spectral selection and successive approximation for DC and AC scans, restart markers, colour scans with only luminance kept. Progressive images up to 24 megapixels are accepted (`MAX_PROGRESSIVE_PIXELS`). On the generated test images the output matched the recorded reference pixels exactly. A 12-megapixel progressive photo took about 27 seconds in one development run.
- **`biometrics/codecs/image_tools.py` `resize_area()`:** resize by averaging each target pixel's source area, integer arithmetic only.
- **`biometrics/codecs/video.py`:** `depth` joins the BRVID002 spectra, as index 4, and `rate_from_fps()` gives a frames-per-second number in the form BRVID stores; every capture path uses it, so clip capture from a lab connector no longer imports the optional camera module.
- **Tests:** `biometrics/tests/test_new_modalities_119.py` (17), `hardware/tests/test_connectors.py` (8), and in existing files `test_progressive_matches_reference_pixels`, `test_sixteen_bit_saturation_counts_the_sensor_maximum` and `rate_from_fps` refusals.

### Changed

- **`biometrics/features/ear_features.py`** and **`biometrics/features/periocular_features.py`** shrink the crop with `resize_area()` instead of nearest-neighbour sampling, which dropped most source pixels and let fine lines flicker in and out with a pixel of framing. `TEMPLATE_VERSIONS` for both is now 2. Thresholds were re-chosen on 40 synthetic people (seed `seed119a`) and measured on 40 others (`seed119b`, 3,120 impostor and 80 genuine attempts): ear 0.70 to 0.79, false accepts 33 to 4 (1.06% to 0.13%), false rejects 0 before and after; periocular 0.77 to 0.89, false accepts 117 to 5 (3.75% to 0.16%), false rejects 2 before and after (2.5%). On the same held-out people knuckle accepted 0 impostors and rejected 1 genuine attempt; ECG accepted 12 (0.38%) and rejected 3 (3.75%).
- **The camera module** moved from `hardware/cameras/` to `hardware/connectors/optional/`, and its infrared binding became a FrameSource connector (`--camera` is short for it). `--spectrum depth` is no longer silently turned into `visible`; that connector's spectrum must be visible, near-infrared or thermal-infrared.
- **`hardware/barcode/serial_port.py`** moved to **`hardware/connectors/optional/serial_port.py`** with `SerialPortLineSource` (built-in name `serial`; `--port COM3` is short for it).
- **`hardware/barcode/barcode_scanner.py`** keeps scan parsing and GS1 check digits and adds `decode_scan(raw)`; reading lines is now a connector's job.
- **`hardware/infrared/infrared_scanner.py`:** `InfraredScanner` reads any `FrameSource` through a `BoundaryGuard`. The saturation check now also covers 16-bit frames, counting samples at 65535; before, it only ran on 8-bit frames.
- **Registration:** knuckle and ECG are in `engine/modalities.py`, `identity/identity_record.py`, `engine/fusion.py`, `features/capture_quality.py`, `features/presentation_attack.py` (knuckle), `gui/core/constants.py` file pickers, and the `enroll`/`verify` options `--knuckle` and `--ecg`.
- **Documentation:** `hardware/README.md` rewritten around the connector line; `biometrics/README.md` gains knuckle and ECG input sections and the area-averaging note; `docs/README.md` describes devices as connectors. `docs/KNOWN_ISSUES.md`: KI-027 and KI-035 are partly fixed, KI-036 names the moved files, and KI-038 (knuckle and ECG tuned on synthetic data only) and KI-039 (lab connectors run in-process; identical frames are refused) are new.

### Removed

- **`hardware/base/infrared_binding.py`** and **`hardware/base/scanner_base.py`**, replaced by `FrameSource` and `LineSource`, and the `BarcodeScanner` class, replaced by `decode_scan()` over any line connector.

### Tests

The fast suite ran 822 tests without `97_Encryption` beside `95_Tooling`: 572 passed, 44 were skipped because Tk is unavailable, and the 206 failures and errors are the same tests, with the same encryption-not-found cause, as in a 1.18.0 run on the same machine (795 tests, 206 failures and errors). Command-line smoke runs captured a still and a clip from `synthetic-camera` and from the outside program's test pattern, scanned through `synthetic-scanner`, read a `synthetic-card`, recorded keystroke and breath files (refusing a recording whose modality did not match), and passed `connector-check` on every synthetic connector.

Not run: anything with a physical camera, scanner, card reader or ECG device (KI-036, KI-038); a lab-written connector; `badge link`, `verify --badge-*` and enrol/verify of knuckle and ECG end to end, which need the keyring and `97_Encryption`; fuzzing of the progressive JPEG decoder and of the connector checks; the slow real-KDF suite; and desktop tests, which need Tk.

---

## [1.18.0] - 2026-12-28 - Official Real Barcode Scanners, Cameras, IP Cameras, Phone Photos and Badge Lookup

This release connects Identity Tools to real devices, in Official only. Barcode and QR scanners work in keyboard mode with no setup or on a serial port. Webcams, capture cards, UVC infrared cameras and IP cameras work through an outside video program installed on the machine (removed in 1.20.0). Phone and camera photos load directly: the image readers now take baseline JPEG, PNG of every colour type and BMP, as well as Netpbm. Scanners whose own software saves images to a folder can be captured from that folder. A scanned badge can now pick which identity `verify` checks.

That program is run separately; nothing is imported from it or installed with Identity Tools, and everything except the camera, video-import and extra-format paths works without it. LTS-2028 1.3.x and 1.4.x are unchanged.

Template formats, keyring and vault layouts and matcher thresholds are unchanged, so no re-enrolment is needed. Images that loaded before load to the same pixels: 8-bit grayscale PNG and PGM are read exactly as before. Image files are now recognised by content rather than extension, so a file whose extension is wrong but whose content is a supported image now loads instead of being refused.

### Added

- **`biometrics/codecs/jpeg.py`.** Pure-Python baseline JPEG reader returning the luminance channel: any sampling factors, restart markers, non-interleaved scans, EXIF orientation 1 to 8, and decoding at 1/2, 1/4 or 1/8 size straight from the DCT coefficients when the image is over `max_pixels` (default 1,500,000). On the test images it matches the recorded reference grayscale output byte for byte. A 12-megapixel photo decodes in about 8 seconds at 1/4 size; a 1-megapixel photo in about 5 seconds at full size. Progressive, lossless, hierarchical, arithmetic-coded and 12-bit JPEGs are refused with a message naming the variant.
- **`biometrics/codecs/bmp.py`.** Uncompressed BMP at 1, 4, 8, 16, 24 and 32 bits, bottom-up or top-down, with BITFIELDS masks.
- **`hardware/cameras/` camera module** (through an outside video program; removed in 1.20.0). Still and clip capture, camera listing, a frame stream and an infrared binding, which lets the 1.17.0 `InfraredScanner` use a UVC infrared camera. Sources are a device name (DirectShow on Windows, AVFoundation on macOS), `/dev/videoN`, an `rtsp://`, `http(s)://` or `rtmp://` URL, a video or image file, or `test` for the program's test pattern. Its output is parsed as 8-bit grayscale PGM frames and checked for size and count. A source beginning with `-` is refused, so it cannot be read as a program option.
- **`hardware/cameras/folder_watch.py`.** `wait_for_new_image()` returns the first new image in a folder once its size and time stop changing, and names a new file that is not a readable image instead of skipping it.
- **`hardware/barcode/serial_port.py`.** `open_line_source()` gives `BarcodeScanner` either standard input (keyboard-wedge scanners) or a serial port: `COMn` on Windows, configured with the built-in `mode` command, and `/dev/tty*` on Linux and macOS, put in raw mode with `termios`. Port names are checked against their platform's form before anything is opened. `list_serial_ports()` reads the Windows registry or `/dev`.
- **`biometrics/engine/badges.py`.** `BadgeMap` links badge codes to identities in `data/badges.json`, storing each code only as HMAC-SHA256 under the keyring master key. A badge belongs to at most one identity; an identity can have up to 16 badges; a damaged file is reported, not replaced.
- **New commands in `biometrics/app.py`:** `devices`, `import-image` (with `--crop`, `--max-side` and `--max-decode-pixels`; falls back to the outside program for formats the built-in readers refuse), `import-video`, `capture` (`--camera` or `--from-folder`; a still, or `--clip` seconds as BRVID002 with `--spectrum`), `scan`, and `badge link|unlink|list`. `verify` takes `--badge-code` or `--badge-port` instead of an identity ID; the badge only selects the identity and the biometrics still decide. `delete` also removes the identity's badges.
- **`biometrics/codecs/image_tools.py`:** `crop()` and `shrink_area()`, an area-averaging shrink that does not alias ridge or iris texture the way nearest-neighbour sampling does.
- **Tests:** `biometrics/tests/test_photo_formats.py` (9), `biometrics/tests/test_badges.py` (4), `hardware/tests/test_cameras.py` (8, of which 3 need the outside program and are skipped without it), and 3 new tests in `hardware/tests/test_scanners.py`, including one that reads a scan through a real Linux pseudo-terminal.

### Changed

- **`biometrics/codecs/png.py` `decode()`** reads grayscale, grayscale with alpha, RGB, RGBA and palette PNGs at every legal bit depth, converting colour with the BT.601 weights and ignoring alpha. The decompression-bomb cap now allows for the bytes per row of colour and 16-bit images. Interlaced PNG is refused. The writer is unchanged.
- **`biometrics/codecs/image_loader.py`** chooses the reader from the file's first bytes, not its extension. It adds `sniff()`, `decode_image()`, `READ_SUFFIXES` and `WRITE_SUFFIXES`, refuses files over 256 MiB before reading, and returns `source_format`. `SUPPORTED_SUFFIXES` was removed; nothing used it.
- **`gui/core/constants.py`:** image file pickers offer JPEG, PNG, BMP, PGM and PBM.
- **`biometrics/engine/fuzzing.py`:** image cases also damage the capture saved as an RGB PNG and as a 24-bit BMP.
- **Documentation:** `hardware/README.md` gains a table of the devices that now work and how they connect. `biometrics/README.md` gains "Photos, cameras and scanners". `docs/KNOWN_ISSUES.md` adds KI-035 to KI-037.

### Fixed

During development, fuzzing of the new JPEG reader found two faults before release, and both were fixed: a Huffman table claiming more codes than its lengths allow could raise `IndexError` instead of `JpegFormatError`, and a header claiming a much larger image than its data could make a tiny file cost a full-size decode. The reader now refuses a scan once 64 bytes of padding past the data would be needed.

### Tests

The tests for this release (`test_photo_formats`, `test_badges`, `test_cameras` with the outside program present, `test_scanners`, `test_fuzzing`, `test_video_support`, `test_codec_and_dsp_support`, `test_grayscale_and_brvid2`) pass. A separate campaign fed 200,000 damaged images straight to the readers (100,000 JPEG, including restart-marker, 4:4:4, grayscale and EXIF-rotated files; 50,000 PNG across palette, RGBA, 1-bit and gray-alpha; 50,000 BMP at 1, 8, 24 and 32 bits) and found nothing; the slowest single case took 0.18 seconds. A command-line smoke run imported a 6-megapixel EXIF-rotated JPEG with a crop, a progressive JPEG through the outside program, a BMP and an MP4, captured a still and an infrared-tagged clip from the program's test pattern, read EAN-13 scans from standard input (and refused one with a bad check digit), and captured from a watched folder. The fast suite ran 795 tests without `97_Encryption` beside `95_Tooling`: 545 passed, 44 were skipped because Tk is unavailable, and the 206 failures and errors are the same tests, with the same encryption-not-found cause, as in the 1.17.0 run.

Not run: anything with a physical camera, scanner or serial port (KI-036); the Windows DirectShow, `mode` and COM-port paths; `badge link` and `verify --badge-*` end to end, which need the keyring and `97_Encryption`; the slow real-KDF suite; and desktop tests, which need Tk.

---

## [1.17.0] - 2026-12-28 - Official Grayscale and Black-and-White Images, BRVID002 Video, Barcode and Infrared Scanners, Large Fuzz Campaign

This release widens what the biometrics code can read and what hardware it can talk to, and fixes the crashes a large fuzz campaign found, in Official only. LTS-2028 1.3.x and 1.4.x are unchanged.

Images can now be plain or binary black-and-white (PBM, P1/P4), plain grayscale (P2) or 16-bit grayscale (P5 with maxval up to 65535, scaled to 0-255), as well as 8-bit PGM and PNG. Video gains BRVID002: fractional frame rates such as 30000/1001, per-frame deflate compression, 16-bit frames, a spectrum tag (visible, near infrared, thermal infrared), optional per-frame timestamps, and a CRC-checked header. BRVID001 files still read and write exactly as before, and `write_video` still writes BRVID001 unless asked for version 2. BRVID is this project's own format; it does not claim conformance with any outside video standard.

Two new hardware drivers follow the PC/SC reader's pattern: they open no port and import no vendor driver, and the caller supplies the connection. Nothing in the CLI or GUI uses them yet.

Template formats, keyring and vault layouts, and matcher thresholds are unchanged, so no re-enrolment is needed.

### Added

- **`hardware/barcode/barcode_scanner.py`** and **`hardware/base/scanner_base.py`.** `BarcodeScanner(line_source, require_identifier=False, reject_bad_check=True)` reads one scan line from any object with `readline()` (serial port, `sys.stdin` for keyboard-wedge scanners), reads the AIM symbology prefix, checks GS1 check digits (EAN-8, UPC-A, EAN-13, GTIN-14), and refuses scans with control characters or longer than `MAX_SCAN_LENGTH` (4096).
- **`hardware/infrared/infrared_scanner.py`** and **`hardware/base/infrared_binding.py`.** `InfraredScanner` for near- and thermal-infrared cameras behind a caller-supplied `InfraredBinding`; `check_frame()` refuses frames with the wrong size, spectrum or bit depth, and optionally frames captured without the illuminator on.
- **Netpbm variants in `biometrics/codecs/pgm.py`:** `decode_any()` (P1, P2, P4, P5 at 8 or 16 bits) and `encode_pbm()`. `biometrics/codecs/image_loader.py` accepts `.pbm` and `.pnm` and writes `.pbm`.
- **BRVID002 in `biometrics/codecs/video.py`:** `encode(..., version=2, compress, spectrum, bit_depth, timestamps_us)`; `decode()` and `probe()` read both versions.
- **`fuzz --workers N`** in `biometrics/app.py`: fuzzes N modalities at once in separate processes. `fuzzing.run()` also returns `cases_per_modality`, and each case now damages the generator's capture or the same capture re-encoded as P2, P4, 16-bit P5 or BRVID002 (compressed or not, with timestamps), so every decoder is reached.
- **Tests:** `hardware/tests/test_scanners.py` (8), `biometrics/tests/test_grayscale_and_brvid2.py` (7), `test_signature_bounds.py` (2), `test_text_table_bounds.py` (2).

### Fixed

- **Signature, saliva and breath crashed on huge numbers.** CSV cells such as `1e300` overflowed later arithmetic (`OverflowError`) or produced `nan` templates. `biometrics/codecs/text_tables.py` `number()` now refuses values larger than `MAX_ABS_VALUE` (1e12), and `biometrics/features/signature_features.py` refuses points larger than 1e9. These were 290 of the campaign's findings (signature 123, saliva 119, breath 48); a rerun of the same seeds found none.
- **Gait refused fractional frame rates.** `biometrics/features/gait_features.py` `extract_from_frames()` now accepts any finite rate at or above the minimum, which BRVID002 clips need.

### Fuzz campaign

Seed `fuzz-1.17`, one process per modality. DNA, keystroke, signature, saliva and breath: 50,000 damaged inputs each, 145,000 cases each. Palm vein, finger vein, ear, palmprint, periocular and face: 2,000 inputs, 7,800 cases each; video, gait and hand geometry: 2,000 inputs, 5,800 cases each. Image and video cases run about 30 to 100 times slower, so these modalities did not reach 100,000. Iris: 2,000 inputs, 7,800 cases; fingerprint: 2,000 inputs, 5,800 cases. All seventeen of these runs together came to 802,800 cases. The voice run did not finish in this pass, so voice has no 1.17.0 campaign result.

Fuzzing shows the readers and matchers fail cleanly on damaged files. It says nothing about false-accept or false-reject rates on real people.

### Tests

The targeted suites for this release (codecs, fuzzing, video, scanners, bounds; 67 tests) pass. The full fast suite was run without `97_Encryption` beside `95_Tooling`; every failure and error in that run was `EncryptionNotFoundError` or an assertion about the encryption link. GUI tests were skipped because Tk is unavailable. Not run: the full suite with `97_Encryption` present, the slow real-KDF suite, and any test against physical barcode or infrared hardware.

### Known limitations of this release

- Face, keystroke, gait and breath matching algorithms are unchanged; no accuracy gain is claimed.
- The scanner drivers are not wired into enrolment or the GUI.

---

## [1.16.0] - 2026-12-28 - Official Attempt Lockout, Replay Refusal, Fuzzing and Matcher Fixes

This release hardens verification against the attacks that need many tries or a recorded sample, adds a fuzzer for every place the biometrics code reads untrusted input, and fixes two matcher weaknesses found by the 1.15.0 data sets, in Official only.

On the command line, every `verify` is now counted per identity. Five failures within 15 minutes lock that identity out for 15 minutes; each further lockout before a success doubles, up to a day, and `unlock` (which asks for the keyring passphrase) clears it. This limits guessing and hill-climbing, where an attacker nudges a probe and keeps whatever raises the printed score. `--reject-replays`, always on at elevated and high clearance, refuses a probe file that was presented before for that identity and a probe whose features equal an enrolment capture's exactly. A new `fuzz` command damages valid captures of all seventeen modalities in the ways files get damaged or tampered with and reports any reader, check or matcher that fails the wrong way. Its first full run (150 damaged inputs per modality, 8,292 cases) found nothing.

Fingerprint compare() now picks its alignment on flow and ridge spacing together, which partly fixes KI-032. Video compare() now tries half-cell shifts, which fixes KI-033. Neither changes what a template stores, so existing templates verify without re-enrolment; their scores can rise.

Behaviour changes for existing users: a sixth failed command-line `verify` within 15 minutes is refused until the lockout ends, including in scripts that retry. Verification creates `data/verification_attempts.json`. If that file is damaged, every identity stays locked until `unlock`; the tool does not quietly start counting again. The desktop does neither check yet (KI-034). No stored format, cryptographic primitive or dependency changes.

On 20 synthetic people (10 calibrating, 10 measured: 20 genuine and 180 impostor attempts), fingerprint went from 2 false rejects to 0, with 0 false accepts in both releases. Video was measured on harder data than in 1.15.0, because the generator now frames captures up to 2 pixels apart instead of 1. It gave 2 false accepts and 1 false reject; 1.15.0 gave 5 false accepts and 0 false rejects on the easier data. Video and fingerprint combined under the calibrated rule at standard clearance had 0 false accepts and 0 false rejects. These are synthetic people; the numbers do not carry over to real people or devices (KI-013).

### Added

- **`biometrics/engine/attempt_guard.py`.** `AttemptGuard(path, clock=time.time)` with `check`, `record`, `reset`, `probe_digests` and `repeated`. Policy: `MAX_FAILURES` = 5 in `WINDOW_SECONDS` = 900; lockout `LOCKOUT_SECONDS` = 900, doubled per further lockout up to `MAX_LOCKOUT_SECONDS` = 86,400; a success clears the failures and the doubling. A clock moved backwards never shortens a recorded lockout. Probe fingerprints are HMAC-SHA256 of the file bytes, keyed from the keyring master key and tagged with the modality; the last `HISTORY_SIZE` = 200 are kept per identity, so the file holds no biometric data. The state file is written atomically with mode 0600. A state file that is not valid JSON or not the expected shape raises `LockedOut` (with `seconds_left` None) instead of being treated as empty.
- **`verify --reject-replays`** and **`unlock <id>`** in `biometrics/app.py` (`_attempt_guard`, `_record_attempt`, `command_unlock`, `ATTEMPT_FILE_NAME`). `command_verify` checks the lockout before verifying. With replay refusal on, it refuses a repeated probe file before verifying (printing `REPLAYED PROBE` and counting a failure). It records every outcome, including verification errors, as an attempt. It warns when 2 or fewer attempts remain and says when an identity has just been locked.
- **Replay refusal in `biometrics/engine/verification.py`.** `verify_modality(reject_replays=False)` returns `"replayed": True`, score 0 and no match when the probe's features equal any stored capture's exactly; `verify_identity` passes it on and turns it on above the standard clearance. DNA is exempt (`REPLAY_EXEMPT`), because one person's allele calls legitimately repeat. `fusion.fuse()` treats a replayed result as blocking, like a failed liveness check.
- **`biometrics/engine/fuzzing.py`** and the **`fuzz` command**. There are eight seeded mutations (`MUTATIONS`): bit flips, truncation, insertion, deletion, block overwrite, header numbers set to 0, -1 or values beyond 32 and 64 bits, CSV cells set to NaN, infinity, 1e400, text or 400 digits with repeated rows, and random bytes. They are applied to a valid capture of each modality, which then goes to `modalities.extract_from_path`, `capture_quality.assess` and, for camera modalities, `presentation_attack.assess_image`. A finding is any exception outside `EXPECTED_ERRORS`, a template of the wrong length or with a non-finite value, or a read slower than `--time-limit` (5 s). `fuzz_compare` gives every `compare()` templates with NaN, infinity, huge values, text, `None`, and one value too few or too many; a finding is an unexpected exception, a score outside [0, 1], or a malformed template scoring above 0. Every finding names its case, so the seed replays it. The command exits 1 on any finding.
- **Tests.** `biometrics/tests/test_attempt_guard.py` (9 tests) covers lockout and expiry, the window, doubling and clearing, a clock moved back, a damaged file locking and `reset` repairing it, keyed fingerprints that spot repeats without storing probe bytes, exact-copy refusal only when asked, the DNA exemption, and a replay blocking fusion. `biometrics/tests/test_fuzzing.py` (5 tests) checks that the record readers survive 40 damaged inputs each and every `compare()` survives malformed templates. It also checks that a reader raising `KeyError` or returning NaN is reported, that mutations are reproducible, and that bad parameters are refused.

### Changed

- **`biometrics/features/fingerprint_features.py` `compare()`.** A loop looks almost the same turned a few degrees, so the best flow alignment could be the wrong turn, and the ridge-spacing maps were then compared at that turn. The `POSE_CANDIDATES` = 8 best flow poses within `POSE_FLOW_MARGIN` = 0.02 of the best are now each scored on flow and spacing together, and the best is returned. On the synthetic finger that showed KI-032, scores at 6 degrees rose from 0.69 to 0.74 to 0.80 to 0.90, and at 9 degrees from about 0.53 to 0.71 to 0.76.
- **`biometrics/features/video_features.py` `compare()`.** After the whole-cell search, half-cell shifts around the best one are tried with bilinear sampling (`_shifted_distance`). A 2-pixel framing change on the KI-033 clip now scores 0.81 to 0.84 (was 0.72 to 0.74; threshold 0.75), and other people still score 0.54 to 0.69.
- **`biometrics/samples/sample_generator.py` `generate_video_capture_frames`** frames later captures up to 2 pixels apart (was 1), now that video matching tolerates it.
- **`biometrics/README.md`** adds "Repeated attempts and replayed probes" and "Fuzzing the readers and matchers", and corrects the data-set limits.
- **`docs/KNOWN_ISSUES.md`.** KI-032 is partly fixed. The rest of the problem is that ridge spacing is measured on an image so smoothed that the ridges are mostly gone; fixing it needs a new fingerprint template version and re-enrolment. KI-033 is resolved. KI-034 records that the desktop does not use the lockout or replay refusal.

### Tests

The fast suite ran 752 tests in the development environment: 502 passed, 44 were skipped because Tk is unavailable, and 206 failed or errored because `97_Encryption` was not present beside `95_Tooling` there. They are the same 206 that fail on the unmodified 1.13.0 tree in that environment, and every one stops at `EncryptionNotFoundError` or the encryption-link check. All new and changed tests passed, including the existing fingerprint, video and recognition-accuracy tests (40 tests). The full `fuzz` run over all seventeen modalities found nothing. The CLI `verify` lockout and replay paths, which need the sealed store, the sealed enrol-and-verify flow tests, the desktop tests and the slow real-KDF suite were **not run** for this release.

---

## [1.15.0] - 2026-12-28 - Official Synthetic Test Data Sets for All Seventeen Modalities

This release lets a lab make its own test data, in Official only. `make-dataset` writes synthetic people for any or all of the seventeen modalities, several varied captures of each, and screen-replay and halftone-print attacks of the camera captures, in the folder layout `evaluate` reads. A manifest records every file's SHA-256, and `check-dataset` confirms a copied data set is complete and unchanged. The same version and seed write the same bytes, so a seed can be shared instead of the files.

To make this possible, fingerprint, voice and video gain repeat-capture generators with real per-person traits, so all seventeen modalities can now be generated and benchmarked; until now those three could not. Building them surfaced two matcher weaknesses, now recorded: some fingerprints lose their match when turned more than about 5 degrees (KI-032), and video loses it when the face is framed 2 pixels differently (KI-033).

No stored format, template, matcher, threshold, cryptographic primitive or dependency changes, and nothing needs to be migrated. `make-samples` and the single-sample generators write exactly the same bytes as in 1.14.0 (checked for all seventeen modalities with one seed). `benchmark` now accepts voice, fingerprint and video, and its synthetic people are the ones `make-dataset` makes with the same seed.

On 20 synthetic people (10 calibrating, 10 measured: 20 genuine and 180 impostor attempts), the three new generators gave:

| Modality | False accepts at default threshold | False rejects at default threshold | Equal-error rate |
| --- | --- | --- | --- |
| Voice | 0/180 | 0/20 | 0% |
| Fingerprint | 0/180 | 2/20 (KI-032) | 0% |
| Video | 5/180 | 0/20 | 0.28% |

Combined, the calibrated rule at every clearance level and the margin rule accepted none of the 180 impostors and rejected none of the 20 genuine attempts; any-one-may-match accepted 5. These are synthetic people; the numbers do not carry over to real people or devices (KI-013).

### Added

- **`biometrics/samples/dataset.py`.** `write_dataset(output_dir, modalities=None, people=10, captures=3, seed="dataset", attacks=True, progress=None)` writes `<modality>/person-NNN/capture-N.<ext>` for each person and capture, `attacks/<modality>/person-NNN/<attack>-N.pgm` for every later capture of iris, face, ear, palmprint, periocular, finger vein and palm vein, and `manifest.json` (format `brisart-identity-tools/synthetic-dataset/v1`, tool version, seed, counts, a synthetic-data note, and path, modality, person, capture, kind, size and SHA-256 for every file). It refuses an output folder that exists and is not empty, an unknown modality, fewer than 2 or more than 1,000 people, captures outside 2 to 20, and an empty seed, before writing anything. `verify_dataset(output_dir)` re-hashes every listed file and reports missing ones, changed ones, and manifest paths that leave the folder. `person_seed(seed, index)` is the one definition of a synthetic person's seed, shared with `benchmark.py`.
- **`make-dataset` and `check-dataset` commands** in `biometrics/app.py` (`command_make_dataset`, `command_check_dataset`). `make-dataset` prints progress per modality and the `evaluate` command for the result; `check-dataset` exits 1 on any problem.
- **Repeat-capture generators** in `biometrics/samples/sample_generator.py`: `generate_fingerprint_capture_pixels` / `write_fingerprint_capture` (each finger has its own core, delta, ridge spacing and four ridge-flow bends; later impressions turn up to 6 degrees, shift up to 3 pixels, press lighter, and add noise and a dry patch), `generate_voice_capture` / `write_voice_capture` (each speaker has their own pitch, three formants and harmonic tilt, with two pauses; later recordings move pitch up to 2% and formants up to 1.5%, add vibrato, change loudness up to 30% and add hiss), and `generate_video_capture_frames` / `write_video_capture` (the person's synthetic face moving slightly from frame to frame, enough to pass the liveness check; later clips are framed up to 1 pixel differently and lit up to 15% from one side). `CAPTURE_FILES` now covers all seventeen modalities.
- **Tests.** `biometrics/tests/test_dataset.py` (8 tests): layout, manifest and attacks only for camera modalities; `evaluate` reads the result; same seed gives the same bytes and another seed different ones; the checker catches a missing file, a changed file and an escaping path; bad parameters and a used folder are refused; every modality has a capture writer; the fingerprint, voice and video generators keep each person's captures closer than other people's and below threshold for impostors; and both commands work end to end.

### Changed

- **`biometrics/engine/benchmark.py`** takes its person seeds from `dataset.person_seed`, so its people match `make-dataset`'s with the same seed; `BENCHMARK_MODALITIES` is now all seventeen. `test_benchmark.py` no longer expects voice to be refused.
- **`biometrics/README.md`** adds "Making a synthetic test data set" and updates the benchmark section.
- **`docs/KNOWN_ISSUES.md`** adds KI-032 (fingerprint rotation) and KI-033 (video framing). The generators keep fingerprint turns within 6 degrees and video framing within 1 pixel, less than real sensors see, so data sets stay usable; the entries record what this hides.

### Tests

The fast suite ran 738 tests in the development environment: 488 passed, 44 were skipped because Tk is unavailable, and 206 failed or errored because `97_Encryption` was not present beside `95_Tooling` there. They are the same 206 tests that fail on the unmodified 1.13.0 tree in that environment, and every one stops at `EncryptionNotFoundError` or the encryption-link check. All new and changed tests passed. A full `make-dataset` of all seventeen modalities (4 people x 2 captures, 136 captures and 56 attack images) was generated, checked with `check-dataset`, and evaluated for voice, fingerprint, video, face and DNA; `quality` passed the new voice, fingerprint and video captures and flagged the attack images. The sealed enrol-and-verify flow tests, the desktop tests and the slow real-KDF suite were **not run** for this release.

---

## [1.14.0] - 2026-12-28 - Official Calibrated Fusion, Clearance Levels and Benchmarking

This release is about deciding on several modalities at once, and about measuring how well that works, in Official only. `verify --calibration FILE` combines modalities as log-likelihood ratios fitted from measured genuine and impostor scores, instead of guessed weights. Modalities read from the same body part now count once. `verify --clearance standard|elevated|high` asks for more independent evidence before accepting. A new `benchmark` command measures every modality, every decision rule and the attack screen on synthetic people, with counts and 95% upper bounds on every rate. `evaluate --calibration-out` builds a calibration file from a lab's own captures.

No stored format, template, cryptographic primitive or dependency changes, and nothing needs to be migrated. `verify` without the new options behaves as before, with one exception: under `--fusion`, face, periocular and video now count as one source, as do palmprint, palm vein and hand geometry, and DNA and saliva. A verification that used two of these together can come out differently from 1.13.0, because the same face or hand no longer counts twice. The printed `combined:` line now names its method and level, and verification reports gain `combined_method`, `combined_clearance` and `combined_policy_failures`. The desktop keeps the standard level without a calibration (KI-031).

On synthetic people, with calibration fitted on 15 people and every rate measured on 15 others (30 genuine and 420 impostor attempts per run):

| Modalities | Any one may match | Every one must match | Margin score | Calibrated, standard |
| --- | --- | --- | --- | --- |
| Face, periocular, ear | 30 false accepts | 0 accepts, 0 rejects | 5 false accepts | 0 accepts, 0 rejects |
| Hand geometry, keystroke, signature, breath, saliva, DNA | 8 false accepts | 2 false rejects | 0 accepts, 0 rejects | 0 accepts, 0 rejects |
| Iris, palmprint, keystroke, signature | 0 accepts, 0 rejects | 1 false reject | 0 accepts, 0 rejects | 0 accepts, 0 rejects |

Alone, face accepted 20 of the 420 impostors at its default threshold, ear 9 and breath 8; the calibrated combinations above accepted none. With 420 impostor attempts and no false accepts, the most a run can show is a rate below about 0.9%, and the benchmark says so. The high level refused every attempt with face, periocular and ear, as it should: face and periocular are one source, so there are only two. These are synthetic people whose captures vary less and differ more than real ones; the numbers check the software and do not carry over to real people or scanners (KI-013, KI-030).

### Added

- **`biometrics/engine/benchmark.py`.** `run(modality_names, people=20, captures=3, seed="benchmark", target_far=0.001, attacks=True)` writes varied repeat captures of synthetic people, extracts them with the enrolment code, splits the people in half, fits the calibration and target thresholds on the first half and reports on the second. The report holds each modality's false accepts and rejects at its default threshold, equal-error rate and genuine acceptance at the target; each decision rule's false accepts and rejects (all, any, margins, calibrated at each clearance level, and calibrated at a threshold picked for the target); and, for camera modalities, the share of synthetic screen replays and halftone prints the attack screen misses and the share of genuine captures it flags. `upper_bound(errors, trials)` gives the 95% Wilson upper bound shown with every rate. `summary_lines(report)` prints it, with a note when there are too few impostor attempts to show the target rate. A capture that fails to extract raises `BenchmarkError` rather than being skipped.
- **`benchmark` command** in `biometrics/app.py` (`command_benchmark`): `--modalities` (default `BENCHMARK_DEFAULT_MODALITIES`: keystroke, signature, hand geometry, breath, saliva, DNA, the six that run in seconds), `--people`, `--captures`, `--seed`, `--target-far`, `--no-attacks`, `--report-json`, `--calibration-out`.
- **Calibrated fusion** in `biometrics/engine/fusion.py`. `fit_calibration(genuine, impostor)` models each modality's genuine and impostor scores as normal distributions after a logit transform, with a spread floor of `MIN_SD` = 0.05. `log_likelihood_ratio(entry, score)` gives the evidence of one score, forced to rise with the score (two normals of different spread otherwise turn back in a tail) and clipped to `LLR_CLIP` = 8 so one source cannot decide alone. `load_calibration` and `save_calibration` read and merge-write files in the `brisart-identity-tools/fusion-calibration/v1` format, rejecting non-finite numbers and non-positive spreads. `fuse(results, calibration=...)` raises `FusionError` naming any modality the calibration lacks, rather than mixing two scales.
- **Clearance levels** (`fusion.CLEARANCE_LEVELS`, `fuse(..., clearance=...)`, `verify --clearance`). `standard` needs one source and a combined margin of 0, or odds of 100 to 1 when calibrated. `elevated` needs two independent sources, margin 0.15 or odds of 10,000 to 1, and no source below margin -0.5 or log ratio -4. `high` needs three sources including one of iris, fingerprint, finger vein, palm vein, DNA or face (`STRONG_MODALITIES`), margin 0.30 or odds of 1,000,000 to 1, and no source below margin -0.25 or log ratio -2. Every unmet requirement is returned in `policy_failures` and printed. Any level above standard makes the combined decision decide; it cannot be combined with `--any-match`.
- **`verify --calibration FILE`** and **`evaluate --calibration-out FILE`**. `evaluation.evaluate()` reports now include a `calibration` entry.
- **Repeat-capture generators for iris and face**, `sample_generator.write_iris_capture` and `write_face_capture` (turn, shift and pupil size for iris; shift and side lighting for face), and `sample_generator.CAPTURE_FILES`, the fourteen modalities with varied repeat captures. Voice, fingerprint and video generators make the same sample every time and cannot be benchmarked.
- **Tests.** `biometrics/tests/test_benchmark.py` (10 tests): bad parameters, the upper bound, trial counts from the split, every report section, a usable calibration, the synthetic-only note, the CLI writing its report and calibration, `verify` parsing the new options, and `verify_identity` letting a clearance level decide. `test_fusion.py` gains 10 tests (17 in all): one face counts once; ratios have the right sign, are clipped and never fall as the score rises; independent evidence adds up; a missing calibration entry and a zero spread raise; calibration files merge; and each clearance level enforces its source, strong-modality and contradiction rules. `test_evaluation.py` checks the calibration file the command writes.

### Changed

- **`fusion.fuse()`** groups modalities by `SOURCE_GROUPS` and averages each group's evidence before combining; under margins a group weighs as much as its heaviest member. It returns `method`, `sources`, `clearance` and `policy_failures` alongside the 1.13.0 keys, and raises `FusionError` (a `ValueError`) where it raised `ValueError`.
- **`verification.verify_identity()`** takes `calibration` and `clearance`, and turns a `FusionError` into a `VerificationError`.
- **`report_writer.build_verification_report()`** keeps the combined method, level and unmet requirements.
- **`biometrics/README.md`** rewrites "Deciding on several modalities" and adds "Benchmarking on synthetic people".
- **`docs/KNOWN_ISSUES.md`**: KI-028 is partly fixed (grouping and calibration) and stays open for the uncalibrated weights and cross-group correlation. KI-030 records that calibrated fusion assumes normal score models and that `benchmark` fits them on synthetic people. KI-031 records that clearance levels and calibration are command-line only.

### Tests

The fast suite ran 730 tests in the development environment: 480 passed, 44 were skipped because Tk is unavailable, and 206 failed or errored because `97_Encryption` was not present beside `95_Tooling` there. The same 206 fail on the unmodified 1.13.0 tree in that environment, and every one stops at `EncryptionNotFoundError` or the encryption-link check. The new and changed fusion, benchmark, evaluation and report tests do not need encryption and all passed. The sealed enrol-and-verify flow tests, the CLI `verify` path end to end, the desktop tests and the slow real-KDF suite were **not run** for this release.

---

## [1.13.0] - 2026-12-28 - Official Capture Checks, Combined Decisions, Evaluation and Vein Modalities

This release makes the existing modalities more dependable and adds three more, in Official only. Enrolment now checks every capture for quality, and screens camera images for the grid a screen or halftone print leaves, before a template is made. A template can hold up to five captures of the same person, and verification keeps the best score. `verify --fusion` decides on a weighted combined score instead of all-must-match or any-may-match. A new `evaluate` command measures false accept and false reject rates on a lab's own captures and suggests a threshold. The new modalities are **periocular** (one eye with its lids and brow), **finger vein** and **palm vein** (near-infrared images), bringing the total to seventeen.

Nothing changes for how existing templates are stored or compared, and nothing needs to be migrated: no cryptographic primitive, record format or dependency changes, and every earlier template verifies as before. Two behaviours do change for existing users. Enrolment refuses a blurred, washed-out, clipped, tiny or near-silent capture, and a camera image with a screen or print pattern, where 1.12.0 enrolled it; `--allow-low-quality` and `--skip-attack-check` restore the old behaviour. Verification of iris, face, ear, palmprint and the new camera modalities scores a flagged probe 0. Records with a periocular or vein template cannot be opened by Official 1.12.0 or earlier releases (KI-023, widened). A template with several captures of an older modality can: Official 1.12.0 was run on one and verified against its first capture, which enrolment makes the best-agreeing one.

The thresholds of the new modalities were chosen on one set of 25 synthetic people and measured on 25 different ones, each enrolled from a clean capture and verified with 3 varied re-captures (75 genuine and 1,800 impostor comparisons per modality):

| Modality | Threshold | Genuine rejected | Impostors accepted | Equal-error rate |
| --- | --- | --- | --- | --- |
| Periocular | 0.77 | 5.33% | 3.00% | 4.00% |
| Finger vein | 0.83 | 0% | 0% | 0% |
| Palm vein | 0.70 | 0% | 0% | 0% |

Periocular is the least accurate camera modality, even on synthetic data (KI-027). Finger vein separated cleanly but narrowly: the lowest genuine score was 0.836 and the highest impostor score 0.814. These are synthetic people; the numbers do not carry over to real people or scanners (KI-013). The attack screen is a heuristic against two kinds of attack and does not stop a good photographic print, a mask or a patterned contact lens (KI-021, rewritten). The combined-score weights rank modalities by reputation and were not fitted to data (KI-028).

### Added

- **`biometrics/features/capture_quality.py`.** `assess(modality, path)` reports `acceptable`, `problems` and `measures`. Images need at least 32 pixels a side, a grey-level spread of 8, at most 25% pure black or white pixels, and for iris, face, ear, palmprint and periocular a minimum sharpness: how much detail a further 5 x 5 blur removes. Voice needs 0.5 s, an RMS of 1% of full scale and almost no clipping; video and gait need 4 frames with contrast. On 6 synthetic people with 3 captures each, every genuine image passed and every one blurred with a 5 x 5 box failed. Signature, keystroke, DNA, saliva and breath are left to their readers (`checked` is False).
- **`biometrics/features/presentation_attack.py`.** Measures how strongly an image's fine detail repeats at 2 to 8 pixel spacings, across and down; at 0.45 or more the capture is treated as a screen replay or a print. Runs for iris, face, ear, palmprint, periocular, finger vein and palm vein. Fingerprint is left out because ridges repeat at these spacings. On 8 synthetic people with 4 captures each in all seven modalities, the 224 genuine images scored at most 0.24 and the 448 synthetic attacks made from them at least 0.52.
- **`biometrics/samples/attack_samples.py`.** `screen_replay()` and `halftone_print()` turn a genuine image into a synthetic attack, for the tests and the benchmark above.
- **`biometrics/engine/fusion.py`.** `margin()` scales a score to -1 at 0, 0 at its threshold and +1 at 1.0, each side separately, so modalities with thresholds as different as 0.32 and 0.95 can be added up. `fuse()` takes the weighted mean (3.0 for iris, fingerprint and DNA down to 0.5 for saliva and breath) and accepts at 0 or above; a failed video liveness check or a flagged attack blocks acceptance.
- **`biometrics/engine/evaluation.py`** and **`python cli.py biometrics evaluate <modality> <folder>`.** Reads one sub-folder of captures per person, compares every genuine pair and every impostor pair (sampled to `--max-impostor-pairs`, default 20,000, with a fixed seed), and reports the rates at the current threshold, the equal-error rate, and the lowest threshold that keeps false accepts at or below `--target-far` (default 1%). Captures that cannot be read are listed and skipped. `--curve-csv` writes the rates at every 0.01 of threshold; `--report-json` the full report.
- **`python cli.py biometrics quality --<modality> <files>`.** Runs the quality check and attack screen on captures without enrolling; exits 1 if any has a problem.
- **`biometrics/features/vein_features.py`.** Finger vein (96 x 40) and palm vein (64 x 64): the image is smoothed and locally normalised, and pixels more than half a local spread darker than their surroundings are vein. `compare_finger_vein()` and `compare_palm_vein()` slide one map over the other (5 pixels along a finger and 3 across; 3 each way for a palm) and score the mean of the two shares of vein pixels that land on or next to a vein of the other. Template version 1, 3,840 and 4,096 values.
- **`biometrics/features/periocular_features.py`.** The ear's gradient-direction descriptor on a 64 x 32 copy of the eye region, 12 x 8 cells, stored at 25 offsets of up to 2 pixels. Template version 1, 19,201 values.
- **Synthetic vein and eye-region samples** in `biometrics/samples/body_samples.py`: `generate_finger_vein_pixels()`, `generate_palm_vein_pixels()`, `generate_periocular_pixels()` and their `write_*_sample()` writers, with `capture` for varied re-captures.
- **Command-line options** `--periocular`, `--finger-vein` and `--palm-vein` on `enroll`, `verify` and `quality`; `--allow-low-quality` and `--skip-attack-check` on `enroll`; `--fusion` and `--skip-attack-check` on `verify`.
- **`docs/KNOWN_ISSUES.md`:** KI-027 (periocular is the least accurate camera modality), KI-028 (combined-score weights are not fitted and assume independent modalities) and KI-029 (the desktop enrols one capture per modality and cannot override the checks).

### Changed

- **`biometrics/engine/enrollment.py`:** `enroll_modality()` and `enroll_identity()` take one path or a list of up to five (`MAX_CAPTURES`) per modality, run the quality check and attack screen on each, and refuse a capture that matches none of the others. The best-agreeing capture is sealed as `vector` and the rest as `extra_vectors`. New keyword arguments `allow_low_quality` and `skip_attack_check`; an unknown modality now fails before any file is read.
- **`biometrics/engine/verification.py`:** `verify_modality()` screens camera probes and returns `presentation_attack`, compares the probe with every stored capture and returns the best score with `captures` and `best_capture`. `verify_identity()` returns `decision` and the combined `fusion` result, and takes `use_fusion` and `skip_attack_check`. A template without `extra_vectors` behaves as before.
- **`biometrics/app.py`:** an enrolment option takes several paths, or can be repeated (`--face a.pgm b.pgm` or `--face a.pgm --face b.pgm`). `verify` prints the winning capture, a flagged attack in place of a score, the combined score, and which rule decided. `--any-match` and `--fusion` cannot be combined.
- **`biometrics/engine/modalities.py`, `biometrics/identity/identity_record.py`, `biometrics/samples/sample_generator.py`:** the three new modalities, with thresholds 0.77, 0.83 and 0.70; `make-samples` writes all seventeen.
- **`biometrics/reports/report_writer.py`:** verification reports record whether each probe was flagged as an attack, the decision rule and the combined score.
- **Desktop (`gui/widgets/dialogs.py`, `gui/tabs/tab_biometrics.py`, `gui/core/constants.py`):** the verify dialog's any-match check box is now three choices (every modality, any one, combined score); the result window shows flagged attacks, the winning capture and the combined score; the dialogs list the three new modalities with file filters.
- **KI-013** covers the new thresholds and the quality and attack thresholds, and points to `evaluate`. **KI-021** is rewritten for the screen. **KI-023** covers the new modalities and records that several-capture templates stay readable.
- **Documentation:** `biometrics/README.md` describes the new modalities, several-capture templates, the three decision rules, the capture checks and `evaluate`; `docs/README.md` names seventeen modalities. The iris, face, ear and palmprint headers no longer say there is no attack detection.

### Tests

50 new tests: `biometrics/tests/test_vein_and_periocular.py` (12), `biometrics/tests/test_capture_quality.py` (9), `biometrics/tests/test_presentation_attack.py` (6), `biometrics/tests/test_fusion.py` (7), `biometrics/tests/test_evaluation.py` (6) and `biometrics/tests/test_enrolment_checks_flow.py` (10: the new modalities end to end with sealed templates, several captures, a refused mixed set, a template without extra captures, the quality and attack refusals and their overrides, fusion accepting a genuine person with one failed weak modality and rejecting an impostor that `--any-match` lets in, and the `quality` command). `biometrics/tests/test_new_modalities_flow.py` now expects the three new sample files and options and checks that an enrolment option collects several paths. `python tests/run_tests.py --fast`: 739 tests, OK, 44 skipped (desktop tests that need a Tk display or Tkinter), on Python 3.12 without Tk. The desktop dialogs were not opened, and the slow real-KDF suite was not run.

---

## [1.12.0] - 2026-12-28 - Official Body, Behaviour and Sample-Based Modalities

Nine new biometric modalities, in Official only, bringing the total to fourteen. Four read camera captures: **ear** (a side-view ear crop), **palmprint** (the centre of the palm), **hand geometry** (a flat hand's silhouette) and **gait** (a BRVID clip of someone walking). Two read behaviour recordings: **signature** (a pen-tablet recording, checking how the signature was written as well as its shape) and **keystroke** (typing rhythm on a fixed phrase). Three read laboratory or sensor results: **DNA** (an STR profile, such as one typed from a saliva swab), **saliva** (a saliva spectrum) and **breath** (an electronic-nose recording of one exhalation). All nine use the existing enrol and verify commands, sealed templates, desktop dialogs and `make-samples`.

The tools do not drive any new hardware. The camera modalities read PGM, PNG or BRVID files like iris and face. Signature, keystroke, DNA, saliva and breath read CSV files that a pen tablet, key logger, laboratory, spectrometer or electronic nose would produce; the software compares what is in the file and cannot tell a fresh capture from a copied or hand-written one (KI-024). Saliva and breath are not established ways to identify people: the matchers assume each person has a stable chemical pattern, which real samples may not have (KI-025). Breath is not a breathalyser and reports no alcohol reading.

Nothing changes for voice, fingerprint, video, iris or face, and nothing needs to be migrated: no cryptographic primitive, stored format or dependency changes. Face templates are byte-for-byte the same as 1.11.0's, so enrolled faces keep verifying (a test pins this). Records with a 1.12.0 modality cannot be opened by Official 1.11.0, LTS-2028 or earlier releases (KI-023, widened).

Thresholds were chosen on one set of synthetic people and then measured on 25 different ones, each enrolled from a clean capture and verified with 3 varied re-captures (75 genuine and 1,800 impostor comparisons per modality):

| Modality | Threshold | Genuine rejected | Impostors accepted | Equal-error rate |
| --- | --- | --- | --- | --- |
| Ear | 0.70 | 0% | 1.61% | 1.14% |
| Palmprint | 0.42 | 0% | 0% | 0% |
| Hand geometry | 0.32 | 0% | 0% | 0% |
| Gait | 0.56 | 0% | 0.06% | 0.03% |
| Signature | 0.45 | 0% | 0% | 0% |
| Keystroke | 0.50 | 0% | 0% | 0% |
| DNA | 0.95 | 0% | 0% | 0% |
| Saliva | 0.92 | 0% | 0% | 0% |
| Breath | 0.80 | 0% | 2.11% | 0.22% |

In addition, 150 traced signatures (one person's shape written at another's pace) all scored 0.34 or less against the 0.45 threshold. These are synthetic people whose variation was designed into the generators: zeros here mean the synthetic classes are well separated, not that the modality is error-free. Real hand geometry and keystroke rhythm, in particular, are known to be weak on their own. The numbers do not carry over to real people or devices (KI-013).

### Added

- **`biometrics/features/ear_features.py`.** Locally normalises a 48 x 72 copy of the crop and describes the whole ear with gradient-direction histograms on an 8 x 12 cell grid, stored at 25 offsets of up to 2 pixels. `compare()` is the best correlation of the enrolled ear with the shifted probe. Template version 1, 19,201 values.
- **`biometrics/features/palmprint_features.py`.** Competitive code: six zero-mean Gabor filters at 32 x 32 points of a 64 x 64 copy; the most negative response names the dark line's direction, and points with weak responses are masked. `compare()` scores one minus the mean angular difference over the 1.5 steps unrelated palms average, at the best of shifts of up to 2 points. Template version 1, 2,048 values.
- **`biometrics/features/hand_geometry_features.py`.** Separates hand from background, finds the palm and the row where the fingers join it, and measures the four fingers' lengths and widths at four heights relative to the palm width. `measure()` returns the raw measurements. `compare()` scales each difference by its typical capture-to-capture spread. Template version 1, 21 values.
- **`biometrics/features/gait_features.py`.** Removes the background with a per-pixel median, normalises each frame's silhouette to 32 x 22 and averages them into a gait energy image, and finds the stride time from the silhouette's width over time. `compare()` combines the energy images' mean difference with the stride-time ratio. Template version 1, 706 values.
- **`biometrics/features/signature_features.py`.** Centres and scales the pen-down path, resamples it at 96 moments, and keeps position, direction of movement and pressure at each, plus duration and pen lifts. `compare()` aligns the two with dynamic time warping. Template version 1, 483 values.
- **`biometrics/features/keystroke_features.py`.** Hold time and key-to-key time for each key press of a fixed phrase. `compare()` returns 0 for different text and otherwise a scaled Manhattan distance through `exp()`. `key_code()` names keys by character or by a stable hash of names such as `space`. Template version 1, 193 values.
- **`biometrics/features/dna_features.py`.** Reads `locus,allele_1,allele_2` profiles over the 20 CODIS core loci, Penta D, Penta E, SE33 and Amelogenin, with common aliases and microvariants such as `9.3`. `compare()` is the share of loci typed in both that agree exactly (at least 8 in common); a sex-marker mismatch caps it at 0.5. `locus_comparison()` lists the agreeing and differing loci. The 0.95 threshold tolerates one differing locus in twenty. Template version 1, 48 values.
- **`biometrics/features/saliva_features.py`.** Resamples a spectrum every 2 cm-1 from 450 to 1750 cm-1, removes the fluorescence background with a smoothed rolling minimum, and standardises it. `compare()` is the best correlation over shifts of up to 4 cm-1. Template version 1, 651 values.
- **`biometrics/features/breath_features.py`.** Measures each gas sensor's response to the exhalation against its clean-air baseline and keeps the pattern of log responses across the array, so a deeper or shallower breath does not matter. Recordings from a different sensor set (names or order) score 0. Template version 1, 34 values.
- **`biometrics/features/gradient_histograms.py`.** The local normalisation, gradient field, cell histograms and correlation that `face_features.py` used privately, moved unchanged so ear recognition can share them.
- **`biometrics/codecs/text_tables.py`.** One CSV reader for the five file-based modalities: size limit, UTF-8 check, byte-order mark, comments, ragged rows and non-numbers, with the line number in every error.
- **`biometrics/samples/body_samples.py`** and **`biometrics/samples/record_samples.py`.** Synthetic ears, palms, hands, walkers, signatures, typing, STR profiles, saliva spectra and breath recordings. `capture=0` is the enrolment capture and higher values are varied re-captures of the same person; `generate_signature_rows(..., timing_seed=...)` makes a traced forgery.
- **Command-line options** `--ear`, `--palmprint`, `--hand-geometry`, `--gait`, `--signature`, `--keystroke`, `--dna`, `--saliva` and `--breath` on `python cli.py biometrics enroll` and `verify`.
- **`docs/KNOWN_ISSUES.md`:** KI-024 (the five file-based modalities trust their input files), KI-025 (saliva and breath are unproven; breath accepts the most impostors) and KI-026 (DNA matching ignores how common a profile is, and twins match).

### Changed

- **`biometrics/engine/modalities.py`:** registers the nine modalities with their thresholds and template versions. Every entry is now built by one `_entry_for()` helper from the feature module, replacing a wrapper function per modality.
- **`biometrics/features/face_features.py`:** uses `gradient_histograms.py` instead of its own copies. Templates and scores are unchanged.
- **`biometrics/identity/identity_record.py`:** `SUPPORTED_MODALITIES` adds the nine names.
- **`biometrics/samples/sample_generator.py`:** `SAMPLE_FILES` lists the nine writers, so `make-samples` and the desktop's Make Samples write all fourteen samples (CSV for the file-based modalities). `write_samples()` checks the seed once before writing anything.
- **`biometrics/app.py`:** a modality's option is its name with hyphens for underscores (`--hand-geometry`, stored as `hand_geometry`); the no-sample error lists every option.
- **Desktop (`gui/core/constants.py`, `gui/widgets/dialogs.py`):** the enrol and verify dialogs list the nine modalities with file filters, and a label shows `Hand Geometry` rather than `Hand_Geometry`.
- **KI-021** now covers ear, palmprint, hand geometry and gait as well as iris and face, and **KI-023** covers identities holding any modality an older release does not know. **KI-013** lists the new thresholds.
- **Documentation:** `biometrics/README.md` describes each modality's input, matching and limits; `docs/README.md` names all fourteen. The iris module's example gave the default threshold as 0.67; it is 0.72. The face module's header said correlations were mapped from [-1, 1] to [0, 1]; they are clamped, so a negative correlation scores 0.

### Tests

58 new tests: `biometrics/tests/test_body_modalities.py` (23), `biometrics/tests/test_record_modalities.py` (30), 4 more in `biometrics/tests/test_new_modalities_flow.py` (end-to-end enrolment and verification of all nine with sealed templates, and the command-line flags), and 1 in `biometrics/tests/test_face_features.py` that pins a face template to the one 1.11.0 produced. `python tests/run_tests.py --fast`: 689 tests, OK, 44 skipped (desktop tests that need a Tk display or Tkinter), on Python 3.12 without Tk. The command line was run end to end: `make-samples`, then `enroll` and `verify` with ear, hand geometry, DNA and breath files, accepting a re-capture of the same synthetic person, rejecting another, and refusing a breath file given as `--dna`. The desktop dialogs were not opened, and the slow real-KDF suite was not run.

---

## [1.11.0] - 2026-12-28 - Official Iris and Face Recognition

Two new biometric modalities, in Official only: **iris** and **face**. Iris turns an eye image into a 2,048-bit iris code and compares codes by the share of differing bits, allowing for head tilt and a larger or smaller pupil. Face scores five regions of a front-facing face crop separately -- eyebrows, left eye, right eye, nose and mouth -- and combines them, so a hidden or unclear region counts for less instead of failing the match; `verify` shows the region scores. Both work through the existing commands, sealed templates, desktop dialogs and `make-samples`.

New modalities are new features, so LTS-2028 1.3.x and 1.4.x do not take them. Nothing changes for voice, fingerprint or video, and nothing needs to be migrated: no cryptographic primitive or dependency changes, and records enrolled by earlier releases keep loading and verifying here. The other direction does not hold. Once an identity has an iris or face template, LTS-2028 and Official 1.10.10 and earlier refuse to load that whole identity record, attachments included, with `unsupported modality: 'iris'` (or `'face'`). Keep identities that must stay readable by LTS-2028 free of iris and face templates (KI-023).

On 20 held-out synthetic subjects per modality (3 degraded captures each, 60 genuine and 1,140 impostor comparisons), iris rejects no genuine captures and accepts no impostors at its default threshold of 0.72; face rejects no genuine captures and accepts 1.8% of impostors at 0.78, with an equal-error rate of 1.5%. Iris captures were turned up to 15 degrees, moved, re-exposed, given 8 gray levels of noise, a pupil between 0.75 and 1.3 times its enrolled size and up to a third of the iris under the eyelid; face captures were moved up to 3 pixels, lit unevenly, re-exposed and given the same noise. These are synthetic eyes and faces: the numbers do not carry over to real people or cameras (KI-013), and neither modality can tell a live eye or face from a photograph (KI-021).

Breath and saliva identification are not included. Neither can be done from the inputs these tools read: saliva identification is DNA analysis, and breath identification is research that needs chemical sensors the tools do not drive.

### Added

- **`biometrics/features/iris_features.py`.** Finds the pupil as the largest round dark region and the iris edge as the circle where the sides of the eye brighten most steeply, unwraps the ring between them into an 8 x 128 strip, and filters it with Gabor filters at two wavelengths; the signs of the responses are the code, and bits on eyelids, lashes, reflections or weak responses are masked. `compare()` returns one minus the smallest fractional Hamming distance over rotations of up to 33.75 degrees. `locate_iris()` reports the circles it found. Template version 1, 4,096 values (code then mask).
- **`biometrics/features/face_features.py`.** Locally normalises a 96 x 96 copy of the crop and describes each of the five regions with gradient-direction histograms on a 6 x 4 cell grid, stored at 25 offsets of up to 2 pixels so a slightly moved face still lines up. `region_scores()` gives each usable region's correlation; `compare()` weights them by region (eyes 0.25 each, mouth 0.20, eyebrows and nose 0.15) and by image quality, and needs at least two usable regions. Template version 1, 24,005 values.
- **`iris` and `face` in `biometrics/engine/modalities.py`**, with default thresholds 0.72 and 0.78 and a new `region_scores(modality, a, b)` that returns per-region scores for face and `None` for every other modality.
- **`--iris` and `--face`** on `python cli.py biometrics enroll` and `verify`. `verify` prints the face region scores on the line under the face result.
- **Synthetic eyes and faces in `biometrics/samples/sample_generator.py`:** `generate_iris_pixels()` / `generate_iris_image()` / `write_iris_sample()` and `generate_face_pixels()` / `generate_face_image()` / `write_face_sample()`. The keyword conditions turn, move, dilate or cover the eye, and move or side-light the face, for repeatable degraded captures.
- **`sample_generator.write_samples()` and `SAMPLE_FILES`.** One place now names and writes a sample for each modality; `make-samples` and the desktop's Make Samples both call it, so a new modality is added once. `make-samples` writes all five by default.
- **`docs/KNOWN_ISSUES.md`:** KI-021 (no presentation-attack detection for iris and face), KI-022 (face needs a cropped, aligned, front-facing face) and KI-023 (identities with an iris or face template cannot be opened by LTS-2028 or earlier Official releases). KI-013 now covers the iris and face thresholds too.

### Changed

- **`biometrics/engine/verification.py`:** a face result carries `"regions"`, the per-region scores behind its overall score. Other results are unchanged.
- **`biometrics/identity/identity_record.py`:** `SUPPORTED_MODALITIES` adds `iris` and `face`. A new test keeps it equal to the engine's registry.
- **`biometrics/app.py`:** the enrol and verify options come from one `MODALITY_OPTIONS` table instead of a block of code per modality, and both commands now refuse a call with no sample file before they load the keyring, so no passphrase is asked for first.
- **Desktop (`gui/tabs/tab_biometrics.py`, `gui/core/constants.py`):** the enrol and verify dialogs list Iris and Face with eye-image and face-crop file filters, the verification result shows the face region scores, Make Samples writes all five samples, and the missing-sample message no longer names only three modalities.
- **Documentation:** `biometrics/README.md` describes both modalities, what input they need and what they cannot detect; the overview in `docs/README.md` names them. Source headers of every changed module are updated.

### Tests

29 new tests: `biometrics/tests/test_iris_features.py` (13), `biometrics/tests/test_face_features.py` (10) and `biometrics/tests/test_new_modalities_flow.py` (6). `biometrics/tests/test_recognition_accuracy.py` checks the two new template versions and uses `retina` as its unknown modality, since `iris` is now known. `python tests/run_tests.py --fast`: 631 tests, OK, 44 skipped (desktop tests that need a Tk display or Tkinter), on Python 3.12 without Tk. The desktop dialogs were not opened, and the slow real-KDF suite was not run.

---

## [1.10.10] - 2026-12-27 - Official Desktop Test Value Type Fix

A one-fix release to the test suite, forward-ported from LTS-2028 1.3.19 and 1.4.10 with the same change. With the desktop tests now running under a virtual display on GitHub Actions, `test_refresh_attachment_list_shows_plain_attachment` failed because it expected the attachment size read back from the list as the number `11`, and the Tk on the runner returns the text `'11'`. The desktop already showed `11` on every Tk; no product code, stored format, command, or dependency changes, and nothing needs to be migrated.

### Fixed

- **`gui/tests/test_tab_biometrics.py`: the attachment-list test no longer depends on how Tk returns values.** Tk hands Treeview values back as text on some builds and as numbers on others. The test now turns each value into text and compares with `[("notes.txt", "11")]`, which is what the list shows, so it passes on either.

### Tests

1 test changed; the test count is unchanged. `python tests/run_tests.py --fast`: 602 tests, OK, 44 skipped, on Python 3.12 without Tk, so the desktop tests, including this one, did not run there. GitHub Actions, which runs them under a virtual display, is where the changed test is verified.

---

## [1.10.9] - 2026-12-27 - Official Desktop Test Hang Fix

Two fixes in the desktop's shared busy dialog, `gui/core/busy.py`, and its tests, forward-ported from LTS-2028 1.3.18 and 1.4.9 with the same code and tests. On GitHub Actions the desktop tests ran under a virtual display for the first time and stopped in `gui/tests/test_busy.py`, where one test opened a real error message box and waited for a click. Official adds nothing of its own in this release.

The desktop behaves as before: a failed background task with no error handler still shows its error in a message box. No stored format, cryptographic primitive, command, option, or dependency changes, and nothing needs to be migrated.

### Fixed

- **`gui/tests/test_busy.py`: the error-path test no longer waits on a real message box.** `test_failing_work_without_on_error_does_not_raise_out_of_the_poll` let `run_in_background()` call `messagebox.showerror()`, which is modal and returns only when dismissed, so under a virtual display the suite never finished. Renamed `test_failing_work_without_on_error_shows_the_error_in_a_message_box`, it replaces `gui.core.busy.messagebox.showerror` with a recorder and checks it was called once with the application title, the error text, and the root window as parent.
- **`gui/core/busy.py`: `BusyDialog` stops its progress bar when it closes.** The indeterminate `ttk.Progressbar` re-arms a Tcl `after` timer every 12 ms and was never stopped, so a destroyed dialog left a timer queued. When the Tk root went first, Tcl printed `can't invoke "winfo" command: application has been destroyed`. `BusyDialog` keeps the bar as `self._bar` and overrides `destroy()` to call `stop()` first, ignoring a `TclError` from a bar that is already gone.

### Added

- **`gui/tests/test_busy.py::test_destroying_the_dialog_stops_the_progress_animation`.** Lists Tcl's pending `after` timers after the dialog is destroyed and fails if a progress-bar timer remains. The file now has 6 tests (previously 5).

### Tests

`python tests/run_tests.py --fast`: 602 tests, OK, 44 skipped (41 need a Tk display, 3 need Tkinter), on Python 3.12 in an environment without Tk, so the desktop tests skipped. `gui/tests/test_busy.py` was checked against a minimal Tk stand-in that models Tcl timers and a blocking message box: the 1.10.8 file stops at `showerror`, the new test fails against the 1.10.8 `busy.py`, and all 6 pass on this release. It has not been run against real Tk, and the other desktop test files have not yet completed a run under a virtual display.

---

## [1.10.8] - 2026-12-25 - Official Correctness, Security, and Biometric Recognition Update

Five correctness fixes, five security fixes, and a voice and fingerprint recognition update, forward-ported from LTS-2028 1.3.17 and 1.4.8 with the same code and tests. Official keeps backward compatibility with both LTS lines and adds nothing of its own beyond applying the owner-only mode to the two Official-only writers, `packages/demo.py` and the integrity ledger.

Nothing touches encryption or the vault, keyring, identity, bundle, or package formats. Every voice and fingerprint template must be enrolled again; verification says so. A restore now refuses to replace existing files, and on Windows a bundle made elsewhere that holds a name Windows cannot store is refused whole.

On a synthetic benchmark of 10 subjects per modality with degraded probes, the mean equal-error rate across voice, fingerprint, and video falls from 21.7% to 6.1% (voice 40.0% → 7.8%, fingerprint 20.0% → 5.6%, video unchanged at 5.0%), and the mean half-total error rate at the default thresholds from 39.4% to 12.4%. Full numbers and method are in the LTS-2028 1.3.17 entry.

### Added

- **`common/bundle_extract.py`** — `extract_archive()` and `write_single_file()`. Every bundle restore now checks all targets first and refuses unsafe names (on Windows also names Windows cannot store safely, such as `:`, device names like `NUL`, and trailing dots), existing files, and paths through a symbolic link or junction, with nothing written; it creates files exclusively at `0o600` and folders at `0o700`, and removes what it wrote if it fails partway.
- **`atomic_write_bytes()`** in `common/atomic_io.py`. `atomic_write_text()` now calls it; behaviour unchanged.
- **`modalities.template_version()`** and `TEMPLATE_VERSIONS` (voice 2, fingerprint 2, video 1). Enrolment stores `template_version` with each template.
- Tests: `common/tests/test_bundle_extract.py` (15), `vault/tests/test_restore_safety.py` (4), `biometrics/tests/test_bundle_restore.py` (4), `tests/test_owner_only_outputs.py` (4), `biometrics/tests/test_recognition_accuracy.py` (9), and 1 in `biometrics/tests/test_template_compatibility.py`.

### Changed

- **Voice** (`biometrics/features/voice_features.py`): broadband noise is measured between harmonics and removed from every frame (`_remove_harmonic_floor()`), each frame's bands are floored 15 dB below its loudest band, and `DISTANCE_SCALE` is 7.0 (was 25.0). Template length stays 13; template version 2.
- **Fingerprint** (`biometrics/features/fingerprint_features.py`): the template adds a 256-value ridge-spacing map (768 values), and `compare()` multiplies the flow score by the spacing agreement under the same alignment. Template version 2.
- **Verification** (`biometrics/engine/verification.py`) refuses a template whose version is not the current extractor's, with the existing "enrol again" message (`LTS-2028-1.3-COR-27`).
- **Owner-only writes** (`SENSITIVE_FILE_MODE`): decrypted files from `VaultService.get_file()`, `extract_attachment_to_file()`, and `extract-attachment` (`LTS-2028-1.3-SEC-9`); package files from `packages/main.py`, `gui/tabs/tab_packages.py`, and `packages/demo.py` with both demo passphrases (`LTS-2028-1.3-SEC-12`); Vault and package audit entries, biometric reports, and the integrity ledger (`LTS-2028-1.3-SEC-13`).

### Fixed

- Restoring a bundle replaced existing files (KI-017, `LTS-2028-1.3-COR-22`).
- A restore that failed partway left a partial tree (`LTS-2028-1.3-COR-23`).
- Names differing only in case lost a file when restored on Windows or macOS; `_unique_arcname()` compares casefolded (`LTS-2028-1.3-COR-24`).
- A single file larger than one chunk attached with `attach` could not be extracted from the desktop or with `restore-paths` (uncaught `BadZipFile`); it is now restored as one file (`LTS-2028-1.3-COR-25`).
- A sample rate below 4000 Hz was reported as "must be a positive integer" (`LTS-2028-1.3-COR-26`).
- Decrypted and restored files were readable by every local user (KI-016, `LTS-2028-1.3-SEC-9`, `LTS-2028-1.3-SEC-10`), and a restore wrote through a link inside the output folder (`LTS-2028-1.3-SEC-11`).

### Removed

- `biometrics/features/similarity.py`: nothing has imported it since 1.10.5.

`python tests/run_tests.py --fast`: 601 tests, OK (43 skipped). KI-016 and KI-017 are resolved; KI-018 (single-file decrypt replaces an existing output), KI-019 (voice leans on pitch), and KI-020 (owner-only modes on Windows and on older files) are recorded. Templates enrolled by this release carry `template_version`, which 1.10.7 ignores; do not verify with 1.10.7 after re-enrolling.

---

## [1.10.7] - 2026-12-19 - Official Desktop Launcher Fix

A one-file correction to 1.10.6. In 1.10.6 the root `app.py`, the desktop shell,
was replaced by a copy of `vault/app.py`, the Vault command line. Running
`python app.py` therefore printed the Vault usage text and stopped with
`the following arguments are required: command` instead of opening the
window, and `python cli.py gui` reached the same parser. This release restores
the desktop shell exactly as it shipped before 1.10.6. The restored shell's header also named the archive folder `98_Tooling`;
it now says `95_Tooling`, matching the fix 1.10.6 made everywhere else.

Nothing else changes. The 1.10.6 fixes, stored formats, cryptographic primitives,
dependencies, commands, and options are as 1.10.6 left them, and no data needs to
be migrated. `vault/app.py` itself was always correct.

### Fixed

- **`app.py`** is the desktop shell again: it defines `App` and `main()` and
  opens the Vault, Biometrics, and Packages tabs. The `1.10.6` copy of the Vault
  command line is gone from the root.

### Added

- **`tests/test_entry_points.py`** (3 tests). Reads `app.py` and
  `vault/app.py` with `ast` and checks that the root file defines `App` and
  `main()`, imports `tkinter`, does not import `argparse`, and differs from
  `vault/app.py`. These run without tkinter or a display; the existing gui test
  in `tests/test_cli_dispatcher.py` is skipped when tkinter is missing, which
  is how the 1.10.6 defect passed the suite.

---

## [1.10.6] - 2026-12-19 - Official Correctness and Security Update

A correctness and security release. It closes the four open defects in
`docs/KNOWN_ISSUES.md`: KI-005 (renaming a vault record made it unreadable),
KI-007 (the desktop attachment list hid real attachments), KI-011 (deleted or
replaced Vault bundles left their chunk records behind), and KI-012 (replaced
Biometrics bundles left stale chunks behind). It adds two security fixes:
atomic writes now create their temporary file owner-only and exclusively, so a
vault or keyring is never on disk under wider permissions and a planted link is
never written through, and bulk bundles are built and restored in memory
instead of through a plaintext ZIP in the system temporary folder.

Forward-ported from LTS-2028 1.3.15 and 1.4.6 with the same code and tests;
Official stays backward compatible with the LTS lines and adds nothing of its
own in this release. The desktop delete for Vault bundles that KI-011 called
for is a new feature and is not in this release; it is recorded as KI-014.

No stored format, cryptographic primitive, or dependency changes, and nothing
needs to be migrated: vault files, keyrings, identity records, and bundles
written by 1.10.5 open unchanged, and files written by this release open in
1.10.5. Two behaviours change on purpose: `vault delete` on a bundle manifest
now asks for the passphrase, because the chunk ids it must delete are sealed in
the manifest, and a JSON update over a file record no longer keeps the file's
plaintext name, size, and SHA-256. The new functions listed under Added exist
to carry the fixes; this release adds no command, option, or desktop action.
Limitations that need real-device data (KI-001, KI-013) or a redesign (KI-003,
KI-004) stay open, and four new issues are recorded.

### Added

- **`VaultService.delete_records(record_ids)`** in
  `vault/store/vault_service.py`. Deletes the listed records in one write of
  the vault file and returns the ids it deleted, skipping ids that are not
  present. `BulkFileService` uses it so that a bundle of many chunks is not
  rewritten once per chunk.
- **`BulkFileService.delete_bundle(manifest_record_id)`** in
  `vault/store/bulk_file_service.py`. Deletes a bundle's chunk records, then
  its manifest, and returns `{"manifest_deleted": bool, "chunks_deleted":
  int}`. It refuses a record that is not a `bundle-manifest`, and it deletes
  only records of kind `bundle-chunk` that the manifest lists.
- **`bundle_chunk_names(record, name)` and
  `visible_attachment_names(filenames)`** in
  `biometrics/engine/bulk_attachments.py`. The first lists every attachment
  named exactly `<name>.chunkN`; the second gives the names an attachment list
  shows. The desktop list calls the second, so the rule is tested without a
  display.
- **`_create_exclusive(path, file_mode)`** in `common/atomic_io.py`, the
  exclusive, mode-first creation used by every atomic write.
- **Tests.** 24 regression tests in four new files:
  `vault/tests/test_record_updates.py` (5),
  `vault/tests/test_bundle_cleanup.py` (7),
  `biometrics/tests/test_attachment_cleanup.py` (7), and
  `common/tests/test_atomic_io_permissions.py` (5, POSIX only; skipped on
  Windows). Run against the unfixed LTS-2028 1.3.14 and Official 1.10.5 code,
  21 of the 24 fail; the other three hold behaviour that was already right (an
  update keeps `created_at`, a finished owner-only file is `0o600`, and a write
  without a mode keeps the umask default). `python tests/run_tests.py --fast`
  ran 561 tests, OK, 43 skipped (537 before this release, with
  `test_archive_root_is_the_folder_holding_98_tooling` failing), on Linux with
  Python 3.12 and no display, so the GUI tests skip.
  `test_archive_root_is_the_folder_holding_95_tooling` was corrected (see
  Fixed). Not run on Windows or macOS; the slow suite (production-cost key
  derivation) was not run for this release.
- **Four known issues in `docs/KNOWN_ISSUES.md`**, found while making these
  fixes, worded the same in all three lines; none is fixed here. KI-014,
  Desktop interface cannot delete a Vault bundle (Low): a delete on the Files
  sub-tab would be a new feature, so it belongs in Official only. KI-015, Vault
  chunk records left by earlier releases are not found automatically (Medium):
  the fix for KI-011 follows the current manifest, and a manifest replaced or
  deleted earlier no longer names its chunks. KI-016, Decrypted output files
  are written with default permissions (Medium): `vault decrypt-file`,
  `biometrics extract-attachment`, and bundle restores write `0o644` files
  under a umask of `022`, and not atomically. KI-017, Restoring a bundle
  replaces existing files without asking (Medium): `zipfile.extractall()`
  overwrites a file of the same name in the output folder and reports success.

### Changed

- **Atomic writes create their temporary file exclusively and with the
  requested mode** (`LTS-2028-1.3-SEC-7`). `atomic_write_text()` in
  `common/atomic_io.py` opened its temporary file with the umask default and
  tightened it only after `os.replace()`, so for the whole write a vault file
  or keyring holding the wrapped master key was readable by other local users
  (`0o644` under a umask of `022`), and an `open()` of a temporary name that
  another user had created as a link wrote through the link. The file is now
  opened with `O_CREAT | O_EXCL` (and `O_NOFOLLOW` where the platform has it),
  created with the requested mode, and set to exactly that mode through the
  descriptor before any byte is written; the mode is applied again after the
  rename, as before. A write that finds anything at its temporary name now
  fails with `AtomicWriteError`. Writes without a mode keep the umask default
  exactly as before. On Windows POSIX modes do not apply, so there the change
  is the exclusive creation only.
- **Identity records are written owner-only** (`LTS-2028-1.3-SEC-7`).
  `IdentityStore.save()` in `biometrics/identity/identity_store.py` now passes
  `SENSITIVE_FILE_MODE`. Records hold sealed templates and attachments and, in
  the clear, attachment names, sizes, and SHA-256 digests; the vault file and
  keyrings were already owner-only. A record written by an earlier release
  keeps its permissions until it is next saved.
- **Bulk bundles never pass through a plaintext ZIP on disk**
  (`LTS-2028-1.3-SEC-8`). `BulkFileService.upsert_paths()` and
  `restore_paths()` in `vault/store/bulk_file_service.py`, and `attach_paths()`
  and `restore_paths()` in `biometrics/engine/bulk_attachments.py`, built the
  archive as a file in the system temporary folder and read it back, and wrote
  the decrypted archive there as `restore.zip` before extracting it. A crash, a
  kill, or a full disk between the two steps left the user's files unencrypted
  in `%TEMP%`, and even a clean run left their bytes on the disk, because
  deleting a file is not erasing it. Both directions now work on an
  `io.BytesIO` buffer. The whole archive was already held in memory; taking it
  out of the buffer holds a second copy for a moment. The archive bytes are
  unchanged, so bundles written before and after this release restore the same
  way.
- **Headers and documentation.** The Known limitations of
  `vault/store/vault_service.py`, `vault/store/bulk_file_service.py`,
  `biometrics/engine/bulk_attachments.py`, `gui/tabs/tab_biometrics.py`,
  `common/atomic_io.py`, and `biometrics/identity/identity_store.py`, and the
  public interfaces and test lists of the touched modules, describe the code as
  it now is. `docs/BSR2_INTEGRATION.md`, `docs/FILE_AND_BUNDLE_ENCRYPTION.md`
  (with a new "Replacing and deleting bundles" part), `common/README.md`,
  `vault/README.md`, and `gui/README.md` no longer describe the defects as
  current. `vault/records/record_model.replace_payload()` is kept for callers
  outside this tree; nothing here calls it any more.
- **`version.py`.** `__version__` is `1.10.6`.

### Fixed

- **Renaming a record made it unreadable (KI-005)** (`LTS-2028-1.3-COR-17`).
  `VaultService.upsert()`, `batch_upsert()`, and `upsert_file_bytes()` sealed
  the payload under a context built from the supplied label and kind but kept
  the record's stored ones, so a changed label or kind made every later `get`
  fail authentication. A new `VaultService._stored()` builds the stored record
  from exactly the label, kind, and payload that were sealed together, keeps
  `created_at` and any other field, and, for a JSON update over a file record,
  drops `original_filename`, `file_size_bytes`, and `file_sha256`, which no
  longer describe the payload. Unchanged: an update that keeps the label and
  kind behaves as before. Not repaired: a record that an earlier release left
  in this state, whose payload is sealed under values that were never stored;
  encryption migration still reports such a record and leaves it as it is.
- **The desktop attachment list hid real attachments (KI-007)**
  (`LTS-2028-1.3-COR-18`). `_refresh_attachment_list()` in
  `gui/tabs/tab_biometrics.py` skipped every name containing `.chunk`, so
  `notes.chunked.txt` was stored and never shown. It now shows what
  `visible_attachment_names()` gives: a bundle once, by its name, and every
  plain attachment, hiding `<bundle>.chunkN` only when `<bundle>.manifest`
  exists. The list itself was not clicked through on a display; the rule it
  calls is tested.
- **Deleted or replaced Vault bundles left their chunks behind (KI-011)**
  (`LTS-2028-1.3-COR-19`). `upsert_large_bytes()` with an existing `record_id`
  now reads the old manifest first and, once the new manifest is stored,
  deletes the old chunk records the new one does not use, so an interruption
  can leave old chunks but never loses the bundle. `command_delete()` in
  `vault/app.py` sends a `bundle-manifest` to `delete_bundle()` after asking
  for the passphrase; any other record is deleted as before, without it.
  Reproduced before the fix: a three-chunk bundle replaced by a one-chunk
  bundle left five records, and deleting the manifest left the chunks. Now two
  records, then none. Not covered: chunks an earlier release already left
  behind (KI-015), and a desktop delete for bundles (KI-014).
- **Replaced Biometrics bundles left stale chunks behind (KI-012)**
  (`LTS-2028-1.3-COR-20`). `attach_large_bytes()` now removes every
  `<name>.chunkN` the new manifest does not list once the new bundle is
  attached, and `remove_bulk_attachment()` removes every `<name>.chunkN` as
  well as the chunks the manifest lists and the manifest, whether or not the
  manifest opens. This also removes chunks an earlier release left behind. Only
  that exact pattern is matched, so `doc.chunked.txt`, `doc.chunk1.txt`, and
  the chunks of a bundle called `doc.chunked` are untouched; a plain attachment
  a person named exactly `doc.chunk3` is removed with the bundle `doc`, because
  the two cannot be told apart.
- **Messages and a test named the archive folder `98_Tooling`**
  (`LTS-2028-1.4-COR-21`). The archive keeps Identity Tools in `95_Tooling`.
  `crypto/encryption.py`'s "keep together" message and header, its link test
  `test_archive_root_is_the_folder_holding_95_tooling` in
  `crypto/tests/test_encryption_link.py`, `app.py`, `docs/README.md`, and
  `docs/BSR2_INTEGRATION.md` said `98_Tooling`, and the test failed on the real
  archive. The link itself counts folders and never depended on the name, so
  encryption was found either way. LTS-2028 1.3.x vendors its encryption and is
  not affected.
- **`docs/KNOWN_ISSUES.md` had lost its template and Resolved list.** The file
  ended after "Use this template for new entries:", although it and earlier
  entries refer to both. The template is back, and the Resolved list is rebuilt
  from this changelog: KI-005, KI-007, KI-011, and KI-012 (this release) and
  KI-006, with a note that KI-008 to KI-010 do not apply to this line.

### Removed

- **The temporary plaintext archive of bulk bundles** (see Changed). The
  `tempfile` and `time` imports of `vault/store/bulk_file_service.py` and
  `biometrics/engine/bulk_attachments.py` went with it.

---

## [1.10.5] - 2026-11-26 — Official Biometric Recognition Update

Voice, fingerprint, and video verification now compare what distinguishes one
person from another instead of summary statistics that were nearly the same for
everyone, and the video liveness gate no longer treats sensor noise or a
flickering light as motion. All three feature extractors, their matchers, and
the liveness gate are rewritten; the verification engine gains two safeguards.
The three modalities and the commands are the same, there is no new
dependency, and no stored format changes. This is a change to recognition
behaviour, not a security fix.

The change was made first in LTS-2028 1.3.14 and is carried unchanged to
LTS-2028 1.4.5 and Official 1.10.5, with the same code and tests, so the three
lines do not drift.

**Compatibility, read this first.** The template each extractor produces has a
different length, so **every stored voice, fingerprint, and video template made
by an earlier version must be enrolled again.** Verification detects the
mismatch and says so (see Verification engine); it never compares unlike
templates and never rewrites a stored record. Scores are not comparable with
earlier versions, and the default thresholds (voice 0.85, fingerprint 0.80,
video 0.75) are unchanged. Encrypted storage, sealed-envelope formats, identity
records, attachments, the command line, and the desktop interface are
unchanged.

| Modality | Template length before | Template length now |
| --- | --- | --- |
| Voice | 20 | 13 |
| Fingerprint | 192 | 512 |
| Video | 72 | 576 |

---

### Why

The earlier extractors gave every sample a vector that pointed in much the same
direction, and the matchers could only tell samples apart by how far they were
from one another in raw magnitude. In particular:

- **Voice** split each 512-sample frame into eight consecutive *time* segments and
  measured their energy. That describes how loudness changes within a frame, not
  which frequencies are present, so it carried almost nothing about the speaker.
- **Video** averaged brightness over a 6 by 6 grid of each frame after stretching
  each frame's own minimum and maximum to the full range. Any change of lighting
  or exposure moved the template as much as a different person would, and half
  of the vector (36 of 72 values) described how the picture moved, which says
  nothing about who is in it.
- **Fingerprint** compared ridge orientation cell by cell with no allowance for
  how the finger was placed, so a rotated or shifted impression of the same
  finger scored like a different finger.
- **Liveness** averaged the absolute pixel difference between frames. A still
  photograph under sensor noise, or a still scene under a flickering light,
  exceeds that average, so both counted as motion.

---

### Change 1 of 6 — Voice (`biometrics/features/voice_features.py`, `biometrics/codecs/dsp.py`)

| Field | Details |
|---|---|
| **Component** | `biometrics/features/voice_features.py`, `biometrics/codecs/dsp.py` |
| **Template** | 12 mel-frequency cepstral coefficients plus median pitch, 13 values |
| **Files changed** | `voice_features.py` rewritten; `dsp.py` gains an FFT, mel filterbank, and pitch estimator |

**What it does now.** Each recording is pre-emphasised (`0.97`), cut into 32 ms Hamming-windowed frames with 50% overlap, and converted to a power spectrum with an FFT. Stationary background noise is estimated from the quietest 15% of frames and subtracted three times from every spectrum, but only when the recording really has pauses to measure it in; unbroken speech or a sustained tone is left alone. Frames below 10% of the loudest cleaned frame are treated as pauses. The spectrum is pooled into 24 mel-scale bands between 100 Hz and 95% of the Nyquist frequency, each band is floored at 3% of its own peak so that bands buried in noise take the same value in a clean and a noisy recording, the log energies are decorrelated with a DCT, and coefficients 1 to 12 are averaged over the speech frames. Coefficient 0, the overall level, is discarded, so recording gain does not change the template. The thirteenth value is the median fundamental frequency of the voiced frames, as `10 * log2(pitch / 100 Hz)`, measured by FFT-based autocorrelation.

**Matching.** `compare()` maps the Euclidean distance `d` between two templates through `exp(-d / 25)`, so identical templates score exactly `1.0`.

**Refused input.** `VoiceFeatureError` is raised for a sample rate that is not an integer of at least 4000 Hz, including booleans; empty input; non-numeric, boolean, NaN, or infinite samples; a constant or silent recording; a recording too short for four analysis frames; and a recording with fewer than three voiced frames, so noise alone cannot be enrolled as a voice. A comparison of templates of different lengths raises the same error; vectors of the right length with non-finite values score `0.0`.

**Signal-processing primitives (`dsp.py`).** Added `next_power_of_two()`, `fft()` (iterative radix-2, standard library only), `power_spectrum()`, `hz_to_mel()`, `mel_to_hz()`, `mel_filterbank()`, `apply_filterbank()`, and `estimate_pitch()`. Removed `frame_signal()`, `zero_crossing_rate()`, `band_energies()`, `normalize_vector()`, and the `DEFAULT_FRAME_SIZE` and `DEFAULT_HOP_SIZE` constants: nothing else uses them, and `band_energies()` is the time-segment measurement described above. The header is rewritten to describe the module as it now is.

### Change 2 of 6 — Fingerprint (`biometrics/features/fingerprint_features.py`)

| Field | Details |
|---|---|
| **Component** | `biometrics/features/fingerprint_features.py` |
| **Template** | A 16 by 16 grid of `(cos 2t, sin 2t)` ridge-orientation vectors, scaled by ridge coherence, 512 values |
| **Files changed** | Rewritten |

**What it does now.** The image is resized to 128 by 128, normalised against the mean and spread of each pixel's own 17 by 17 neighbourhood, so a faint, dry, or over-inked impression has the same scale as a good one, and lightly smoothed. Gradients are accumulated over 8 by 8 pixel blocks into a structure tensor, pooled with the eight neighbouring blocks, and each cell stores the dominant ridge orientation as a doubled-angle vector whose length is the local coherence. A blank, smudged, or noisy cell therefore carries little weight.

**Matching.** `compare()` rotates and shifts the probe's flow field to best align with the enrolled one and returns the coherence-weighted mean of `cos(2 * angle difference)` over the overlap, raised to the sixth power. The search is coarse to fine: every 15 degrees over a full circle with one cell of shift on a field pooled to 8 by 8, then 3-degree steps within 7.5 degrees and two cells of shift on the full field around the best three coarse candidates. At least 40% of cells must overlap. A probe of the same print rotated by any angle, or shifted by up to about 16 pixels, scores as the same print.

**Refused input.** `FingerprintFeatureError` is raised for bad dimensions or a wrong-sized buffer, an image spanning fewer than eight grey levels, and an image in which no region shows coherent ridges (uniform, noise-only, or fully blurred). Templates of different lengths raise it; non-finite or evidence-free templates score `0.0`.

### Change 3 of 6 — Video template (`biometrics/features/video_features.py`)

| Field | Details |
|---|---|
| **Component** | `biometrics/features/video_features.py` |
| **Template** | An illumination-normalised 24 by 24 appearance image, 576 values |
| **Files changed** | Rewritten |

**What it does now.** Each sampled frame, at most 12 with longer clips evenly subsampled, is reduced to 48 by 48, gamma-compressed so that a lighting gain becomes an additive offset, band-passed with a difference of Gaussians (widths `1.5` and `4.0`) to remove slowly varying shading and fine noise, contrast-equalised, soft-limited with `tanh`, and pooled to 24 by 24. The per-pixel median over the frames is the template, which discards a blink, a hand passing the lens, or a few corrupted frames. Motion is no longer part of the template: how a person moves differs from one recording to the next, and whether motion is real is the liveness gate's job.

**Matching.** `compare()` slides one template over the other by up to three cells in each direction, takes the smallest root-mean-square difference over the overlap, and maps it through `exp(-d / 0.55)`. Small changes in framing do not count against a match.

**Refused input.** `VideoFeatureError` is raised for bad dimensions, an empty clip, a frame of the wrong length, and a clip in which every sampled frame is uniform. A clip with only some blank frames is accepted from the frames that have detail.

### Change 4 of 6 — Liveness (`biometrics/features/liveness.py`)

| Field | Details |
|---|---|
| **Component** | `biometrics/features/liveness.py` |
| **Files changed** | `compute_coherent_motion()` and a noise estimator added; `assess_liveness()` extended |

**Before.** `assess_liveness()` reported a clip as live when the mean absolute frame-to-frame pixel difference reached `0.75`.

**Now.** A clip is live only when that measure still reaches `0.75` and `compute_coherent_motion()` finds localised change above the clip's own noise. Frames are reduced to a 16 by 16 grid of block means, which averages pixel noise down by the block area. For each pair of frames the overall brightness change, an offset and a gain fitted by least squares, which is what a flickering light or an auto-exposure step produces, is removed. The sensor-noise level is estimated from the frames' finest-scale texture using Immerkaer's estimator, so it does not depend on how much of the picture moves. Blocks whose residual exceeds five times the expected block noise, and that have a neighbouring block doing the same, are counted; the clip must show at least 0.5% of such blocks. Frames too small to analyse, under four pixels, are judged by the frame-difference gate alone.

The result dictionary keeps `motion_energy`, `threshold`, and `is_live` and adds `coherent_motion` and `coherent_threshold`. `assess_liveness()` now rejects a non-finite, boolean, or non-numeric threshold; `compute_*` functions reject boolean or non-integer dimensions.

**What it still does not do.** A photograph moved in front of the camera, a replayed recording, a mask, and a deepfake all contain real motion and are accepted. A subject who is completely still for the whole clip, without blinking or speaking, is refused. This is a motion-presence check, not anti-spoofing.

### Change 5 of 6 — Verification engine (`biometrics/engine/verification.py`)

`verify_modality()` now rejects a `threshold` that is NaN, infinite, zero, negative, above `1`, a boolean, or not a number, with `VerificationError`, before any stored template is opened. Previously a NaN threshold made every comparison fail silently and a threshold of `0` accepted everyone.

When the stored template and the probe have different lengths, as happens with a template made by an earlier version, verification raises `VerificationError` naming the identity and modality and telling the owner to enrol that modality again, instead of an unexplained `ValueError`.

### Change 6 of 6 — Sample generator (`biometrics/samples/sample_generator.py`)

The synthetic voice envelope used `cos(2*pi*t/0.05)`, which returns to zero after 50 ms, so every generated voice sample was silent after its first 50 ms. It now uses `cos(pi*t/0.05)` and holds full level for the whole duration. Generated voice files from `make-samples` change as a result.

`biometrics/features/similarity.py` removed. `distance_similarity()` was used only by the three old matchers; each modality now owns its comparison.

---

## 1.10.4 - 2026-11-26

### Changed
- `crypto/encryption.py`: Resolve BSR2 from archive-root `97_Encryption/v4`, replacing `97_Encryption/Official`. Preserve the existing fail-closed validation and module-origin checks.
- `crypto/tests/test_encryption_link.py`: Update the expected dependency location for the installed layout.
- `version.py`: Increment the patch release version.

### Compatibility
- Required layout: `BrisartResearchArchive/97_Encryption/v4` and `BrisartResearchArchive/98_Tooling/Identity_Tools/Official`.
- Existing encryption formats and stored records are unchanged; `97_Encryption` was not modified.

---

## [1.10.3] - 2026-11-23

A one-fix release: bulk encryption and bulk attachment now reject a chunk size
that is not a positive integer, and `biometrics attach-paths` checks
`--chunk-mb` before it asks for the passphrase. Closes KI-006. Forward-ported
from LTS-2028 1.3.13, where the fix started, with the same code and tests;
Official stays backward compatible with the LTS lines. The change is compatible
with the LTS lines: input validation only, no stored-format, feature, or
dependency change. This is a data-integrity fault, not a confidentiality one:
nothing was disclosed, but a bundle could be stored and reported as a success
while holding none of its data. LTS-2028 1.4.3 receives the same change, and
LTS-2028 1.3.x keeps its vendored BSR2 Alpha 3 and its own wording about the
envelope payload limit.

---

### Fix 1 of 1 — Bulk chunk size was never validated

| Field | Details |
|---|---|
| **ID** | `LTS-2028-COR-10` |
| **Severity** | Medium |
| **Component** | `vault/` (bulk file encryption), `biometrics/` (bulk attachments and the `attach-paths` command) |
| **Affected versions** | 1.10.2 and every earlier Official release that includes the bulk modules. The same fault is in LTS-2028 1.3.0 – 1.3.12 and 1.4.0 – 1.4.2, fixed in 1.3.13 and 1.4.3. |
| **Files changed** | `vault/store/bulk_file_service.py`; `biometrics/engine/bulk_attachments.py`; `biometrics/app.py`; `vault/tests/test_bulk_file_service.py`; `biometrics/tests/test_bulk_attachments.py`; `docs/KNOWN_ISSUES.md`; `docs/FILE_AND_BUNDLE_ENCRYPTION.md`; `version.py` |

**Gap.** `BulkFileService`, `attach_large_bytes()`, and `attach_paths()` took a
`chunk_bytes` and passed it straight to the chunk iterator, which calls
`range(0, len(data), chunk_size)`. Nothing checked it. `vault encrypt-paths`
already limited `--chunk-mb` to 1 to 15, but `biometrics attach-paths` passed
its value through unchecked, so the faults were reachable from the command
line as well as from code. Reproduced before the fix through
`BulkFileService` and `attach_large_bytes()` (on 1.3.x and Official); the
command line passes `--chunk-mb` straight through to them:

| `chunk_bytes` | Before |
|---|---|
| `0` | Bare `ValueError: range() arg 3 must not be zero` |
| negative | **Reported success.** A manifest was written with `chunk_count` 0 and no data chunks. Restoring it failed the size check (`reassembled size 0 does not match manifest's recorded size 11`), so the content was not recoverable, and the error appeared only at restore time |
| `1.5`, `"8"` | Bare `TypeError` from `range()` |
| `True` | Accepted as 1-byte chunks: 11 sealed records for 11 bytes |

**Fix.** Each bulk module gets one small `_validate_chunk_bytes()` helper
(duplicated rather than shared, as with `_unique_arcname()`, so the two tools
keep no import dependency on each other). It accepts only a positive `int` and
raises the module's own error, `BulkFileServiceError` or `BulkAttachmentError`,
which is a `ValueError`. A `bool` is refused explicitly because `True` is an
`int`. The upper bound is not checked in the API; the 15 MiB ceiling applies to the
two commands only, as it already did for `vault encrypt-paths`.
`biometrics attach-paths` now accepts `--chunk-mb` from 1 to 15, the same range
as `vault encrypt-paths`, and checks it before it loads the keyring or prompts
for a passphrase. Valid sizes behave exactly as before.

**Changes by file.**

- **`vault/store/bulk_file_service.py`.** `BulkFileService.__init__()` validates
  `chunk_bytes`. `upsert_large_bytes()` checks `self.chunk_bytes` again, so an
  attribute changed after construction cannot store a bundle with no data
  chunks. The header's Edge cases and Known limitations describe the new error.
- **`biometrics/engine/bulk_attachments.py`.** `attach_large_bytes()` validates
  first; `attach_paths()` validates before it zips or reads any path, so an
  invalid size is reported ahead of a missing-file error.
- **`biometrics/app.py`.** New `MAX_CHUNK_MB = 15`. `command_attach_paths()`
  rejects an out-of-range `--chunk-mb` with an `AppError` before the keyring is
  loaded. The CLI message matches `vault encrypt-paths` on this line. The
  option now has a help string.
- **`vault/tests/test_bulk_file_service.py`, `biometrics/tests/test_bulk_attachments.py`.**
  Regression tests; see Tests.
- **`docs/KNOWN_ISSUES.md`.** KI-006 moves to Resolved and its row leaves the
  open-issues table. **`docs/FILE_AND_BUNDLE_ENCRYPTION.md`.** "Chunk-size
  validation" states what is now checked and what is not.
- **`version.py`.** `__version__` is `1.10.3`.

LTS-2028 1.4.3 and LTS-2028 1.3.13 carry the same change; only the version
strings (and, in 1.3.13, the wording about the envelope payload limit) differ.

### Tests

- **Regression tests, 3 in `vault/tests/test_bulk_file_service.py` and 4 in
  `biometrics/tests/test_bulk_attachments.py`.** Zero and negative sizes are
  rejected and nothing is stored; non-integers and `True` are rejected; a size
  changed after construction is rechecked and the vault holds no records;
  `attach_paths()` reports the chunk size before a missing path; and
  `attach-paths` rejects `--chunk-mb` of 0, -1, and 16 before the keyring
  function is called (it fails the test if called).
- **Results.** The new tests are the same as in LTS-2028 1.3.13, and fail
  against that line's unfixed code. With the fix here, `python
  tests/run_tests.py --fast` ran 477 tests, OK, 43 skipped (GUI tests, which
  need a display; this environment has none). The two bulk test modules ran 28
  tests, OK.
- The slow suite (production-cost key derivation) was not run to completion
  for this release.

### Known issues recorded

Two new open issues, found while reading the bulk code for this fix, are
recorded in `docs/KNOWN_ISSUES.md`. Neither is fixed in this release. Both
are present in all three lines and are worded identically in each.

- **KI-011: Deleting or replacing a Vault bulk bundle leaves its old chunk
  records behind.** `VaultService.delete()` removes only the record it is
  given, and `upsert_large_bytes()` with an existing `record_id` does not
  remove the previous bundle's chunks. Reproduced through the service API on
  all three lines: a 4-record bundle (one manifest, three chunks) became 5
  records after being replaced by a one-chunk bundle, and still held 4 chunk
  records after its manifest was deleted. The desktop interface has no
  delete for bundles, so `python cli.py vault delete` is the only path. The
  CLI and desktop paths were read, not run end to end.
- **KI-012: Replacing a Biometrics bulk attachment with a smaller one leaves
  stale chunks behind.** Re-attaching under the same name overwrites only the
  chunk names the new bundle uses, and `remove_bulk_attachment()` removes only
  the chunks the current manifest lists. Reproduced through the attachment
  API on all three lines: after a four-chunk bundle was replaced by a
  one-chunk bundle and then removed, `doc.chunk1` to `doc.chunk3` were still
  in the record.
- **Python headers.** `vault/store/bulk_file_service.py` and
  `biometrics/engine/bulk_attachments.py` list them under Known limitations.
  This is a comment-only change.

### Compatibility

- No change to cryptographic primitives, stored formats, or dependencies. A
  bundle stored with a valid chunk size, by any earlier release, opens
  unchanged.
- A bundle that an earlier release stored with a negative chunk size has no
  data chunks. This release does not repair it, and restoring it still fails
  the size check, as before.
- `biometrics attach-paths --chunk-mb` above 15 was not range-checked before
  and is now rejected, matching `vault encrypt-paths`. The default (8) is
  unchanged.
- Direct callers that passed a non-`int` `chunk_bytes` (for example a float)
  used to get a bare `TypeError`; they now get `BulkFileServiceError` or
  `BulkAttachmentError`, both `ValueError` subclasses.

---

## [1.10.2] - 2026-11-22

A fix release for the move from `95_Identity_Tools` to
`98_Tooling/Identity_Tools`. After the move, Identity Tools could not find
BSR2 and reported `Encryption not found`; this release finds it again at
`97_Encryption/Official`, and the link now includes the signature module
BSR2 0.4.1-alpha added. LTS-2028 1.4.2 receives the same fix. LTS-2028 1.3.12
receives the documentation part only, because 1.3.x does not link to
`97_Encryption`.

### Fixed: the BSR2 link after the move into 98_Tooling

- **`crypto/encryption.py`: `ARCHIVE_ROOT` is four folders up, not three.**
  - **Before:** `Path(__file__).resolve().parents[3]`. With the tree at
    `95_Identity_Tools/<line>/` that was the archive folder. After the move to
    `98_Tooling/Identity_Tools/<line>/` it is `98_Tooling`, so the link looked
    for `98_Tooling/97_Encryption/Official`, found nothing, and every operation
    that needs encryption failed with `Encryption not found`.
  - **Now:** `parents[4]` (`crypto/` → line → `Identity_Tools/` →
    `98_Tooling/` → archive). `ENCRYPTION_DIR` is still
    `<archive>/97_Encryption/Official`; there is still no override and no
    absolute path. The status line still reads
    `Encryption: BSR2 Alpha 4 (0.4.1-alpha), from 97_Encryption/Official`.
  - The "not found" message now says to keep the `98_Tooling` and
    `97_Encryption` folders together in the same archive folder, instead of
    naming `95_Identity_Tools`.
- **`app.py`.** The `ENCRYPTION_WARNING` header note names `98_Tooling`
  instead of `95_Identity_Tools`.
- **`crypto/encryption.py`: the link includes `brisart_security_signature`.**
  BSR2 0.4.1-alpha added this module (Ed25519). The link is meant to cover
  every module `97_Encryption/Official` ships, and
  `test_every_library_module_in_97_encryption_is_linked` failed until it was
  added to `REQUIRED_MODULES` (now fourteen modules, available as
  `bsr2.signature`). Nothing in this line signs or verifies with it.

### Tests

- **`crypto/tests/test_encryption_link.py`.**
  - New `test_archive_root_is_the_folder_holding_98_tooling`: the application
    tree sits at `ARCHIVE_ROOT/98_Tooling/Identity_Tools/<line>` and
    `ARCHIVE_ROOT/97_Encryption` exists. This catches the next move that
    changes the folder depth.
  - The shared-parent check compares `ENCRYPTION_DIR.parent.parent` with the
    tree's third parent (the archive), not its second.
  - The missing-encryption subprocess test copies the tree to
    `<temp>/98_Tooling/Identity_Tools/<line>`, the real layout, so it tests
    a moved archive without `97_Encryption` rather than a different depth.
  - The not-found message assertion matches the new wording.
- Before the fix, with the tree at `98_Tooling/Identity_Tools/Official`:
  `python tests/run_tests.py --fast` failed with 4 failures and 163 errors,
  nearly all `Encryption not found`.
- After: `python tests/run_tests.py --fast` ran 470 tests, OK, 43 skipped
  (the GUI tests, which need a display; this environment has none).
  `crypto/tests/test_encryption_link.py` ran 15 tests, OK.
- The slow suite (production-cost key derivation) was not run to completion
  for this release.

### Documentation

- **`docs/README.md`.** The requirement reads "`98_Tooling` (which holds
  `Identity_Tools`) and `97_Encryption` sit together in the same archive
  folder."
- **`docs/BSR2_INTEGRATION.md`, "Integration boundary".** The layout diagram
  shows `98_Tooling/Identity_Tools/Official/crypto/encryption.py`; the module
  list and table include `signature` (linked, not used); a sentence says
  where the link looks and why.
- **`docs/SECURITY.md`.** The workflow names are now
  `test-98-identity-tools-*.yml`.
- **Python headers.** `crypto/encryption.py` (Settings, Edge cases, Known
  limitations, the module-by-module list) and
  `crypto/tests/test_encryption_link.py` (Edge cases, test count) describe the
  new layout.

### Outside this tree

Same pass, archive level: the `.gitignore` rules for keyrings, device keys,
passphrase files, and runtime `data/` pointed at `/95_Identity_Tools/` and
matched nothing after the move; they now point at
`/98_Tooling/Identity_Tools/`. The three CI workflows are renamed
`test-98-identity-tools-*.yml` and point at the new folders. See the archive
`CHANGELOG.md` entry of 2026-11-22.

### Compatibility

- No stored-format, keyring, or dependency change. Data written by 1.10.1
  opens unchanged.
- A line folder copied out of `98_Tooling/Identity_Tools`, or an archive with no `97_Encryption` beside `98_Tooling`, reports `Encryption not found`, as before.

---

## [1.10.1] - 2026-11-08

A documentation release; no code, stored-format, or dependency change. Four
things change. The threat model's closing list of protection limits becomes a
section that explains each limit and what you can do about it, and the rest of
the documentation points to it. The encryption migration record moves out of
`docs/BSR2_INTEGRATION.md` into its own document, `docs/ENCRYPTION_MIGRATION.md`.
KI-006 is corrected: it understated where the chunk-size fault can be reached.
The security policy's reporting and response sections, which were vague, are
rewritten with named channels, a severity scale, response targets, and a
disclosure policy. LTS-2028 1.4.1 and 1.3.11 receive the same pass.

### Documentation: what these tools do not protect against

- **`docs/BSR2_INTEGRATION.md`: "What these tools do not protect against"
  replaces "Protection limits".**
  - **Before:** the last section was a list of short phrases ("Master keys in
    process memory", "Keyrings co-located with protected data"), with no
    explanation and nothing a reader could act on.
  - **Now:** the section sits directly after "Primary caveat", so it is the
    second thing a reader sees. Each limit says in plain words what is
    exposed, and ends with *What you can do*. It is grouped by where the limit
    applies: the encryption itself, while the tools are running, files on
    disk, biometrics, packages and records, and hardware. The custody item
    also covers the integrity ledger (KI-004).
  - Facts were checked against the code, not copied from the old list:
    which fields stay readable without a passphrase (vault records, biometric
    identities and attachments, packages), where each keyring lives, the
    `unlock_attempts` field, and that the GUI keeps a store unlocked until
    Lock or the window closes. Only comparisons of secret values (keyring
    check values, factor bindings) are described as constant-time.
  - Restoring a bundle writes the rebuilt ZIP to a temporary directory
    before extracting it. The old list didn't say so; the new section does.
- **`docs/KNOWN_ISSUES.md`.**
  - The introduction says what is tracked here (defects, and limitations that
    still have a next step) and links to the new section for design limits,
    in place of the "Protection limits" link.
  - KI-005, KI-006, and KI-007 use the full template: numbered steps, an
    expected and an actual behavior that say what happens, and a next step
    with a workaround. "Tried/Ruled out" is spelled "Tried / Ruled out"
    everywhere, as in the template.
  - **KI-006 is wider than it said.** It described direct API callers only.
    `biometrics attach-paths --chunk-mb` also passes its value through
    unchecked, so `--chunk-mb 0` reaches the same fault; only
    `vault encrypt-paths` checks the range (1 to 15). The title is now
    "Biometrics bulk CLI and direct bulk APIs do not validate chunk size", and
    the environment, steps, and workaround include the CLI. The code is
    unchanged; the fix is still a separate code change.
- **`docs/FILE_AND_BUNDLE_ENCRYPTION.md`.** "Direct API chunk-size limitation"
  becomes "Chunk-size validation" and states which commands check the size and
  which don't (KI-006). It no longer mentions an envelope payload limit,
  which sealing has not had since 1.10.0.
- **`docs/README.md`.** The opening caveat links to the new section, and
  "Important boundaries" says that it is a short list and links to the full
  one.
- **`docs/SECURITY.md`.** "Assurance boundaries" links to the new section for
  each item, and marks physical-device validation as Official only. The text
  stays identical in all three lines.
- **Component READMEs.** `vault/`, `biometrics/`, `packages/`, and `crypto/`
  link their security sections to the new section. `biometrics/README.md`
  adds that each attachment's filename, size, and SHA-256 are readable without
  unlocking.
- **Python headers.** `vault/store/bulk_file_service.py` and
  `biometrics/engine/bulk_attachments.py` no longer tell callers to stay
  "below the envelope payload limit", which no longer exists.
  `biometrics/app.py` notes that `--chunk-mb` is not range-checked (KI-006).
- **`docs/BSR2_INTEGRATION.md`, "Custody chains and audit files".** The
  ledger paragraph names the Official-only integrity ledger, links to it, and
  cites KI-004, in place of "where the current application supplies an
  integrity ledger".

### Documentation: encryption migration gets its own document

- **`docs/ENCRYPTION_MIGRATION.md` (new).**
  - **Before:** the migration record was one long section of
    `docs/BSR2_INTEGRATION.md`, between the integration boundary and master
    keys, and five other documents linked into the middle of it. How to
    actually migrate was spread across the Vault, Biometrics, and Packages
    READMEs.
  - **Now:** the record has its own file, unchanged in substance, with its
    headings promoted one level. It opens with "Before you migrate" (keep a
    copy, nothing changes until you agree, the passphrase stays and the
    recovery code is replaced) and "Migrating each store", one table with the
    CLI command and GUI prompt for Vault, Biometrics, and Packages.
- **`docs/BSR2_INTEGRATION.md`.** "Encryption migration" is now a short
  pointer to the new document, so the existing anchor still resolves. The
  file goes back to one subject: how BSR2 is linked and what it protects.
  "Related documentation" lists the new document.
- **Links.** `docs/README.md`, `crypto/README.md`, `vault/README.md`,
  `biometrics/README.md`, and `packages/README.md` link to
  `docs/ENCRYPTION_MIGRATION.md` instead of
  `BSR2_INTEGRATION.md#encryption-migration`. `docs/README.md`'s
  Documentation list gives the migration document its own entry.

### Documentation: security reporting and response policy

- **`docs/SECURITY.md`, "Reporting".**
  - **Before:** reports were to use "a private reporting channel": GitHub
    Private Vulnerability Reporting where enabled, otherwise "a private contact
    channel published by the maintainer". Neither was named. GitHub releases
    have been discontinued, but the repository's private advisory route still
    applies, so it stays. Nothing said what counts as a security issue.
  - **Now:** two named private channels, handled the same way. GitHub
    Private Vulnerability Reporting is preferred. Email to
    Jason@brisartresearcharchive.com, with a fixed subject format, takes the
    full report for anyone who would rather not use GitHub. Public reports
    before disclosure are ruled out. New subsections define what is a security issue, list what is handled
    as an ordinary known issue instead (documented design limits, open KIs,
    1.3.x's KI-008 to KI-010, ended releases, an attacker already controlling
    an unlocked session), and limit testing to data the reporter owns.
  - The report fields now follow the `docs/KNOWN_ISSUES.md` template, plus
    **Impact** and **Disclosure**, and ask for `python cli.py version` and
    `python tools/envinfo.py` output from the affected line's folder. Reports
    containing real secrets are deleted once a reproduction is rebuilt.
- **`docs/SECURITY.md`, "Severity" (new).** Critical, High, Medium, and Low
  are defined against the protections the tools claim, not the limits they
  already document. The maintainer's assessment is final and explained when it
  differs from the reporter's.
- **`docs/SECURITY.md`, "Response expectations".**
  - **Before:** acknowledgement "within a few days", an assessment "within
    roughly two weeks", and no fix targets.
  - **Now:** a table: acknowledgement within 3 days, triage within 14 days,
    status updates at least every 14 days, and fix targets by severity
    (Critical 14 days, High 30, Medium 90, Low next scheduled release). They
    remain targets for a solo maintainer, not service levels, but a missed
    target is announced in advance with a new date. "Fix shipped" means on
    every affected supported line. Every report closes with a stated outcome:
    fixed, won't fix, not reproduced, duplicate, or not a security issue.
- **`docs/SECURITY.md`, "Disclosure" (new).** Coordinated disclosure: no
  publication until the fix ships on every affected line, or 90 days after
  triage, whichever comes first, unless agreed otherwise. Fixes are recorded
  as changelog **Security** entries with an identifier, severity, affected
  versions, files, and the gap closed; won't-fix issues go to
  `docs/KNOWN_ISSUES.md`. Credit is opt-in.
- The text is identical in all three lines.

### Compatibility

No code, stored-format, or dependency change. Python edits are limited to
module docstrings and the version string: `version.py` moves from 1.10.0 to
1.10.1, which `python cli.py version` and Help > About report. Data written by
1.10.0 and 1.10.1 is identical. Every Markdown link and heading anchor in the
line resolves, checked by resolving each link's file and heading after the
split.

---

## [1.10.0] - 2026-11-08

Identity Tools Official adopts BSR2 as its only encryption and
migrates existing data to it. This is Identity Tools' part of the archive-wide
cryptography migration recorded in the root `CHANGELOG.md` (2026-10-23).
LTS-2028 1.4.x adopts exactly the same changes in 1.4.0: it shares Official's
architecture, and all encryption in both comes from `97_Encryption`. Official
differs only by its non-security extras. LTS-2028 1.3.x keeps vendored BSR2 and
does not adopt them.

The release does three things. First, the four BSR2 files vendored into
`vendor/` are gone: every module that needs encryption reaches
`97_Encryption/Official` through one link, `crypto/encryption.py`, which links
all thirteen BSR2 modules. Second, new data is written in BSR2's current formats: sealed format v3 (`BSR2-S64-SIV`), BSR-STREAM-1
above 16 MiB, BSR2-MHF-1 keyring wrappers, BSR2-S64 factor bindings, and BSR2-S64
typed-text package keys. Third, data in the previous encryption keeps opening,
and every tool offers to migrate it. The GUI asks with a pop-up before
unlocking, the CLIs print a notice and provide `migrate` commands, and OK
re-encrypts the store in place. The previous encryption is kept only as a
reader and is removed entirely in a later release.

The per-project migration record the archive policy asks for is in
`docs/BSR2_INTEGRATION.md`, under "Encryption migration": previous and
replacement implementation, affected formats, migration method, in-place
behaviour, remaining compatibility, rollback limits, and tests.

### Added

- **`crypto/encryption.py`: the single link to BSR2.** It
  locates `<archive root>/97_Encryption/Official` and imports all thirteen
  library modules: `primitives`, `sponge`, `entropy`, `drbg`, `envelope`, `aead`,
  `stream`, `kdf`, `keys`, `recovery`, `archive`, `cli`, and `version`.
  `require()` hands them out as a namespace of modules (`bsr2.aead.seal`,
  `bsr2.kdf.derive_key`), so every call site names the construction it uses.
  The link is refused, and reported as `Encryption not found: <reason>`, in
  five cases:
  - the directory or a module is missing;
  - a module fails to import;
  - a `brisart_security_*` module was already loaded from somewhere else;
  - the library lacks a format Identity Tools writes or reads (legacy
    envelope v2, sealed format v3, stream format 1, BSR2-MHF-1).

  It also holds `MIGRATION_NOTICE`, the one message every CLI and GUI shows
  before migrating.

- **`biometrics/identity/encryption_migration.py` (new).** It migrates a
  biometrics data directory. The keyring goes first, through the throttled
  path. Then each identity file is rewritten on its own, and only if something
  changed. Templates and attachments are resealed under their own contexts.
  This machine's legacy device binding is re-bound when it verifies here. An
  interrupted run leaves everything readable and can be run again. Device
  bindings recorded on another machine are reported. They don't count towards
  `needs_migration()`, so the prompt doesn't return on every unlock.

- **`crypto/tests/legacy_fixtures.py` (new, test support).** A real v1
  keyring, plus writers for legacy envelopes and bindings, so migration tests
  can build pre-1.10.0 data without the pre-1.10.0 code. It is not collected
  as a test module.

- **Migration tests:** `vault/tests/test_vault_migration.py`,
  `biometrics/tests/test_encryption_migration.py`, and
  `packages/tests/test_package_migration.py` (see Compatibility).

- **`packages/tests/test_demo.py` (new).** `packages/demo.py` had no test of
  its own. The new test runs the demo cycle in memory, then runs it with
  `save_to_disk=True` and opens the saved package as Bob from his saved
  passphrase.

### Changed

- **`crypto/envelope.py`: current formats, no size cap, legacy read and
  reseal.** `seal_bytes()` writes `{"format": "BSR2-S64-SIV/3", "data":
  <base64>}` up to 16 MiB and `{"format": "BSR-STREAM-1", ...}` above it, so
  the old 16 MiB ceiling is gone. Length hiding uses BSR2's
  `block` padding, the same 256-byte buckets this module used to add by hand.
  `open_bytes()` dispatches on shape and still opens legacy v2 envelopes.
  Failures in any format surface as `EnvelopeAuthenticationError`. Two new
  functions:
  - `is_legacy()` reports whether a payload is a legacy v2 envelope.
  - `reseal()` re-encrypts a legacy payload in the current format under the
    same key and context. Every store's migration uses it.

  On the verification machine a 20 KB round trip took 1.4 s in v3, against
  11.2 s with the legacy envelope.

- **`crypto/keyring.py`: format v2, BSR2-MHF-1, and `migrate()`.**
  - **Per-wrapper KDF:** each wrapper records its own KDF: BSR2-MHF-1 with
    encoded parameters (8,192 blocks, 1 MiB, one pass by default) or the
    legacy iterated KDF.
  - **v1 keyrings:** a v1 keyring is read through a v2 view and left exactly
    as stored until a wrapper is replaced, so unlocking it keeps it readable by
    the release that wrote it. Keys the keyring does not own, such as the
    biometrics attempt state, are kept through that conversion.
  - **`needs_migration` and `migrate(passphrase)`:** `migrate()` unlocks first,
    so a wrong passphrase changes nothing. It then re-derives the passphrase
    wrapper with BSR2-MHF-1 and replaces a legacy recovery wrapper with a newly
    issued recovery code, returned once. The old code can't be re-derived
    because it is never stored.
  - **Limits and check value:** stored MHF parameters are capped at 65,536
    blocks and four passes. New and rewritten check values are BSR2-S64 MACs.
  - **Randomness:** master keys and recovery codes come from BSR2's entropy module, five bits per recovery-code character.
  - **`create()` signature:** it takes `memory_blocks` (default
    `MEMORY_BLOCKS`, read at call time) in place of `iterations`.
  - **Unlock time:** a new keyring unlocks in seconds instead of the minute or
    more the 10,000-iteration floor took.

- **`crypto/factors.py`: BSR2-S64 bindings.** `bind_factor()` writes
  `bsr2$mac64$...`. `verify_bound_factor()` also accepts the legacy
  `bsr2$keyed_mac$...` form, and `is_legacy_binding()` recognises it.

- **`crypto/rng.py`: BSR2 DRBG seeded from its entropy module.**
  Seeds come from `entropy.system_entropy`, which health-checks operating-system
  output, instead of `secrets`. The DRBG is reseeded before its own lifecycle
  limits, so long runs don't hit them.

- **`vault/store/vault_service.py`: `needs_encryption_migration(path)` and
  `VaultService.migrate_encryption(passphrase)`.** Migration runs under the
  same attempt limiting as `unlock()`. It reseals every legacy record (JSON,
  file, bundle manifest, bundle chunk) and writes the vault file once,
  atomically. A record that fails to authenticate under its stored context
  (KI-005) is left alone and reported. `vault/reports/audit_log.py` accepts the
  new `encryption_migrated` action.

- **`biometrics/identity/keyring_access.py`: `migrate_with_passphrase()`.** It
  wraps `Keyring.migrate()` in the same attempt gate as unlocking, and writes
  the migrated keyring with its attempt state.

- **`packages/ciphers.py`: content keys and typed-text keys from BSR2.** `new_content_key()` uses its entropy module.
  `text_master_key()` is now the single typed-text derivation (a BSR2-S64 hash)
  for the CLI, GUI, and demo. Before, three separate copies of an unsalted
  SHA-256 lived in `packages/main.py`, `packages/demo.py`, and
  `gui/tabs/tab_packages.py`. `legacy_text_master_key()` keeps SHA-256 only
  for opening and migrating packages keyed before 1.10.0.

- **`packages/package.py`: per-recipient migration.**
  `recipient_key_from_text()` picks the current text key, or the legacy one
  for a recipient not yet migrated. `needs_encryption_migration()` and
  `migrate_recipient()` reseal the payload and re-seal that recipient's key
  slot and verifier under the current key. They also append a
  `payload_rewrapped` custody entry with `"reason": "encryption_migration"`.
  The content key does not change, so recipients not yet migrated keep opening
  the package. `packages/audit.py` accepts `encryption_migrated`.

- **CLIs: migration commands and notices.**
  - **New commands:** `vault migrate`, `biometrics migrate`, and
    `package migrate --identity-id ID`. Each shows `MIGRATION_NOTICE`, asks
    `Migrate now? [y/N]` (`--yes` skips the question), and reports what was
    migrated, what was left, and any new recovery code.
  - **Unlock notice:** an unlock or open that touches legacy data prints a
    one-line notice pointing to the matching command.
  - **`cli.py`:**
    - `version` prints the encryption link.
    - A new `encryption` tool runs BSR2's own toolkit unchanged:
      keys, file encryption, sealed messages, hashing, archives with recovery
      records, `kdf-bench`, and `selftest`.
  - **Exit status 3:** `vault/app.py`, `biometrics/app.py`, `packages/main.py`,
    and `cli.py encryption` exit 3 with `Encryption not found: ...` when the
    link is unavailable.

- **GUI: the migration pop-up.**
  - **Vault and Biometrics tabs:** unlocking a store that holds legacy data
    first shows `MIGRATION_NOTICE`, plus a note that a new recovery code may be
    issued.
    - OK migrates in place of the unlock, then shows what was re-encrypted,
      what was left, and any new recovery code.
    - Cancel unlocks with the previous encryption and asks again next time.
  - **Packages tab:** opening a package asks the same question for that
    recipient.
  - **Shared text:** `gui/widgets/dialogs.py` holds `KEYRING_MIGRATION_NOTE`
    and `migration_summary()`, used by both tabs.
  - **Encryption link:** `app.py` shows the link in a status line and in
    Help > About, as `..., from 97_Encryption/Official`. When encryption is
    not linked, a warning pop-up at start-up gives the reason and says to
    proceed with caution. The pop-up is Official-only; LTS-2028 keeps the
    status line and error dialogs.

- **`crypto/errors.py`: `EncryptionNotFoundError(RuntimeError)`.** It sits
  outside the `Bsr2IntegrationError` family. That way a missing link is never
  reported as a wrong passphrase or a non-matching factor.

- **`tests/run_tests.py`: the root is found without `vendor/`, and the slow
  list matches the new costs.** Keyring round trips now run in the fast suite.
  Slow are `LegacyKeyringTests` and `LegacyKeyringVaultMigrationTests`, which
  unlock a real v1 keyring through the legacy KDF.

- **Documentation.**
  - `docs/BSR2_INTEGRATION.md`:
    - New "Encryption migration" section.
    - A table of each BSR2 module's job.
    - The hashing that stays outside the link, none of it encryption: the
      legacy text key, the SHA-256 integrity fingerprints in
      `common/hashing.py`, and the ONVIF-mandated SHA-1 digest.
  - `crypto/README.md`: a table of formats written and still read.
  - `docs/SECURITY.md`: the revised release-line policy, identical in both
    lines. LTS-2028 is the baseline for security changes, the lines share one
    architecture, and all encryption comes from `97_Encryption`. It also
    lists the features that stay Official-only, since LTS-2028 takes no new
    features until it reaches end of life.
  - Migration sections in `vault/README.md`, `biometrics/README.md`,
    `packages/README.md`, and `docs/README.md`.
  - `docs/FILE_AND_BUNDLE_ENCRYPTION.md`, `docs/KNOWN_ISSUES.md` KI-003, and
    the headers of the bulk-file modules and GUI tabs: they no longer give a
    16 MiB envelope cap as the reason for chunking. Chunking is unchanged and
    remains the stored bundle format.

### Removed

- **`vendor/`** (four byte copies of BSR2 0.3.0-alpha and `README.md`),
  **`crypto/vendor.py`** (its `sys.path` shim), and
  **`tests/test_bsr2_vendor_integrity.py`** (digest pins for those copies).
- **`crypto/factors.py`: `hash_factor()`, `verify_factor()`,
  `is_factor_hash()`, `needs_rehash()`, `is_legacy_digest()`,
  `is_bound_factor()`.** Nothing outside `crypto/` called them, and Identity
  Tools stores no password-derived factor hashes.
- **`crypto/envelope.py`: `MAX_PAYLOAD_BYTES` and `PADDING_BLOCK_BYTES`.**
  There is no cap to report, and padding is BSR2's now.
- **`gui/tests/test_tab_packages.py`: the four `_derive_master_key` tests.**
  The method is gone. The derivation is tested where it now lives, in
  `packages/tests/test_package_migration.py`.

### Fixed

- **The Official CI workflow targets the real tree.** Renamed from
  `test-95-identity-tools-main.yml` to
  `.github/workflows/test-95-identity-tools-official.yml`. It named
  `95_Identity_Tools/main`, which does not exist. It now names `Official`,
  changes under `97_Encryption/Official/**` also trigger it, and its
  self-trigger path, display name, and report names say `official` instead of
  `main`.
- **CI for both LTS-2028 lines.** `test-95-identity-tools-lts2028.yml` named
  `95_Identity_Tools/LTS-2028`, which no longer exists. It is replaced by
  `test-95-identity-tools-lts2028-1.3.yml` and
  `test-95-identity-tools-lts2028-1.4.yml`, one per LTS-2028 line.
- **`docs/SECURITY.md` describes the three supported lines**, their end of
  life, how security fixes reach each one, 1.3.x's known vulnerabilities, and
  the three-month minimum for migration in 1.4.x, in place of the two-line
  policy. All three lines carry the identical text.
- **`docs/README.md` names the application roots `Official/`,
  `LTS-2028 1.4.x/`, and `LTS-2028 1.3.x/`** instead of `main/` and
  `LTS-2028/`. It and `docs/BSR2_INTEGRATION.md` now say migrated data can't
  be read by any LTS-2028 1.3.x release, not only by 1.3.10.
- **How migration decrypts and re-encrypts, step by step.** The "Encryption
  migration" record in `docs/BSR2_INTEGRATION.md` explains how old data is
  recognized, how it is read without being changed, the three steps of
  `crypto.envelope.reseal()`, the four steps of `Keyring.migrate()`, how
  device bindings and package verifiers are replaced, and when each store
  writes its files. The vault, biometrics, and packages READMEs link to it.
- **Migration pop-up text.** `crypto.encryption.MIGRATION_NOTICE` names the
  previous encryption as BSR2 Alpha 3, and says migrated data can't be opened
  by any LTS-2028 1.3.x release, or by Official 1.9.2 and earlier. The same
  wording replaces "1.3.10, or earlier" in the module headers and READMEs that
  said it.
- **Documentation audit.** Every file's documentation was checked against the
  code: each Python header's `File:` path, its six sections in order, its
  "Depends on" and "Imported by" lists against the real imports, 252 documented
  constants, and 1,193 documented error messages. All of them now match.
  Corrected along the way: the "Imported by" lists of the `crypto/` modules and
  `biometrics/identity/` modules that the migration code imports; `cli.py`'s
  "Depends on" list (`crypto.errors`); the test count in
  `vault/tests/test_vault_migration.py`; "Residual Risks" references, which now
  name "Protection limits"; the remaining `main` references in
  `docs/KNOWN_ISSUES.md`, `docs/INTEGRITY_LEDGER.md`, `version.py`, and
  `biometrics/app.py`; the package typed-text key, which
  `docs/BSR2_INTEGRATION.md` and `gui/README.md` described as SHA-256; and
  headers that told project history instead of current behavior (`liveness.py`,
  `enrollment.py`, `verification.py`, `hashing.py`, `timestamps.py`, and the
  collapsed bullet lists in `common/integrity_ledger.py`). Overlong Markdown
  lines are re-wrapped without changing their wording.
- **Readability pass.**
  - `docs/README.md` gains a "Quick start": a first vault in five
    commands, run end to end before writing it down, and what each step asks
    for.
  - `docs/README.md` opens with a note naming the line it documents, its
    Layout lists what each folder is for, and its Documentation section is now
    links grouped as Start here, Each tool, Shared code, and History.
  - `docs/KNOWN_ISSUES.md` opens with an "Open issues at a glance" table
    linking each entry, and says how to report a new problem. Its template's
    **Environment** field points to `python tools/envinfo.py`.
  - `docs/BSR2_INTEGRATION.md` opens with a list of contents. Its
    "Encryption migration" record uses subheadings for each policy item and each
    step.
  - `docs/SECURITY.md` says which commands print the version and environment
    for a report, and states response targets directly. The text is identical in
    all three lines.
  - Plain-text references to other documents are now links, and every link and
    heading anchor in the documentation resolves. All 160-plus commands shown in
    the documentation were checked against each tool's `--help`: every
    subcommand and option exists.
  - `docs/KNOWN_ISSUES.md`: KI-005 to KI-007 give their reported date,
    2026-11-08, matching the LTS-2028 lines.
  - Headers no longer describe a single-envelope size limit that sealing no
    longer has (`gui/tabs/tab_biometrics.py`, `vault/README.md`,
    `vault/store/bulk_file_service.py`).
  - Leftovers from earlier edits are gone: "BSR2 comes from BSR2", "(new)" in
    two GUI docstrings, and stray spaces inside file paths in
    `crypto/attempt_store.py`.

### Release lines

Brisart Identity Tools now holds LTS-2028 as two separate lines. Together
with Official, it maintains three lines, and all of them receive security
updates until their designated end of life (31 December 2028 for both
LTS-2028 lines). The policy is in `docs/SECURITY.md`, identical in all three
lines.

- **LTS-2028 1.3.x:** the original LTS-2028 line, kept on vendored BSR2
  0.3.0-alpha and its original contract. Its encryption has known
  vulnerabilities that it will not fix, because fixing them means changing
  the encryption:
  - the keyring passphrase KDF is not memory-hard (KI-008, Medium);
  - the v2 envelope is not nonce-misuse resistant (KI-009, Low);
  - the vendored randomness lacks BSR2 Alpha 4's fork, copy, and
    constant-sample protections (KI-010, Low).

  They are recorded in 1.3.x's own `docs/KNOWN_ISSUES.md`. This release is
  not affected: Official uses BSR2's current formats and
  randomness for everything it writes. It uses the previous encryption only to
  read existing data, and offers to migrate that data.
- **LTS-2028 1.4.x:** the original LTS-2028 line, with the new encryption as
  its only change, starting with 1.4.0. It ships the same encryption and
  migration as this release, and keeps the migration until at least
  8 February 2027.

### Compatibility

- **BSR2 is required.** The `95_Identity_Tools` and
  `97_Encryption` folders must sit together in the same folder, with BSR2 Alpha 4 (0.4.0-alpha) or later in `97_Encryption/Official`. Where that
  folder is doesn't matter. Kept apart, the tools start, report
  `Encryption not found` with that instruction, and the GUI warns with a
  pop-up at start-up. Nothing falls back to other cryptography, and no message
  shows the absolute location of the archive.
- **Backward compatible for reading.** Everything Official 1.9.2, LTS-2028
  1.3.10, and earlier write
  still opens, unlocks, and verifies: legacy envelopes, v1 keyrings, legacy
  bindings, and SHA-256 text-keyed packages. It stays that way until a later
  release removes the previous encryption. Nothing is rewritten on read:
  unlocking, reading, or answering Cancel to the pop-up leaves a store readable
  by the release that wrote it. A v1 keyring is kept exactly as stored until a
  wrapper is replaced, and only attempt-limiting state is written. Data changes
  format only when it is migrated or written again.
- **Migration is in place and one-way.** Each store is rewritten through
  atomic replacement, with no copy of the previous files kept. Migrated or
  newly written data cannot be read by Official 1.9.2, LTS-2028 1.3.10, or
  earlier. LTS-2028 1.4.0 uses the same formats and reads it.
- **Recovery codes.** A recovery code that used the previous KDF is replaced
  during migration by a new one, shown once. The old code doesn't open the
  migrated keyring, but still opens any earlier copy of it. Passphrases are
  unchanged.
- **What can stay legacy after migrating:**
  - a vault record that fails to authenticate under its stored context
    (KI-005);
  - a device binding recorded on another machine;
  - package recipients who have not migrated yet.

  Each is reported. Running the migration again finishes whatever can be
  finished.
- **API changes, all inside `crypto/` and `packages/`:**
  - `encryption.require()` returns modules.
  - `Keyring.create(iterations=...)` is now `Keyring.create(memory_blocks=...)`.
  - `KEYRING_FORMAT` is v2.
  - The removals listed above.

  The three tests that asserted the legacy envelope's field names now assert
  the v3 shape.
- **Test results.** The full suite passes against linked BSR2 Alpha 4
  (0.4.0-alpha). The 43 skips are GUI tests that need Tk, which the verification
  environment lacks.
  - `--fast`: 469 tests passed, 43 skipped.
  - `--slow`: 47 tests passed across all nine slow classes, including both
    real-v1-keyring vault tests and `LegacyKeyringTests`.
- **What the tests cover:**
  - `crypto/tests/test_encryption_link.py`: payloads and a binding sealed by
    1.9.2 itself open, reseal to v3 with identical content, and re-bind.
  - `crypto/tests/test_keyring.py`: loading a v1 keyring leaves it as
    stored. A real v1 keyring unlocks without being rewritten, then migrates;
    its new recovery code unlocks and the old one no longer does.
  - Vault, biometrics, and package tests, each covering:
    - legacy data reads before migration;
    - migration is complete, with content unchanged;
    - a wrong passphrase or text changes nothing;
    - partial migration is reported;
    - a second run migrates nothing.
  - `vault/tests/test_vault_migration.py` (slow): a vault on the real v1
    keyring is unlocked and read without changing anything an older release
    reads, then migrates end to end.
- **Checked by hand on the verification machine, against data written by
  LTS-2028's own code (vendored BSR2 Alpha 3, 0.3.0-alpha):** a vault with two JSON
  records and a file record, a biometrics keyring and identity with a
  fingerprint template, an attachment, and a device binding, and a package
  with two recipients.
  - **Before migrating:** the 1.10.0 CLIs read all of it, and each printed
    the migration notice. `vault get` returned the records, and
    `vault decrypt-file` and `biometrics extract-attachment` returned
    byte-identical files. `biometrics verify` matched, and `package open`
    worked for both recipients.
  - **Reading without migrating:** the vault and biometrics files were
    unchanged apart from attempt state, and LTS-2028 still opened them
    afterwards.
  - **Migrating:** `vault migrate`, `biometrics migrate`, and
    `package migrate` (one recipient at a time) re-encrypted everything.
    Keyrings became v2 with BSR2-MHF-1 wrappers, every payload became
    `BSR2-S64-SIV/3`, and bindings became `mac64`. Contents stayed
    byte-identical. The new recovery codes unlocked and the old ones were
    rejected. A recipient not yet migrated still opened the package. Running
    the migration again migrated nothing. LTS-2028 1.3.10 could not open the
    migrated vault, biometrics data, or package, as stated above.
  - **The pop-up:** Tk is not available in the verification environment, so
    the Vault, Biometrics, and Packages tabs were driven with Tk stubbed out.
    Everything else was real code on the LTS-written data. Cancel unlocked or
    opened with the previous encryption, left the data as written, and the
    question came back next time. OK migrated, showed the summary with the
    new recovery code, and the question did not come back.

---

## [1.9.2] - 2026-10-12

A documentation-overhaul and correctness release bringing the current codebase,
module headers, READMEs, architecture documentation, and regression coverage back
into alignment with the behavior actually implemented by BrisartIdentityTools.

The documentation review also exposed several correctness issues in the CLI, GUI,
package persistence, biometric video commands, and test classification. Those
issues are corrected in this release. Main-only functionality, including
`hardware/`, the Integrity Ledger, and the saved-files package demo, remains in
place and is unaffected except where shared infrastructure is explicitly listed
below.

No stored Vault, identity, keyring, biometric-template, attachment, package,
custody-chain, hardware, or Integrity Ledger format changed. There is no data
migration.

### Security

- **`gui/tabs/tab_biometrics.py`: GUI-created Biometrics keyrings now use the
  same protected write path as the command-line interface.** The Biometrics tab
  previously created `keyring.json` using a normal `open()` / `json.dump()`
  write, while the CLI already used the shared atomic-write infrastructure and
  requested owner-only (`0600`) permissions on POSIX. New GUI-created keyrings
  are now written through `common.atomic_io.atomic_write_json()` with
  `SENSITIVE_FILE_MODE`, and loading an existing keyring calls
  `warn_if_permissive()`. This removes the protection mismatch between the GUI
  and CLI paths. POSIX permission enforcement remains platform-specific and is
  not claimed on Windows.

### Fixed

- **`cli.py`: tool exit statuses are now propagated correctly.** The
  `biometrics`, `vault`, and `package` dispatcher handlers previously discarded
  the status returned by the underlying tool and returned `0` themselves. This
  meant commands such as a biometric verification could report `NO MATCH` or an
  error while the top-level `python cli.py ...` process still exited
  successfully. Each handler now returns the underlying tool's exit status:
  `0` for success, `1` for a negative result, and `2` for a reported error.
  Scripts that call `python cli.py` and check its exit status will now see `1`
  or `2` where they previously always saw `0`.

- **`cli.py`: the `gui` command now imports the actual GUI entry point.** The
  dispatcher attempted to import `gui.app`, even though the GUI shell was moved
  to the repository-root `app.py` during the 1.2.0 architecture split. Running
  `python cli.py gui` therefore raised `ImportError`. The dispatcher now imports
  the root-level `app.py` and calls the same `main()` entry point used by
  `python app.py`. No GUI files were moved as part of this fix.

- **`packages/main.py` and `gui/tabs/tab_packages.py`: package saves are now
  atomic.** Package writes previously used direct file writes, allowing an
  interrupted write to leave the destination file partially written or
  truncated. Both the CLI and GUI package-save paths now use
  `common.atomic_io.atomic_write_json()`, so the completed replacement is
  performed through the project's shared atomic-write mechanism. Package file
  permissions are otherwise unchanged. The helper does not provide file
  locking, so concurrent writers targeting the same package can still overwrite
  one another's updates. Main's saved-files demonstration workflow remains
  otherwise unchanged.

- **`biometrics/app.py`: `record-video` and `probe-video` now report ordinary
  input failures without uncaught tracebacks.** `record-video` now creates a
  missing parent directory before writing its BRVID output. A request with
  `--frames 0` is rejected with an `error:` message and exit status `2`.
  `probe-video` likewise reports a missing file or invalid/non-BRVID input as an
  `error:` and exits `2` instead of allowing the underlying exception to escape
  to the command line.

- **`tests/run_tests.py` and the bulk-attachment regression tests: `--fast`
  no longer includes work that belongs to the slow test set.** The
  bulk-attachment tests now use 256-byte chunks rather than 32 KiB chunks,
  retaining their chunking coverage without doing unnecessarily large amounts
  of encrypted test work. `vault.tests.test_sealed_vault.VaultFilePermissionTests`
  is now registered in `SLOW_TEST_CLASSES` because it exercises the real
  password KDF. This changes test classification and test fixture size only;
  production encryption behavior is unchanged.

- **`biometrics/config/settings.py` and `biometrics/README.md`: biometric
  settings documentation now distinguishes compatibility values from active
  runtime configuration.** The previous header implied that
  `TEMPLATE_WIDTH`, `TEMPLATE_HEIGHT`, `GRID_SIZE`, and `DEFAULT_THRESHOLD`
  directly controlled the current extraction and matching paths even though
  those paths do not read these values. The documentation now identifies them
  accurately and points to the code where extraction geometry and matching
  thresholds are actually defined. The existing names and values are
  unchanged.

- **`version.py`: the module header now describes the version constant it
  actually contains.** The standardized header previously stated that the
  module defined no constants even though it defines `__version__`. The header
  now reflects the module's real responsibility, and the Current-line version
  is `1.9.2`.

### Added

- **`tests/test_cli_dispatcher.py`:** added regression coverage confirming that
  the top-level dispatcher preserves the exit statuses returned by Biometrics,
  Vault, and Packages. Coverage also verifies that the `gui` command reaches
  the root GUI shell's `main()` function without needing to open the actual
  application window; that GUI-dispatch test is skipped when Tkinter is
  unavailable.

- **`gui/tests/test_tab_biometrics.py`:** added coverage for the GUI Biometrics
  keyring-creation path, including verification that the serialized keyring
  state is written and, on POSIX, that a newly created keyring receives mode
  `0600`. The permission-specific test is skipped on Windows.

- **`biometrics/tests/test_video_support.py`:** expanded regression coverage for
  the `record-video` and `probe-video` command error paths, including zero-frame
  recording requests and missing or invalid probe inputs.

### Changed

- **Repository-wide documentation was rewritten against the current
  implementation.** `docs/README.md` and the READMEs under `vault/`,
  `biometrics/`, `packages/`, `gui/`, `common/`, and `crypto/` now describe
  the behavior and limitations of the code they accompany rather than carrying
  forward stale descriptions from earlier layouts.

- **`docs/BSR2_INTEGRATION.md`:** rewritten around the actual integration
  boundary and threat model so the document distinguishes the guarantees
  supplied by the surrounding application from the guarantees and limitations
  of the vendored BSR2 implementation.

- **`docs/SECURITY.md`:** revised so project maintenance/support policy and
  security assurance are described separately rather than implying that long
  support lifetime itself provides additional security assurance.

- **`docs/KNOWN_ISSUES.md`:** KI-003 now documents the memory and temporary-
  storage considerations of bulk encryption alongside its throughput
  limitation.

- **Biometric documentation was corrected to match the implemented feature
  shapes and checks.** Fingerprint extraction is documented as operating on
  128x128 input with an 8x8 grid and producing a 192-value feature vector.
  Video extraction is documented as producing a 72-value vector composed of
  36 spatial and 36 motion values. `record-video` is described as generating
  synthetic BRVID data, and the video liveness mechanism is described as a
  motion-presence check rather than general anti-spoofing.

- **Bulk-encryption documentation now distinguishes envelope-size handling from
  resource usage.** Chunking allows content larger than the per-envelope limit
  to be processed, but is no longer described as eliminating memory,
  temporary-storage, or throughput constraints.

- **Package key and history documentation was tightened.** Package
  text-to-key prompts are documented as using a single unsalted SHA-256
  derivation for demonstration use. Custody chains and audit files are
  documented as unkeyed history/tamper-evidence mechanisms rather than
  authenticated or immutable records.

- **`docs/FULL_FILE_ENCRYPTION.md` was renamed to
  `docs/FILE_AND_BUNDLE_ENCRYPTION.md`.** The new filename reflects that the
  document covers both individual-file encryption and the bundled
  file/folder/drive workflows. References to the old documentation filename
  were updated.

- **Python module headers were standardized.** Project-owned Python modules now
  use the six-section documentation structure: Purpose,
  Communication / relationships, Settings / parameters, Edge cases,
  Known limitations, and Examples. The pass also corrected headers whose
  descriptions had drifted from the implementations beneath them.

### Verification

- Regression coverage was expanded for CLI exit-status propagation, GUI
  dispatch, Biometrics GUI keyring creation, and video-command error handling.
  Package-save call sites and fast/slow test registration were inspected
  directly.

- `python tests/run_tests.py --fast` was run on Linux with Python 3.12 in a
  headless environment: 441 tests ran and 47 GUI tests were skipped because no
  display was available; all other tests passed.

Not verified in that environment: the real-KDF slow suite
(`python tests/run_tests.py --slow`) and opening the Tkinter GUI on a physical
display.

### Compatibility and residual risk

- No stored Vault, identity, keyring, biometric-template, attachment, package,
  custody-chain, hardware, or Integrity Ledger format changed. No migration is
  required.

- No BSR2 cryptographic primitive, envelope behavior, authentication policy,
  attempt-limiting behavior, or KDF parameter changed.

- The GUI keyring correction aligns that creation path with the existing POSIX
  sensitive-file behavior; it does not introduce a portable Windows ACL
  mechanism.

- Atomic package writes protect against an interrupted replacement leaving the
  destination partially written, but they do not provide concurrent-writer
  locking.

- The video liveness mechanism remains a motion-presence check rather than
  general anti-spoofing, and the documentation now states that limitation
  explicitly.

- No new external dependencies were introduced. Main remains standard-library
  only outside the deliberately optional, caller-supplied bindings and
  transports used by its hardware subsystem.

---

## [1.9.1] - 2026-09-12

A test-correctness follow-up to 1.9.0.

The unlock-throttling implementation forward-ported from
LTS-2028-SEC-1 and LTS-2028-SEC-2 remained correct. However, the
shared-counter Vault regression test inherited an incomplete correction
from LTS-2028-COR-1.

Version 1.9.0's regression test attempted to expire the ordinary
backoff window by resetting `locked_until` to `0.0`. This was
incorrect. `locked_until` represents the full lockout imposed after the
maximum failed-attempt threshold is reached; ordinary exponential
backoff is calculated using `failed_attempts` and `last_failure_at`.

### Fixed

**Forward-port of `LTS-2028-COR-2` (Low)**

`vault/tests/test_unlock_throttle.py` now preserves
`failed_attempts == 1` while setting `last_failure_at` to `0.0`,
making the recorded failure old enough that the ordinary backoff
interval has elapsed while keeping the shared counter intact.

The corrected test verifies that:

1. A failed passphrase increments the shared persisted counter.
2. The recovery-code path observes the same persisted state.
3. Expiring the ordinary backoff interval does not reset the counter.
4. A valid recovery-code unlock succeeds after the interval has elapsed.
5. Successful recovery-code authentication clears the shared state.

### Verification

The corrected test was validated through the real-KDF slow suite:

```text
PASS  ran 46 test(s)

Ran 46 tests in 6258.102s

OK
```
---

## [1.9.0] - 2026-09-12

A security-hardening release forward-porting the completed LTS-2028 unlock-throttling patch set into the Current line. This release closes missing application-layer attempt controls in the Vault and Biometrics keyring authentication paths while preserving Main's existing hardware architecture, Integrity Ledger, stored data formats, and dependency model.

The security work originated on the frozen LTS-2028 line, where the shared application architecture was corrected and verified first, then was adapted to Main without importing LTS release numbering or branch-specific history. Main remains the Current development line; the permanent LTS identifiers below are retained solely for cross-branch traceability.

### Security

- **Vault unlock throttling, forward-ported from `LTS-2028-SEC-1` (High).** `VaultService.unlock()` and `VaultService.unlock_with_recovery_code()` now consult the existing `crypto.throttle.AttemptLimiter` through the new `crypto/attempt_store.py` persistence adapter. Passphrase and recovery-code failures share one `"unlock_attempts"` counter inside `vault.json`, so switching credential types does not reset the attempt budget. A caller in an active backoff or lockout period is refused before a `Keyring` is constructed or the slow KDF is run. Failed authentication updates the persisted state; successful authentication clears it.

- **Biometrics keyring unlock throttling, forward-ported from `LTS-2028-SEC-2` (High).** The Biometrics CLI and GUI now route passphrase authentication through the new `biometrics/identity/keyring_access.py` entry point instead of calling `Keyring.unlock_with_passphrase()` independently. Both interfaces therefore enforce the same policy and persist the same `"unlock_attempts"` state inside `keyring.json`; neither interface can be used to bypass backoff or lockout established through the other.

- **Shared policy.** Both components inherit the unchanged `AttemptLimiter` defaults: five failed attempts, exponential backoff from one second to a maximum of 300 seconds, and a 900-second (15-minute) lockout after the fifth failure. This release wires the already-shipped limiter into the applicable unlock paths; it does not modify the limiter or any cryptographic primitive.

### Fixed

- **Shared-counter regression-test correction, forward-ported from `LTS-2028-COR-1` (Low).** The Vault recovery-code test now expires only the temporary `locked_until` gate while preserving `failed_attempts`, then verifies that a successful recovery-code unlock clears the same counter previously incremented by a failed passphrase attempt. The production throttling behavior was correct; the original test incorrectly attempted the recovery-code unlock while the legitimate initial backoff was still active. The corrected test is deterministic and does not use `sleep()`.

### Added

- `crypto/attempt_store.py`: a small, component-neutral persistence adapter for reading, checking, updating, and clearing `AttemptLimiter` state in caller-owned JSON containers.
- `biometrics/identity/keyring_access.py`: the single throttled Biometrics keyring-unlock entry point shared by the CLI and GUI.
- `crypto/tests/test_attempt_store.py`: focused coverage for fresh state, stable field naming, failure recording, lockout, successful clearing, shared-counter semantics, default-limiter behavior, and status inspection.
- `vault/tests/test_unlock_throttle.py`: real-KDF integration coverage for Vault passphrase and recovery-code throttling.
- `biometrics/tests/test_keyring_access.py`: real-KDF integration coverage for the shared Biometrics keyring-access path and retry messaging.

### Changed

- `vault/store/vault_service.py`: both Vault unlock methods now check persisted attempt state before keyring construction, record failures, and clear state on success. Main-only Integrity Ledger behavior and all non-unlock Vault operations remain unchanged.
- `biometrics/app.py`: CLI keyring unlocking now uses `biometrics.identity.keyring_access`.
- `gui/tabs/tab_biometrics.py`: GUI keyring unlocking now uses the same shared access function as the CLI.
- `tests/run_tests.py`: `VaultUnlockThrottleTests` and `KeyringAccessThrottleTests` are registered as slow real-KDF suites; existing Main test registrations are preserved.
- `docs/BSR2_INTEGRATION.md`, `crypto/README.md`, `vault/README.md`, and `biometrics/README.md`: documentation now describes the wired application-layer throttling behavior and its residual limits instead of presenting `AttemptLimiter` only as an available building block.

### Verification

- Confirmed that every Python file in the complete 1.9.0 working tree parses and compiles successfully.
- Confirmed all eight `crypto.tests.test_attempt_store` tests pass.
- Confirmed by syntax-tree inspection that the Biometrics CLI and GUI call only `keyring_access.unlock_with_passphrase()` and retain no direct keyring passphrase-unlock bypass.
- Confirmed both Vault unlock paths contain limiter checks, failure recording, and successful-state clearing.
- Confirmed the corrected Vault shared-counter test preserves `failed_attempts` while expiring only `locked_until`.
- Confirmed both new real-KDF test classes are registered in the slow test set.

### Compatibility and residual risk

- No existing Vault, identity, keyring, biometric-template, attachment, package, custody-chain, hardware, or Integrity Ledger format is broken. The only persisted addition is the optional plain `"unlock_attempts"` field inside the applicable Vault or keyring container. Existing files load unchanged and begin with fresh attempt state.
- No migration is required.
- No BSR2 primitive or cryptographic envelope behavior changed. This is application-layer attempt throttling only.
- The limiter state is file-based and unauthenticated. A local actor with write access to `vault.json` or `keyring.json` can edit or remove the plain `"unlock_attempts"` field. The control constrains ordinary live-interface guessing but is not a tamper-proof defense against a fully capable local actor.
- No new external dependencies were introduced. Main remains pure Python and standard-library only outside its deliberately optional, caller-supplied hardware bindings and transports.

---

### [1.8.0] - 2026-09-12

Extends `hardware/` (introduced in 1.7.0) with fingerprint-scanner
support and brings `hardware/cameras/onvif_camera.py` onto the same
architectural rule the rest of the subsystem already follows. Every
existing subsystem (Vault, Biometrics, Packages, Crypto) remains
untouched: nothing in `hardware/` is imported by, or wired into, any of
them. No stored vault, identity, keyring, biometric-template, attachment,
package, or custody-chain format changed. There is no data migration.

As with 1.7.0, this remains **main-only and excluded from LTS-2028 by
policy**.

**Supersedes part of 1.7.0's description**, not its shipped code: 1.7.0
described `onvif_camera.py` as connecting "all the way to the camera
itself rather than deferring to a caller-supplied binding," reasoning
that ONVIF has no OS-proprietary layer forcing a split the way PC/SC
does. That reasoning was correct, but this release changes the decision
it led to: `onvif_camera.py` is now split behind a transport contract
**for consistency with the rest of `hardware/`**, not because a
proprietary wall requires it. See `hardware/README.md`'s "Why ONVIF is
split the same way despite having no proprietary wall" for the full
reasoning. This is a breaking change to `ONVIFCamera.__init__`'s
signature — see **Changed** below.

#### Added
- **`hardware/base/onvif_transport.py`**: `ONVIFTransport`, an abstract
  two-method contract (`post`, `get`) for the one operation this project
  deliberately does not implement for cameras — opening a network
  connection and exchanging bytes with the camera itself. Mirrors the
  same boundary `pcsc_binding.py` already draws for smart-card readers.
  This project ships the contract only.
- **`hardware/base/biometric_binding.py`**: `BiometricBinding`, an
  abstract six-method contract (`open_session`, `close_session`,
  `list_devices`, `open_device`, `close_device`, `capture`) for the one
  operation this project deliberately does not implement for
  fingerprint scanners — the raw call into an OS-owned biometric
  framework (the Windows Biometric Framework/WinBio, `libfprint`/
  `fprintd` on Linux) or a vendor SDK where no OS-level framework
  exists. Unlike ONVIF, there is no open wire protocol here to fall
  back on; every real capture path goes through one of these. This
  project ships the contract only.
- **`hardware/biometric/fingerprint_scanner.py`**: a `BiometricBase`
  driver for any fingerprint scanner reachable through an
  organization-supplied `BiometricBinding`. Contains 100% of the logic
  this project can implement in pure Python — device-name matching,
  retry policy, and strict shape validation of a capture result
  (`{"width": int, "height": int, "pixels": bytes}`, flat 8-bit
  grayscale, `len(pixels) == width * height`, matching the same buffer
  convention `biometrics/codecs/image_tools.py` already uses) — with
  zero third-party packages and zero OS/SDK calls of its own. The
  constructor requires a caller-supplied `BiometricBinding` instance and
  raises `TypeError` immediately if one is not provided. A malformed
  capture result from a binding is rejected with a specific
  `DeviceConnectionError` at this boundary rather than passed downstream
  silently corrupt; "no finger presented" raises the new
  `FingerNotPresentError` rather than returning `None` or a blank
  buffer.

#### Changed
- **`hardware/cameras/onvif_camera.py`: `ONVIFCamera.__init__` now
  requires a `transport` argument (breaking change).** Previously:
  `ONVIFCamera(host, username, password, port=...)`, using
  `urllib.request` directly. Now:
  `ONVIFCamera(transport, host, username, password, port=...)`,
  raising `TypeError` immediately if `transport` is not an
  `ONVIFTransport` instance. All SOAP construction, WS-Security digest
  generation, and XML parsing are unchanged; only the two operations
  that touch the network (`post` for SOAP calls, `get` for the
  snapshot fetch) now go through `self._transport` instead of
  `urllib.request.urlopen()` directly. This file's import list no
  longer includes `urllib.request`. Existing code constructing
  `ONVIFCamera` must be updated to supply an `ONVIFTransport`
  implementation; see `hardware/README.md`, "Writing your own binding,
  transport, or driver."
- **`hardware/hardware_manager.py`: `HardwareManager.create_device()`
  now accepts and forwards arguments.** Previously:
  `create_device(self, device_name: str)`. Now:
  `create_device(self, device_name: str, *args, **kwargs)`, forwarding
  directly to the registered class's constructor. This was necessary
  because `PCSCReader`, `ONVIFCamera`, and `FingerprintScanner` all now
  require a binding/transport argument at construction — without this
  change, `HardwareManager` could only construct the zero-argument
  placeholder drivers. `HardwareManager` still never imports,
  constructs, or knows about any concrete binding/transport
  implementation.
- **`hardware/README.md`: rewritten to describe all three device
  categories under one consistent rule** ("Brisart owns protocol and
  logic; the organization deploying this software owns the literal
  connection to the outside world") instead of describing PC/SC and
  ONVIF under two different postures. Includes a new section
  explaining why ONVIF is held to the same rule despite having no
  OS-proprietary wall forcing it, updated dependency-status entries for
  `fingerprint_scanner.py`, and a `HardwareManager` usage example
  showing how a binding/transport is passed through
  `create_device(name, *args, **kwargs)`.

#### Notes
- **Dependency accounting, precisely stated, across all three real
  drivers:** `onvif_camera.py`, `pcsc_reader.py`, and
  `fingerprint_scanner.py` each import only the Python standard library
  or other `hardware/*` modules. No PyPI package, no vendored
  third-party source, and no license notice obligation is introduced
  anywhere in this subsystem.
- **The architecture is now uniform, not applied only where a wall
  forces it.** PC/SC and biometric scanners have a genuine
  OS-proprietary or vendor-SDK wall with no way around it on any
  platform; ONVIF does not, and is still split behind a transport
  contract by deliberate consistency choice. All three device
  categories in `hardware/` now follow one rule.
- Every one of the three real drivers' constructors requires its
  binding/transport object and raises `TypeError` immediately if it is
  missing or the wrong type — there is no default, no silent fallback,
  and no partially-working mode for any of them.
- None of `onvif_camera.py`, `pcsc_reader.py`, or
  `fingerprint_scanner.py` has been validated against physical hardware
  as part of this repository's own test suite. All three are correct
  against their documented protocol/contract; real-world calibration
  against specific vendor firmware and a specific organization's
  binding/transport implementation is open, in the same spirit as
  `docs/KNOWN_ISSUES.md`'s KI-001.
- No new external dependencies were introduced anywhere in this
  project. The standing caveats are unchanged and still apply in full:
  BSR2 is unreviewed research cryptography (see
  `docs/BSR2_INTEGRATION.md`), the package custody chain is
  tamper-evident rather than a digital signature, and the video
  liveness gate remains a motion-presence check rather than general
  anti-spoofing (KI-001).

---

### [1.7.0] - 2026-09-12

Introduces `hardware/`, an optional device-integration layer for physical
cameras and smart card readers — the first release on **main** to diverge
from LTS-2028 in scope rather than only in patch content. Every existing
subsystem (Vault, Biometrics, Packages, Crypto) is untouched: nothing in
`hardware/` is imported by, or wired into, any of them. A checkout with
`hardware/` deleted entirely still behaves identically to one that
includes it. No stored vault, identity, keyring, biometric-template,
attachment, package, or custody-chain format changed. There is no data
migration.

As explicitly called out in 1.3.x's own release notes, this feature is
**main-only and excluded from LTS-2028 by policy**: LTS-2028 remains
feature-frozen, pure-Python, and free of any hardware or device
integration for its full support lifetime.

#### Added
- **`hardware/base/device_base.py`**: `DeviceBase`, the root abstract
  contract every device satisfies — `name` (property),
  `connect() -> bool`, `disconnect() -> None`, `health_check() -> bool`.
  Contains no vendor-specific logic of any kind.
- **`hardware/base/camera_base.py`**, **`biometric_base.py`**,
  **`reader_base.py`**: thin `DeviceBase` subclasses adding exactly one
  modality-specific abstract method each — `capture_image()`, `scan()`,
  and `read_card()` respectively.
- **`hardware/registry.py`** and **`hardware/hardware_manager.py`**: a
  plain dict-backed device registry (`register()` / `get()` /
  `list_registered()`) and `HardwareManager.create_device(name)`, the
  single entry point between the rest of this project and any
  registered driver. No driver is registered automatically; nothing
  under `hardware/` runs unless explicitly opted into.
- **`hardware/exceptions.py`**: `HardwareError`, `DeviceConnectionError`,
  `UnsupportedDeviceError` — the exception family every driver in this
  subsystem raises.
- **`hardware/cameras/onvif_camera.py`**: a real, complete `CameraBase`
  driver for any ONVIF-compliant IP camera (Axis, Hikvision, Dahua, and
  most budget IP cameras). Implements WS-Security UsernameToken auth,
  `GetCapabilities`, `GetProfiles`, `GetSnapshotUri`, and
  `GetSystemDateAndTime` as hand-built SOAP/XML using only
  `urllib.request`, `xml.etree.ElementTree`, `hashlib`, `base64`, and
  `os` from the standard library. **Zero third-party packages.** ONVIF
  is a published, vendor-neutral network standard with no OS-proprietary
  layer comparable to smart-card middleware, so this driver connects
  all the way to the camera itself rather than deferring to a
  caller-supplied binding.
- **`hardware/card_readers/pcsc_reader.py`**: a real `ReaderBase` driver
  for any PC/SC-compliant smart card reader (ACR122U, HID Omnikey,
  Identiv, and most USB/contactless readers). Contains 100% of the
  logic this project can implement in pure Python — reader-name
  matching, retry policy, `GET_UID` APDU construction, status-word
  validation, and hex encoding of the ATR/UID — with **zero third-party
  packages and zero OS calls of its own**. This file makes no `ctypes`
  call and contains no platform check anywhere in its source.
- **`hardware/base/pcsc_binding.py`**: `PCSCBinding`, an abstract
  seven-method contract (`establish_context`, `release_context`,
  `list_readers`, `connect`, `disconnect`, `get_atr`, `transmit`) for the
  one operation this project deliberately does not implement: the raw
  call into an operating system's own PC/SC service (`winscard.dll` on
  Windows, `PCSC.framework` on macOS, `libpcsclite` on Linux). This
  project ships the contract only; `PCSCReader` requires a
  caller-supplied `PCSCBinding` instance at construction and raises
  `TypeError` immediately if one is not provided. Implementing that
  binding, for whichever OS(es) a deployment actually runs, is left to
  the organization deploying this software.
- **`hardware/cameras/placeholder_camera.py`**,
  **`hardware/card_readers/placeholder_reader.py`**,
  **`hardware/biometric/placeholder_biometric.py`**: zero-dependency
  reference implementations proving each `DeviceBase` contract is
  satisfiable, used for architecture testing ahead of real drivers.
- **`hardware/drivers/`**: reserved, currently empty directory for
  future low-level drivers.
- **`hardware/README.md`**: documents the device contract, the
  dependency status of every driver, and the reasoning behind the
  PC/SC binding hand-off.

#### Notes
- **Dependency accounting, precisely stated:** every file under
  `hardware/` imports only the Python standard library or other
  `hardware/*` modules. No PyPI package, no vendored third-party source,
  and no license notice obligation is introduced anywhere in this
  subsystem.
- **The one real proprietary boundary in this release is PC/SC, and
  this project stops one step short of it.** PC/SC has no path on any
  OS that avoids the operating system's own smart-card service —
  `pcsc_reader.py` contains every piece of logic that can be written
  without touching it, and defers the actual OS call to a
  `PCSCBinding` an operator supplies. ONVIF has no equivalent wall: it
  is XML over an HTTP socket, which the standard library already
  speaks completely, so `onvif_camera.py` is shipped as a complete,
  working driver.
- Neither driver has been validated against physical hardware as part
  of this repository's own test suite (no CI runner has a camera or
  card reader attached). Both are correct against their documented
  protocols; real-world calibration against specific vendor firmware
  is open, in the same spirit as `docs/KNOWN_ISSUES.md`'s KI-001.
- A lab that never registers a driver via `hardware.registry.register()`
  is entirely unaffected by this release — `HardwareManager` and the
  registry perform no work and make no calls until something explicitly
  opts in.
- No new external dependencies were introduced anywhere in this
  project; `hardware/` keeps BrisartIdentityTools' non-hardware
  subsystems exactly as dependency-free as before. The standing
  caveats are unchanged and still apply in full: BSR2 is unreviewed
  research cryptography (see `docs/BSR2_INTEGRATION.md`), the package
  custody chain is tamper-evident rather than a digital signature, and
  the video liveness gate remains a motion-presence check rather than
  general anti-spoofing (KI-001).

---

## [1.6.0] - 2026-09-11

Adds an **Integrity Ledger**: an external, hash-chained ledger of periodic
file checkpoints, meant to narrow — not close — the "edit a sealed file,
then revert it to its original bytes before anyone checks" blind spot every
tamper-evidence mechanism already in this repository (BSR2's authentication
tag, `packages.custody`'s in-package hash chain, the external audit logs in
`vault/`, `biometrics/`, and `packages/`) shares by mathematical necessity:
all of them only ever inspect a file's *current* state. No stored vault,
identity, keyring, biometric-template, attachment, or package format
changed. There is no data migration.

### Added

- **`common/integrity_ledger.py`**: new module. `append_checkpoint()`
  records a file's SHA-256 + size into an external, hash-chained ledger
  (the same hash-chain construction `packages.custody` already uses, so the
  *ledger itself* is tamper-evident — editing, deleting, or reordering a
  past checkpoint entry is detectable via `verify_ledger()`).
  `current_status()` compares a file's current hash against its most recent
  checkpoint. `history_for_path()` and `list_tracked_paths()` inspect a
  ledger's recorded history. Depends only on `common.hashing`,
  `common.atomic_io`, and `common.timestamps` — no BSR2/crypto involvement,
  since this ledger's own integrity comes from a plain hash chain, not
  encryption.
- **`tools/integrity_checkpoint.py`**: new standalone CLI, in the same style
  as `tools/envinfo.py`. `checkpoint`, `status`, `history`, `verify`, and
  `list-tracked` subcommands, meant to be run by hand or on an OS-level
  scheduler (cron / Windows Scheduled Task) against any file this project
  produces (a `vault.json`, a biometrics `keyring.json`, a package `.json`
  file, or anything else a lab wants tracked).
- **`docs/INTEGRITY_LEDGER.md`**: new file. Explains the mechanism, states
  plainly what it does and does not detect (with a worked example of both
  the "checkpoint lands inside the tamper window" case it catches and the
  "tamper-then-revert entirely between checkpoints" case it cannot), and
  gives CLI usage and suggested cadence.
- **`common/tests/test_integrity_ledger.py`**: 20 new tests, including two
  that directly exercise the core scenario this feature exists for: a
  tamper-then-revert that straddles a checkpoint is caught
  (`test_edit_then_revert_straddling_a_checkpoint_is_caught`), and the
  honest confirmation that a tamper-then-revert entirely between two
  checkpoints is *not* caught
  (`test_edit_then_revert_entirely_between_checkpoints_is_not_caught`).

### Notes

- **This is new feature work and therefore lands on `main` only**, per the
  LTS-2028 policy documented in `docs/SECURITY.md` ("No new features ...
  are introduced into an LTS line for the life of that line"). Nothing
  about the tamper-evidence already shipped in LTS-2028 (1.3.x) is broken
  or being fixed here — BSR2's authentication tag, `packages.custody`'s hash
  chain, and every audit log already work exactly as designed, within their
  documented limits. This module adds a *new* capability (narrowing, not
  fixing, the current-state-only blind spot), which is explicitly out of
  scope for an LTS line.
- **This does not close the "edit then perfectly revert" gap; it narrows
  it, in proportion to checkpoint frequency.** A lab that never runs
  `checkpoint` gets nothing from this feature. A lab that runs it
  continuously would close the gap almost entirely, at the cost of running
  a persistent process this project deliberately does not ship. Anywhere
  in between is a genuine tradeoff between operational overhead and how
  small a tamper-then-revert window remains undetectable — stated
  explicitly in `docs/INTEGRITY_LEDGER.md` and the module's own docstring,
  the same way `biometrics/features/liveness.py`'s scope statement and
  `docs/KNOWN_ISSUES.md`'s KI-003 entry state their own limits rather than
  implying more than they deliver.
- Added `docs/KNOWN_ISSUES.md` KI-004, documenting this same blind-window
  limitation as a permanent, by-design characteristic (not a defect to be
  fixed), consistent with how KI-003 already documents the bulk-encryption
  throughput ceiling.
- No new external dependencies were introduced; the project remains pure
  Python, standard-library only.

---

## [1.5.0] - 2026-09-11

Adds an inspectable, on-disk variant of the Identity-Bound Package demo,
alongside the existing in-memory-only demo. No stored vault, identity,
keyring, biometric-template, attachment, or package format changed. There
is no data migration.

### Added

- **`packages/demo.py`**: new shared module, `run_demo(save_to_disk, output_root)`,
  used by both `packages.main`'s `demo` command and
  `gui.tabs.tab_packages.PackagesTab`'s Packages tab, so the CLI and GUI demo
  paths can never drift apart from each other. Runs the exact same real
  create -> add-recipient -> open -> validate-custody cycle the original
  demo always performed.

- **CLI**: `python main.py demo --save [--output-dir DIR]` now additionally
  writes every artifact produced during the demo to a new, clearly-named
  folder (`DEMO_DO_NOT_USE_<timestamp>_<package_id>/` under
  `data/packages/demo` by default): the real `package.json`, each
  recipient's passphrase text (`alice_passphrase.txt` / `bob_passphrase.txt`),
  a formatted `custody_chain.txt`, and a `README.txt` walking through what
  happened and what to try next -- including how to hand-edit the package
  file and watch authentication correctly reject the tampered result.

- **GUI**: the Packages tab gained a second button, **"Run Demo (Save Files)"**,
  next to the existing **"Run Demo"** button. The existing button's behavior
  is completely unchanged (still in-memory only, nothing written to disk).
  The new button runs the same cycle with `save_to_disk=True` and offers to
  open the resulting folder directly in the OS file manager
  (`os.startfile` on Windows, the system folder opener elsewhere, best-effort only).

### Notes

- **Demo keys are derived from passphrase text, not raw bytes.** Every
  existing CLI/GUI command that asks for "master key text" derives a key by
  hashing whatever text is typed (`hashlib.sha256(text)`); there is no
  existing path that accepts a raw 32-byte key directly. `run_demo()`
  therefore generates each recipient's key from a random passphrase string
  and saves that passphrase text to disk, rather than a raw key -- so a
  saved demo package can be opened immediately through the existing `open`
  command or the GUI's "Open Package..." dialog with zero changes required
  anywhere else in the codebase. Verified directly: `main.py open <saved
  package> --identity-id bob` with the saved passphrase returns the real
  decrypted payload.

- **This is the one place in the repository a master key's text-equivalent
  is ever written unwrapped to disk**, and it is deliberate and clearly
  labeled: the folder name is prefixed `DEMO_DO_NOT_USE_`, and the written
  `README.txt` states in capital letters that this is not how a real
  package's key material should ever be stored (every other key-holding
  file -- a vault, a biometrics keyring -- stores only a BSR2-wrapped key).

- Tamper-detection was re-verified against the saved output: flipping a
  single hex character in `payload.ciphertext` and reopening as bob
  correctly raises an authentication failure, exactly as it would for any
  other sealed package.

- This is new feature work and therefore lands on `main` only, per the
  LTS-2028 policy documented in `docs/SECURITY.md` ("No new features ...
  are introduced into an LTS line for the life of that line"). LTS-2028
  (1.3.x) is unaffected and its `demo` command's behavior is unchanged.

- No new external dependencies were introduced; the project remains pure
  Python, standard-library only.

---

## [1.4.0] - 2026-09-11

### Added

- Introduced a dedicated `hardware/` subsystem on the main development branch.
- Established the foundation for future hardware and device integration support.
- Added a reserved hardware integration namespace to isolate device-specific functionality from the core identity platform.
- Implemented an architecture that allows hardware functionality to be added, updated, or removed independently of the core BrisartIdentityTools codebase.
- Established a clear separation between the dependency-free identity framework and future hardware integration layers.
- Created the initial foundation for future biometric device, access-control device, and hardware adapter support.

### Architecture

- Defined the hardware subsystem as an optional extension layer that communicates with existing BrisartIdentityTools functionality rather than modifying core platform behavior.
- Preserved the existing dependency-free architecture of the core identity platform.
- Designed the hardware subsystem so future hardware support can be developed without requiring invasive changes throughout the repository.
- Established the architectural boundary that differentiates the Current (main) development line from the Long-Term Support (LTS) line.

### Notes

- No hardware devices are supported in this release.
- No hardware drivers are included in this release.
- No third-party dependencies were introduced.
- Existing identity, biometric, vault, package, and cryptographic functionality remain unchanged.
- LTS-2028 (1.3.x) remains feature-frozen and continues to exclude all hardware and device integration functionality.

---

## [1.3.6] - 2026-09-11

A security-hardening and bug-fix patch continuing the untrusted-input
parsing work of 1.3.3. Every biometric enroll/verify run decodes an
attacker-influenceable file (a WAV voice sample, a PGM/PNG fingerprint, a
BRVID clip) *before* any cryptography happens, so these files are the
earliest thing that touches the system. This release closes remaining
"individually-valid header fields whose product or target size is
unbounded" gaps in the codec layer. No stored vault, identity, keyring,
biometric-template, attachment, package, or custody-chain format changed.
There is no data migration; 1.3.5 data loads unchanged.

As an LTS-2028 (1.3.x) release, this remains feature-frozen, pure-Python,
and dependency-free: no new features, no hardware or device integration,
and no third-party dependencies are introduced. These are security and
correctness fixes only.

### Security

- **`biometrics/codecs/wave_tools.py`: the WAV sample rate is now bounded,
  so the duration guard can no longer be neutralized by an absurd header
  value.** `read_wave()` validated only `sample_rate <= 0` and had no upper
  bound, so the existing `frame_count > sample_rate * MAX_DURATION_SECONDS`
  ceiling could be pushed arbitrarily high by a hostile WAV declaring an
  astronomically large sample rate — the same class of bug closed for the
  BRVID container (`frame_count * width * height`) and the PNG IDAT stream
  in 1.3.3. A new `MAX_SAMPLE_RATE` ceiling is checked up front, and a WAV
  whose declared rate exceeds it is refused before any frames are read.
  A legitimate recording's real, header-declared samples still round-trip
  byte-for-byte. Regression test:
  `biometrics/tests/test_codec_and_dsp_support.py::WaveToolsTests::test_rejects_absurd_sample_rate`.

### Fixed

- **`biometrics/codecs/image_tools.py`: `resize_nearest()` and
  `crop_center()` now bound their *target* dimensions, not just the source
  image's.** `_check_image()` already refused a decoded image whose own
  width/height exceeded `MAX_DIMENSION`, but the target dimensions these two
  functions resize/crop to were only checked `>= 1`, never `<= MAX_DIMENSION`
  — so a target request larger than the supported maximum would allocate
  `target_width * target_height` bytes with no ceiling. This is not reachable
  from today's callers (the fingerprint and template paths pass fixed 64- and
  128-pixel constants), but a shared image utility should refuse an
  out-of-range target the same way it already refuses an out-of-range source.
  Both functions now raise `ImageToolsError` on a target dimension above
  `MAX_DIMENSION`. Regression test:
  `biometrics/tests/test_codec_and_dsp_support.py::ImageToolsTests::test_rejects_oversized_target_dimensions`.

- **`biometrics/codecs/video.py`: `probe()` now applies the same
  `MAX_BODY_BYTES` ceiling to `frame_count * width * height` that `decode()`
  gained in 1.3.3.** The header-only inspection path computed
  `expected_size = HEADER_STRUCT.size + frame_count * width * height` purely
  to report `size_matches_header`, so it never allocated the body and was not
  itself an allocation bug — but leaving the product unbounded here while
  `decode()` bounds it was an avoidable inconsistency. `probe()` now refuses a
  header whose implied body exceeds the ceiling, so the two entry points into
  the BRVID container agree on what a well-formed header is. Regression test:
  `biometrics/tests/test_video_support.py::VideoCodecTests::test_probe_rejects_body_over_ceiling`.

### Notes

- These fixes originate on the `LTS-2028` branch and are PR-merged into
  `main`, so both supported lines carry them: LTS-2028 (1.3.x) as a
  security-and-correctness patch, and the latest release on `main` (Current)
  through the merge. The Supported Versions table in `docs/SECURITY.md` is
  unchanged.

- This is parsing-layer and input-validation hardening only. It does **not**
  change, and does not claim to strengthen, BSR2's own cryptography — every
  wrapped master key and sealed payload is exactly as protected as it was in
  1.3.5. The standing caveats still apply in full: BSR2 is unreviewed research
  cryptography (see `docs/BSR2_INTEGRATION.md`), the package custody chain is
  tamper-evident rather than a digital signature, and the video liveness gate
  remains a motion-presence check rather than general anti-spoofing (KI-001).

- No stored format changed and no shipped module's cryptographic behavior
  changed; 1.3.5 vaults, identities, keyrings, templates, and packages load
  unchanged.

- No new external dependencies were introduced; the project remains pure
  Python, standard-library only.

---

## [1.3.5] - 2026-09-10

A small, targeted patch closing the same filename-ordering bug fixed in
1.3.3 (`biometrics/reports/report_writer.py`) and 1.3.4
(`vault/reports/audit_log.py`) — this time in the third and last sibling
audit-log module, `packages/audit.py`. No stored vault, identity, keyring,
biometric-template, attachment, package, or custody-chain format changed.
There is no data migration.

### Fixed

- **`packages/audit.py`: package audit entry filenames now use
  microsecond-precision timestamps, matching the identical fix already
  applied to `biometrics/reports/report_writer.py` in 1.3.3 and
  `vault/reports/audit_log.py` in 1.3.4.** `_entry_filename()` previously
  derived its name from `utc_now_iso().replace(":", "").replace("+", "Z")` —
  a hand-mangled, second-precision timestamp that didn't even go through the
  shared `common.timestamps.filename_timestamp()` helper — plus a 4-byte
  random suffix. Two package audit events recorded in the same second sorted
  only by that random suffix, so `list_entries()`'s documented oldest-first
  ordering guarantee did not actually hold for same-second events. This is
  more than a theoretical risk for this module specifically:
  `packages.package`'s `create_package`/`add_recipient`/`open_package`
  functions each call `audit.record_event()`, and `packages/main.py`'s own
  `demo` command runs a full create → add-recipient → open cycle in one
  process invocation — three real audit events that routinely land in the
  same wall-clock second. `_entry_filename()` now uses the filename-safe
  `common.timestamps.microsecond_timestamp()`, so a burst of package audit
  events sorts deterministically oldest-first, matching the ordering
  `vault.reports.audit_log.list_entries()` and
  `biometrics.reports.report_writer.list_reports()` already provide. The
  random suffix is retained. Regression tests:
  `packages/tests/test_package_audit.py::PackageAuditTests::test_entry_filename_uses_microsecond_precision`
  and
  `packages/tests/test_package_audit.py::PackageAuditTests::test_rapid_successive_events_sort_oldest_first_by_filename`.

### Notes

- This closes out the bug class across all three sibling audit/report-log
  modules in the repository (`biometrics/reports/report_writer.py`,
  `vault/reports/audit_log.py`, `packages/audit.py`); no other module in the
  codebase constructs a chronologically-sortable filename from a timestamp.
- This is a filename-formatting fix confined to the external package audit
  log. It does not change, and does not claim to strengthen, the in-package
  custody chain (`packages/custody.py`), BSR2's own cryptography, or any
  stored package/vault/identity format — every wrapped content key, key
  slot, and sealed payload is exactly as protected as it was in 1.3.4. The
  standing 1.3.4 caveats still apply in full: BSR2 is unreviewed research
  cryptography (see `docs/BSR2_INTEGRATION.md`), the package custody chain
  is tamper-evident rather than a digital signature, and the video liveness
  gate remains a motion-presence check rather than general anti-spoofing
  (KI-001).
- No stored format changed and no shipped module's cryptographic behavior
  changed; 1.3.4 vaults, identities, keyrings, templates, and packages load
  unchanged.
- No new external dependencies were introduced; the project remains pure
  Python, standard-library only.

---

## [1.3.4] - 2026-09-10

A small, targeted patch closing a filename-ordering inconsistency between the
Vault and Biometrics audit trails. No stored vault, identity, keyring,
biometric-template, attachment, package, or custody-chain format changed.
There is no data migration.

### Fixed

- **`vault/reports/audit_log.py`: audit entry filenames now use
  microsecond-precision timestamps, matching the identical fix already
  applied to `biometrics/reports/report_writer.py` in 1.3.3.** `_entry_filename()`
  derived its name from a second-precision `utc_now_iso()` plus a 4-byte
  random suffix, so two vault audit events recorded in the same second (a
  batch upsert, or several records created back-to-back) sorted only by that
  random suffix — `list_entries()`'s documented oldest-first ordering
  guarantee did not actually hold for same-second events, even though the
  identical class of bug had already been fixed on the biometrics side in
  1.3.3 (`f78cade801`, "Harden parsing of untrusted biometric inputs" cycle).
  `_entry_filename()` now uses the filename-safe
  `common.timestamps.microsecond_timestamp()`, so a burst of vault events
  sorts deterministically oldest-first, matching the ordering
  `biometrics.reports.report_writer.list_reports()` already provides. The
  random suffix is retained. Regression tests:
  `vault/tests/test_audit_log.py::VaultAuditLogTests::test_entry_filename_uses_microsecond_precision`
  and
  `vault/tests/test_audit_log.py::VaultAuditLogTests::test_rapid_successive_events_sort_oldest_first_by_filename`.

### Notes

- This is a filename-formatting fix confined to the audit-log layer. It does
  not change, and does not claim to strengthen, BSR2's own cryptography, the
  vault record schema, or any stored payload — every wrapped master key and
  sealed record is exactly as protected as it was in 1.3.3. The standing
  1.3.3 caveats still apply in full: BSR2 is unreviewed research cryptography
  (see `docs/BSR2_INTEGRATION.md`), the video liveness gate is a
  motion-presence check rather than general anti-spoofing (KI-001), and the
  bulk file/folder/drive throughput ceiling remains an inherent property of
  pure-Python BSR2 (KI-003).

- No stored format changed and no shipped module's cryptographic behavior
  changed; 1.3.3 vaults, identities, keyrings, templates, and packages load
  unchanged.
  
- No new external dependencies were introduced; the project remains pure
  Python, standard-library only.

---

## [1.3.3] - 2026-09-09

A security-hardening and bug-fix patch on the **untrusted-input parsing
surface**. Every biometric enroll/verify run decodes an attacker-influenceable
file (a PNG fingerprint image, a BRVID clip) *before* any cryptography happens,
so a malformed or hostile file is the earliest thing that touches this system.
This release closes a genuine decompression-bomb in the PNG decoder and tightens
several header-validation and input-bound paths around it. No stored vault,
identity, keyring, biometric-template, attachment, package, or custody-chain
format changed. There is no data migration; 1.3.2 data loads unchanged.

### Security

- **`biometrics/codecs/png.py`: the IDAT stream is no longer decompressed
  without a size ceiling (decompression-bomb fix).** `decode()` previously
  called `zlib.decompress(b"".join(idat_parts))` with no bound on the size of
  the decompressed result, so a small, well-formed grayscale PNG whose IDAT
  expands to an enormous scanline buffer — a classic decompression bomb,
  reachable through any decoded `--fingerprint` image — could drive an
  unbounded allocation on the machine doing enrollment or verification. The
  exact size of the decompressed scanline data is fully determined by the
  already-validated IHDR dimensions (one filter byte plus `width` pixel bytes
  per row, `height` rows), so decompression is now performed through
  `zlib.decompressobj()` capped at exactly that ceiling and **refused** if the
  stream would expand past it, before the oversized buffer can be
  materialised. A valid image's real, header-declared scanline data still
  round-trips byte-for-byte. Regression test:
  `biometrics/tests/test_codec_and_dsp_support.py::PngRoundTripTests::test_rejects_decompression_bomb`.

### Fixed

- **`biometrics/codecs/video.py`: `frame_count * width * height` is now bounded
  before any frame slicing.** `decode()` bounded `frame_count`, `width`, and
  `height` individually (`MAX_FRAME_COUNT`, `MAX_DIMENSION`) but not their
  *product*, so a header sitting at each individual maximum implied a body far
  larger than any real clip. A new `MAX_BODY_BYTES` ceiling is checked against
  `frame_count * width * height` up front, so a corrupt-but-individually-valid
  header is refused based on the header alone, before the body length check.
  Regression test:
  `biometrics/tests/test_video_support.py::VideoCodecTests::test_rejects_body_over_ceiling_before_slicing`.

- **`biometrics/codecs/image_tools.py`: `block_grid_means()` no longer returns a
  silently wrong result for a `grid_size` larger than the image.** When
  `grid_size` exceeded `width` or `height`, `_partition()` produced
  zero-width/zero-height blocks whose `count` was `0`, and the
  `total / count if count else 0.0` guard quietly substituted `0.0` — yielding a
  feature vector that looked valid but was meaningless. `block_grid_means()` now
  rejects a `grid_size` larger than either dimension with an `ImageToolsError`,
  so a misconfigured extractor fails loudly instead of producing a degenerate
  template. Regression test:
  `test_codec_and_dsp_support.py::ImageToolsTests::test_block_grid_means_rejects_oversized_grid`.

- **`vault/app.py`: `encrypt-paths --chunk-mb` is now bounded so a caller cannot
  request a chunk size at or above BSR2's single-envelope limit.** The chunk
  size was passed straight through to `BulkFileService` with no upper bound; a
  value of 16 or more produces chunks that BSR2's envelope refuses to seal
  (`MAX_PLAINTEXT_BYTES` ≈ 16 MiB), failing the whole operation partway through
  with a confusing envelope error rather than a clear argument error.
  `--chunk-mb` is now validated to `1..15` (new `MAX_CHUNK_MB`) and rejected
  with a plain message otherwise, before any work is done.

- **`biometrics/reports/report_writer.py`: report filenames now use
  microsecond precision.** `_report_filename()` derived its name from a
  second-precision `utc_now_iso()` plus a 4-byte random suffix, so two events in
  the same second sorted only by that random suffix. It now uses the
  filename-safe `common.timestamps.microsecond_timestamp()`, so a burst of
  enroll/verify events sorts deterministically oldest-first in `list_reports()`,
  matching the ordering guarantee its docstring already states. The random
  suffix is retained.

### Added

- **`biometrics/tests/test_codec_and_dsp_support.py`**: new regression cases for
  the PNG decompression-bomb ceiling (a small PNG whose IDAT would inflate past
  its own IHDR dimensions is rejected) and the oversized-`grid_size`
  `ImageToolsError`.
- **`biometrics/tests/test_video_support.py`**: new regression case for the
  BRVID `frame_count * width * height` body-size ceiling.

### Notes

- This is parsing-layer and input-validation hardening only. It does **not**
  change, and does not claim to strengthen, BSR2's own cryptography — every
  wrapped master key and sealed payload is exactly as protected by BSR2 as it
  was in 1.3.2. The standing 1.3.2 caveats still apply in full: BSR2 is
  unreviewed research cryptography (see `docs/BSR2_INTEGRATION.md`), the package
  custody chain is tamper-evident rather than a digital signature, the video
  liveness gate is a motion-presence check rather than general anti-spoofing
  (KI-001), and losing both a vault's passphrase and its recovery code is
  unrecoverable by design.

- No stored format changed and no shipped module's cryptographic behavior
  changed; the fixes are confined to how malformed or hostile *input* is
  detected and refused at the earliest possible boundary.

- No new external dependencies were introduced; the project remains pure
  Python, standard-library only.

---

## [1.3.2] - 2026-09-08

A security-hardening patch closing a doc/code mismatch: `docs/BSR2_INTEGRATION.md`
and `biometrics/README.md` both claimed that files holding a BSR2-wrapped master
key are "created on first use with mode 0600 ... and the loader warns if the mode
is later widened." That protection did not actually exist in the code. No stored
vault, identity, keyring, biometric-template, attachment, package, or
custody-chain format changed. There is no data migration.

### Security

- **`vault.json` and the biometrics `keyring.json` are now written with
  owner-only (0600) permissions on POSIX platforms, and widened permissions are
  now flagged.** Both files hold a BSR2-wrapped master key -- `vault.json`'s
  `keyring` section, and the standalone biometrics `keyring.json` -- but
  `vault/store/vault_file.py`'s `create_vault_file`/`save_state` and
  `biometrics/app.py`'s `_load_or_create_keyring` previously wrote them with
  whatever default permissions the process umask produced, and neither ever
  inspected permissions on load. `common/atomic_io.py`'s `atomic_write_text`/
  `atomic_write_json` gained an optional `file_mode` parameter (new constant
  `SENSITIVE_FILE_MODE = 0o600`); both call sites now request it on every
  write. A new `warn_if_permissive()` helper is called after every vault-file
  load (`vault_file.load_state`) and every keyring-file load
  (`biometrics.app._load_or_create_keyring`), printing an advisory to stderr
  if the file on disk is more permissive than 0600 -- catching a file that
  predates this fix, or one that was widened by hand afterward. Both
  `file_mode` and `warn_if_permissive` are no-ops on Windows (`os.name ==
  "nt"`), for the same reason `atomic_io._flush_directory` already no-ops
  there: `os.chmod` cannot express POSIX owner/group/other bits the way
  `SENSITIVE_FILE_MODE` intends, so enforcing it there would be a false sense
  of protection rather than a real one.

### Added

- `common/tests/test_common_utils.py`: new `AtomicIoPermissionTests` class
  covering `file_mode` (applies the requested mode; omitting it does not
  force `SENSITIVE_FILE_MODE` onto ordinary writes) and `warn_if_permissive`
  (flags an overly-open file, stays silent for a correctly-restricted or
  missing one). Skipped on Windows.

- `vault/tests/test_sealed_vault.py`: new `VaultFilePermissionTests` class
  confirming `VaultService.create` writes `vault.json` at 0600, and that a
  subsequent `upsert` re-applies 0600 even if the file was widened by hand in
  between. Skipped on Windows.

### Notes

- No stored format changed and no shipped module's cryptographic behavior
  changed; 1.3.1 vaults, identities, keyrings, templates, and packages load
  unchanged.

- This is filesystem-permission hardening only. It does not change, and does
  not claim to strengthen, BSR2's own encryption -- the wrapped master key
  inside these files is exactly as protected by BSR2 as it was in 1.3.1. The
  1.3.1 security caveats (BSR2 is unreviewed research crypto, the package
  custody chain is tamper-evident rather than a digital signature, losing
  both a vault's passphrase and recovery code is unrecoverable by design)
  are unchanged and still apply.

- On Windows (this project's primary development platform per `version.py`'s
  own git history), this patch is a no-op by design; protecting these files
  there is a filesystem/ACL concern outside what `os.chmod` can portably
  guarantee, and is intentionally not claimed here.

---

## [1.3.1] - 2026-09-07

A documentation and test-coverage release. No stored vault, identity,
keyring, biometric-template, attachment, package, or custody-chain format
changed. There is no data migration.

### Added

- **`docs/SECURITY.md`**: new file. Describes how to report a security
  vulnerability privately (GitHub Private Vulnerability Reporting preferred,
  direct maintainer contact as fallback), response-time expectations, in-scope
  vs. out-of-scope components (`vendor/` is out of scope but still forwarded
  upstream), and restates the standing BSR2 research-cryptography caveat from
  `docs/BSR2_INTEGRATION.md` without softening it.

- **`docs/KNOWN_ISSUES.md`**: new file. Tracks open, non-trivial issues using
  a standardized bug-report template (Reported date / Severity / Environment /
  Component / Steps to Reproduce / Expected behavior / Actual behavior /
  Tried-Ruled-out / Next step). Initial entries: KI-001 (video liveness
  threshold uncalibrated against real camera hardware), KI-002 (GUI test
  coverage gap, now partially resolved by this release's new `gui/tests/`),
  and KI-003 (bulk file/folder/drive encryption's ~1.4 KB/s throughput
  ceiling, a documented BSR2 limitation rather than a defect).

- **`tools/envinfo.py`**: new standalone diagnostic script. Prints OS,
  machine/processor architecture, Python version/architecture, and Tcl/Tk
  version in one block, meant to be pasted directly into a `KNOWN_ISSUES.md`
  bug report's Environment field. Reads only OS/Python/Tk metadata; never
  modifies anything or sends data anywhere.

- **`gui/tests/test_constants.py`**: new regression tests for
  `gui.core.constants._find_repo_root()`, the repo-root bootstrap walk every
  other `gui` module depends on at import time. Covers finding the root when
  `version.py` is two levels up, one level up, when no `version.py` exists
  anywhere in the chain (graceful fallback rather than a crash), and when
  multiple `version.py` files exist at different levels (nearest one wins).
  Also covers `APP_TITLE`, `_MODALITY_FILETYPES`, and `_Cancelled`.

- **`gui/tests/test_busy.py`**: new regression tests for
  `gui.core.busy.run_in_background` and `BusyDialog` — the background-
  thread/queue contract every slow (BSR2 KDF-touching) GUI action goes
  through. Covers the success path, the error path (with and without an
  `on_error` handler), and that `work()` genuinely runs off the main thread.

- **`gui/tests/test_path_panel.py`**: new regression tests for
  `gui.widgets.path_panel.PathSelectionPanel` — the shared file/folder/drive
  picker used by both the Vault "Files / Folders / Drives" sub-tab and the
  Biometrics "File Attachments" sub-tab. Covers add/dedup/remove/clear
  behavior, first-seen ordering, and the `on_change` callback.

### Changed

- **`version.py`**: bumped `__version__` from `1.3.0` to `1.3.1`.

### Notes
- All three `gui/tests/` files use a `_HAS_DISPLAY` skip guard: they run for
  real on a machine with a working Tk display (any normal desktop) and skip
  cleanly on a headless CI runner with no display, consistent with how GUI
  tests are conventionally handled when CI doesn't provision a display.

- `gui/tabs/*.py` (the actual Vault/Biometrics/Packages tab wiring) still has
  no direct test coverage; this remains open as the "Next step" in
  `docs/KNOWN_ISSUES.md`'s KI-002 entry.

- No new external dependencies were introduced.

---

## [1.3.0] - 2026-09-03

Re-introduces a video-modality liveness/anti-spoofing GATE, closing the gap
explicitly documented since 1.0.0 in `biometrics/README.md`'s Status section
and `docs/BSR2_INTEGRATION.md`'s Residual Risks item 7 ("there is currently
no liveness or anti-spoofing check for any modality"). This is a new
implementation built against the current BRVID video pipeline, not a
resurrection of the 0.6.0-beta AVI-based liveness code removed in the 1.0.0
restructure. No stored template format changed; existing enrolled video
templates verify unchanged.

### Added

- **`biometrics/features/liveness.py`**: new module. `assess_liveness()` measures mean absolute per-pixel frame-to-frame difference across a decoded BRVID clip and reports `is_live` against `DEFAULT_LIVENESS_THRESHOLD` (0.75). A clip built from a single repeated frame, or any clip with genuinely zero motion, scores exactly `0.0` and always fails the gate. **This is a motion-presence check, not general anti-spoofing** — it does not detect a played-back video recording, a physically-wobbled photograph, or a high-quality mask/deepfake with natural micro-motion; see the module's own docstring for the full scope statement.

- **`biometrics/engine/enrollment.py`**: `enroll_modality()`/`enroll_identity()` gained an `allow_static: bool = False` parameter. For the `video` modality only, a static clip is refused at enrollment time by default — mirroring the 0.6.0-beta design ("a photograph cannot be baked into a template and make the verification-time gate meaningless"), re-implemented against the current codebase.

- **`biometrics/engine/verification.py`**: `verify_modality()`/`verify_identity()` gained the same `allow_static` parameter. For the `video` modality only, a static probe is reported as a non-match with a populated `"liveness"` field **before** its similarity score is ever computed, rather than being scored against the stored template. Every other modality's result dict is unaffected and never gains a `"liveness"` key.

- **`biometrics/app.py`**: `enroll` and `verify` both gained a `--allow-static` flag, threaded through to the functions above. `verify`'s console output now prints `LIVENESS_FAILED` (with the measured motion energy and threshold) instead of a similarity score when the gate rejects a video probe.

- **`biometrics/tests/test_liveness.py`**: new regression tests covering zero-motion detection, the enrollment-time refusal and its override, the verification-time non-match-before-scoring behavior, and that non-video modalities are entirely unaffected.

### Notes

- Backward compatible: no change to any stored record's schema, and no change to any existing CLI flag's meaning. `--allow-static` is new and optional; omitting it preserves the exact enrollment/verification flow for every non-video modality.

- **The default threshold is calibrated only against this project's own synthetic sample generator, not a real camera.** Real-world tuning against actual video captures is unfinished and open-ended — this release delivers the mechanism (a working, tested gate with a documented override), not a validated production threshold.

- No new external dependencies were introduced.

---

## [1.2.3] - 2026-09-03

A patch release fixing a silent data-loss bug shared by the Vault and
Biometrics bulk file/folder/drive bundling paths. No stored vault,
identity, keyring, biometric-template, attachment, package, or
custody-chain format changed. There is no data migration.

### Fixed

- **A same-named standalone file added to a bulk bundle could silently overwrite another file of the same name on restore, with zero error or warning.** `vault/store/bulk_file_service.py`'s and `biometrics/engine/bulk_attachments.py`'s (hand-duplicated, per this project's existing separation between the two tools) `_build_zip_from_paths()` assigned a standalone file's archive entry name as nothing more than its own bare filename (`root_path.name`), with no check against every other archive entry name already written into the same bundle. Selecting two individual files that happen to share a filename — an ordinary thing to do, e.g. two different folders each containing their own `report.pdf` or `notes.txt`, each added to the bundle one at a time via "Add Files..." — silently wrote two zip entries under the identical name. `zipfile` permits this at write time with no error or warning of any kind. On restore, `zipfile.ZipFile.extractall()` extracts entries in archive order, and a later entry with the same name silently overwrites an earlier one already written to disk — so one of the two originally-selected files was permanently and silently dropped from the bundle. The bundle's own reported metadata (`files_bundled` count at encrypt/attach time, `files_restored` count at restore time) continued to claim full success throughout, since both files genuinely were written into and extracted from the archive; only the file actually left on disk afterward was wrong.

### Changed

- **Every archive entry name (standalone file or walked folder/drive entry) is now tracked as it is written into a bulk bundle.** New `_unique_arcname()` helper (added independently to both `vault/store/bulk_file_service.py` and `biometrics/engine/bulk_attachments.py`) disambiguates a colliding name by inserting `" (2)"`, `" (3)"`, etc. before the file's extension — the same numbering convention a filesystem itself uses when asked to keep two same-named files side by side — so nothing is silently discarded and the disambiguated names remain human-readable after restore.

### Notes

- Backward compatible: no change to any stored record's schema, any CLI flag's name or meaning, or any function's public signature. Existing bundles created before this fix restore identically to before; the fix only changes how a *new* bundle's internal archive entry names are chosen when a collision would otherwise occur.
- Verified with two real, same-named files (`report.pdf`) bundled from two different source folders in a single `encrypt-paths`/`attach-paths` call, on both the Vault and Biometrics code paths independently: before the fix, restoring the bundle produced only one `report.pdf` on disk (the other's bytes were gone with no error); after the fix, the restored folder correctly contains both `report.pdf` and `report (2).pdf`, each byte-for-byte identical to its own original source file. A third same-named addition was also verified to correctly become `report (3).pdf` rather than colliding with the already-disambiguated `report (2).pdf`.
- No new external dependencies were introduced.

---

## [1.2.2] - 2026-08-25

A patch release fixing a metadata-loss bug in the Vault's record summary
path. No stored vault, identity, keyring, biometric-template, attachment,
package, or custody-chain format changed. There is no data migration.

### Fixed

- **`vault/records/record_model.py`**: `public_summary()` previously returned
  only the five fields every record kind shares (`record_id`/`label`/`kind`/
  `created_at`/`updated_at`), silently dropping a file record's plaintext
  `original_filename`, `file_size_bytes`, and `file_sha256` fields (set
  directly on the record by `VaultService.upsert_file_bytes()`). Because
  `upsert_file_bytes()` manually re-merged those fields onto its own return
  value, a file's size appeared correctly immediately after encryption — but
  `VaultService.list_records()` and `get_summary()` call `public_summary()`
  directly with no such merge, so the GUI's "Files / Folders / Drives" tab
  silently blanked its Size column back to empty on every refresh, even
  though the size was sitting in the clear on disk the whole time.
  `public_summary()` now includes `original_filename`/`file_size_bytes`/
  `file_sha256` whenever present on the record, and omits them otherwise, so
  ordinary `"note"`/`"credential"` records and `"bundle-manifest"` records
  (whose size is sealed inside an encrypted payload) are summarized exactly
  as before.

### Added

- **`vault/tests/test_public_summary_file_metadata.py`**: four regression
  tests confirming a file record's size/filename/hash survive a fresh
  `list_records()` call (the actual bug), that `get_summary()` also carries
  them, that ordinary JSON records never gain these keys, and that updating
  a file record keeps its metadata current.

---

## [1.2.1] - 2026-08-25

A patch release fixing a record-kind bug in the Vault's chunked bulk file/folder/drive
encryption path. No stored vault, identity, keyring, biometric-template, attachment,
package, or custody-chain format changed. There is no data migration.

### Fixed

- **`vault/store/bulk_file_service.py`**: chunk records created by
  `BulkFileService.upsert_large_bytes()` (and therefore `upsert_paths()`) were
  previously sealed under the same `"file"` kind used by a genuinely standalone
  single-file record. This made an internal bundle chunk indistinguishable from a
  real standalone file record created directly through
  `VaultService.upsert_file`/`upsert_file_bytes`. Chunks are now sealed under the
  already-defined `BUNDLE_CHUNK_KIND` (`"bundle-chunk"`) instead, so a chunk, a
  bundle manifest, and a standalone file each carry a distinct, correct `kind`.
- **`gui/tabs/tab_vault.py`**: the "Files / Folders / Drives" list no longer shows
  internal bundle chunks as if each were its own independent encrypted file (only
  standalone files and bundle manifests are listed). The "Decrypt / Restore
  Selected..." button now checks the selected record's `kind` first: a standalone
  `"file"`-kind record is decrypted directly to disk, while any other kind (a
  bundle manifest) is restored via the existing zip-based `restore_paths()` flow.
  Previously, selecting a genuine standalone file record here always triggered the
  bundle-restore path, which assumes a JSON manifest, and failed with a confusing
  "decrypted payload is not valid JSON" error instead of decrypting the file.
- **`vault/store/vault_service.py`**: `upsert_file_bytes()`/`upsert_file()` now
  accept an optional `kind` parameter (defaults to `"file"`, unchanged for existing
  callers) so callers like `BulkFileService` can seal internal pieces under a
  distinct kind without duplicating the sealing logic.

### Added

- **`vault/tests/test_bulk_file_service.py`**: three regression tests confirming
  bundle chunks use `BUNDLE_CHUNK_KIND`, bundle manifests use
  `BUNDLE_MANIFEST_KIND`, and a standalone file record's kind is never conflated
  with either.

---

## [1.2.0] - 2026-08-25

A GUI architecture release that splits the former single-file desktop interface
into focused, folder-grouped modules. The visible Vault, Biometrics, and
Packages workflows remain in one Tkinter window, but the implementation is now
organized so the window shell, background-operation handling, reusable widgets,
and each tool tab can be maintained independently.

No stored vault, identity, keyring, biometric-template, attachment, package, or
custody-chain format changed. There is no data migration.

### Added

- **`app.py`** is now the small root-level GUI entry point. It owns only the main
  window, notebook assembly, menu bar, About dialog, and `main()`.

- **`gui/core/constants.py`** centralizes the application title, biometric
  file-type filters, cancellation sentinel, and repository-root import
  bootstrap. The root is located by walking upward to `version.py` rather than
  assuming a fixed directory depth.

- **`gui/core/busy.py`** centralizes the modal busy dialog and the shared
  background-operation runner used to keep slow KDF and encrypted-data work
  from blocking Tkinter's event loop.

- **`gui/widgets/dialogs.py`** contains reusable modal-dialog helpers instead of
  repeating dialog construction across tabs.

- **`gui/widgets/path_panel.py`** contains the shared file, folder, and drive-root
  selection panel used by bulk Vault and biometric-attachment workflows.

- **`gui/tabs/tab_vault.py`**, **`gui/tabs/tab_biometrics.py`**, and
  **`gui/tabs/tab_packages.py`** now own their respective interfaces.

### Changed

- **The desktop GUI is modular instead of monolithic.** The former
  `gui/app.py` implementation was split by responsibility. The executable shell
  now lives at the repository root as `app.py`, while reusable GUI code lives
  under `gui/core/`, `gui/widgets/`, and `gui/tabs/`.

- **The supported direct GUI launch command is now `python app.py`.** The GUI
  README and root README now document the actual root entry point and current
  file layout.

- **GUI import setup is depth-independent.** Importing
  `gui.core.constants` establishes the repository root before any tab imports
  Vault, Biometrics, or Packages modules.

- **Documentation now matches the split GUI architecture.** `README.md`,
  `gui/README.md`, and `docs/README_FULL_FILE_ENCRYPTION.md` no longer describe
  `gui/app.py` or the deleted drag-and-drop module as current files.

### Removed

- **`gui/app.py`** was removed after its responsibilities were divided between
  the root `app.py` shell and the new GUI submodules.

- **`gui/windows_dnd.py`** was removed. The 1.2.0 interface uses the shared
  Tkinter path-selection panel and standard picker dialogs.

### Notes

- The split is architectural. GUI actions still call the existing Vault,
  Biometrics, and Packages application layers; cryptography, validation,
  persistence, and identity policy were not reimplemented in the interface.

- The project remains standard-library only and does not add a GUI dependency.

- The 1.1.1 vendored-BSR2 digest-pin fix and the 1.1.0 biometric similarity fix
  remain unchanged.

- Existing security caveats remain in effect: BSR2 is unreviewed research
  cryptography, the package custody chain is tamper-evident rather than a
  digital signature, and losing both a vault passphrase and recovery code is
  unrecoverable by design.

---

## [1.1.1] - 2026-08-25

A patch fixing the digest-pin defect that shipped as a documented **Known
issue** in 1.1.0, plus the CI path and documentation that referred to the
pre-`tests/` layout. No shipped module's behavior changed, no stored format
changed, and there is nothing to migrate. With this release the full suite
(308 fast tests) passes clean.

### Fixed

- **`tests/test_bsr2_vendor_integrity.py` digest pin (the 1.1.0 Known issue) is
  resolved.** The test's `_sha256()` normalized line endings (`\r\n → \n`)
  before hashing, so on a Windows (CRLF) checkout the digest it produced could
  never match the authoritative **raw-byte** pins in `PINNED_DIGESTS`
  (`89ccae49…`, `b50b01b7…`, `93b0f72d…`, `d5ba6022…`), and
  `test_vendored_files_match_their_pinned_digests` failed even though `vendor/`
  was byte-for-byte correct. `_sha256()` now hashes the exact bytes on disk with
  **no** line-ending conversion, so it compares directly against the raw-byte
  pins. As stated in 1.1.0, the pins themselves were always correct — they are
  unchanged; only the test's hashing was wrong.

- **`run_tests.py` and `test_bsr2_vendor_integrity.py` now resolve the
  repository root robustly.** Both locate the root by walking up to the
  directory that contains both `version.py` and `vendor/`, rather than assuming
  a fixed depth. This keeps discovery, `sys.path`, and the `vendor/` lookup
  correct now that all three root-level test files live under `tests/`, and
  removes the fixed-path fragility that caused the 1.0.3 "vendored BSR2
  directory is missing" class of error.

- **CI workflow invoked the runner at its old path.** `.github/workflows/tests.yml`
  called `python run_tests.py` in the `fast` and `slow` jobs, but the runner
  moved to `tests/` in 1.1.0, so both jobs would fail at the first step. Both now
  call `python tests/run_tests.py`. The `smoke` job is unchanged.

### Changed

- **Documentation corrected to match the enforced pin.** `README.md`,
  `docs/BSR2_INTEGRATION.md`, and `vendor/README.md` still carried notes from
  the 1.0.0 window stating the vendor digest test had been "dropped" or "does
  not currently exist." Those notes are replaced with an accurate description:
  `vendor/` is pinned by `tests/test_bsr2_vendor_integrity.py`, which SHA-256s
  every vendored file against a byte-for-byte digest and fails CI on any drift,
  edit, or unpinned `.py` file. The README's test-command examples now point at
  `python tests/run_tests.py`.

### Notes

- The 1.1.0 biometric similarity fix, the `tests/` reorganization, and the
  removal of ruff are all unchanged and remain in effect; this release only
  closes the pin defect and aligns CI and docs with the shipped layout.

- The security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package custody chain is tamper-evident rather than a
  digital signature, and losing both a vault's passphrase and recovery code is
  unrecoverable by design.

---

## [1.1.0] - 2026-08-25

A biometric matching-accuracy release, combined with a test-suite reorganization
and the final removal of ruff from the toolchain. No stored template format
changed and no shipped module's runtime behavior changed except the biometrics
similarity scoring described below.

### Fixed

- **All three biometric modalities (fingerprint, voice, video) used a
  similarity metric that was blind to real impostors.** `compare()` in each of
  `fingerprint_features.py`, `video_features.py`, and `voice_features.py` used
  plain cosine similarity, which measures only the *angle* between two feature
  vectors, never how far apart their actual values are. For all three of this
  project's feature spaces (fingerprint ridge-orientation + magnitude values,
  raw video pixel-brightness block-means, voice energy/band-DCT vectors), the
  vectors are mostly positive and similarly shaped regardless of whose
  biometric data they came from, so two completely different people's vectors
  still pointed in a broadly similar direction. Cosine similarity reported
  that as a near-perfect match.

  Verified directly against real generated samples (the `ci-enroll` /
  `ci-other` seeds the CLI smoke test uses), confirmed end-to-end through the
  actual CLI:

  | Modality | old cosine score (bug) | new score | threshold | result |
  |---|---|---|---|---|
  | fingerprint | 0.9974 | 0.6197 | 0.80 | correctly rejected |
  | voice | 0.9762 | 0.6213 | 0.85 | correctly rejected |
  | video | 0.9159 | 0.6162 | 0.75 | correctly rejected |

  A genuine self-match scored 1.0000 before and after the fix in every case,
  so real enrollments continue to verify correctly.

  Mean-centering (a Pearson-correlation-style cosine variant) was tried first
  and barely moved the impostor score: cosine similarity is fundamentally an
  angle-only metric, and this project's impostor/genuine separation lives in
  magnitude of difference, not angle, so no cosine variant was going to fix it.

### Added

- **`biometrics/features/similarity.py`** — a new shared module holding
  `distance_similarity()`: a normalized-Euclidean-distance-based score in
  `(0.0, 1.0]`, self-relative to each vector pair's own average magnitude and
  mapped through exponential decay so identical vectors score exactly `1.0`.
  All three feature modules now import this one function instead of each
  defining their own `compare()` math.

### Changed

- **`fingerprint_features.py`, `video_features.py`, `voice_features.py`** —
  each module's `compare()` is now a thin wrapper delegating to
  `distance_similarity()`. Feature extraction itself is unchanged; only the
  similarity/scoring step changed.
- **Test suite reorganized under `tests/`.** `run_tests.py`,

  `test_bsr2_vendor_integrity.py`, and `test_cli_dispatcher.py` moved from the
  repository root into `tests/`, alongside every other tool's `tests/`
  directory, for a more consistent layout. `run_tests.py`'s discovery logic
  is unaffected since it walks the whole tree by dotted module name rather
  than assuming a fixed location for these three files.

### Removed

- **ruff removed entirely.** `pyproject.toml` (which existed solely to
  configure ruff) is deleted, the `lint:` job is removed from
  `.github/workflows/tests.yml`, and the local `.ruff_cache/` is cleared.
  This project remains pure Python with zero external dependencies end to
  end, including in its dev/CI tooling.

### Known issue (not fixed in this release)

- **`tests/test_bsr2_vendor_integrity.py` still has a stale digest pin.**
  `PINNED_DIGESTS` in its current, moved location still holds the
  CRLF-normalized hash values (`89ccae49...`, `b50b01b7...`, `93b0f72d...`,
  `d5ba6022...`), which do not match what the test's own `_sha256()`
  (line-ending-normalizing) hashing produces against the actual `vendor/*.py`
  files on disk. This means `test_vendored_files_match_their_pinned_digests`
  will still fail if the suite is run as-is. This is a carry-over from
  1.0.3.1 that was diagnosed but not yet corrected in the files that shipped
  in this snapshot — flagging it explicitly rather than presenting the suite
  as fully green. Fixing it requires either updating `PINNED_DIGESTS` to
  match the test's own normalized output, or intentionally switching
  `_sha256()` to raw (non-normalized) hashing and re-pinning to match --
  a decision that was in progress but not finalized as of this release.

### Notes

- No enrolled template's stored bytes changed and no re-enrollment is
  required; the biometrics fix applies at verification time against
  templates exactly as they were already stored.

- If you have any automation or tests that assert a specific non-1.0
  similarity score for fingerprint/voice/video, those expected values will
  need updating to reflect the new distance-based scoring.

- The 1.0.3.1 security caveats are unchanged and still apply: BSR2 is
  unreviewed research crypto, the package custody chain is tamper-evident
  rather than a digital signature, and losing both a vault's passphrase and
  recovery code is unrecoverable by design.

---

## [1.0.3] - 2026-08-24

A one-line path fix to the vendored-BSR2 digest-pin test. No shipped module
changed and no stored format changed; this release only makes
`test_bsr2_vendor_integrity.py` actually find the `vendor/` directory it is
supposed to hash, so the integrity pin restored in 1.0.1 genuinely runs
instead of erroring on a wrong path.

### Fixed

- **`test_bsr2_vendor_integrity.py` looked for `vendor/` one directory too
  high.** The test computed `_VENDOR_DIR = Path(__file__).resolve().parent.parent
  / "vendor"`, but the file ships at the **repository root** (next to `vendor/`),
  not under a `tests/` subdirectory, so `.parent.parent` walked up to the
  repository's *parent* folder and looked for `<parent>/vendor` — which does not
  exist. Every subtest failed with a `FileNotFoundError` / "vendored BSR2
  directory is missing" against a path like `.../GitHub/vendor` instead of
  `.../GitHub/BrisartIdentityTools/vendor`. Changed to
  `Path(__file__).resolve().parent / "vendor"` (one level up, since the file is
  already at the root) and corrected the stale `<root>/tests/test_...py` comment.
  The four pinned SHA-256 values were already correct and are unchanged; with
  the path fixed, all four subtests pass and the vendor pin is genuinely
  enforced.

### Notes

- No stored format changed and no shipped module's behavior changed; 1.0.2 data
  loads unchanged and there is nothing to migrate.

- This was purely a test-path arithmetic bug: the vendored files, their pinned
  digests, and the test's comparison logic were all correct. Only the directory
  the test looked in was wrong.

- The 1.0.1 security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package custody chain is tamper-evident rather than a
  digital signature, and losing both a vault's passphrase and recovery code is
  unrecoverable by design.

---

## [1.0.2] - 2026-08-24

A CI, test-runner, and tooling pass on top of 1.0.1. No shipped module's
behavior changed — this release fixes the failing GitHub Actions workflow,
splits the test suite into fast and slow (real-KDF) runs so CI is affordable
again, corrects one test whose assertions did not match shipped behavior, and
trims `pyproject.toml` down to the only thing that actually reads it. No stored
format changed and no data migration is required.

### Fixed

- **GitHub Actions biometrics smoke job could never pass.** The `smoke` job's
  biometrics steps call `python app.py enroll ...`, which unlocks a local
  keyring via `getpass`. On CI there is no TTY, so `getpass` reads empty input
  and `Keyring.create("")` raised `passphrase cannot be empty` on the very
  first enroll — the job failed before exercising anything. Every
  keyring-touching biometrics step now pipes its passphrase in on stdin, the
  same pattern the vault steps already used. `make-samples`/`list`/`inspect`/
  `delete` do not touch the keyring and need no passphrase.

- **Wrong exception type asserted in `crypto/tests/test_rng.py`.** Two tests
  asserted `generate(0, ...)` and `generate(32, b"")` raise
  `Bsr2IntegrationError`, but `crypto/rng.py` does not wrap the vendored
  `BrisartDRBGError` (a `ValueError`), so it surfaces unwrapped. Both tests now
  assert `ValueError`, matching shipped behavior. (The alternative — wrapping
  the error in `rng.py` for API consistency with the rest of the layer — was
  considered and deferred; it would be a behavior change, not a test fix.)

### Changed

- **`run_tests.py` rewritten for explicit, fail-loud discovery and a fast/slow
  split.** The tree is pure PEP 420 (no `__init__.py`) and `conftest.py` is a
  pytest-only hook `unittest` never loads, so the old
  `unittest discover -s . -t .` was fragile (could silently collect nothing or
  error on import). The runner now discovers each `tests/` directory explicitly
  with the repository root as `top_level_dir`, adds the two root-level test
  modules by name, and **fails loudly on a collection import error instead of
  passing with zero tests**. New flags:

  - `python run_tests.py` — every test.
  - `python run_tests.py --fast` — everything except the real-KDF tests.
  - `python run_tests.py --slow` — only the real-KDF tests.

  Fast/slow is filtered at the **class** level, so a module holding both fast
  and slow classes (`test_keyring`, `test_factors`,
  `test_label_normalization`) still runs its fast classes under `--fast`.

- **CI workflow split into `fast` and `slow` jobs.** The ~75 real-BSR2-KDF
  derivations (`test_sealed_vault`, `test_file_records`, `test_batch_upsert`,
  `KeyringUnlockTests`, `FactorHashKdfRoundTripTests`) previously ran on **every**
  matrix Python (3.10–3.13) via `run_tests.py`, at roughly a minute per
  derivation — about 300 Actions-minutes per push. Now the `fast` job runs the
  full non-KDF suite across 3.10–3.13, and a separate `slow` job runs the
  real-KDF tests **once** on 3.12. Every test still runs on every push; the
  cost is just no longer paid four times over.

- **`pyproject.toml` trimmed to a ruff-only config.** This project is cloned
  and run in place (`python cli.py`, `python run_tests.py`) and is never built
  as a wheel or published, so the `[project]` metadata table was dead config
  and — worse — carried a hardcoded version that had drifted from `version.py`.
  The `[project]` table (and its duplicate version) was removed; `version.py`
  (`__version__`) is now the single source of truth, consistent with how
  `vault/` and `biometrics/` settings already import it. The `[tool.ruff]`
  configuration is unchanged except for one added `per-file-ignores` glob
  (`test_*.py`) so the two root-level test modules are covered like the ones
  under `tests/`.

### Notes

- No stored format changed and no shipped module's behavior changed; 1.0.1 data
  loads unchanged and there is nothing to migrate.

- The version bump exists to record the CI/tooling fixes; the application code,
  stored formats, and BSR2 construction are identical to 1.0.1.

- The 1.0.1 security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package custody chain is tamper-evident rather than a
  digital signature, and losing both a vault's passphrase and recovery code is
  unrecoverable by design.

---

## [1.0.1] - 2026-08-24

A test-coverage and integrity pass on top of 1.0.0. No shipped module's
behavior changes — this release adds 204 new tests across 19 files, fills the
biggest coverage gaps left after the 1.0.0 restructure (the entire `crypto/`
layer previously had no direct tests), and **restores the vendored-BSR2 digest
pin that was dropped in 1.0.0**. No stored format changed and no data migration
is required.

### Added

**Direct tests for the `crypto/` layer (previously untested)**
- `crypto/tests/test_envelope.py` — seal/open round trips, length-hiding
  padding buckets, context binding (a ciphertext cannot be moved between
  contexts), uniform authentication failure on modified ciphertext / wrong key
  / wrong context, and the `MAX_PAYLOAD_BYTES` refusal. Uses a random 32-byte
  master key, so it exercises real BSR2 sealing without paying the KDF cost.

- `crypto/tests/test_keyring.py` — malformed-state rejection, the iteration
  floor **and** ceiling (0.8.0-beta), recovery-code formatting, and a small
  real-KDF unlock round trip (passphrase and recovery code).

- `crypto/tests/test_factors.py` — keyed-MAC bind/verify (fast), parse-time
  rejection of out-of-range iteration counts without running the KDF, plus one
  real-KDF hash/verify round trip.

- `crypto/tests/test_throttle.py` — regression coverage for the 0.8.0-beta
  corrupt-state hardening: `NaN`/`Infinity`/negative fields are discarded, a
  `NaN` `locked_until` no longer silently unlocks, and an astronomical
  `failed_attempts` no longer builds a giant integer.

- `crypto/tests/test_context.py` and `crypto/tests/test_rng.py` — context-string
  construction/rejection and DRBG output-length/independence checks.

**Coverage for the rest of the tree**
- `common/tests/test_common_utils.py` — atomic writes, hashing, and the
  timestamp helpers, including an explicit check that the `utc_now_iso` alias
  exists (its absence was the 1.0.0 import crash).

- `vault/tests/` — `test_record_model.py`, `test_record_ids_and_time.py` (the
  0.4.0 shared-timestamp rule), and `test_audit_log.py`.

- `biometrics/tests/` — `test_bulk_attachments.py` (multi-chunk + mixed
  file/folder bundling, missing-chunk detection), `test_device_key.py`, and
  `test_report_writer.py`.

- `packages/tests/` — `test_custody_chain.py` (including the 0.8.2-beta
  non-list `CustodyError`), `test_identity.py`, `test_package_audit.py`, and
  `test_verification.py`.

- `tests/test_cli_dispatcher.py` — the `cli.py` dispatch table, including that
  every documented tool (`biometrics`, `vault`, `package`, `gui`, `version`,
  `help`) is reachable.

### Fixed

- **Restored the vendored-BSR2 digest pin.** `tests/test_bsr2_vendor_integrity.py`
  is recreated: it SHA-256s every file in `vendor/` against pinned values and
  fails if any drifts, is edited, or an unpinned `.py` file appears. This closes
  the open item flagged in `README.md`, `docs/BSR2_INTEGRATION.md`, and
  `vendor/README.md` after 1.0.0 dropped the original test.

### Notes

- No stored format changed and no shipped module's behavior changed; 1.0.0 data
  loads unchanged and there is nothing to migrate.

- Most new tests use injected 32-byte keys or envelope-shaped fixtures so they
  run fast; the real-KDF round trips are isolated into their own test classes
  and are slow by design (~85 s per derivation), consistent with the existing
  sealed-vault and package suites.

- The 1.0.0 security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package custody chain is tamper-evident rather than a
  digital signature, and losing both a vault's passphrase and recovery code is
  unrecoverable by design.

---

## [1.0.0] - 2026-08-24

The first non-beta, production/stable release of **BrisartIdentityTools**.

This release is far more than a version bump over `0.8.2-beta`. Between the two
builds the entire repository was **restructured into a single flat tree**, three
brand-new subsystems were added (a desktop GUI, a full file/folder/drive
encryption layer, and a unified CLI dispatcher), a shared `common/` utility
layer was extracted, and a batch of defensive bug fixes landed. Every tool
directory was renamed and reorganized.

No stored format changed: vaults, identities, keyrings, templates, and packages
written by `0.8.2-beta` load unchanged. There is nothing to migrate.

---

### Added

**Desktop GUI (`gui/`)**
- **`gui/app.py`** — a single-window Tkinter desktop front-end covering all
  three tools (Vault, Biometrics, Packages) in one process. Standard library
  only (`tkinter` ships with Python), so it adds no new dependency. Every
  button calls directly into the existing service layer
  (`vault.store.vault_service.VaultService`,
  `biometrics.engine.enrollment`/`verification`, `packages.package`); no crypto,
  validation, or persistence logic is duplicated in the GUI.

  - **Vault tab**: choose/init/unlock/lock a vault, list records (works while
    locked), create records via a JSON payload editor, view/decrypt or delete a
    record, **plus** a new "Files / Folders / Drives" sub-tab for bulk
    encryption of any size.

  - **Biometrics tab**: create/unlock the keyring, enroll against
    voice/fingerprint/video files, verify a probe with an "any modality matches"
    option, inspect, delete, generate synthetic samples, **plus** a new "File
    Attachments" sub-tab.

  - **Packages tab**: create a package, add/remove recipients, open as a
    recipient, verify and display the custody chain, and run the same demo cycle
    as `packages/main.py demo`.

  - Every KDF-touching operation runs on a background thread behind a modal
    "Working..." progress dialog, so the window never appears frozen during a
    derivation that can take tens of seconds to minutes.

**Full file / folder / drive encryption**
- **`vault/store/bulk_file_service.py`** — `BulkFileService`: chunked
  encrypt/decrypt of content of any size, plus `upsert_paths()` /
  `restore_paths()` to zip any mix of files, folders, and drive roots into one
  bundle (preserving relative structure) before chunking past BSR2's ~16 MiB
  single-envelope limit. Reassembly verifies a whole-content SHA-256.

- **`biometrics/engine/bulk_attachments.py`** — the same chunking/bundling
  logic, biometrics-side, storing chunks as ordinary attachments plus a manifest.

- **`biometrics/engine/attachments.py`** — attach an arbitrary raw file (any
  extension, or none) to an identity, sealed under the same master key,
  byte-for-byte recoverable.

- **`vault/store/vault_service.py`** — new `upsert_file` / `upsert_file_bytes` /
  `get_file` / `get_file_bytes` methods to seal arbitrary raw bytes as a vault
  record (never parsed as JSON), with plaintext filename/size/SHA-256 metadata.

- **`docs/README_FULL_FILE_ENCRYPTION.md`** — documents the feature and its
  honest real-world throughput ceiling (BSR2 is ~1.4 KB/s in pure Python).

**Unified CLI dispatcher**
- **`cli.py`** — `python cli.py <tool> ...` launches `biometrics`, `vault`,
  `package`, or `gui` in-process, plus `version` and `help`.

**Shared utility layer (`common/`)**
- **`common/atomic_io.py`** — the single canonical `atomic_write_text` /
  `atomic_write_json`, replacing three near-identical write-then-rename copies.

- **`common/hashing.py`** — canonical `sha256_bytes` / `sha256_file`, replacing
  five pasted copies.

- **`common/timestamps.py`** — canonical UTC timestamp helpers.

- **`common/README.md`**.

**Other new files**
- **`version.py`** — single source of truth for the ecosystem version
  (`__version__ = "1.0.0"`), imported by both `vault` and `biometrics` settings
  so the two tools can never report different versions.
- New tests: `vault/tests/test_bulk_file_service.py`,
  `vault/tests/test_file_records.py`, `biometrics/tests/test_attachments.py`.
- New docs/READMEs across every subsystem (`crypto/README.md`,
  `packages/README.md`, `vault/README.md`, `biometrics/README.md`,
  `vendor/README.md`).

---

### Changed

**Repository restructure — every tool directory renamed and reorganized**
- `LabID_Beta/`            → **`biometrics/`** (reorganized into
  `codecs/`, `engine/`, `features/`, `identity/`, `reports/`, `samples/`,
  `config/`, `tests/`).
- `IdentityVault_beta/`    → **`vault/`** (persistence moved under
  `vault/store/`).
- `identity_bound_packages/` → **`packages/`**.
- `brisart_bsr2/`          → **`crypto/`** (BSR2 integration layer).
- `bsr2_vendor/`           → **`vendor/`** (vendored BSR2, byte-identical).
- The repository is now **one flat namespace-package tree (PEP 420)** with
  fully-qualified imports throughout; `brisart_bsr2/__init__.py` and other
  `__init__.py` markers were dropped. A single `conftest.py` /
  `run_tests.py` now drives every suite in one pass.
- `packages/crypto.py` → **`packages/ciphers.py`** (renamed to avoid colliding
  with the new top-level `crypto/` package).

**Versioning & packaging**
- Version bumped `0.8.2-beta` → **`1.0.0`**.
- `pyproject.toml` development-status classifier moved from
  `4 - Beta` → **`5 - Production/Stable`**; description and keywords updated to
  mention the GUI.
- `README.md` quick-start now documents `python cli.py gui` and the new
  restructured layout / commands.

**CLI surface**
- `vault/app.py` gained `encrypt-file`, `decrypt-file`, `encrypt-paths`, and
  `restore-paths` subcommands.
- `biometrics/app.py` gained `attach`, `attach-paths`, `extract-attachment`,
  `restore-paths`, and `remove-attachment` subcommands.

---

### Removed

- **`tests/test_bsr2_vendor_integrity.py`** — the digest pin that verified the
  vendored BSR2 files were byte-identical to upstream was **dropped during the
  restructure and not recreated**. Until it (or an equivalent digest check) is
  re-added, an accidental edit to `vendor/` will not be caught by CI. Flagged as
  an open item in `vendor/README.md` and `docs/BSR2_INTEGRATION.md`.
- **`LabID_Beta/core/scoring.py`** and **`LabID_Beta/core/template_engine.py`** —
  no longer present in the reorganized `biometrics/` tree.
- All `_beta` / `LabID` / `IdentityVault` / `brisart_bsr2` / `bsr2_vendor`
  directory names and their contents (superseded by the renamed trees above).

---

### Fixed

- **Timestamp import crash (`common/timestamps.py`)** — every consumer imports
  `utc_now_iso`, but the canonical module only defined `utc_now`. An
  `utc_now_iso = utc_now` alias was added; without it, importing any vault,
  biometrics, or packages module raised
  `ImportError: cannot import name 'utc_now_iso'` and broke all three tools.
- **Wrong sealed-envelope algorithm assertion in tests** — `test_sealed_vault.py`
  and `test_sealed_biometrics_flow.py` asserted the envelope `algorithm` was
  `"BSR2"`, but the real constant is `"BSR2-ARX-SPONGE-ETM"`. The old assertion
  always failed even though sealing was correct; both tests now assert the
  correct value.
- **CI invalid-identity-id smoke step (`.github/workflows/tests.yml`)** — the
  step meant to exercise path-traversal/invalid-char validation was passing a
  bad second positional argument, so argparse rejected the command before
  validation ran (the step passed for the wrong reason). It now uses the real
  CLI signature so the identity-id validation is actually exercised. A stray
  duplicate `tests.yml` at the repo root (which Actions never reads) was noted
  for removal.
- **Custody chain hardening (`packages/custody.py`)** — `verify_chain` now
  rejects a non-list chain and non-dict entries with `CustodyError` before
  iterating, instead of raising a raw `TypeError` on a hand-edited
  `"custody_chain": 123`. New regression tests cover both cases.
- **Unused imports (`packages/package.py`)** — removed `RecipientIdentityError`
  and `validate_identity_id` imports (never referenced) that failed the ruff
  `F401` lint job.

---

### Notes

- **No data migration required.** Every stored format, encryption scheme, and
  the underlying BSR2 construction are unchanged from `0.8.2-beta`; CLI and GUI
  usage can be freely mixed against the same vault/keyring/package files.
- The GUI is a **second way to drive the same application layer**, not a new
  one. Every security caveat in `docs/BSR2_INTEGRATION.md` still applies: BSR2 is
  unreviewed research cryptography, the package custody chain is tamper-evident
  rather than a digital signature, and losing both a vault's passphrase and
  recovery code is unrecoverable by design.
- The full file/folder/drive encryption removes the *architectural* 16 MiB
  ceiling via chunking, but the *practical* ceiling is now throughput
  (~1.4 KB/s in pure Python) — realistic for individual files and folders up to
  tens of MB, not for backing up a whole multi-hundred-GB drive.

---

## [0.8.2-beta] - 2026-08-23

One more defensive bug fix in the identity-bound package open path, in the same
vein as 0.8.1: a malformed custody chain crashed a boolean validator instead of
being reported as invalid. Latent — the normal create-then-open flow never
triggers it. It only fires on a hand-edited `.ibp`. No stored format changed and
no data migration is required. The fix is confined to
`identity_bound_packages/custody.py`.

### Fixed

**Identity-bound packages — verify_chain crashed on a non-list custody chain**

`verify_chain` is a boolean predicate, and 0.4.0 already hardened it so a
truncated custody event returns `False` rather than raising `KeyError`. But it
still iterated `custody_chain` without checking it is a list, so a hand-edited
package carrying `"custody_chain": 123` (or any non-iterable) raised `TypeError`
straight out of the function. Because the package `signature` does not cover
`custody_chain`, `verify_signature` passes first, so in `open_package` that
`TypeError` escaped uncaught instead of producing the uniform
`ValueError("Custody chain is broken or tampered with.")`, and skipped the
`DENIED ... reason=custody` audit event that every other denial records.
`verify_chain` now rejects a non-dict package, a non-list chain, and a non-object
event, returning `False` before iterating.

### Notes

- No stored format changed. Packages, identities, and vaults written by 0.8.1
  load unchanged; there is nothing to migrate.
- This hardens the code against corrupt and adversarial stored input. The 0.7.0
  security caveats are unchanged and still apply: BSR2 is unreviewed research
  crypto, the package `signature` field remains a shared-secret hash rather than
  a digital signature, and losing both the passphrase and the recovery code is
  unrecoverable by design.
  
---

## [0.8.1-beta] - 2026-08-23

Two defensive bug fixes in the identity-bound package open path. Both are
latent: the normal create-then-open flow never triggers either one. They only
fire on a malformed or hand-edited `.ibp` — a package missing a signed field, or
a payload that authenticates but is not valid UTF-8 — where the previous code
raised the wrong exception type and, in `open_package`, skipped the audit event
that every other denial records. No stored format changed and no data migration
is required. The fixes are confined to `identity_bound_packages/package.py`.

### Fixed

**Identity-bound packages — verify_signature crashed on a truncated package**

`verify_signature` is a boolean predicate, and 0.8.0 already hardened it to
report a package with a missing `signature` as invalid rather than raising. But
`_sign` reads `format`, `package_id`, `recipient_policy`, and `payload_hash` by
direct subscript, so a package missing any of those — a truncated file or a
hand-edited one — still raised `KeyError` out of `verify_signature`. In
`open_package` that escaped as an uncaught `KeyError` instead of the intended
`ValueError("Signature verification failed (package altered).")`, and skipped the
`DENIED ... reason=signature` audit event. `verify_signature` now rejects a
non-dict input and any package missing a signed field, returning `False` before
`_sign` is called.

**Identity-bound packages — a non-UTF-8 payload escaped the open pipeline**

In `open_package`, the payload was decrypted inside the guarded block but decoded
to text outside it, so an authenticated-but-non-UTF-8 payload surfaced as an
uncaught `UnicodeDecodeError` instead of the pipeline's uniform
`ValueError("Payload decryption failed (package altered).")`, and skipped the
`DENIED ... reason=decrypt` audit event. The decode now runs inside the guarded
block, so corruption is reported consistently and always audited.

### Notes

- No stored format changed. Packages, identities, and vaults written by 0.8.0
  load unchanged; there is nothing to migrate.
- Both fixes harden the code against corrupt and adversarial stored input. The
  0.7.0 security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package `signature` field remains a shared-secret hash
  rather than a digital signature, and losing both the passphrase and the
  recovery code is unrecoverable by design.

---

## [0.8.0-beta] - 2026-08-23

A hardening pass over the BSR2 integration and application layers. 0.7.0 moved
every stored secret behind authenticated encryption; this release makes the code
around that encryption hold up when the values it reads back are hostile or
corrupt rather than well-formed. Every finding shares one theme: a persisted
value on the authentication path — limiter state, an iteration count, a stored
record — was trusted more than a file an attacker or a disk fault can edit
deserves. No stored format changes and no data migration is required.

Nothing in `bsr2_vendor/` is touched; it remains byte-identical and pinned by
`tests/test_bsr2_vendor_integrity.py`. Every fix lives in the integration or
application layer. The two behaviours that could hang or crash a process were
reproduced against the vendored primitives before and after the fix.

### Security

- **Attempt limiter no longer crashes or silently unlocks on corrupt state.**
  `AttemptLimiter._normalize` treated `NaN` and `Infinity` as valid numbers,
  because they are floats and `nan < 0` is `False`. A limiter state persisted
  with `locked_until` set to `NaN` made `locked_until > now` evaluate `False`,
  so a genuine lockout silently evaporated; and the subsequent
  `int(failed_attempts)` raised an uncaught `ValueError` out of a method whose
  contract is to raise `AttemptLockedOut` or return state, turning a corrupt
  state file into a hard crash on the unlock path. Non-finite fields are now
  discarded and read as fresh state, the same fail-safe already applied to
  non-numeric fields.
- **Attempt-limiter backoff can no longer be turned into a stall.** The backoff
  delay was computed as `base * 2 ** (failed_attempts - 1)` before being clamped
  to `max_delay_seconds`. Because `failed_attempts` comes from caller-persisted
  state, a stored count in the billions built a multi-gigabit integer that was
  then immediately discarded — a single `check()` measured at roughly 48 seconds.
  The exponent is now capped before exponentiation, so the clamp result is
  identical for honest input and the work is bounded regardless of the stored
  value.
- **KDF iteration counts are now bounded above as well as below.** 0.7.0
  validated the 10,000-iteration floor on read, to stop a tampered header from
  requesting a cheap derivation. It did not bound the ceiling. A stored factor
  hash or keyring header carrying an astronomical iteration count made
  verification or unlock run the deliberately slow KDF to completion — years of
  work — before the digest could even be compared and fail. Factor hashes
  (`factors.py`) and keyrings (`keyring.py`, on both the create and load paths)
  now reject an over-maximum count as malformed at parse time, so a tampered
  value fails fast without ever entering the KDF. The ceiling sits far above
  BSR2's 120,000 default, so no legitimate keyring or hash is affected.

### Fixed

**IdentityVault — batch upserts validated values too late to stay atomic**

`upsert_records` validated `kind` and `label` in its up-front pass but not
`value`, so a non-string value slipped through to the second, mutating loop and
raised from inside `build_plain_payload` — after earlier items in the batch had
already been applied to the in-memory vault and with the final save skipped, the
same failed-open, work-lost behaviour that 0.4.0 fixed for the missing-field
case. `value` is now validated during the prepare pass, so a bad item is
rejected before any record is mutated and the batch stays all-or-nothing.

**Identity-bound packages — malformed identity files raised a bare KeyError**

`IdentityProfile.__init__` read `identity_id` and `name` by direct subscript, so
an identity file missing either field raised a raw `KeyError` out of the
constructor, inconsistent with every other structural check in the class and
invisible to callers catching `Bsr2IntegrationError`. A missing field is now
reported as an integration error like every other malformed-file case.

**Identity-bound packages — a non-UTF-8 payload escaped the open pipeline**

In `open_package`, the payload was decrypted inside the guarded block but decoded
to text outside it, so an authenticated-but-non-UTF-8 payload surfaced as an
uncaught `UnicodeDecodeError` instead of the pipeline's uniform
`ValueError("Payload decryption failed (package altered).")`, and skipped the
`DENIED ... reason=decrypt` audit event that every other open failure records.
The decode now runs inside the guarded block, so corruption is reported
consistently and always audited.

### Notes

- No stored format changed. Vaults, identities, keyrings, templates, and
  packages written by 0.7.0 load unchanged; there is nothing to migrate.
- These fixes harden the code against corrupt and adversarial *stored* input.
  The 0.7.0 security caveats are unchanged and still apply: BSR2 is unreviewed
  research crypto, the package `signature` field remains a shared-secret hash
  rather than a digital signature, and losing both the passphrase and the
  recovery code is unrecoverable by design.

---

## [0.7.0-beta] - 2026-08-04

Encryption at rest, using real BSR2. Everything the repository previously stored
in the clear — vault record values, biometric templates, package payloads — is
now sealed with authenticated encryption. Still zero third-party dependencies:
BSR2 is standard library only, and it is vendored rather than depended on.

This release changes stored formats and refuses some previously readable files.
See **Changed** and **Migration** below.

### Added

- `bsr2_vendor/`: BSR2 vendored **byte-identical** from
  [BrisartSecurityResearch](https://github.com/JasonBrisart/BrisartSecurityResearch)
  at commit `656d962c447b7ac69d76b717820c34ae8e56b38a` — sponge primitives,
  authenticated envelope, DRBG, and OS entropy collection. No cryptographic
  primitive is implemented in this repository.
- `tests/test_bsr2_vendor_integrity.py`: pins every vendored file by SHA-256, so
  an upstream drift or a local edit fails the suite instead of silently changing
  what ships.
- `brisart_bsr2/`: the integration layer between BSR2 and the three tools.
  - `keyring.py` — master-key wrapping. A random 32-byte master key is sealed
    under a passphrase-derived key and again under an offline recovery code, so
    unlocking costs one slow derivation per session rather than one per
    operation.
  - `envelope.py` — seal/open with length-hiding padding (8-byte length prefix,
    256-byte blocks) applied inside the authenticated plaintext.
  - `context.py` — canonical context strings binding each ciphertext to the
    object it belongs to.
  - `factors.py` — factor hashing split by input entropy.
  - `rng.py` — DRBG seeded from `secrets.token_bytes` with transparent reseeding
    at upstream's lifecycle limits.
  - `throttle.py` — `AttemptLimiter` with caller-persisted state.
  - `errors.py` — one exception family; callers never import vendor exceptions.
- Offline recovery codes: 40 characters of Crockford base32 (200 bits), shown
  once at `init`. A second full-strength path to the master key, which is the
  price of being able to recover at all.
- `LabID_Beta/identity/device_key.py`: 32-byte local device key, created on first
  use with mode `0600` via `os.open` so it is never briefly world-readable.
  Refuses to overwrite an existing key, which would orphan every sealed
  template.
- `docs/BSR2_INTEGRATION.md`: full threat model — what each protection buys, the
  KDF cost reasoning, per-tool boundaries, and residual risks.
- New tests covering round trips, tamper rejection, context binding (a template
  sealed for one identity cannot be moved to another), keyring unlock failure,
  recovery-code unlock, iteration-downgrade rejection, and legacy migration.
  Repository total is now **111 passing tests**.

### Changed

- **Minimum Python is now 3.10** (was 3.9). Vendored BSR2 uses `int | None` in
  annotations that Python evaluates at import time, so 3.9 fails to import the
  envelope module. Patching the vendored file would break byte-identical
  vendoring and the digest pin in `tests/test_bsr2_vendor_integrity.py`, so the
  floor moved instead. CI covers 3.10 through 3.13.
- **Vault record values are sealed** under the vault master key. Record shells
  (`record_id`, `kind`, `label`, timestamps) stay readable so `list` and `verify`
  work while locked — a deliberate metadata trade-off, documented rather than
  implied.
- **Biometric templates are sealed** under the device key and bound to identity
  id plus modality. Template format is now
  `brisart-identity-tools/labid-template/v2`.
- **Package payloads are sealed** under a random per-package content key, which
  is itself wrapped once per recipient. Consequence: creating a package requires
  every recipient's identity unlocked at creation time, because BSR2 is
  symmetric and there is no public-key path without a dependency.
- Factor hashing replaced unsalted single-pass SHA-256, which leaked shared
  secrets through identical digests and fell to GPU guessing. Low-entropy inputs
  now use BSR2's slow KDF; high-entropy inputs use a keyed MAC, because
  stretching them adds nothing while a fast digest on a passphrase is a real
  weakness.
- Package verification runs cheap structural checks before expensive factor
  verification, so a tampered package is rejected without paying for a
  derivation.
- `IdentityProfile`'s keyring is now built lazily, so an identity that only ever
  adopts a master key directly is no longer forced to carry and validate a
  keyring it never uses.
- Renamed `test_plaintext_vault.py` → `test_sealed_vault.py` and
  `test_plaintext_labid_flow.py` → `test_sealed_labid_flow.py`; both previously
  asserted that data was readable on disk.
- `.gitignore` now excludes `device_key.json`, `*.identity`, `*.ibp`, and runtime
  `data/` directories. A device key decrypts every template beside it.
- CI smoke job sets `IDENTITY_VAULT_PASSPHRASE` and raises its timeout, since the
  vault and package CLIs each pay a real KDF.
- README's security model rewritten: what is encrypted, and what is explicitly
  not protected.

### Security

- Every sealed object is bound to a context string, so a ciphertext cannot be
  moved between records, identities, modalities, or recipients. A moved envelope
  fails authentication instead of decrypting into the wrong slot.
- Authentication failures are uniform: modified ciphertext, wrong key, and wrong
  context are indistinguishable to the verifier and reported identically.
- Keyring iteration counts are validated on read, so a tampered header cannot
  request a cheap derivation.
- Ciphertext length no longer reveals plaintext length beyond a 256-byte bucket.
- Digest comparison is constant-time.
- **Unchanged:** the package `signature` field is still a shared-secret hash, not
  a digital signature. It detects alteration; it does not prove origin.
- **Unchanged:** BSR2 is unreviewed research crypto. Upstream's `SECURITY.md`
  says not to use it as the sole protection for credentials, identity records, or
  recovery secrets. That caveat is inherited, not softened.

### Migration

- Legacy plaintext **vaults** load and are migrated to sealed storage on first
  write.
- Legacy plaintext **templates** load, flagged
  `storage_protection: unprotected_legacy_plaintext`, and are re-sealed on next
  write.
- Pre-BSR2 **packages are refused**, not opened. Their payloads were never
  encrypted and there is no key to recover; they must be re-created.
- Expect roughly a minute per passphrase unlock, and about three minutes for
  `init` (it derives both the passphrase and recovery wrappers). The KDF is slow
  on purpose; this is not a hang.
- **Losing both the passphrase and the recovery code is unrecoverable by
  design.**

---

## [0.6.0-beta] - 2026-08-02

Video FaceID, with liveness as an enforced gate. Still zero dependencies: the
AVI container is parsed and written by hand with `struct`.

### Added

- Uncompressed AVI support in `LabID_Beta/core/video.py`: RIFF chunk walking,
  `hdrl`/`strf` stream-format parsing, 8-bit palette and 24-bit BGR frame
  decoding, bottom-up and top-down row order, per-row stride padding,
  interleaved `rec ` records, plus a writer used to generate samples and to
  prove the reader against bytes this module laid out itself.
- `probe_avi_grayscale` for reporting resolution and frame count.
- Video FaceID templates in `LabID_Beta/core/video_features.py`: key-frame
  selection, per-frame face descriptors aggregated across the clip, and
  frame-to-frame motion statistics.
- A `video` modality wired through enroll and verify, inferred automatically
  from an `.avi` extension.
- **Liveness gate.** A recording of a still photograph scores a near-perfect
  face match, so liveness is enforced as a pass/fail gate rather than blended
  into the similarity score. A static clip returns `LIVENESS_FAILED` even when
  its face score clears the threshold. `--allow-static` overrides the gate and
  reports the raw score.
- Static-recording enrollment is refused by default, so a photograph cannot be
  baked into a template and make the verification-time gate meaningless.
- `record-video` CLI command: assembles two or more same-size PGM/PNG frames
  into an AVI recording usable for enrollment or verification. Camera capture
  needs a platform-specific driver, which would mean a dependency, so the
  recording path starts from frames already on disk.
- `probe-video` CLI command.
- 4 video demo samples: a live enrollment clip, a matching clip, a
  different-subject clip that also moves, and a static photo replay.
- 18 new tests (15 codec/template/liveness, 3 end-to-end video flow),
  including an AVI assembled byte by byte inside the test so a matching bug in
  both the reader and the writer would still be caught. Repository total is now
  **91 passing tests**.

### Changed

- Verification reports carry a `liveness` block and a
  `candidate_video_sha256`, and `result` can now be `LIVENESS_FAILED`.
- The "far" video sample genuinely moves, so it exercises a face-score
  rejection instead of being stopped by the liveness gate first.
- `test_samples_are_written_to_the_requested_directory` no longer asserts an
  exact sample count, which broke on every new modality; it now checks that all
  four sample formats are present and that every file lands in the requested
  directory.
- CI smoke tests exercise video FaceID, the recording round trip, the photo
  replay rejection, and the static-enrollment refusal plus its override.

---

## [0.5.0-beta] - 2026-08-02

LabID now supports three stdlib-only biometric modalities instead of just the
original grayscale face path.

### Added

- Real PNG support in `LabID_Beta/core/png.py`: chunk parsing, CRC validation,
  zlib decompression, all five PNG scanline filters, and grayscale conversion
  for grayscale, RGB, RGBA, grayscale+alpha, and indexed images.
- Real WAV PCM support in `LabID_Beta/core/wave_tools.py`: 8/16/24/32-bit
  decode, stereo-to-mono downmix, and 16-bit mono output, all without `audioop`
  so the code still runs on Python 3.13.
- Pure-Python DSP in `LabID_Beta/core/dsp.py`: framing, Hann window, radix-2
  FFT, power spectrum, mel filterbank, DCT-II / MFCCs, RMS, zero-crossing rate,
  and autocorrelation pitch estimation.
- Voice templates and verification based on MFCC summary statistics, pitch,
  energy, and zero-crossing rate.
- Fingerprint templates and verification based on normalized intensity,
  orientation/coherence fields, and minutiae-like ridge ending / bifurcation
  proxy grids.
- Multi-modal LabID dispatch so enroll/verify now handle `face`, `voice`, and
  `fingerprint` through one CLI.
- Demo samples for all three modalities: face PGM/PNG, voice WAV, and
  fingerprint PNG.
- 4 new LabID regression/integration tests. Repository total is now 73 passing
  tests across the three suites.

### Changed

- LabID face templates now accept PNG as well as PGM.
- Verification reports now record generic candidate source hashes plus
  modality-specific image/audio hashes.
- Fingerprint uses a stricter default threshold (`0.975`) than face/voice
  (`0.94`), because its score geometry is tighter and should not be forced into
  the same threshold bucket.
- CI smoke tests now exercise face PNG, voice WAV, and fingerprint PNG flows.

---

## [0.4.0-beta] - 2026-08-02

First release where "beta" reflects the state of the code rather than a label.
Every fix below was reproduced against the previous code before being changed,
and each one has a regression test that fails without the fix.

### Fixed

**IdentityVault — duplicate records from label normalization**

Stored labels pass through `safe_label()`, which collapses internal runs of
whitespace. Lookups compared against `label.strip()`, which does not. Any label
containing a double space therefore never matched an existing record, so
duplicate detection failed open and `upsert_record` appended a new record on
every call instead of updating in place. `get_record_by_label` then raised
`KeyError` for a label that was visibly present in the file.

**IdentityVault — batch writes were not atomic**

`upsert_records` mutated the in-memory vault as it walked the batch and saved
only at the end. An invalid item at position N raised after items 0..N-1 had
already been applied, and because the save never ran the caller silently lost
that work with no indication of how far the batch got. All items are now
validated before anything is mutated. Missing `kind`, `label` or `value` fields
are also reported explicitly instead of raising `KeyError`.

**LabID — identity ids silently collapsed onto one another**

`safe_identity_id` stripped disallowed characters instead of rejecting them, so
`ja/son`, `ja son` and `ja*son` all became `jason`, and `../../etc/passwd`
became `etcpasswd`. Since the id builds the record and template filenames, two
distinct identities silently shared one record and one biometric template.
Invalid ids are now rejected with the offending characters named, and there is a
length limit.

**LabID — re-enrollment destroyed the existing template**

`enroll_identity` wrote the identity record and biometric template with no
existence check, so enrolling an id that already existed replaced both without
warning and destroyed the only stored copy of that identity's template.
Re-enrollment now fails unless `--overwrite` is passed.

**LabID — generated samples were written to the current directory**

`make-samples` wrote its PGM files into whatever directory the CLI happened to
be invoked from, which scattered artifacts and made them easy to commit by
accident. They now go to `data/samples/`.

**LabID — storage paths could not be reconfigured**

Modules imported `IDENTITY_DIR`, `TEMPLATE_DIR` and `REPORT_DIR` into their own
namespace at import time, which froze the storage location on first import.
Paths are now resolved through the settings module at call time.

**LabID — new records claimed to be updated before they existed**

`build_identity_record` called `utc_now()` separately for `created_at` and
`updated_at`. The two calls can straddle a second boundary, making a brand-new
record look like it had already been modified. Both fields now share one
timestamp.

**Identity-bound packages — digest comparisons were not constant time**

Passphrase, voice, face, fingerprint, signature, payload and custody-chain
checks all compared SHA-256 digests with `==`, which short-circuits at the first
differing character and leaks how much of a guess was correct through timing.
All of them now use `hmac.compare_digest` via `crypto.digests_equal`.

**Identity-bound packages — malformed input crashed the validators**

`verify_signature` raised `TypeError` on a package with no `signature`,
`verify_chain` raised `KeyError` on a truncated custody event, and
`identity_authorized` raised `KeyError` on a package with no
`recipient_policy`. Functions whose contract is to return a boolean now report
invalid input as invalid.

**Identity-bound packages — unopenable packages could be created**

`create_package` accepted an empty recipient list, an unknown mode, a
non-string message, and a `THRESHOLD` count outside the recipient range,
producing packages that no identity could ever open. These are now rejected at
creation time.

**Identity-bound packages — importing a module created directories**

`identity.py`, `package.py` and `audit.py` called `mkdir` at module scope, so
merely importing them left untracked `identities/`, `packages/` and `logs/`
directories in the working tree. Directories are created when something is
actually written.

**Repository — the test suites could not be run**

`IdentityVault_beta/tests` failed with `ModuleNotFoundError` from the repository
root and `ImportError: Start directory is not importable` from inside its own
directory, so the suite could not be executed at all. Package markers and a
`conftest.py` now make every suite importable from either location.

### Added

- `run_tests.py`, a single entry point that runs all three suites. The three
  application trees use different import roots, so no one `unittest discover`
  call could collect them.
- 65 regression tests across the three suites (73 total, all passing) covering
  every fix above. The repository previously had 8 tests, neither suite of which
  could actually be executed.
- GitHub Actions CI: the full suite on Python 3.9 through 3.13, a `ruff` lint
  job, and a smoke-test job that exercises the real CLI paths end to end
  (enroll, verify, refused re-enrollment, refused duplicate label, package demo)
  and fails if the tests leave artifacts in the working tree.
- `pyproject.toml` with project metadata and a `ruff` configuration selecting
  the rule families that catch real defects.
- `utc_stamp()` replaces an unused `local_stamp()` helper that returned a naive
  local timestamp.

### Notes

Storage in this beta is plaintext by design. These tools provide
identity-based authorization, integrity checking, custody tracking and audit
logging, not confidentiality. Factor hashes are unsalted single-pass SHA-256,
which is fine for a workflow demo and not a secure credential store; a
production version needs a slow salted KDF such as Argon2 or scrypt, along with
protected biometric templates and liveness detection.

