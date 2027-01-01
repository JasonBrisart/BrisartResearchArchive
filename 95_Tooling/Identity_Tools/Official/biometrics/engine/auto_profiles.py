"""
File: biometrics/engine/auto_profiles.py

Purpose
-------
Automatic profiles: take a pile of unlabelled photos, recordings and video
clips, work out which ones show the same person, and either file each one
under the enrolled profile it matches or -- when automatic profile making
is on -- start a new numbered profile ("Profile 1", "Profile 2", ...) for a
person nobody has enrolled. Nothing is written until apply() is called
with the plan, so the plan can be shown and checked first.

How files are grouped: within each modality, every file and every enrolled
profile starts on its own and the two closest groups are joined, again and
again, while their average similarity (every member against every member)
stays at or above that modality's grouping threshold. Two enrolled profiles
are never joined. Averaging over all members, rather than taking the single
best pair, keeps one look-alike capture from pulling two people together.
A photo and a voice recording carry nothing in common, so different
modalities are linked only through folders: with group_by_folder, all
files in one person's folder are taken to be one person, including
modality sub-folders (Ana/iris/..., Ana/voice/...).

Which modality a file holds comes from its suffix and, for the many
modalities read from the same kind of file, a modality word in its name or
in the two folders above it: "iris" or "eyes", "fingerprints", "palm vein",
"keystroke", "ecg", and so on.

Public interface:
- SUFFIX_MODALITY -- file suffix -> kind of file ("image", "voice",
  "video", "recording" for CSV); FILE_KIND -- modality -> kind of file;
  NAME_HINTS -- modality words looked for in names.
- modality_for(path, image_modality="face") -> modality or None.
- person_folder(path) -> the folder standing for one person.
- CLUSTER_THRESHOLDS -- modality -> grouping threshold where it differs
  from the modality's verification threshold.
- cluster_threshold(modality) -> float.
- known_profiles(records, master_key) -> list of {"identity_id", "label",
  "vectors": {modality: [vector, ...]}} from the sealed templates.
- plan(paths, known=(), create=True, group_by_folder=False,
  image_modality="face", existing_ids=(), progress=None) -> {"people",
  "rows"}: "people" is one entry per person found -- {"identity_id" (None
  for a new profile), "label", "new", "files": {modality: [path, ...]}};
  "rows" is one entry per file -- {"path", "modality", "decision",
  "label", "percent", "reason"}, where decision is "matched", "new",
  "unmatched" (automatic profiles off), "unsure", "conflict" or
  "unreadable".
- apply(plan_result, store, master_key, records, strengthen=False,
  paused=(), main_store=None, relaxed=False, keep_pictures=False) -> list of
  report lines: new profiles are enrolled (up to enrollment.MAX_CAPTURES
  captures per modality); a modality an existing profile lacks is added to
  it; with strengthen, matched files are added to existing templates through
  enrollment.add_captures; with keep_pictures, each photo among the files is
  also sealed onto the profile it is filed under (photo_library); profiles
  whose id is in paused are left exactly as they are.
- is_auto(identity_id) -> bool; AUTO_PREFIX = "auto-".
- class UnknownFaceCollector(captures=PROFILE_CAPTURES) -- offer(frame,
  result, existing_ids, box=None) after each live identification of one
  box; returns a one-person plan once an unknown face is steady, else None.
  The caller asks or saves with apply(), then calls clear().

Communication / relationships
-----------------------------
Depends on: biometrics.engine.modalities, enrollment, photo_library,
live_identify (AMBIGUITY_MARGIN, guide_box, crop); hardware.connectors.contracts;
biometrics.codecs.pgm; biometrics.identity.identity_record; crypto.context,
crypto.envelope (opening templates).
Standard library: os, pathlib, shutil, tempfile.
Imported by: biometrics/app.py (auto-profiles), biometrics/engine/
profile_storage.py (linked-folder sync), gui/widgets/live_view.py,
gui/widgets/live_view.py (automatic profiles from the camera).
Covered by tests: biometrics/tests/test_auto_profiles.py.

Settings / parameters
---------------------
- CLUSTER_THRESHOLDS = {"face": 0.85}: face's verification threshold (0.93)
  is set for one-to-one checks and split one person's captures into
  several groups; 0.85 grouped 10 synthetic people x 4 captures perfectly
  (see Known limitations). Voice and video use their verification
  thresholds.
- While no profile has a face enrolled, the first readable camera crop
  starts Profile 1 at once (nothing to compare against yet).
- PROFILE_CAPTURES = 3 -- agreeing camera crops before an unknown face
  becomes a profile; UnknownFaceCollector.WINDOW = 5 -- the newest crops
  kept, so one blurred or turned-away crop no longer restarts the count.
- AUTO_PREFIX = "auto-"; new profiles are auto-0001, auto-0002, ... and
  labelled "Profile 1", "Profile 2", ... after the highest existing number.

Edge cases
----------
- A file that cannot be read or has an unknown suffix is reported as
  unreadable and skipped; so is a CSV file without a modality word.
- A modality word that names a different kind of file ("eyes" on a WAV
  file) is ignored.
- A file whose average match to two enrolled profiles is above threshold
  and within live_identify.AMBIGUITY_MARGIN of each other is "unsure" and
  filed nowhere.
- A folder (with group_by_folder) whose files match two different enrolled
  profiles is a "conflict": none of its files are filed.
- With automatic profiles off, files of people nobody enrolled are
  "unmatched".
- apply() saves an existing profile back to the store it came from
  (main_store for enrolled identities), never as a second copy in the
  automatic store; when records hold two copies of one id the first wins.
- apply() reports, per profile, enrolments refused by the capture checks
  (quality, presentation attack, captures that disagree) and goes on.

Known limitations
-----------------
- Grouping thresholds were chosen on synthetic people from
  biometrics/samples/sample_generator.py, not real faces or voices.
- Every file is compared with every other file of its modality, so the
  work grows with the square of the number of files: tens of files take
  seconds to a minute, hundreds take much longer in pure Python.
- Faces must be front-facing crops, as for enrolment; a whole camera frame
  is not searched for a face.
- Strengthening compares each new capture with the template's first
  capture, so a profile cannot drift step by step towards someone else;
  it also means a poor first capture limits what can be added.
- A file of a modality nobody has enrolled can only be linked to a known
  person through a person folder.

Examples
--------
::

    known = known_profiles(store.list_records(), key)
    result = plan(paths, known, create=True, group_by_folder=True)
    for line in apply(result, store, key, store.list_records()):
        print(line)
"""

