# Biometrics

Research-grade, local enrollment and verification for nineteen modalities:
voice, fingerprint, video, iris, face, periocular, ear, palmprint, finger
vein, palm vein, knuckle print, hand geometry, gait, signature, keystroke
rhythm, ECG heartbeat, DNA profiles, saliva spectra and breath recordings,
plus thirty-one experimental readers (see below), fifty in all. Enrolment checks each capture
for quality and, for camera images, for screen and print patterns; several
captures can be enrolled per modality; verification can decide on a weighted
combination of modalities; and `evaluate` measures error rates on a lab's own
captures.

The implementation uses standard-library Python for decoding, feature
extraction, matching, storage, and integration with BSR2. It does not use a
trained biometric model or a cloud recognition service.

## Supported modalities

| Modality | Input | Feature representation |
| --- | --- | --- |
| Voice | Supported PCM WAV files | Mean mel-cepstral coefficients (noise-compensated, gain-independent) and median pitch |
| Fingerprint | Supported PGM or PNG images | Coherence-weighted ridge-orientation field on a 16 x 16 grid |
| Video | BRVID grayscale frame sequences | Illumination-normalised appearance image (24 x 24), temporal median over frames |
| Iris | Supported PGM or PNG eye images | 2,048-bit iris code from the unwrapped iris ring, with a mask of the bits that can be trusted |
| Face | Supported PGM or PNG front-facing face crops | Gradient-direction descriptors for five regions: eyebrows, left eye, right eye, nose, mouth |
| Periocular | Supported PGM or PNG crops of one eye with its lids and brow | Gradient-direction descriptor on a 12 x 8 cell grid, from an area-averaged crop |
| Ear | Supported PGM or PNG side-view ear crops | Gradient-direction descriptor of the whole ear on an 8 x 12 cell grid, from an area-averaged crop |
| Palmprint | Supported PGM or PNG images of the centre of the palm | Competitive code: the dominant line direction at 32 x 32 points, with a mask |
| Finger vein | Supported PGM or PNG near-infrared finger images | Binary vein map, 96 x 40 |
| Palm vein | Supported PGM or PNG near-infrared images of the centre of the palm | Binary vein map, 64 x 64 |
| Knuckle | Supported PGM or PNG crops of one finger's middle knuckle, finger lying across | Competitive code of the crease directions, with a mask (the palmprint layout) |
| Hand geometry | Supported PGM or PNG silhouettes of a flat right hand | Four finger lengths and sixteen widths, relative to palm width |
| Gait | BRVID clips of a person walking past a still camera | Gait energy image (32 x 22 average silhouette) and stride time |
| Signature | CSV pen-tablet recording: `t_ms,x,y,pressure` | 96 time-resampled points of position, velocity and pressure, plus duration and pen lifts |
| Keystroke | CSV key timings: `key,down_ms,up_ms` | Key, hold time and key-to-key time for each of up to 64 key presses |
| DNA | CSV STR profile: `locus,allele_1,allele_2` | Allele pair at each of 23 STR loci plus Amelogenin |
| Saliva | CSV spectrum: `wavenumber_cm1,intensity` | Background-removed, standardised spectrum from 450 to 1750 cm-1 |
| Breath | CSV electronic-nose recording: `time_s` then one column per sensor | Shape of the response pattern across 4 to 32 sensors, each sensor's response fitted with its drift removed (since 1.21.0; re-enrol breath) |
| ECG | CSV single-lead recording: `time_s,ecg_mv`, 100 to 2000 Hz, 6 to 300 s | Average heartbeat (70 points, 10 ms apart) from the beats that agree with the median beat, plus mean RR interval |

### Experimental modalities

Thirty-one more readers are registered as experimental. Their thresholds are set on
synthetic people only and their weight in combined decisions is small.
They are listed by body area in `biometrics/engine/catalogue.py`:
eyebrow shape, face heat map, lip print, tongue print, teeth and bite, lip
movement, chewing pattern, scars, marks and tattoos, retina, eye-white veins, eye
movement, blink pattern, nail bed, grip pressure, toe prints, footprint,
back-of-hand and wrist veins, face pulse, pulse wave, body proportions,
posture, skin texture, heart sounds, brainwaves, bioimpedance, ear-canal
echo, body odour, skin spectrum, mouse movement and touch and swipe. The
chewing pattern (1.52.0) reads a BRVID clip of someone eating: chewing rate
and the shape of one chew, which side of the jaw works harder, how regular
the chews are and how much of the clip is pauses.

Supported input formats are narrower than all possible WAV, PNG, or video
encodings. The codec modules define the accepted variants.

A fixed-length vector makes samples compatible with the matching function.
It does not establish equal recognition quality across different resolutions,
recording durations, devices, or capture conditions.

## Matching

Each modality owns its comparison in its feature module, because the
templates have different shapes:

- Voice: Euclidean distance between the cepstral and pitch vectors, mapped
  through `exp(-distance / scale)`.
- Fingerprint: the probe's ridge-flow field is rotated (a full circle) and
  shifted to best align with the enrolled field, and the coherence-weighted
  agreement of ridge directions is returned.
- Video: the two appearance images are slid over each other by a few cells and
  the smallest root-mean-square difference is mapped through
  `exp(-distance / scale)`.
- Iris: one code is rotated against the other by up to about 34 degrees each
  way, and the score is one minus the smallest share of differing bits among
  the bits valid in both. Unrelated irises differ in about half their bits.
- Face: each region is scored separately (the best correlation over small
  shifts, searched both ways), and the overall score is their mean weighted
  by region importance and image quality, so a hidden or blurred region
  counts for less. Since 1.21.0 the crop is area-averaged and each edge
  direction is shared between two histogram bins; face templates from
  1.20.x and earlier must be enrolled again.
  `verify` prints the region scores under the face line.
- Periocular and ear: the best correlation between the enrolled descriptor
  and the probe's at shifts of up to 2 pixels. Since 1.19.0 the crop is
  shrunk by averaging each working pixel's area instead of picking one pixel
  from it, which keeps fine lines steady between captures; older ear and
  periocular templates must be enrolled again.
- Finger and palm vein: the maps are slid over each other (up to 5 pixels
  along a finger and 3 across, 3 each way for a palm), and the score is the
  mean of the two shares of vein pixels that land on or next to a vein of
  the other map.
