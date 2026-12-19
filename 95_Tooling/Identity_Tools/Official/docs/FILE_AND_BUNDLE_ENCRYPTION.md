# File and Bundle Encryption

Vault and Biometrics can seal arbitrary file bytes. Bulk workflows combine
selected files and directory trees into a ZIP bundle, then seal that bundle
as chunks plus a manifest.

File extensions do not determine whether bytes can be sealed. Successful
processing still depends on readable inputs, valid parameters, available
resources, and the cryptographic integration's limits.

## Payload size

Since 1.10.0 a single sealed payload has no size cap: content up to 16 MiB is
sealed as one v3 message (`BSR2-S64-SIV/3`) and anything larger as a
BSR-STREAM-1 payload. Before 1.10.0 the legacy envelope refused anything over
16 MiB, which is why the bulk workflows below exist.

Bulk workflows still split content into chunks, 8 MiB by default, which keeps
each sealed record and vault write a bounded size. Bundles written by earlier
releases restore unchanged.

## Chunk and manifest model

The bulk representation records chunk order, total content size, and a
whole-content SHA-256 fingerprint.

Restore opens the chunks, reassembles the content, and checks the recorded
size and fingerprint.

This detects missing or inconsistent content relative to the stored manifest.
It is not an independently authenticated historical record or proof that the
original source files were trustworthy.

## Memory and temporary storage

The current implementation is not a bounded-memory streaming archive system.

For path bundles:

1. A ZIP archive is built in memory.
2. Its bytes are divided into chunks for sealing.

Restore reassembles the complete bundle in memory and extracts it from there.
Neither step writes the archive to a temporary directory; releases before
1.3.15, 1.4.6, and 1.10.6 did, and deleted it afterwards without erasing it
(`LTS-2028-1.3-SEC-8`).

Consequences:

- Large bundles can exhaust memory; for a moment while the archive is taken
  out of its buffer, two copies of it are held.
- The stored JSON representation adds overhead.
- Restored files are written as ordinary plaintext files and replace files of
  the same name in the output folder without asking (KI-016, KI-017).
- Chunking does not establish an unlimited-size guarantee.

## Replacing and deleting bundles

From 1.3.15, 1.4.6, and 1.10.6, replacing a Vault bundle under the same record
id removes the previous bundle's chunk records once the new bundle is stored,
and `python cli.py vault delete <manifest id>` deletes the bundle's chunk
records and then its manifest. Deleting a bundle asks for the passphrase,
because the chunk ids are sealed inside the manifest; deleting any other record
does not. Attaching a Biometrics bundle under an existing name removes every
`<name>.chunkN` the new bundle does not use, and `biometrics remove-attachment`
removes every `<name>.chunkN` of the bundle (`LTS-2028-1.3-COR-19`,
`LTS-2028-1.3-COR-20`).

Vault chunk records that an earlier release left behind are not found
automatically (KI-015); they are listed as `[bundle-chunk]` records labelled
`<bundle label> (part N)` and can be deleted by id. The desktop interface has
no delete for Vault bundles (KI-014).

## Files, folders, and drive roots

Drive roots are traversed as directory trees. This is not sector-level disk
imaging or a complete system-backup mechanism.

Unreadable files can be skipped. A completed operation must be checked for its
reported skipped-file information.

The workflow does not promise a consistent snapshot of files changing during
collection, preservation of every filesystem attribute, or complete recovery
of a running operating system.

## Throughput

Earlier development documentation reports approximately:

- 1,376 bytes per second for sealing a small sample.
- 1,479 bytes per second for restoring a small sample.

Those are historical sample measurements, not current-machine benchmarks or
guaranteed sustained rates.

Measure representative data on the intended deployment before selecting a
bundle size. Whole-drive processing should not be described as practical
merely because chunking can represent multiple envelopes.

## Vault CLI

Run from the selected application root.

```bash
python -m vault.app --vault v.json encrypt-file report.pdf

python -m vault.app --vault v.json decrypt-file \
  RECORD_ID restored-report.pdf

python -m vault.app --vault v.json encrypt-paths \
  report.pdf Photos --label research-bundle

python -m vault.app --vault v.json restore-paths \
  RECORD_ID restored-output
```

Replace `RECORD_ID` with the actual identifier returned by the application.

## Biometrics CLI

An enrolled identity is required.

```bash
python cli.py biometrics attach alice report.pdf --name report.pdf

python cli.py biometrics extract-attachment \
  alice report.pdf restored-report.pdf

python cli.py biometrics attach-paths \
  alice research-bundle report.pdf Photos

python cli.py biometrics restore-paths \
  alice research-bundle restored-output

python cli.py biometrics remove-attachment alice research-bundle
```

## GUI

```bash
python app.py
```

Use the Vault file/bundle controls or the Biometrics attachment controls.

The shared path-selection panel uses Tkinter file and directory pickers.
Native drag-and-drop is not part of this layout.

## Restore safety

Restore writes files into the selected destination. Use a dedicated output
directory and check the result before replacing original data.

The implementation delegates archive extraction to `zipfile`; it is not a
complete hostile-archive sandbox, resource quota system, or transactional
restore engine.

An interrupted operation can leave partial output or stored chunks. Keep
independent backups until a restore has been checked.

## Implementation map

- `vault/store/vault_service.py`: standalone file records.
- `vault/store/bulk_file_service.py`: Vault chunks and path bundles.
- `biometrics/engine/attachments.py`: standalone identity attachments.
- `biometrics/engine/bulk_attachments.py`: attachment chunks and path bundles.
- `gui/widgets/path_panel.py`: shared path selection.

## Tests

Relevant regression tests include:

- `vault/tests/test_file_records.py`
- `vault/tests/test_bulk_file_service.py`
- `biometrics/tests/test_attachments.py`
- `biometrics/tests/test_bulk_attachments.py`

These tests are not a certification of unlimited-size processing, full-drive
backup correctness, crash recovery, or every platform's filesystem behavior.

## Cryptographic caveat

BSR2 is unreviewed research cryptography. Chunking and successful round trips
do not establish independent security assurance.

See [BSR2 integration and threat model](BSR2_INTEGRATION.md).

### Chunk-size validation

`vault encrypt-paths` and `biometrics attach-paths` accept `--chunk-mb` from 1
to 15 only, and both check it before anything is processed (the biometrics
check was added in 1.10.3, `LTS-2028-COR-10`). The bulk APIs
(`BulkFileService`, `attach_large_bytes()`, `attach_paths()`) reject a
`chunk_bytes` that is not a positive integer with an error; the 15 MiB ceiling
applies to the two commands only. See KI-006 under Resolved in
`KNOWN_ISSUES.md`.