import os
from pathlib import Path

from biometrics.engine import catalogue, enrollment, modalities, photo_library
from biometrics.engine.live_identify import AMBIGUITY_MARGIN
from biometrics.identity.identity_record import has_modality

AUTO_PREFIX = "auto-"
IMAGE_SUFFIXES = (".pgm", ".pbm", ".ppm", ".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff")
SUFFIX_MODALITY = dict({s: "image" for s in IMAGE_SUFFIXES},
                       **{".wav": "voice", ".brvid": "video", ".avi": "video", ".csv": "recording"})
# Which kind of file each modality is read from.
FILE_KIND = {"face": "image", "iris": "image", "fingerprint": "image", "ear": "image", "palmprint": "image",
             "hand_geometry": "image", "periocular": "image", "finger_vein": "image", "palm_vein": "image",
             "knuckle": "image", "voice": "voice", "video": "video", "gait": "video",
             "signature": "recording", "keystroke": "recording", "dna": "recording", "saliva": "recording",
             "breath": "recording", "ecg": "recording"}
FILE_KIND.update({m: {"sound": "voice"}.get(e.kind, e.kind) for m, e in catalogue.ENTRIES.items()
                  if e.status == catalogue.EXPERIMENTAL})
# Words in a file or folder name that say which modality it holds; joined names are checked first.
# Experimental modalities first, so "toe print" or "lip motion" is not read as a fingerprint or a face.
_EXPERIMENTAL_HINTS = (
    ("toe_print", ("toe_print", "toeprint", "toe", "toes")), ("footprint", ("footprint", "sole", "foot", "feet")),
    ("lip_print", ("lip_print", "lipprint")), ("tongue_print", ("tongue_print", "tongue")),
    ("nail_bed", ("nail_bed", "nailbed", "nail", "nails")),
    ("dorsal_hand_vein", ("dorsal_hand_vein", "hand_vein", "handvein")), ("wrist_vein", ("wrist_vein", "wrist")),
    ("retina", ("retina", "fundus")), ("sclera_vein", ("sclera_vein", "sclera")),
    ("eyebrow_shape", ("eyebrow_shape", "eyebrow", "eyebrows")), ("face_thermal", ("face_thermal", "thermal")),
    ("skin_texture", ("skin_texture", "skin")), ("dental", ("dental", "teeth", "tooth", "bite")),
    ("marks_and_tattoos", ("marks_and_tattoos", "tattoo", "tattoos", "scar", "scars", "mark", "marks")),
    ("body_shape", ("body_shape", "body", "silhouette")), ("posture", ("posture", "stance")),
    ("blink_pattern", ("blink_pattern", "blink", "blinks")), ("eye_movement", ("eye_movement", "gaze", "saccade")),
    ("chewing", ("chewing", "chew", "eating")), ("lip_motion", ("lip_motion", "lips", "lip")),
    ("face_blood_flow", ("face_blood_flow", "rppg", "pulse")),
    ("heart_sound", ("heart_sound", "heart", "stethoscope", "pcg")), ("ear_echo", ("ear_echo", "echo")),
    ("pulse_wave", ("pulse_wave", "ppg", "pulse")), ("brainwave", ("brainwave", "eeg", "brain")),
    ("grip_pressure", ("grip_pressure", "grip")), ("bioimpedance", ("bioimpedance", "impedance")),
    ("skin_spectrum", ("skin_spectrum", "reflectance")), ("mouse_dynamics", ("mouse_dynamics", "mouse")),
    ("touch_dynamics", ("touch_dynamics", "touch", "swipe", "swipes")),
    ("body_odor", ("body_odor", "body_odour", "odor", "odour", "scent")),
)
NAME_HINTS = _EXPERIMENTAL_HINTS + (("finger_vein", ("finger_vein", "fingervein")), ("palm_vein", ("palm_vein", "palmvein")),
              ("hand_geometry", ("hand_geometry", "handgeometry")), ("periocular", ("periocular",)),
              ("fingerprint", ("fingerprint", "fingerprints")), ("palmprint", ("palmprint", "palmprints")),
              ("fingerprint", ("finger", "fingers", "thumb", "thumbs", "print", "prints")),
              ("palmprint", ("palm", "palms")), ("hand_geometry", ("hand", "hands")),
              ("iris", ("iris", "irises", "eye", "eyes")), ("face", ("face", "faces", "portrait", "portraits")),
              ("ear", ("ear", "ears")), ("knuckle", ("knuckle", "knuckles")),
              ("voice", ("voice", "voices", "speech")), ("gait", ("gait", "walk", "walking")),
              ("video", ("video", "videos", "clip", "clips")), ("signature", ("signature", "signatures")),
              ("keystroke", ("keystroke", "keystrokes", "typing")), ("dna", ("dna", "str")),
              ("saliva", ("saliva",)), ("breath", ("breath",)), ("ecg", ("ecg", "ekg", "heart")))