- Palmprint and knuckle: one minus the mean angular difference of line
  directions over points valid in both, relative to the 1.5 steps unrelated
  palms average, at the best of small shifts.
- ECG: the P wave, QRS complex and T wave are aligned separately (they may
  move 30, 10 and 80 ms, because the T wave comes earlier at a faster heart
  rate), and the summed RMS difference is mapped through `exp(-0.8 x d)`.
- Hand geometry: differences of each finger measurement, scaled by its
  typical capture-to-capture spread, through `exp(-0.5 x mean)`.
- Gait: mean difference of the energy images through `exp(-d / 0.05)`,
  discounted by up to 30% for a different stride time.
- Signature: dynamic time warping of the two point sequences, through
  `exp(-cost / 0.35)`, discounted for a different duration or number of pen
  lifts. Tracing a signature at your own pace does not pass.
- Keystroke: 0 unless the same keys were typed in the same order; otherwise a
  scaled Manhattan distance of hold and key-to-key times through `exp(-d)`.
- DNA: the share of loci typed in both profiles whose genotypes agree
  exactly, needing at least 8 in common; a sex-marker mismatch caps it at
  0.5.
- Saliva: the best correlation of the two spectra over shifts of up to
  4 cm-1.
- Breath: one minus the RMS difference of the two response patterns over
  0.5; recordings from different sensor sets score 0.

Scores are similarity measurements, not identity probabilities or confidence
levels calibrated against a real-world population.

A template can hold up to five captures (`enroll --face a.pgm b.pgm c.pgm`).
Verification compares the probe with each and keeps the best score, and
`verify` says which capture it was. Each capture must match at least one of
the others at enrolment, so a capture of the wrong person is caught then.

## Deciding on several modalities

`verify` has three rules. By default every requested modality must match.
`--any-match` accepts if any one does. `--fusion` decides on a combined
score, which is printed under every rule.

Without a calibration, each modality's score becomes its distance above or
below its own threshold, scaled to -1 to +1, and the combined score is their
weighted mean, accepted at 0 or above. Weights run from 3.0 (iris,
fingerprint, DNA) down to 0.5 (saliva, breath), set by how distinctive each
modality is generally reported to be.

With `--calibration FILE`, each score becomes a log-likelihood ratio: how
much more likely that score is from the enrolled person than from someone
else, using genuine and impostor score models measured by `benchmark` or
`evaluate --calibration-out`. Independent ratios add, so two weak modalities
that both agree can outweigh one borderline strong one. One modality can add
or remove at most 8 (about 3,000 to 1), so a single over-confident model
cannot decide alone.

Modalities read from the same body part count once: face, periocular and a
face video are one source; palmprint, palm vein, hand geometry and knuckle
another;
DNA and saliva a third. Their evidence is averaged before it is combined.

`--clearance` asks for more evidence, and makes the combined decision decide:

| Level | Independent sources | Combined score needed (margins / calibrated) | Also |
| --- | --- | --- | --- |
| `standard` | 1 | 0 / 4.6 (100 to 1) | |
| `elevated` | 2 | 0.15 / 9.2 (10,000 to 1) | no source below -0.5 / -4 |
| `high` | 3 | 0.30 / 13.8 (1,000,000 to 1) | one of iris, fingerprint, finger vein, palm vein, DNA or face; no source below -0.25 / -2 |

Each unmet requirement is printed in words and kept in the report. These
levels are this tool's policy, not an assurance level from any standard. A
failed video liveness check or a flagged presentation attack rejects the
whole verification under fusion at any level.

## Repeated attempts and replayed probes

Every `verify`, on the command line and in the desktop, is counted per
identity, and counted before it is judged: the attempt is written down as a
failure first and erased if it matches. Five attempts without a match within
15 minutes lock that identity out for 15 minutes; the sixth is refused. Each
further lockout before a successful verification doubles, up to a day. A
successful verification clears the count. `python cli.py biometrics unlock
<id>` clears a lockout and asks for the keyring passphrase. Because the count
comes first, starting many verifications at once, or stopping one after it
has printed its score, gains nothing: this limits guessing and hill-climbing
(nudging a probe and keeping changes that raise the score). The count lives in
`data/verification_attempts.json`, guarded by a lock file beside it. A damaged
file, a time or count in it that is not a number, or a lock that cannot be
taken locks the identity until `unlock` rather than silently starting over.

`--reject-replays`, always on at `elevated` and `high` clearance, refuses:

- a probe file presented before for that identity (the tool remembers a
  keyed fingerprint of the last 200 probe files, never the files);
- a probe whose features equal a stored enrolment capture's, or that scores
  0.998 or more against it. In the synthetic trials two different captures of
  one person scored at most 0.9949 against each other, and a stored capture
  with one brightness step added, a few samples nudged or the decimals of a
  table nudged in the seventh place scored 0.9990 or more. DNA is exempt: one
  person's allele calls repeat. Face and finger vein are refused only for an
  exact copy, because their genuine recaptures scored 0.99987 and 0.9976,
  too close to an altered copy for a line to separate them (KI-055).

At `elevated` and `high` clearance the checks the level relies on cannot be
loosened: `--allow-static`, `--skip-attack-check` and a `--threshold` below a
modality's default are refused. A score that is not a number from 0 to 1 is
refused at every level.

Someone with write access to the data folder can delete the count; this
protects the tool's own entry points, not the files. The desktop counts and
locks out, but does not offer clearance levels or replay refusal (KI-031,
KI-034).

## Trying to fool the readers

`python cli.py biometrics spoof-trials` plays the part of someone holding a
captured sample. For each modality it makes synthetic people and then tries:
the enrolled capture presented again, and copies of it altered a little more
each time (brightness steps and noise for pictures and video, nudged samples
and gain for audio, nudged numbers for tables); a blend of two people
presented against each of them; an empty probe; a capture of another
modality in the same file type; and, for the screened camera modalities, a
screen replay, a halftone print, a wide-spacing grid, and a grid over only a
quarter of an enlarged picture. It also checks that no genuine recapture is
refused as a replay, that no score leaves 0 to 1, and that a capture scores
at least 0.999 against itself.

Findings come in two kinds. A **defect** is a trial that must never succeed
and makes the command exit 1: an exact or barely altered replay that is not
refused, a genuine capture refused as a replay, an empty or foreign probe that
matches, a screen attack the screen misses. A **measurement** is a number to
read and not a fault: the zero-effort false-accept rate, how many blends score
above the threshold, and the smallest alteration that still passes as a fresh
capture. `--modalities`, `--people` (default 6), `--captures` (default 3),
`--seed`, `--workers` and `--report-json` are available. Everything is
synthetic: a clean run shows the code handles these tricks on generated data,
not that a real camera or scanner is hard to fool (KI-036, KI-055, KI-056).

