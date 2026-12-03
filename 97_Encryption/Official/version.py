"""
File: version.py

Purpose
-------
Single source of truth for the release identity of the Brisart Research Archive
97_Encryption project (BrisartSecurityResearch). The command line, the
research reports, and the tests read the release from here, and the documents
must agree with it. The brisart_security library does not import it.

Communication / relationships
-----------------------------
Imported by cli.py (``info`` and ``--version``), gui/window.py (the window
title), research/run_research_suite.py (report provenance), and
tests/test_entry_points.py. No imports of its own.

Settings / parameters
---------------------
PROJECT_RELEASE        Semantic project release string ("0.5.0-alpha").
RELEASE_NAME           Human release name ("BSR2 Alpha 4").
PERMUTATION_ID         Identifier of the frozen BSR2 permutation.
LEGACY_ENVELOPE_ID     Algorithm identifier of the JSON/hex version 2 envelope.
SEALED_FORMAT_VERSION  Binary sealed-message format version (3).
STREAM_FORMAT_VERSION  Chunked stream format version (1).
ARCHIVE_FORMAT_VERSION Brisart Secure Archive (.bsa) format version (1).

Edge cases
----------
The release, the permutation, and each container format are versioned
independently. Bumping PROJECT_RELEASE never changes a wire format by itself.
0.4.1-alpha added Ed25519 signatures (brisart_security/signature.py), and
0.5.0-alpha moved the modules into the brisart_security package, made
encryption and decryption faster, fixed bugs, and added the window; neither
changed a format version, and RELEASE_NAME stays "BSR2 Alpha 4".

Known limitations
-----------------
Constants only. Nothing here validates that the documents agree with it; the
release checklist in docs/TESTING.md covers that.

Examples
--------
>>> from version import PROJECT_RELEASE
>>> PROJECT_RELEASE
'0.5.0-alpha'
"""

PROJECT_RELEASE = "0.5.0-alpha"
RELEASE_NAME = "BSR2 Alpha 4"
PERMUTATION_ID = "BSR2-P1024"
LEGACY_ENVELOPE_ID = "BSR2-ARX-SPONGE-ETM"
SEALED_FORMAT_VERSION = 3
STREAM_FORMAT_VERSION = 1
ARCHIVE_FORMAT_VERSION = 1