CLUSTER_THRESHOLDS = {"face": 0.85}


def modality_for(path, image_modality: str = "face"):
    """The modality a file holds, or None.

    The file name and the two folders above it are searched for a modality
    word ("iris", "fingerprints", "palm vein", ...); a word naming a modality
    read from a different kind of file is ignored. Without one, photos are
    image_modality, WAV files voice and clips video; CSV recordings need the
    word, since signature, keystroke, DNA, saliva, breath and ECG
    recordings are all CSV."""
    path = Path(path)
    kind = SUFFIX_MODALITY.get(path.suffix.lower())
    if kind is None:
        return None
    for name in [path.stem] + list(reversed(path.parent.parts[-2:])):
        joined = "_".join(name.lower().replace("-", " ").replace(".", " ").replace("_", " ").split())
        tokens = set(joined.split("_"))
        for modality, words in NAME_HINTS:
            if FILE_KIND[modality] == kind and any(
                    (f"_{word}_" in f"_{joined}_") if "_" in word else word in tokens for word in words):
                return modality
    return {"image": image_modality, "voice": "voice", "video": "video"}.get(kind)


_HINT_WORDS = {word for _, words in NAME_HINTS for word in words} | set(FILE_KIND)


def person_folder(path) -> str:
    """The folder that stands for one person: the file's folder, or the
    nearest folder above it when that folder is only named after a modality
    (Ana/iris/1.png and Ana/voice/1.wav are both Ana)."""
    folder = os.path.dirname(os.path.abspath(path))
    while os.path.basename(folder).lower().replace(" ", "_").replace("-", "_") in _HINT_WORDS:
        parent = os.path.dirname(folder)
        if parent == folder:
            break
        folder = parent
    return folder