## Fuzzing the readers and matchers

`python cli.py biometrics fuzz` damages a valid synthetic capture of every
modality in the ways files really get damaged or tampered with -- flipped
bits, truncation, inserted and deleted bytes, overwritten blocks, huge or
negative header sizes, NaN, infinity and text in CSV cells, random bytes --
and feeds each to the reader, the capture checks and the attack screen. It
also gives every `compare()` templates with NaN, infinity, huge values,
text, `None` and the wrong length. Anything that fails other than with an
ordinary refusal, returns non-finite numbers or the wrong length, lets a
malformed template score above 0, or takes longer than `--time-limit`
(5 s) is a finding, listed with its case number so `--seed` replays it.
`--iterations` (default 200 per modality) and `--report-json` are also
available; the command exits 1 when there are findings.

## Capture checks at enrolment

Before a template is made, each capture is checked:

- Images: at least 32 pixels a side, a grey-level spread of at least 8,
  at most 25% of pixels pure black or white, and, for iris, face, ear,
  palmprint and periocular, enough sharpness (how much detail a further
  5 x 5 blur would remove).
- Voice: at least 0.5 s, loud enough, and almost no clipped samples.
- Video and gait: at least 4 frames with visible contrast.

Signature, keystroke, DNA, saliva, breath and ECG files are checked by their
own readers instead. `--allow-low-quality` enrols a capture anyway, and
`python cli.py biometrics quality --face f.pgm ...` runs the checks without
enrolling.

Camera images of the iris, face, ear, palmprint, periocular, finger vein,
palm vein and knuckle are also screened for the regular grid that a phone or monitor
screen, or a halftone print, leaves in a photo of it. A flagged capture is
refused at enrolment, and a flagged probe scores 0 at verification.
`--skip-attack-check` turns the screen off. This is a heuristic: a
high-resolution print, a mask or a patterned contact lens leaves no such
grid and passes (KI-021).

## Measuring error rates on your own captures

`python cli.py biometrics evaluate <modality> <folder>` reads a folder with
one sub-folder per person, each holding that person's captures. It compares
every pair of captures, reports the false accept and false reject rates at
the current threshold, the equal-error rate, and the lowest threshold that
keeps false accepts at or below `--target-far` (default 1%).
`--curve-csv` writes the rates at every 0.01 of threshold, `--report-json`
the whole report, and `--calibration-out` adds the modality's score models
to a calibration file for `verify --calibration`. Use captures from separate
sessions; frames from one sitting make the numbers look better than real use.

## Making a synthetic test data set

`python cli.py biometrics make-dataset <new folder>` writes synthetic people
for all nineteen modalities, or the ones named with `--modalities`, in the
layout `evaluate` reads:

```
<folder>/manifest.json
<folder>/<modality>/person-001/capture-1.<ext>   capture 1 is the clean one
<folder>/<modality>/person-001/capture-2.<ext>   later captures vary
<folder>/attacks/<modality>/person-001/screen_replay-2.pgm
<folder>/attacks/<modality>/person-001/halftone_print-2.pgm
```

`python cli.py biometrics evaluate face <folder>/face` then measures face on
it. The attack images, for iris, face, ear, palmprint, periocular, finger vein
and palm vein, sit in their own tree so they never count as genuine; pass
them to `quality` or `verify` to test the attack screen. `--people` (default
10, up to 1,000), `--captures` (3, from 2 to 20), `--seed` and `--no-attacks`
set the size and content. The folder must be new or empty.

Every person has their own traits, drawn from the seed: an eye's iris
texture, a face's layout, a finger's core, delta and ridge flow, a voice's
pitch and formants, and so on. Later captures vary the way a second sitting
does: the head turns, the finger lands elsewhere, the light changes, the
voice drifts slightly. The same tool version and seed write the same bytes,
so a lab can share a seed instead of the files. `manifest.json` lists every
file with its person, capture, kind, size and SHA-256, and
`python cli.py biometrics check-dataset <folder>` re-checks them, exiting 1
if anything is missing or changed.

The data is synthetic. It is for testing software, settings and workflows,
and for comparing one release with another; it says nothing about how the
tool performs on real people. Fingerprint captures turn at most 6 degrees and
video framing moves at most 2 pixels, less than real sensors see (KI-032).

## Benchmarking on synthetic people

`python cli.py biometrics benchmark` generates synthetic people with varied
repeat captures and measures, on people the calibration never saw:

- each modality alone: false accepts and rejects at the default threshold,
  the equal-error rate, and the share of genuine attempts accepted at
  `--target-far` (default 0.1%);
- every decision rule together: all-must-match, any-may-match, the margin
  score, the calibrated score at each clearance level, and the calibrated
  score at a threshold picked for the target;
- the attack screen, for camera modalities: the share of synthetic screen
  replays and halftone prints it misses, and of genuine captures it flags.

Every rate is shown as errors/attempts with a 95% upper bound, and the
summary says when there are too few impostor attempts to show the target
rate. `--modalities` picks any of the nineteen; the default is the six fast
record and hand modalities. The benchmark makes the same people as
`make-dataset` with the same seed. Images and gait take about a second per
capture. `--people` (20), `--captures` (3), `--seed`, `--no-attacks`,
`--report-json` and `--calibration-out` are also available.

The benchmark checks the software and compares settings. Synthetic people
are not real people, so its rates are not the rates of a deployment; measure
those with `evaluate` on real captures.

Default acceptance thresholds come from
`biometrics/engine/modalities.py`. Each module's score mapping was calibrated
so that the default threshold sits near a 1% impostor-acceptance point on
synthetic development data; that calibration must be repeated on the real
capture device before the thresholds are relied upon. The extractors and
modality registry are authoritative for current vector dimensions and
thresholds.

Malformed, non-finite, or evidence-free templates score 0.0. Verification
rejects thresholds outside (0, 1].

Templates enrolled with an earlier extractor have a different length.
Verification reports that the stored template cannot be compared and asks for
that modality to be enrolled again.

## Fingerprint template

Fingerprint extraction resizes input to the dimensions defined in
`biometrics/features/fingerprint_features.py`:

