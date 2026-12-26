# Changelog

## [0.3.0] - 2026-12-25 - First release as its own program

Brisart Audio Analyzer is the listening half of EpisodeSorter 0.2.0, released on its own. It listens to an audio file and reports what is in it: real length, format and tags, how much of it is speech and how loud, the noise floor, peaks, clipping, stretches of dead air, and plain-language problem notes. Given a folder of reference clips, it recognises who is speaking. It reads audio through Brisart Audio Decoder and uses nothing outside the Python standard library.

The measurements, listening profiles and voice recognition (GMM-UBM, default threshold `0.15`) are unchanged from EpisodeSorter 0.2.0, so profiles have the same shape. The Analyzer does not turn speech into words; that needs a trained speech model, which cannot be built or shipped from the standard library.

Brisart Audio Decoder is found in the `BRISART_AUDIO_DECODER` folder if that variable is set, otherwise in a `BrisartAudioDecoder` folder next to this one. If neither exists, the Analyzer stops and says where it looked.

### Added

- `cli.py info FILE [--listen PERCENT]`: reports format, duration, tags, speech share and level, noise floor, peak, clipping and every problem found.
- `cli.py voices FILE --clips FOLDER [--listen PERCENT] [--threshold]`: shows who was recognised, their share of the judged speech, when each was first heard, and how much speech matched no one.
- `listening/problems.py`: `problems(profile, name, unmatched, have_references)` returns the audio problem notes that used to be part of EpisodeSorter's to-do list (wrong extension, damaged frames, little speech, quiet or loud speech, clipping, dead air, unrecognised voices). `format_clock` lives here and is the one timestamp format Brisart audio programs print.
- `run.py`: asks for a file and runs `info`.
- `version.py`: identity, `NAME_FOLDER = "BrisartAudioAnalyzer"`, and `REQUIRES`, which names Brisart Audio Decoder and its environment variable.

### Changed

- `listening/features.py`, `listening/listen.py` and `listening/voices.py`: wording now refers to recordings instead of podcast episodes. `EPISODE_SHARE` is now `RECORDING_SHARE`, with the same value. Behaviour is unchanged.

### Removed

- The organising notes (duplicates, missing titles, files that fit no group) are no longer produced here. They depend on a whole library, so they now belong to Brisart File Organizer.

### Tests

- 17 tests in `tests/`, run with `python -m unittest discover -s tests`. All pass on Python 3.12 with no skips when Brisart Audio Decoder sits next to this folder. Nine tests, covering features, profiles and voice recognition, carry over from EpisodeSorter 0.2.0. Eight are new: four cover `problems()` and `format_clock`, and four cover the command line (`info`, an unreadable file, `voices`, bad arguments).
- Voice recognition is tested on synthetic voices only. Its accuracy on real recordings has not been measured.