def cluster_threshold(modality: str) -> float:
    return CLUSTER_THRESHOLDS.get(modality, modalities.default_threshold(modality))


def is_auto(identity_id: str) -> bool:
    return isinstance(identity_id, str) and identity_id.startswith(AUTO_PREFIX)


def known_profiles(records, master_key) -> list:
    from crypto.context import template_context
    from crypto.envelope import open_json
    known = []
    for record in records:
        vectors = {}
        for modality in record.get("templates", {}):
            try:
                payload = open_json(master_key, record["templates"][modality],
                                    template_context(record["identity_id"], modality))
            except Exception:                              # noqa: BLE001 - an unreadable template is left out
                continue
            if (payload.get("modality") == modality and isinstance(payload.get("vector"), list)
                    and payload.get("template_version", 1) == modalities.template_version(modality)):
                vectors[modality] = [payload["vector"]] + list(payload.get("extra_vectors", []))
        if vectors:
            known.append({"identity_id": record["identity_id"], "label": record.get("label", record["identity_id"]),
                          "vectors": vectors})
    return known


def _group(modality, items, known):
    """Average-linkage grouping; returns clusters as lists of node indexes.

    Nodes 0..len(known)-1 are enrolled profiles (several vectors each), the
    rest are files (one vector each)."""
    nodes = [k["vectors"][modality] for k in known] + [[v] for _, v in items]
    fixed = len(known)
    n = len(nodes)
    pair = [[0.0] * n for _ in range(n)]                      # sum of scores between node members
    for i in range(n):
        for j in range(i + 1, n):
            if i < fixed and j < fixed:
                continue
            total = sum(modalities.compare(modality, a, b) for a in nodes[i] for b in nodes[j])
            pair[i][j] = pair[j][i] = total
    clusters = {i: {"members": [i], "size": len(nodes[i]), "known": i < fixed} for i in range(n)}
    sums = {(i, j): pair[i][j] for i in range(n) for j in range(i + 1, n)}
    threshold = cluster_threshold(modality)
    while True:
        best = None
        for (a, b), total in sums.items():
            if clusters[a]["known"] and clusters[b]["known"]:
                continue
            avg = total / (clusters[a]["size"] * clusters[b]["size"])
            if avg >= threshold and (best is None or avg > best[0]):
                best = (avg, a, b)
        if best is None:
            break
        _, a, b = best
        clusters[a]["members"] += clusters[b]["members"]
        clusters[a]["size"] += clusters[b]["size"]
        clusters[a]["known"] = clusters[a]["known"] or clusters[b]["known"]
        del clusters[b]
        merged = {}
        for (x, y), total in sums.items():
            if b in (x, y):
                continue
            if a in (x, y):
                other = y if x == a else x
                key = (min(a, other), max(a, other))
                extra = sums.get((min(b, other), max(b, other)), 0.0)
                merged[key] = total + extra
            else:
                merged[(x, y)] = total
        sums = merged
    return [c["members"] for c in clusters.values()], pair