- `TARGET_WIDTH = 128`
- `TARGET_HEIGHT = 128`
- `GRID_SIZE = 16` (8 x 8 pixel blocks).
- Two values per grid cell: `(cos 2t, sin 2t)` of the ridge orientation `t`,
  scaled by how coherent the ridges are there.
- Feature-vector length: 512.

The template stores ridge flow only; it does not detect minutiae, so it
separates fingers by their overall pattern and is weaker for fingers of the
same pattern class with similar layouts.

`biometrics/config/settings.py` also defines `TEMPLATE_WIDTH`,
`TEMPLATE_HEIGHT`, `GRID_SIZE`, and `DEFAULT_THRESHOLD` (64x64, 8, 0.94).
Nothing reads them, so changing them has no effect on extraction or matching.

## Voice template

Voice extraction pre-emphasises the recording, cuts it into 32 ms windowed
frames, applies an FFT, subtracts stationary noise measured in the recording's
pauses, pools the spectrum into 24 mel bands, and keeps cepstral coefficients 1
to 12 averaged over the speech frames plus the median pitch. Feature-vector
length: 13. `biometrics/codecs/dsp.py` provides the signal processing.

## Video features and motion checks

Video extraction reduces each sampled frame to 48 x 48, applies gamma
compression, a difference-of-Gaussians band-pass and contrast equalisation so
that lighting and exposure changes largely cancel, pools the result to 24 x 24,
and takes the per-pixel median over the sampled frames:

- 576 appearance values; motion is not part of the template.
- Feature-vector length: 576.

`MAX_FRAMES_SAMPLED` controls frame subsampling separately from vector length.
The supplied extractor samples at most 12 frames for feature extraction.

Enrollment and verification also use a video motion-presence gate unless
`--allow-static` is supplied.

This gate measures frame-to-frame pixel changes and requires localised change
that stands above the clip's sensor noise after overall brightness changes are
removed, so a still photograph with sensor noise or a flickering light does not
count as motion. It is not proof that the capture depicts a live person and is
not general anti-spoofing. Replayed video, moving photographs, synthetic
motion, and other moving inputs are outside what this check can reliably
distinguish. A subject who is completely still for the whole clip, without
blinking or speaking, may be refused.

The default motion threshold has not been calibrated against representative
real-camera data. Voice and fingerprint matching do not provide equivalent
liveness checks.

## Photos, cameras and scanners

Image modalities read files by their content: baseline and progressive JPEG
(with the phone's EXIF rotation applied); PNG of any colour type and depth,
interlaced or not; BMP, uncompressed or RLE; Netpbm (grayscale,
black-and-white and colour PPM); and TIFF: the first image, in strips or
tiles, chunky or separate planes, uncompressed, PackBits, LZW or Deflate,
bilevel, grayscale, palette, RGB, RGBA or CMYK, 8 or 16 bits per sample, with
or without the horizontal predictor, turned upright by its orientation tag.
JPEG-compressed, fax-compressed and YCbCr TIFF are refused. Colour becomes
grayscale with the BT.601 weights, 16-bit samples are rounded to 8 bits, and
transparent pixels (PNG alpha or tRNS, TIFF alpha) are shown over white.
A photo can be passed straight to `enroll` or `verify`, but matchers expect a
crop of the feature, so for a whole-scene photo use `import-image` first:

```text
python cli.py biometrics import-image phone.jpg face.pgm --crop 820,410,900,900 --max-side 256
```

`--crop` is in the original photo's pixels as a viewer shows it upright.
Large JPEGs are decoded at 1/2, 1/4 or 1/8 size (`--max-decode-pixels`), which
takes seconds instead of minutes in pure Python. Progressive JPEG is read
too; WebP and HEIC are not, so save those as JPEG, PNG or BMP first.

`capture OUT --camera http://...` takes a still from a network camera's
snapshot or Motion-JPEG URL after letting exposure settle for `--skip`
frames; `--clip SECONDS` records a BRVID002 clip for video and gait, tagged
with `--spectrum`. Any other camera -- USB, infrared, depth, machine-vision,
vendor SDK -- is connected on the lab's side through the Brisart Stream:
the lab's own program writes frame records in the camera's own pixel format
(YUV, Bayer, RGB/BGR, 16-bit, JPEG and more) and `capture` reads them with
`--stream FILE`, `--stream -`, `--stream tcp://HOST:PORT` or
`--stream listen://127.0.0.1:PORT`. Scanners, card readers and sensors use
the same stream with `scan`, `read-card`, `record`, `badge link` and
`verify`; see [hardware/README.md](../hardware/README.md). `import-video` converts a
Motion-JPEG AVI file, or a folder of numbered still images, to BRVID002.
`devices` lists the built-in connectors and serial ports.
`capture OUT --from-folder DIR` waits for the next image a scanner's own
software saves to a folder.

Barcode and QR scanners work in keyboard mode with no setup (`--port stdin`)
or on a serial port (`--port COM3`). `badge link ID --port stdin` links a
scanned badge to an identity, and `verify --badge-port stdin --face probe.pgm`
looks the identity up from the badge before checking biometrics. Badge codes
are stored only as keyed hashes in `data/badges.json`; a badge chooses who is
being checked and never verifies anyone by itself. Deleting an identity
removes its badges.

## Capturing each biometric

Every biometric has a capture plan (`biometrics/capture/plans.py`): what
the person does, the device, the connector Identity Tools drives, and what
the capture must contain. `record OUT --modality NAME` runs the plan
(`biometrics/capture/acquire.py`) and keeps the file only if the
modality's reader and the quality checks accept it; `--how` prints the
plan. The desktop's Hardware tab has the same thing as **Capture
Biometric...**.

| Method | Biometrics | How Identity Tools captures it |
| --- | --- | --- |
| Picture | face, ears, iris, fingerprints, veins, prints and the other images | Several frames from the camera or reader; the sharpest is kept; near-infrared and thermal plans refuse frames of another spectrum |
| Clip | face video, gait, blinks, eye and lip movement, chewing, face pulse | Seconds x frames a second from the camera, with its timestamps |
| Recording | EEG, pulse wave, ECG, grip pressure, breath, body odour, touch | The sensor driver for the device (OpenBCI Cyton for EEG, lines of numbers for the rest); length and sample rate checked |
| Sweep | bioimpedance, skin spectrum, saliva | The instrument's scan, read until it ends |
| Sound | voice, heart sounds, ear-canal echo | The computer's sound input; the ear echo plays clicks while recording |
| On screen | mouse movement, signature, typing rhythm | Recorded in the Capture Biometric window itself |
| Import | DNA | The genetic analyser's STR export, checked by the reader |

`connection-trials` runs mock device sessions through each biometric's
driver and boundary checks (`biometrics/capture/connection_trials.py`):
90% are correct links with everyday noise (data in random-sized pieces,
start-up banners, mixed line ends and separators), which must deliver the
exact data sent; 10% are broken links (a cable pulled mid-record, the
wrong record type, a silent or frozen device, the wrong camera spectrum,
the wrong number of values, a muted microphone, a corrupt export), which
must be refused. It reports, per biometric, the share of trials that
connected and any wrong outcome, and exits with code 1 if a biometric
connects in less than `--min-rate` (0.8) or takes wrong data. Use
`--workers` to spread a long run over the processor's cores:

```text
python cli.py biometrics connection-trials --trials 1000000 --workers 12
```

The drivers are described in [hardware/README.md](../hardware/README.md).
They follow the devices' published formats but have not been run against
physical devices here.

## Live identification

`engine/live_identify.py` scores the face inside each box of a camera frame
against the face template of every enrolled identity and automatic profile,
through `verification.verify_modality` -- the same template opening,
photo/screen screen, replay refusal and threshold as `verify`. A wide frame
has three boxes side by side (the middle one is the guide box that faces
are enrolled from); a 4:3 frame has three smaller ones. A box is identified
only when it shows face-like detail, so up to three people are identified
at once, each on their own. When one profile best matches two boxes, only
the higher-scoring box keeps it. Results come back best first with a
whole-number percentage, and each box's decision is a match, no match, too
close to call (two passing scores within 0.03), or nothing enrolled. The
desktop's Hardware > Live View draws each person's box in that profile's
own colour. `identify_people` is given the boxes: Live View's own face finder
supplies one per face (see "Finding faces by their eyes"), and called without
boxes it uses the three fixed ones; the
percentage is the matcher's similarity, not a probability, and 1:N
identification makes a wrong match more likely as more people are enrolled.

## Finding faces by their eyes

Live View finds the faces in each picture with `engine/face_detector.py`. It replaces the search 1.57.0 and earlier used -- a fixed
skin-colour range, then blobs, then eyes inside them -- which found none of the two darkest drawn skin tones and lost faces against wood- or
sand-coloured backdrops (KI-053). The new one looks for what every face has, whatever its colour: two iris-sized spots on one level, with
skin between and round them, cheeks and a forehead of one brightness, a nose bridge about the skin's own brightness, and, at a glance, a brow
line and a mouth. It does this on a pyramid of reduced pictures, so a face of 16 to 300 px between the eyes is found at the size it is; it
checks colour only on the candidate's own forehead and cheeks (skin-like, redder than yellow, one chromaticity -- true for every skin tone and
not for a blue wall, cream bedding or blond hair); it checks the ring round each eye is skin or the white of the eye; and it puts each eye on
its iris at full resolution, so the eyes are usually within a pixel or two and the box built on them sits on the face.

