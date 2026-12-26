"""
Brisart Audio Decoder — embedded tag reading (ID3v2, ID3v1, RIFF INFO, Vorbis comments).

Purpose:
    Reads the titles, artists, dates and comments that audio files often already
    carry, so files can be named and grouped by them without listening.
    Everything is normalised to the same small set of keys.

Communication / relationships:
    read_id3/id3v2_size are used by audio/mp3.py (and by audio/pcm.py for ID3
    chunks inside WAV/AIFF); parse_vorbis_comments by audio/flac.py;
    RIFF_INFO_KEYS by audio/pcm.py; audio/export.py writes RIFF INFO from
    the same key names. Every source exposes the result as `.tags`.

Settings / parameters:
    Normalised keys: title, artist, album, date, track, comment, genre.
    ID3v2.2, 2.3 and 2.4 text frames are read; ID3v1 is used only for keys the
    ID3v2 tag lacks.

Edge cases:
    Latin-1, UTF-16 (with or without BOM) and UTF-8 text encodings are decoded;
    undecodable bytes are replaced rather than failing. Whole-tag
    unsynchronisation is reversed. Truncated or malformed frames end parsing
    quietly and keep what was read. Multiple values are joined with "; ".

Known limitations:
    Pictures, chapters and private frames are ignored. Per-frame
    unsynchronisation in ID3v2.4 is not reversed (rare in practice).

Examples:
    read_id3(open("ep.mp3", "rb").read())   # {"title": "Lab Pricing", "artist": "Jason"}
"""

ID3_KEYS = {
    "TIT2": "title", "TT2": "title", "TPE1": "artist", "TP1": "artist", "TALB": "album", "TAL": "album",
    "TDRC": "date", "TYER": "date", "TYE": "date", "TRCK": "track", "TRK": "track",
    "TCON": "genre", "TCO": "genre", "COMM": "comment", "COM": "comment",
}
RIFF_INFO_KEYS = {"INAM": "title", "IART": "artist", "IPRD": "album", "ICRD": "date",
                  "ITRK": "track", "IPRT": "track", "ICMT": "comment", "IGNR": "genre"}
VORBIS_KEYS = {"TITLE": "title", "ARTIST": "artist", "ALBUM": "album", "DATE": "date",
               "TRACKNUMBER": "track", "COMMENT": "comment", "DESCRIPTION": "comment", "GENRE": "genre"}


def _syncsafe(data):
    return (data[0] << 21) | (data[1] << 14) | (data[2] << 7) | data[3]


def id3v2_size(data, pos=0):
    """Total bytes of an ID3v2 tag starting at `pos`, or 0."""
    if data[pos:pos + 3] != b"ID3" or len(data) < pos + 10:
        return 0
    size = 10 + _syncsafe(data[pos + 6:pos + 10])
    if data[pos + 5] & 0x10:
        size += 10
    return size


def _text(encoding, raw):
    if encoding == 1:
        text = raw.decode("utf-16", "replace") if raw[:2] in (b"\xff\xfe", b"\xfe\xff") else raw.decode("utf-16-le", "replace")
    elif encoding == 2:
        text = raw.decode("utf-16-be", "replace")
    elif encoding == 3:
        text = raw.decode("utf-8", "replace")
    else:
        text = raw.decode("latin-1")
    parts = [part.strip() for part in text.replace("\ufeff", "").split("\x00")]
    return "; ".join(part for part in parts if part)


def _id3v2(data):
    size = id3v2_size(data)
    if not size:
        return {}
    major, flags = data[3], data[5]
    body = data[10:size]
    if flags & 0x80 and major < 4:
        body = body.replace(b"\xff\x00", b"\xff")
    pos = 0
    if flags & 0x40 and len(body) >= 4:
        pos = _syncsafe(body[:4]) if major == 4 else 4 + int.from_bytes(body[:4], "big")
    tags = {}
    id_length, header_length = (3, 6) if major == 2 else (4, 10)
    while pos + header_length <= len(body):
        frame_id = body[pos:pos + id_length].decode("latin-1")
        if not frame_id.strip("\x00") or not frame_id.isalnum():
            break
        if major == 2:
            length = int.from_bytes(body[pos + 3:pos + 6], "big")
        elif major == 4:
            length = _syncsafe(body[pos + 4:pos + 8])
        else:
            length = int.from_bytes(body[pos + 4:pos + 8], "big")
        payload = body[pos + header_length:pos + header_length + length]
        pos += header_length + length
        key = ID3_KEYS.get(frame_id)
        if not key or not payload or key in tags:
            continue
        encoding = payload[0]
        if key == "comment":
            rest = payload[4:]
            terminator = b"\x00\x00" if encoding in (1, 2) else b"\x00"
            split = rest.find(terminator)
            if encoding in (1, 2):
                while split != -1 and split % 2:
                    split = rest.find(terminator, split + 1)
            value = _text(encoding, rest[split + len(terminator):] if split >= 0 else rest)
        else:
            value = _text(encoding, payload[1:])
        if value:
            tags[key] = value
    return tags


def _id3v1(data):
    if len(data) < 128 or data[-128:-125] != b"TAG":
        return {}
    block = data[-128:]
    fields = {"title": block[3:33], "artist": block[33:63], "album": block[63:93],
              "date": block[93:97], "comment": block[97:127]}
    tags = {}
    for key, raw in fields.items():
        value = raw.split(b"\x00")[0].decode("latin-1").strip()
        if value:
            tags[key] = value
    if block[125] == 0 and block[126]:
        tags["track"] = str(block[126])
    return tags


def read_id3(data):
    tags = _id3v1(data)
    tags.update(_id3v2(data))
    return tags


def parse_vorbis_comments(block):
    tags = {}
    try:
        vendor = int.from_bytes(block[0:4], "little")
        pos = 4 + vendor
        count = int.from_bytes(block[pos:pos + 4], "little")
        pos += 4
        for _ in range(count):
            length = int.from_bytes(block[pos:pos + 4], "little")
            entry = block[pos + 4:pos + 4 + length].decode("utf-8", "replace")
            pos += 4 + length
            name, _, value = entry.partition("=")
            key = VORBIS_KEYS.get(name.upper())
            if key and value.strip():
                tags[key] = f"{tags[key]}; {value.strip()}" if key in tags else value.strip()
    except (IndexError, ValueError):
        pass
    return tags