def _next_numbers(existing_ids):
    numbers = [int(i[len(AUTO_PREFIX):]) for i in existing_ids
               if is_auto(i) and i[len(AUTO_PREFIX):].isdigit()]
    start = max(numbers, default=0)
    while True:
        start += 1
        yield start


def plan(paths, known=(), create=True, group_by_folder=False, image_modality="face", existing_ids=(),
         progress=None) -> dict:
    known = list(known)
    rows, items = [], {}
    for count, path in enumerate(paths, 1):
        path = str(path)
        modality = modality_for(path, image_modality)
        row = {"path": path, "modality": modality or "", "decision": "unreadable", "label": "", "percent": 0,
               "reason": ""}
        rows.append(row)
        if progress:
            progress(count, len(paths), path)
        if modality is None:
            row["reason"] = ("a CSV recording needs the modality in its file or folder name (signature, keystroke, "
                             "dna, saliva, breath or ecg)" if Path(path).suffix.lower() == ".csv"
                             else "not a photo, WAV recording, CSV recording or video clip")
            continue
        try:
            vector = modalities.extract_from_path(modality, path)
        except (OSError, ValueError) as exc:
            row["reason"] = str(exc)
            continue
        items.setdefault(modality, []).append((len(rows) - 1, vector))

    # Group each modality, then join groups that share a folder (when asked).
    parent = {}

    def find(x):
        while parent.setdefault(x, x) != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(a, b):
        parent[find(a)] = find(b)

    file_group = {}
    for modality, mod_items in items.items():
        mod_known = [k for k in known if modality in k["vectors"]]
        clusters, pair = _group(modality, mod_items, mod_known)
        fixed = len(mod_known)
        for members in clusters:
            group = ("group", modality, min(members))
            find(group)
            for node in members:
                if node < fixed:
                    union(group, ("known", mod_known[node]["identity_id"]))
                else:
                    row_index, _ = mod_items[node - fixed]
                    file_group[row_index] = group
                    # How well this file matches each enrolled profile, for the score and the unsure check.
                    scores = sorted(((pair[node][k] / len(mod_known[k]["vectors"][modality]), k)
                                     for k in range(fixed)), reverse=True)
                    rows[row_index]["_scores"] = scores
                    rows[row_index]["_known_ids"] = [k["identity_id"] for k in mod_known]
                    if len(members) > 1:
                        others = [m for m in members if m != node]
                        weights = [len(mod_known[m]["vectors"][modality]) if m < fixed else 1 for m in others]
                        rows[row_index]["percent"] = int(round(100 * sum(pair[node][m] for m in others)
                                                               / sum(weights)))
    if group_by_folder:
        by_folder = {}
        for row_index, group in file_group.items():
            by_folder.setdefault(person_folder(rows[row_index]["path"]), []).append(group)
        for groups in by_folder.values():
            for group in groups[1:]:
                union(groups[0], group)

    # One person per joined component.
    components = {}
    for row_index, group in file_group.items():
        components.setdefault(find(group), []).append(row_index)
    known_by_id = {k["identity_id"]: k for k in known}
    numbers = _next_numbers(list(existing_ids) + [k["identity_id"] for k in known])
    people = []
    for root, row_indexes in components.items():
        ids = sorted({key[1] for key in parent if key[0] == "known" and find(key) == root})
        if len(ids) > 1:
            for i in row_indexes:
                rows[i].update(decision="conflict", reason="matches " + " and ".join(
                    known_by_id[x]["label"] for x in ids))
            continue
        if ids:
            person = {"identity_id": ids[0], "label": known_by_id[ids[0]]["label"], "new": False, "files": {}}
        elif create:
            number = next(numbers)
            person = {"identity_id": f"{AUTO_PREFIX}{number:04d}", "label": f"Profile {number}", "new": True,
                      "files": {}}
        else:
            for i in row_indexes:
                rows[i].update(decision="unmatched", reason="no enrolled profile matches; automatic profiles are off")
            continue
        for i in row_indexes:
            row = rows[i]
            scores = row.get("_scores", [])
            passing = [s for s in scores if s[0] >= cluster_threshold(row["modality"])]
            if len(passing) > 1 and passing[0][0] - passing[1][0] < AMBIGUITY_MARGIN:
                row.update(decision="unsure", reason="too close to two enrolled profiles")
                continue
            row.update(decision="new" if person["new"] else "matched", label=person["label"])
            if not person["new"] and scores:
                row["percent"] = int(round(100 * scores[0][0]))
            person["files"].setdefault(row["modality"], []).append(row["path"])
        if person["files"]:
            people.append(person)
    for row in rows:
        row.pop("_scores", None)
        row.pop("_known_ids", None)
    return {"people": people, "rows": rows}


