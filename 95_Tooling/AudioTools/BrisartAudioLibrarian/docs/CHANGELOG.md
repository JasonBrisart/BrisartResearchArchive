# Changelog

## [0.3.0] - 2026-12-25 - Renamed and split into three programs

EpisodeSorter is now Brisart File Organizer. Decoding moved to Brisart Audio Decoder, and listening and voice recognition moved to Brisart Audio Analyzer. The Organizer keeps everything that depends on a whole library: finding audio, reading transcripts, keywords, titles, groups and topics, the catalog and index, the to-do list, the editable plan, search, apply and undo. It still uses only the Python standard library.

The pipeline, `groups.txt` rule syntax, plan columns, catalog and index layout are unchanged. Wording throughout is about recordings instead of podcast episodes, so the program works for any audio library.

Brisart Audio Decoder and Brisart Audio Analyzer are found through `BRISART_AUDIO_DECODER` and `BRISART_AUDIO_ANALYZER` when those variables are set, otherwise in sibling folders named `BrisartAudioDecoder` and `BrisartAudioAnalyzer`. If either cannot be found, the Organizer stops and says where it looked.

Migration: the workspace folder is now `_brisart_organizer` instead of `_episodesorter`. Rename the old folder to keep your voice clips, `groups.txt`, cached profiles and the undo journal. Numbered names in new plans are now `012 - Title.mp3` instead of `Ep 012 - Title.mp3`. Existing `plan.csv` files still apply as written. `info` has moved to Brisart Audio Analyzer.

### Added

- `version.py`: `NAME_FOLDER = "BrisartFileOrganizer"` and `REQUIRES`, which names the two required programs and their environment variables.
- `cli.py` `link_programs()`: finds the required programs before anything imports them.
- `library/scan.py` `todos()`: combines the Analyzer's `problems()` with this program's own notes about duplicates, unreadable files, missing titles and files that fit no group.

### Changed

- `organize/plan.py`: `episode_number` is now `number_in_name`. Besides "ep", "episode" and "#", it recognises "part", "pt", "no", "vol", "volume" and "track", with or without a dot. Dates and numbers inside words such as "piano 3" are still ignored. The plan prefix is now the number alone (`012 - `).
- `library/workspace.py`: `find_episodes` is now `find_audio`.
- `library/scan.py`: `Episode` is now `Recording`.
- `format_clock` is now imported from the Analyzer's `listening/problems.py` instead of `transcription/transcript.py`.
- The `"Offline, pure-Python audio library listening, sorting and naming."` help text and every source header now describe recordings in general.

### Removed

- `cli.py info`: use `python cli.py info FILE` in Brisart Audio Analyzer.
- `audio/` and `listening/`: these now live in Brisart Audio Decoder and Brisart Audio Analyzer.

### Tests

- 35 tests in `tests/`, run with `python -m unittest discover -s tests`. All pass on Python 3.12 with no skips when both required programs sit next to this folder.
- Four new tests cover `todos()`. The naming test now covers "Part 3", "Vol. 2" and "piano 3".
- The pipeline test uses a WAV named `.m4a` for the wrong-extension case instead of the FLAC fixture, which stays with the Decoder.
- `info` assertions left the round-trip CLI test along with the command.

## [0.2.0] - 2026-12-25 - Pure-Python listening, voice recognition and a to-do list

EpisodeSorter now runs on the Python standard library alone. The Vosk and ffmpeg integrations are gone. MP3, FLAC, WAV and AIFF are decoded by EpisodeSorter's own decoders. Every episode is listened to directly, and what it contains becomes something you can sort by: who is speaking, how long it really is, its tags, its speech level, and where it has problems.

This release does not turn speech into words. Accurate speech-to-text needs a trained acoustic model, and none can be built or shipped from the standard library. Transcripts saved next to the audio (.srt, .vtt, .txt) are still read and still drive titles, keywords, highlights, topic clusters, word rules and search.

Migration: the `--engine` and `--model` options and the `engines` command no longer exist. Use `--listen` and `info` instead. Existing `groups.txt` rules keep working unchanged. Old `plan.csv` files still apply, because only `source`, `folder` and `new_name` are read. Transcripts cached by 0.1.0's Vosk engine are no longer used. Every episode is listened to once on the first 0.2.0 scan, and the result is cached in the new `listening/` workspace folder.

### Added