One face can make several pairs -- its eyes, the two sides of its hair, the frame of its glasses, its nostrils, its mouth corners, one eye and
a spot beside it -- so choosing among them is where most of the work is: a pair that encloses a narrower one is the hair (and is removed when it
has no irises of its own); a small pair inside a strong bigger one is the frame of glasses; and where pairs share a feature, the one whose two
irises are real and alike wins. Live View searches in full about every 0.8 s and follows the known eyes in between (7 to 44 ms; a full search is 200 to 700 ms), searching again at
once when one is lost.

On drawn faces it found 146 of 150 (1.57.0: 77, none of the two darkest tones) with the eyes 0.8 px out on average (2.1); on a harder set of
150 drawn people (beards, glasses, bald heads, eight backdrops, two people side by side, 1280-wide pictures) it found 100 (67%; 1.57.0: 44%). It
also gave more wrong boxes on that set (80 against 15), nearly all of them a wrong pair on a face it had missed, and a drawn textured hand is
called a face: watch the Automatic Profiles window while trying it on real people. These are drawn faces, not a camera (KI-066).

## Typing profile: whose typing is this, whatever they type

The fixed-phrase keystroke reader (above) needs the same words every time. `engine/typing_profile.py` learns from free text, a few hundred
keystrokes at a time, and gets surer the longer someone types. A profile keeps running statistics -- never the text and never the order of keys --
of how long each key is held, how long it takes to get from one key to the next (for the commonest letter pairs and for every pair of fingers on
a QWERTY keyboard), how fast and steadily a person types and how often they correct. Each stretch of 100 keystrokes is compared with every profile
and the evidence adds up (older stretches count a little less); the answer is "probably Ana", "unsure", or "not like any profile" (a stranger's
typing fits none of them well). If the last three stretches name a different profile with at least 99 percent, the old evidence is replaced by
theirs, so a change of typist is followed in a few hundred keys instead of not at all.

The Typing profile window (Hardware > Live View > Typing profile...) records the keys of its own text box only, says so on screen, and keeps no text;
Learn adds to a chosen profile (or makes one from a name) and saves as it goes and when paused; Identify says whose it is. The same works on a
recording a lab made: `biometrics typing learn ID FILE`, `typing identify FILE`, `typing show ID` (a `key,down_ms,up_ms` file; all ask for the
passphrase). It does not listen to other programs, by design. On simulated typists the answer was right 96 to 100 percent of the time from 200
keystrokes; it has never seen a person (KI-068), and it can be copied by a program that replays the timings: it is a soft signal, not a lock.

## Appearance traits, height and a weight guess

Besides the fifty biometrics, Live View can read a person's *look* from the camera
(`engine/appearance.py`) and keep it on their profile (`engine/trait_history.py`). These are **soft
biometrics**: eye colour, hair colour and length, facial hair, glasses, a smile and whether teeth show (and
their shade), earrings, a nose ring, freckles and moles, the width of the face, and -- from a hand the hand
finder found -- how long the nails are and whether there is ink on the palm. With the camera's height, tilt and
field of view set, also how tall a standing person is. Many change in a week (hair, beard, glasses, earrings,
nails) and none separates two people the way a fingerprint does, so they are read with a confidence, kept as a history,
and used to **describe** a person and narrow a search, never to decide who they are. They are switched on with
`biometrics traits read on` or the "Read appearance" box in Live View, and are off until a lab turns them on.