def apply(plan_result, store, master_key, records, strengthen=False, paused=(), main_store=None,
          relaxed=False, keep_pictures=False) -> list:
    """Save a plan. New people are enrolled into store; an existing profile
    gains any modality it lacks and, with strengthen, its existing templates
    take the matched files as further captures (enrollment.add_captures).
    An existing profile is saved back to the store it came from: main_store
    when its id is there, else store. Profiles in paused get nothing new.
    relaxed (the camera path) skips the capture-quality check so any crop
    can start or grow a profile; the photo/screen screen and the match to a
    profile's first capture still apply. keep_pictures also seals each photo
    among the files onto the profile it is filed under (photo_library; at most
    photo_library.PHOTOS_PER_PART per part), so the profile keeps the pictures
    as well as the templates; a paused profile keeps nothing. Returns one
    report line per person, plus a line for each picture left out."""
    by_id = {}
    for r in records:
        by_id.setdefault(r["identity_id"], r)            # the first copy (enrolled identities) wins
    main_ids = set(main_store.list_identity_ids()) if main_store is not None else set()
    paused = set(paused)
    lines = []
    for person in plan_result["people"]:
        label = person["label"]
        if person["new"]:
            sources = {m: paths[:enrollment.MAX_CAPTURES] for m, paths in person["files"].items()}
            try:
                record = enrollment.enroll_identity(person["identity_id"], label, master_key, sources,
                                                    allow_low_quality=relaxed)
            except (enrollment.EnrollmentError, ValueError, OSError) as exc:
                # One bad modality should not lose the others: enrol what passes.
                record = None
                for modality, paths in sources.items():
                    try:
                        base = record or enrollment.create_identity(person["identity_id"], label, master_key)
                        record = enrollment.enroll_modality(base, modality, paths, master_key,
                                                            allow_low_quality=relaxed)
                    except (enrollment.EnrollmentError, ValueError, OSError) as inner:
                        lines.append(f"{label}: {modality} not enrolled -- {inner}")
                if record is None:
                    lines.append(f"{label}: not created -- {exc}")
                    continue
            kept_line = ""
            if keep_pictures:
                record, kept, notes = photo_library.keep_sources(record, person["files"], master_key)
                kept_line = f"; {kept} picture(s) sealed" if kept else ""
                lines += [f"{label}: {note}" for note in notes]
            store.save(record)
            lines.append(f"{label}: new profile {person['identity_id']} with "
                         + ", ".join(f"{len(p)} {m}" for m, p in sources.items()) + kept_line)
            continue
        record = by_id.get(person["identity_id"])
        if record is None:
            lines.append(f"{label}: profile no longer exists; files not filed")
            continue
        filed = sum(len(p) for p in person["files"].values())
        if person["identity_id"] in paused:
            lines.append(f"{label}: {filed} file(s) matched; storing is off for this profile, nothing saved")
            continue
        added, stronger = [], []
        for modality, paths in person["files"].items():
            try:
                if not has_modality(record, modality):
                    record = enrollment.enroll_modality(record, modality, paths[:enrollment.MAX_CAPTURES],
                                                        master_key, allow_low_quality=relaxed)
                    added.append(modality)
                elif strengthen:
                    record, count, refused = enrollment.add_captures(record, modality, paths, master_key,
                                                                     allow_low_quality=relaxed)
                    if count:
                        stronger.append(f"{count} {modality}")
                    for path, reason in refused:
                        lines.append(f"{label}: {os.path.basename(path)} not added to {modality} -- {reason}")
            except (enrollment.EnrollmentError, ValueError, OSError) as exc:
                lines.append(f"{label}: {modality} not added -- {exc}")
        kept = 0
        if keep_pictures:
            record, kept, notes = photo_library.keep_sources(record, person["files"], master_key)
            lines += [f"{label}: {note}" for note in notes]
        if added or stronger or kept:
            (main_store if person["identity_id"] in main_ids else store).save(record)
        lines.append(f"{label}: {filed} file(s) matched" + (f"; added {', '.join(added)}" if added else "")
                     + (f"; strengthened with {', '.join(stronger)}" if stronger else "")
                     + (f"; {kept} picture(s) sealed" if kept else ""))
    return lines