- `audio/mp3.py`, `audio/mp3_tables.py`: a pure-Python MPEG-1/2/2.5 Layer III decoder with the bit reservoir, MPEG-1 and MPEG-2 scale factors, Huffman decoding, requantization, mid/side and intensity stereo, alias reduction, IMDCT and polyphase synthesis. Output is the mono average of the channels. `Mp3Source.spans()` decodes only the requested share of each minute while still walking every frame header, so timestamps stay exact. With a bandwidth limit it skips synthesising high subbands and halves the output rate. Against FFmpeg 7.0.2, decoded output matched at 116–124 dB SNR across MPEG-1, MPEG-2 and MPEG-2.5, CBR and VBR, and mono, stereo and joint stereo. Layer I/II and free-format streams are rejected with a clear error.
- `audio/flac.py`: a pure-Python FLAC decoder covering STREAMINFO, Vorbis comments, CRC-8-checked frame headers, constant, verbatim, fixed and LPC subframes, Rice residuals with escapes, wasted bits and all stereo decorrelation modes. In sampled mode it skips between spans by re-syncing on frame headers whose sample numbers it verifies. It is bit-exact against FFmpeg on 16- and 24-bit files.
- `audio/pcm.py`: WAV (8/16/24/32-bit PCM, 32/64-bit float, WAVE_FORMAT_EXTENSIBLE, µ-law, A-law) and AIFF/AIFF-C (NONE, sowt, fl32, fl64) readers that seek straight to each span. Data chunks that run past the end of the file are clamped.
- `audio/tags.py`: ID3v2.2/2.3/2.4 and ID3v1 tags, RIFF INFO, AIFF text chunks and Vorbis comments, normalised to title, artist, album, date, track, comment and genre.
- `audio/source.py`: `open_audio()` recognises files by content, not by extension. AAC/M4A, Ogg, WMA and WebM are found and reported with a "convert it to MP3, FLAC or WAV" message.
- `listening/features.py`: a pure-Python real FFT, 24 mel bands (100–5000 Hz) and 12 MFCCs per 25 ms frame, plus frame levels in dBFS.
- `listening/listen.py`: `listen()` builds a cached profile containing duration, tags, speech share, speech level, noise floor, peak, clipped samples, dead air (≥ 5 s below −50 dBFS, merged across sampled gaps and marked approximate) and timbre frames for voice matching.
- `listening/voices.py`: GMM-UBM voice recognition from clips placed in the workspace `voices/` folder (`Name.mp3`, or a `Name/` folder of clips). Clips are judged 3 seconds at a time. The background model is balanced so a host heard everywhere cannot drown out their own model, and person models adapt both component weights and means. The default threshold is `THRESHOLD = 0.15`, adjustable with `--voice-threshold`.
- `listening/checks.py`: `todos()` builds each episode's to-do list. It covers damaged frames, little or no speech, quiet or very loud speech, clipping, dead air, unrecognised voices, a missing title, no matching group, duplicates, unreadable files, and content whose format does not match its extension.
- `groups.txt` terms `voice:Name` and `tag:text`. Plain words now also match the filename and tags, where one mention is enough. `match_rules()` returns why each group matched.
- Titles fall back from the title tag to transcript keywords, then to recognised guests ("With Sarah Chen"). A voice heard in at least 60 % of the episodes where anyone was recognised is treated as the host and left out of guest titles. The track tag supplies the episode number when the filename has none.
- `cli.py info FILE`: listens to one file and prints its format, tags, levels, dead air and damaged frames.
- `scan --listen PERCENT` (default 25) and `--voice-threshold`. `--jobs` now listens to episodes in parallel processes.
- The catalog now opens with a "What needs doing" list, followed by a "Voices" section. `plan.csv` gains `title_from` and `voices` columns. `index.json` gains format, duration, tags, levels, dead air, voices, unmatched speech share and to-dos.
- Tests: 57 tests in `tests/`, run with `python -m unittest discover -s tests`, all passing on Python 3.12 with no skips. They include embedded MP3 and FLAC fixtures with reference measurements from an independent decoder, synthetic WAV/AIFF in every supported format, dead-air and clipping detection, voice recognition on synthetic speakers, and the full scan, plan, apply and undo cycle. Voice recognition was also checked outside the suite with nine recordings from four espeak-ng speech-engine voices: every known voice was found, and the two voices without clips were credited to nobody. It has not been measured on human recordings.

### Changed