Every reading is placed from the two eyes, with the distance between the pupils as the unit. The person's own
forehead and cheeks are the skin reference, so hair, beard and jewellery are "unlike this person's skin" whatever their skin tone
(a fixed skin-colour range would call blond hair skin), and the white of the eye is the white reference: its colour
corrects a warm or cool light and its brightness corrects a dim or bright one before any colour is named. A trait is read only when the face
has enough pixels -- about 60 px between the eyes for the colour of the iris, about 40 for the lips, teeth, earrings, a nose
ring and freckles -- and is reported *unavailable, with the reason* below that, not guessed.

What is **not** read: breasts, buttocks, the abdomen or any bare body area. Measuring a person's body under or in place of their clothes is
not something this tool does, and the body-shape and posture biometrics remain file-based silhouettes.

**History and comparison.** Each profile keeps one sealed attachment of observations (`appearance-traits.json`, sealed like a template and
not listed as a picture), the weight and height a person has told the tool, and its weight guesses. The *aggregate* is the value the evidence
agrees on with how much of it agrees, how many observations, and a number's spread; recent observations count more for traits that change
(half-life 30 days), so a dyed head of hair is described by the new colour once it has been seen enough, while eye colour is not affected by age. A
fresh look is compared with a profile's aggregate to a score from 0 to 1: eye colour, height and face width count most, hair, facial hair, glasses,
earrings and freckles count little, a smile and teeth showing count for nothing. Live View shows that score beside a face as "look vs profile"; it never
changes a decision.