PROFILE_CAPTURES = 3


class UnknownFaceCollector:
    """Notices a face the camera keeps seeing that matches nobody.

    offer() is given one live_identify result (for one box) with its frame.
    A crop of an unrecognised face is kept in an owner-only temporary
    folder (the newest WINDOW crops); once PROFILE_CAPTURES of them group
    as one person, offer() returns a plan for one new numbered profile,
    which the caller shows or saves with apply() and then clear(). A
    recognised or too-close-to-call face clears the kept crops (someone
    known is in front of the camera); a photo/screen flag is never kept.
    .status says in words what the collector is waiting for, so the window
    can show why no profile has been made yet. Nothing is saved here."""

    WINDOW = 5

    def __init__(self, captures: int = PROFILE_CAPTURES):
        self.captures = captures
        self.pending, self.folder = [], None
        self.status = "waiting for an unrecognised face"

    def offer(self, frame, result, existing_ids, box=None):
        import tempfile
        from biometrics.codecs import pgm
        from biometrics.engine import live_identify
        from hardware.connectors import contracts
        if any((r.get("presentation_attack") or {}).get("is_attack") for r in result.get("results", [])):
            self.status = "not kept: the face check flagged a photo or screen"
            return None
        if result["decision"] not in ("no_match", "no_faces_enrolled"):
            self.clear()
            self.status = "recognised; no new profile needed"
            return None
        if self.folder is None:
            self.folder = tempfile.mkdtemp(prefix="brisart-unknown-")
            os.chmod(self.folder, 0o700)
        box = box or live_identify.guide_box(frame["width"], frame["height"])
        w, h, pixels = live_identify.crop(frame["width"], frame["height"], contracts.eight_bit(frame), box)
        path = os.path.join(self.folder, f"face_{os.urandom(6).hex()}.pgm")
        pgm.write_pgm(path, w, h, pixels)
        self.pending.append(path)
        while len(self.pending) > max(self.WINDOW, self.captures):
            _remove(self.pending.pop(0))
        need = 1 if result["decision"] == "no_faces_enrolled" else self.captures
        if len(self.pending) < need:
            self.status = f"collecting the unrecognised face: {len(self.pending)} of {need}"
            return None
        if need == 1:                                    # nobody has a face yet: start a profile now
            result_plan = plan(self.pending[-1:], [], create=True, existing_ids=existing_ids)
            if result_plan["people"]:
                result_plan["people"] = result_plan["people"][:1]
                self.status = f"ready: {result_plan['people'][0]['label']} from the first capture"
                return result_plan
            self.status = "the first capture could not be read; trying the next"
            return None
        result_plan = plan(self.pending, [], create=True, existing_ids=existing_ids)
        steady = sorted((p for p in result_plan["people"] if len(p["files"].get("face", [])) >= self.captures),
                        key=lambda p: -len(p["files"]["face"]))
        if not steady:
            self.status = (f"{len(self.pending)} captures kept but they do not agree yet -- "
                           "hold still, face the camera, keep the light steady")
            return None
        result_plan["people"] = steady[:1]
        self.status = f"ready: {steady[0]['label']} from {len(steady[0]['files']['face'])} agreeing captures"
        return result_plan

    def clear(self):
        import shutil
        if self.folder is not None:
            shutil.rmtree(self.folder, ignore_errors=True)
        self.pending, self.folder = [], None


def _remove(path):
    try:
        os.remove(path)
    except OSError:
        pass