- `library/scan.py` follows a new pipeline: listen, read transcripts, recognise voices, analyse, name and place, list to-dos, then write outputs. One file that crashes a decoder is recorded for that file and the scan continues. Among byte-identical copies, the one kept is the one with a transcript, otherwise the one with the shortest path.
- `organize/plan.py`: `choose_folder()` returns the folder together with the reason for it. A file whose content is a different format from its extension gets the correct extension in its suggested name.
- `library/workspace.py` adds the `listening/` profile cache and the `voices/` folder. A profile made at higher coverage satisfies a lower-coverage scan.
- `library/search.py` searches only episodes that have a transcript file.
- `version.py` adds `LISTENING_DIRNAME` and `VOICES_DIRNAME`.

### Removed

- `transcription/engines.py`, including the Vosk engine, the model lookup and the per-file engine choice. Sidecar reading moved to `transcription/sidecar.py`.
- `audio/decode.py`, the ffmpeg subprocess decoder, and `models/README.md`.
- `scan --engine`, `scan --model` and the `engines` command.

## [0.1.0] - 2026-12-25 - First release: offline transcription, titles, grouping and sorting

EpisodeSorter turns a folder of podcast episodes into a searchable, organised library without sending anything off the machine and without any language model. It transcribes each episode, pulls out the words and phrases that set it apart from the rest of the library, suggests a title, picks timestamped highlight passages, groups episodes by rules you write and by topic similarity, and proposes a rename-and-sort plan that you edit before anything is touched.

Everything except speech recognition is standard-library Python. Recognition uses Vosk with a locally stored model and is optional: transcripts that already sit next to the audio (.srt, .vtt, .txt) are used directly, and every other part of the tool works on them without Vosk installed. Formats other than 16-bit PCM WAV are decoded through a local ffmpeg executable.

Audio files are never modified. `apply` copies by default, never overwrites, and records every operation so `undo` can reverse it. This release has no GUI, no speaker identification and no stemming.

### Added

- `audio/decode.py`: `open_pcm()` streams mono 16-bit PCM in 4-second chunks; 16-bit WAV via `wave`, everything else via ffmpeg at 16 kHz. `mix_to_mono()` averages channels (`audioop` when present, pure Python otherwise). Undecodable files raise `DecodeError` with the reason.
- `transcription/engines.py`: `Transcriber` chooses per file between a sidecar transcript and `VoskEngine`; `parse_cues()` reads SRT and WebVTT with per-word timings; `cache_tag()` invalidates cached transcripts when the model or sidecar changes. Vosk is imported only when used.
- `transcription/transcript.py`: `Word`, `Transcript` and `format_clock()`.
- `analysis/text.py`: tokenizer and a stopword list extended with spoken filler, contractions and profanity so they never become keywords.
- `analysis/keywords.py`: TF-IDF over single words and repeated two-word phrases; `suggest_title()` builds titles such as "Compiler Design, Lab Pricing & Offline Tools". One-off words are ignored in long transcripts so mishearings do not become keywords.
- `analysis/highlights.py`: the three most keyword-dense, non-adjacent 20-second passages per episode, with timestamps.
- `analysis/groups.py`: `groups.txt` rules (`Group name: term, phrase`, "/" for nested folders, overlapping terms counted once) and average-linkage topic clustering with readable labels.
- `library/workspace.py`: episode discovery that skips the workspace and `_sorted`; content-based IDs so renamed or moved files keep their transcripts; atomic writes.
- `library/scan.py`: the full pipeline, transcript caching, duplicate detection (the copy with a sidecar is kept), `--jobs` parallel recognition, and a commented `groups.txt` template on first run.
- `library/search.py` and `cli.py search`: every mention of a word or phrase across the library with timestamp and context.
- `organize/plan.py`: `plan.csv` with "Ep 012 - Title.ext" names when an episode number is in the old filename (dates are not mistaken for numbers); `apply` (copy or `--move`), collision-safe naming, Windows-safe names, path containment, and `undo` of the most recent apply.
- `report/catalog.py`: `catalog.md` (groups, topic clusters, duplicates, untranscribed files, and per-episode title, length, keywords and highlights) and `index.json`.
- `cli.py` commands `scan`, `search`, `apply`, `undo`, `engines`; `run.py` prompts for a folder and scans it.
- `models/README.md`: where Vosk models go and which to choose.
- Tests: 38 in `tests/` (`python -m unittest discover -s tests`). Coverage includes decoding through ffmpeg, sidecar parsing, Vosk result handling against a stand-in module, keyword and title logic, highlights, rules, clustering, end-to-end scan, caching, search, apply, undo and the CLI. All 38 ran and passed on Python 3.12 with ffmpeg present, except 2 tests that only apply when ffmpeg is absent and were skipped. Recognition with a real Vosk model was not run.
