# AirGapped-Web Import Workflow

There are now two ways to add a website to AirGapped-Web, plus a Backup & Restore
path for moving the whole crawled database between browsers or machines.

---

## Option A — Automatic (Archiver)

1. Open **Archiver** (`app/pages/archiver.html`).
2. Enter a start URL and a page limit (1-100). Optionally keep the crawl on the same domain, restrict it to the start page's folder, and choose whether to inline images and CSS (scripts are removed in that mode).
3. Click **Start Crawl & Archive**. Captured pages are written into the offline database (browser localStorage) and appear instantly under Websites, Search, and the Snapshot Viewer. Use **Stop** to end early; pages captured so far are still saved. Pages that fail, time out after 20 seconds, or are not HTML are skipped and listed in the log.
4. If a public site is CORS-blocked, use **Manual Capture**: open the page in your browser, copy its source, paste it with the URL, and archive that single page.

Crawled sites can be removed from the Website page ("Delete This Crawled Site") or from the Archiver's "Stored Archives" list.

---

## Option B — Manual file-backed import

For permanent, file-backed archives that live in the repo itself:

1. Place preserved files under `archive/records/<site-id>/<date>/`.
2. Add website, snapshot, page, and import records to `archive/catalog/archive-data.js`.
3. Open `index.html` and confirm **Catalog status: Valid**.

### Catalog path rule

Stored paths are archive-relative and must begin with `records/` (the validator also accepts `archives/`). Do not store `archive/...`, `.` or `..` segments, absolute machine paths, drive letters, or remote URLs. Names containing spaces, `#`, or `?` are allowed; links to them are percent-encoded automatically.

### Record schema

- **website**: id, title, original_url, domain, description, tags, snapshot_ids
- **snapshot**: id, website_id, label, captured, root_path, description, page_ids
- **page**: id, website_id, snapshot_id, title, original_url, local_path, summary, captured, tags, text
- **import**: id, website_id, snapshot_id, label, imported, source_type, source_note, root_path, status

Crawler records additionally use `page.inline_html` (offline bytes) and an `inline` flag on snapshots/imports.

---

## Backup & Restore (moving the crawled database)

The crawled database (Option A) lives only in the browser's local storage. To
move it, keep it safe, or recover it after clearing browser data, use the
**Backup & Restore** panel on the Archiver page.

1. **Download Full Backup (.json)** writes the entire overlay database — every
   crawled website, snapshot, page, and import — to a single portable file named
   `airgapped-web-backup-<date>.json`. The file includes record counts and a
   CRC-32 checksum.
2. On another machine or browser, choose that file under **Restore from a backup
   file**. The page reads it immediately and shows what it contains and whether
   its integrity check passed. A file that is not a backup, is from a newer
   version, or fails its checksum is refused and nothing changes. Then:
   - **Merge into Database** — keeps whatever is already there and adds only
     records with new IDs (duplicates, including IDs already used by the
     file-backed catalog, are skipped and counted), or
   - **Replace Database** — overwrites the whole local database with the backup
     after a confirmation that shows the current and incoming counts.
3. The panel also shows a **storage-usage** meter (record counts, characters
   stored, and a percentage of an assumed 5,000,000-character limit; the real
   limit varies by browser and is not exposed).

Backups made by 0.5.0 have no checksum and still restore, with a note that
integrity could not be checked. The checksum catches accidental damage (a bad
copy, a truncated file); it does not prove who made the file.

Backup files are plain JSON and move entirely offline — there is no server and
no sync service; carrying the file *is* the sync mechanism. For permanent,
unbounded storage, prefer **Export to Files (.zip)** into the file-backed catalog
(Option B). Export includes only pages whose stored paths are safe and tells you
if any were left out.