**Height** is geometry, not a guess from the size of a head: the distance to the face comes from the pixels between the eyes against a typical 63 mm, the
direction from where the eyes sit in the picture, and the camera's height, tilt and field of view (`biometrics traits calibrate --camera-height-cm 150
--pitch-deg 8 --vfov-deg 50`) turn that into the eyes' height above the floor; a standing person is 11.5 cm taller than that. It assumes a standing
person facing the camera, refuses when the eyes are under 24 px apart (at 1280 x 720 with a 50 degree lens, a person beyond about 2.6 m), and states its
uncertainty -- 4 to 5 cm, because it allows for the tilt being a degree and the camera height 1.5 cm out (KI-065).

**Weight is a guess, and is labelled as one.** A camera cannot see weight. Until profiles teach the tool otherwise it is a population prior from the height
alone (about 81 kg give or take 15 at 1.75 m, the same for everyone of that height). Tell the tool a real weight and, if you like, a real height
(`biometrics traits tell Ana --weight-kg 72 --height-cm 176`) and it learns from **all** the profiles together: with eight or more profiles told a weight, a
ridge regression on height and face width replaces the prior and its leave-one-out error, widened for a person unlike the fitted ones and cut with Student's t,
is the interval given; with five or more told a height, it also learns how far the camera's height reading runs from the truth and corrects for it. The more
profiles, and the more observations of each, the better the guess and the narrower its interval; the guess history shows how it moved, and once a true weight
is told `traits show` says how far the guesses were out. Only numbers cross profiles (height, face width, weight), never another profile's pictures. On a
*simulated* population built to contain the relationship, the mean error fell from about 9.5 kg (prior) to 5.9 kg with 8 profiles, 5.2 with 20 and 4.9 with 80,
and the stated 90 percent interval held 89 to 90 percent of the time on average -- but only 71 to 85 percent in the worst tenth of training sets, so a small
fit can be badly wrong about strangers without knowing it. That shows the method works, not that a real face's width says much about a real person's weight
(KI-064). A weight is health information: it is sealed with the keyring like a template and is never used to refuse anyone.

    biometrics traits read on
    biometrics traits calibrate --camera-height-cm 150 --pitch-deg 8 --vfov-deg 50
    biometrics traits show Ana
    biometrics traits tell Ana --weight-kg 72 --height-cm 176 --trait eye_colour=hazel
    biometrics traits learn

On drawn heads and hands (flat colour, with noise, a colour cast, dim or bright light, or a blur added; twelve scenes at each of three sizes) every trait was
right with the eyes 42, 55 and 90 px apart under noise of 16 levels, a warm or cool cast and dim or bright light, and across 315 combinations of eye colour,
hair colour, hair length and three skin tones eye colour and hair colour were right 315 times each. What failed was what a blur removes: the nose ring at every
size, earrings and freckles at 42 px. These are drawn faces, not a camera: how often any reading is wrong on real video is unmeasured (KI-063), and the hand
traits (nails, ink) are weak readings of a palm-side view.

## Hands in Live View

With Hand shape or Palm print ticked under Scan for, Live View finds the hands
in the camera picture as well as the faces (`engine/hand_finder.py`). A hand is
skin colour round a palm with at least three separate fingers on one side; the
faces being followed are left out first, so a face, neck or shoulder is never a
hand, and a fist, a hand with the fingers together, an arm and a sleeve are not
found. Each hand gets a number ("hand 1"), a thin ring on the palm, a line to
each fingertip and a name tag, and is followed as it moves; a hand that leaves
is held for a moment and then let go.

Each hand is read two ways: its silhouette (turned so the fingers point up, and
mirrored if the thumb is on the right, so a left and a right hand give the same
shape) by the hand-shape reader, and the centre of its palm by the palm-print
reader. The two readings for a profile are combined, so one good reading cannot
carry a clearly wrong one. The tag then says "Ana Lopez's hand 72%" when a
profile matches, red "unknown" when none does, amber "not sure" when two are
about equally close, and grey while it waits or with the reason it cannot read
the hand ("come closer", "spread the hand open", "thumb not showing").

A hand also has a place: one beside a face (within about three face widths and
clearly nearer it than any other face) is that face's hand. When a hand matches
nobody but the face beside it matched a profile, the tag says "(by position)",
with no percentage, because nothing about the hand itself said so. When the
hand matches one profile and the face beside it another, the tag says so and
nothing is saved from it.

While a vault is open a hand is added to a profile that already exists -- never
a new one: every reading if the hand matched by its print, and only the reading
the profile does not have yet if it is only beside the face. Show an open hand,
palm to the camera, fingers spread and thumb out, within about half a metre of a
720p camera.

On drawn hands (ten people, three turns, places and distances each) the finder
read all 30 pictures with the fingers' direction right to within 1 degree; the
palm print matched the same hand in 29 of 30 comparisons and a different hand in
3 of 405; the hand shape matched the same hand in 30 of 30 and a different hand
in none of 405; the two combined, as Live View decides, matched the same hand in
29 of 30 and a different hand in none of 405. These are drawn hands from the same
model the readers' own samples come from, never a real camera or a real hand
(KI-060). Live View cannot tell a palm from the back of a hand (KI-061), and
palm prints read from the camera were compared only with each other, not with
palms from a scanner or file (KI-062).

Live View no longer treats a face part whose features are merely very close to
the stored capture's as a replay: the next frame of a still subject differs
from the last only by sensor noise, and one such frame scored 0.9977 against the
last, just under the 0.998 line `verify` uses (1.54.0 applied that line to Live
View as well). A frame whose features are exactly the stored capture's is still
refused; a hand is never checked for replays. `verify` itself is unchanged.

## Automatic profiles

`engine/auto_profiles.py` sorts unlabelled captures into profiles. Which
biometric a file holds comes from its suffix and, because many biometrics
are read from the same kind of file, from a word in its name or in the two
folders above it: `Ana/iris/1.png` is an iris, `Ana/fingerprints/r1.png` a
fingerprint, `Ana/Palm Vein/2.bmp` a palm vein, `Ana/keystroke.csv`
keystroke timings. Photos without such a word are faces (or the image
modality chosen), WAV files voice and `.brvid` clips video; CSV recordings
need the word.

Within each biometric it joins the files (and the profiles) whose average
similarity, every member against every member, stays at or above a grouping
threshold; profiles are never joined together. Files that match a profile
are filed under it; with automatic profile making on, each remaining person
becomes a new profile `auto-0001` "Profile 1", `auto-0002` "Profile 2", and
so on. Different biometrics have nothing in common to compare, so they are
linked into one profile only through a person's folder, with "one folder per
person" chosen; modality sub-folders (`Ana/iris`, `Ana/voice`) count as
Ana's folder. Files too close to two profiles are left unsure; a person's
folder that matches two profiles is a conflict; neither is filed.

Profiles get stronger as more of a person's captures are taken in:
`enrollment.add_captures()` adds matched files to the existing template,
after the usual capture checks, only when they match the template's first
(enrolment) capture -- never one added later -- so a profile cannot drift
step by step towards someone else. The first capture always stays, and the
newest others fill the remaining places up to five.

`engine/profile_storage.py` keeps what the user allowed: automatic profiles
on or off (off until turned on, after a notice), asking before saving,
strengthening, one folder per person, syncing linked folders when the
keyring is unlocked, the storage folder (`data/auto_profiles` unless
chosen), the linked folders, and the profiles whose storing is off.
Automatic profiles are kept in their own store in the storage folder.
Turning automatic profiles off, or storing off for one person, stops new
data being written and deletes nothing. A sync reads only linked files it
has not taken in before (recognised by their contents).

    biometrics auto-profiles captures/ --create --by-folder --dry-run
    biometrics auto-profiles captures/ --create --by-folder --strengthen
    biometrics auto-profiles --purge

In the desktop there is no automatic-profiles switch: Live View enrols
every face it follows while a vault is unlocked (see gui/widgets/live_view.py).
`auto-profiles --purge` deletes every automatic profile.

On synthetic people (sample_generator), four to ten people with three or
four captures each were grouped with no person split and no two people
mixed, for face, voice and video; three people's face, iris and fingerprint
folders were linked into three profiles. Face groups at 0.85 rather than its
0.93 verification threshold, which split people. These thresholds have not
been checked on real people. Automatic profiles store biometric templates of
whoever is in the files or in front of the camera, so use them only where
the people involved have agreed to it.

## Pictures on a profile

A profile can hold the pictures behind its templates, sealed with the same
keyring master key as the templates, so they are encrypted on disk and open
only while the keyring is unlocked. They are stored as attachments inside the
profile's own record file: `data/identities/<id>.json` for an enrolled
identity, `data/auto_profiles/profiles/<id>.json` (or the folder chosen for
automatic profiles) for a "Profile N". `data` is relative to the folder the
program is started from. Your original files are never moved, changed or
deleted.

What keeps a picture: **Live View** keeps the crops of every face it follows
(it always has). Since 1.55.0 **`enroll`** (command line and desktop) can keep
the pictures among the files it is given, and **automatic profiles** can keep
the photos they file, whether the profile is new or existing (a paused
profile keeps nothing). Like every switch in automatic profiles it is **off
until a lab turns it on**: the `keep_pictures` setting, which is the "Keep a
sealed copy of each photo" box in the Automatic Profiles window. It covers
the desktop's Enroll and automatic profiles; on the command line
`--keep-pictures` keeps them for one `enroll` or `auto-profiles` and
`--no-keep-pictures` does not even when the setting is on. Turning it off
stops new pictures being kept and deletes nothing. A profile keeps at most 40
pictures per part (the oldest are dropped), a picture above 2 MiB is not
kept, and one profile holds at most 64 MiB of pictures; the same picture is
never kept twice for a part. What was left out is reported in words.

What you see: the desktop's **Photos window**. Double-click a profile (on the
Biometrics tab, or in the Automatic Profiles window) and it opens with the
profile's name in its title. Each part the profile has pictures of is a
folder with its count; double-click it to list its pictures numbered in the
order they were taken -- `ear-1`, `ear-2`, `ear-3` -- and select one to see it
(the keyring must be unlocked). Export writes the pictures, opened, as
`<folder>/<profile name>/<part>/<part>-<n>.<ext>`, with nothing else beside
them. Exported files are **not** encrypted; export refuses a folder that
already holds the profile's folder with something in it. The same from the
command line:

    biometrics photos list Ana
    biometrics photos export Ana pictures_out --part ear

A profile is found by id or exact name. `photos list` does not need the
passphrase; `photos export` does. The numbers are worked out from the order
each time, so nothing is renamed and a number moves up when an older picture
goes. When an automatic profile is merged into an enrolled person, its
pictures go with it and fall into place by capture time.

Limits worth knowing: the pictures live inside the record file, which every
verify and identify loads whole, so a profile with many large pictures loads
more slowly (KI-058); the part, the number of pictures and the time each was
taken are stored in the clear, only the picture is encrypted; and the
camera's own pictures from before 1.55.0, and those Live View still makes,
are listed before the newer ones in slot order, which is not exact capture
order (KI-059). Pictures of people are sensitive: keep them only where the
people involved have agreed to it.

## Face unlock for the vault

`engine/biometric_unlock.py` lets one enrolled person open a vault by
looking at the camera. Setting it up needs the vault unlocked with its
passphrase and the biometrics keyring unlocked; the vault's master key is
then sealed under the biometrics master key, bound to that vault and that
person, in `data/face_unlock.json`. Unlocking needs the biometrics keyring
unlocked too, and then three camera checks in a row in which that person --
and nobody else too close to call -- matches with at least 0.02 to spare
over the face threshold, from a picture that changes between checks.

A face is not a secret. A good photo, video or mask of the person can pass
the camera checks; the photo/screen screen only catches regular screen and
print patterns. What protects the vault on disk is still the passphrase,
through the biometrics keyring: without it the sealed copy cannot be
opened. Face unlock saves typing the vault passphrase; the passphrase and
recovery code keep working, and it can be turned off at any time.

## Iris, face and periocular input

Iris images should show one open eye, roughly centred, with the pupil as the
darkest region. Real iris systems photograph the eye in near-infrared light;
under ordinary light, dark irises show little texture and matching will be
weak. Eyelids, lashes and reflections are masked out, but an eye that is
mostly closed is refused.

Face images must already be cropped to the face: front-facing, eyes level,
the face filling the frame, as the synthetic samples are. There is no face
detection or alignment step (KI-022).

Both are screened for screen and print patterns (above), which does not
stop every reproduction (KI-021). Match thresholds are calibrated on
synthetic samples only (KI-013).

Periocular crops show one eye with its lids, crease, brow and the skin
around it, upright, about twice as wide as tall, brow at the top. Left and
right eyes are different templates. Periocular was the least accurate camera
modality on synthetic data before 1.19.0 (KI-027); use it beside others
until it has been measured on real crops.

## Finger and palm vein input

- Finger vein: a near-infrared image of one finger lying left to right,
  cropped inside the finger's outline, as a vein scanner's guide produces.
- Palm vein: a near-infrared image of the square centre of the palm.

Under ordinary light veins barely show, and the image is refused as having
too little vein structure. There is no finger or hand detection, and
rotation is not searched.

## Knuckle input

A crop of one finger's middle joint seen from the back of the hand, finger
lying left to right, the joint creases in the middle, 1 to 2.2 times wider
than tall. Index and middle fingers, and left and right hands, are different
templates. There is no joint finder; the crop must already be framed.
Knuckle prints are tuned on synthetic data only (KI-038).

## Ear, palmprint, hand geometry and gait input

- Ear: a side-view crop with the ear upright and filling the frame.
- Palmprint: the square centre of the palm, upright, evenly lit.
- Hand geometry: a right hand, palm flat on a darker background, fingers up
  and slightly apart, thumb out to the left below the finger bases. Touching
  fingers merge and the capture is refused.
- Gait: a fixed camera, a still background, one person walking side-on
  across the frame for at least two full strides (16 or more frames at
  5 frames per second or more).

Ear and palmprint captures are screened for screen and print patterns; hand
geometry silhouettes and gait clips are not, and none of these can tell a
person from a cut-out or a replayed clip (KI-021).

## Signature, keystroke, DNA, saliva, breath and ECG input

These six read CSV files. The tools do not drive a pen tablet, key logger,
DNA analyser, spectrometer, electronic nose or ECG electrodes; another program or laboratory
produces the file, and these modalities compare what it contains. A copied
or hand-written file matches like a real one (KI-024).

- Signature: `t_ms,x,y,pressure`, one row per pen sample; pressure 0 marks
  the pen lifted. The pressure column may be left out.
- Keystroke: `key,down_ms,up_ms`, one row per key press of a fixed phrase
  (8 to 64 keys). Name keys by their character, or `space`, `shift` and so
  on. The phrase typed at verification must match the enrolled one exactly.
- DNA: `locus,allele_1,allele_2`, one row per locus, at least 8 autosomal
  loci; leave `allele_2` empty for a single reported allele. Supported loci
  are the 20 CODIS core loci, Penta D, Penta E, SE33 and Amelogenin (X/Y).
  A saliva or cheek swab is the usual source of the DNA; the source does not
  change the format. Matching counts agreeing loci; it is not a
  random-match probability and cannot tell identical twins apart (KI-026).
- Saliva: `wavenumber_cm1,intensity` covering at least 450 to 1750 cm-1,
  exported from a Raman (or similar vibrational) spectrometer. This compares
  saliva chemistry, which changes with food and time of day; it is not an
  established biometric (KI-025).
- Breath: `time_s` (optional) then one column per gas sensor, starting with
  clean air for the first 15% of rows and then one exhalation. Enrol and
  verify on the same sensor array. This is the weakest modality, even on
  synthetic data (KI-025), and it is not a breathalyser: no alcohol or other
  concentration is measured.
- ECG: `time_s,ecg_mv`, one lead (a chest strap, a pair of wrist or finger
  electrodes, or lead I of a monitor), evenly sampled at 100 to 2000 Hz,
  6 to 300 seconds, at rest. At least 5 clean heartbeats are needed. Use the
  same lead and electrode placement for enrolment and verification. ECG is
  tuned on synthetic heartbeats only (KI-038).

## Compatibility and samples

An identity that holds an iris or face template can no longer be opened by
LTS-2028 or by Official 1.10.10 and earlier, one that holds any of the nine
1.12.0 modalities cannot be opened by Official 1.11.0 either, and one that
holds periocular, finger vein or palm vein cannot be opened by Official
1.12.0 either, and one that holds knuckle or ECG cannot be opened by Official
1.18.0 or earlier (KI-023). A template with several captures can be read by
1.12.0 and earlier, which use its first, best-agreeing capture only.

`make-samples` writes one synthetic sample per modality, named
`<seed>_<modality>` with `.wav`, `.pgm`, `.brvid` or `.csv`. Re-captures of
the same synthetic person, for trying verification with a different
capture, come from `body_samples` and `record_samples` with `capture=1` or
higher.

## BRVID and synthetic video

BRVID is a custom container holding a header and raw grayscale frames. It is
not a general-purpose compressed video format.

The `record-video` CLI command generates a synthetic BRVID sequence. It does
not capture a camera or assemble positional image filenames.

Correct usage:
