# Changelog
All notable changes to AirGapped-Web are documented here.

---

## [0.6.0] - 2026-12-16 - Crawler reliability, checksummed backups, and a tested core

0.6.0 is a reliability and integrity release for the Archiver and the offline database. It repairs defects that could lose or mislabel captured data, makes the crawler behave correctly on real sites (redirects, non-page links, hung requests), turns the Backup & Restore feature into one that can detect a damaged file and refuses to be pointed at the wrong one, and adds the first automated test suite and CI workflow the project has had. The browsing experience, page layout, navigation, record schema, storage key, and the file-backed catalog format are unchanged, and a stored database from 0.5.0 opens in 0.6.0 without conversion. Crawled sites captured by 0.6.0 use longer, token-suffixed record ids and, when needed, a numbered folder name (`records/<site>/<date>-2/`), which is the only visible difference in stored data.

The release is mostly structural where it is not corrective. `core.js` and `archiver.js` each did several unrelated jobs; backup handling, crawling, and site export now have their own modules (`backup.js`, `crawler.js`, `site-export.js`), `archiver.js` holds only the page's user interface, and `zip.js` is pure data code with no DOM or download side effects. This makes every non-visual rule testable in Node without a browser, which is what the new `tests/` folder does. Internal JavaScript entry points moved with the code (see Changed and Removed); the app is a static set of files with no external consumers of those names, so nothing outside this folder is affected.

0.6.0 does not move the database out of `localStorage`, so the practical size limit of roughly five million characters per browser origin still applies, and the new usage meter reports an assumed budget rather than a measured one. It does not add JavaScript-rendered page capture, robots.txt handling, login support, or link rewriting between captured pages; links inside a captured page still point at the original addresses and do not work offline. It does not repair duplicate ids already stored by 0.5.0 and earlier (see Fixed).

Verification for this release, stated by what was and was not executed. Executed: `node --test tests/*.test.js` under Node 24 in the authoring environment, 62 tests, 62 passed, 0 failed, 0 skipped; eight deliberate breakages of the code (www comparison, checksum comparison, `..` check, snapshot-id uniqueness, export path filter, content-type check, wrong-file detection, redirect handling) were each caught by at least one test and then reverted; and a manual end-to-end pass in Chromium over `file://` against a local CORS-enabled test site covering a crawl with image, stylesheet, script, `srcset`, redirect, PDF, 404, and folder-scoped links, repeated same-day crawls and manual captures, search, snapshot and page viewing, page download, zip export (opened and CRC-checked with Python's `zipfile`), backup download, restore preview, merge, wrong-file and tampered-file rejection, Stop during a crawl, and a hostile page whose scripts and markup-bearing title did nothing inside the sandbox. That browser pass is not stored in the repository and is not repeated by CI. Not executed: the new workflow on GitHub itself, Firefox, Safari, or Windows browsers, crawls of real public websites, and a database large enough to reach the real `localStorage` limit. Releases 0.1.0 to 0.5.0 had no automated tests, so any behaviour not covered by the 62 tests is unverified by automation.

### Added

- **Automated tests in `tests/`.** Seven files (`core.test.js`, `zip.test.js`, `backup.test.js`, `crawler.test.js`, `site-export.test.js`, `search.test.js`, `wiring.test.js`) run with `node --test tests/*.test.js` and contain 62 tests using only Node's built-in runner. `tests/helpers/env.js` evaluates the real files from `app/modules/` against an in-memory `localStorage`, so the tests exercise exactly the shipped code; `tests/helpers/zipread.js` is an independent ZIP reader so a writer bug cannot be hidden by a matching reader bug. Before this release the project had no automated tests at all.
- **CI workflow `.github/workflows/test-95-airgapped-web.yml`.** Checks that every `app/modules/*.js` file parses with `node --check`, runs the suite on Node 22, publishes pass/fail/skip counts to the job summary, rejects a run that executes zero tests or only skipped tests, and uploads the logs as a seven-day artifact. It triggers on changes under `95_Tooling/AirGapped-Web/` and on manual dispatch.
- **Backup integrity.** `exportBackup()` in the new `app/modules/backup.js` writes schema 2 envelopes that add `counts` and a `checksum` (`{ algorithm: "crc32", value }`) over the compact JSON of the overlay, computed with `AGW.zip.crc32`. `inspect()` validates a parsed file and verifies the checksum without touching storage; `restore()` refuses a file whose checksum does not match. CRC-32 detects accidental corruption and truncation from copying between machines; it is not a signature and does not detect deliberate tampering.
- **Restore preview.** Choosing a file on the Archiver page now reads and checks it immediately and shows its site, page, snapshot, and import counts, export time, writing version, and whether integrity was verified. The Merge and Replace buttons stay disabled until a file has passed; Replace's confirmation now shows the current and incoming counts side by side.
- **Storage usage meter.** `overlayStats()` in `core.js` now returns `quotaEstimate` and `quotaFraction`, and the Backup & Restore panel shows a progress bar with a plain-language label, including a "nearly full" notice at 80%. The 5,000,000-character budget is an assumption because browsers do not expose the real limit.
- **Crawler options and controls.** New `stayInFolder` option (checkbox "Only follow links under the start page's folder", implemented by `scopePrefix()` and `inScope()` in `crawler.js`); a Stop button that ends the crawl after the current page and still saves what was captured; and a `[n/max]` progress prefix on each fetch line in the log.
- **Search upgrades in `search.js`.** Queries are split into terms and every term must match (previously the whole query had to appear as one contiguous string, so "calibration budget" found nothing unless those words were adjacent). Results are ranked by where terms match (title, tags, URL, summary, text), show a short excerpt around the match in page text, and the `?q=` query-string parameter pre-fills the box. The pure entry point is `AGW.searchPages(query, data)`; `AGW.pageMatchesQuery` remains.
- **Download captured HTML.** `page-detail.js` adds a button on pages with stored HTML that saves the page as a single `.html` file through the new shared `AGW.core.downloadFile`.
- **Catalog cross-link validation.** `validateData()` now reports an error when a page's `snapshot_id` points at a snapshot of a different website, and warnings when a website lists a snapshot, a snapshot lists a page, or an import points at a snapshot that belongs elsewhere. The shipped example catalog still validates with zero errors and zero warnings (asserted by a test).
- **Dark colour scheme and keyboard focus styling** in `app/assets/style.css` via `prefers-color-scheme` and `:focus-visible`; inline styles in the Archiver, Snapshot Viewer, and Page views moved to the classes `.log-box`, `.check`, `.mono`, `.meter-row`, `.viewer-frame`, and `.excerpt`. Layout and light-mode colours are unchanged.

### Changed

- **Backup code moved from `core.js` to `app/modules/backup.js`.** `AGW.core.exportOverlay` and `AGW.core.importOverlay` became `AGW.backup.exportBackup` and `AGW.backup.restore`; their file format is a superset of 0.5.0's. From reading the 0.5.0 `importOverlay` source (not by running it), a 0.6.0 backup should also load in 0.5.0 because that code checks `format` and reads `overlay` and ignores the added fields. 0.5.0 (schema 1) backups still restore in 0.6.0, are reported as having no checksum, and are never rejected for lacking one. A schema number higher than this build understands is rejected with a message instead of being half-read.
- **Merge restore also skips ids that exist in the file-backed catalog.** `restore()` previously compared only against the overlay, so a backup could introduce an id already used in `archive/catalog/archive-data.js` and make the home page report duplicate ids. Skipped records are counted and shown in the log. Records that are not objects with a non-empty string `id` are dropped and reported as "malformed" rather than stored.
- **Crawler code moved from `archiver.js` to `app/modules/crawler.js`; site export moved to `app/modules/site-export.js`.** `crawl()` now returns `{ pages, failed, stopped }` instead of a bare array and accepts injectable `fetchPage` and `processPage` steps for testing. Behaviour that did not change: breadth-first order, the 1-100 page clamp, the Manual Capture fallback, and the `inline_html` storage model.
- **Same-site comparison ignores a leading `www.`**, so `example.com` and `www.example.com` count as one site when "Stay on the same domain" is on.
- **Capture with "Inline images & CSS" on now also removes `<script>` elements, `srcset`/`sizes` on inlined images, and `<source>` siblings inside `<picture>`.** Scripts never ran in the sandboxed viewer and only consumed storage; `srcset` and `<source>` took priority over the inlined `src`, so images could still try to load from the internet instead of displaying the stored copy. Images over 1,000,000 bytes are left remote and counted in the log as "blocked or too large" to protect the storage budget. With inlining off, the raw HTML is stored exactly as before.
- **Search text no longer contains script and style code, and block elements are separated by a space.** `extractMeta()` previously used the body's raw `textContent`, so inline JavaScript was searchable and headings fused to the following paragraph ("WelcomeHello"). Pages already stored keep their old text until re-captured.
- **`localArchiveLink()` percent-encodes each path segment**, so file names containing `#`, `?`, spaces, or `%` open correctly; names made only of letters, digits, `-`, `_`, and `.` produce identical links to before. `snapshotPreferredPage()` now matches only a file named exactly `index.html` or `index.htm` (not `myindex.html`) and skips unsafe paths when choosing a default page.
- **Single deletions on the Archiver page ask for confirmation**, matching "Clear all" and the Website page. Export on the Website page now shows its result (success count or the reason it failed) in a status line instead of doing nothing when it fails.
- **Catalog version raised from `0.5.0` to `0.6.0` in `archive/catalog/archive-data.js`**, with the description now saying "checksummed JSON file".
- **Documentation:** `docs/README.md`, `docs/architecture.md`, and `docs/import-workflow.md` describe the new module layout, the backup format, the crawl options, and the test and manual-check procedure, and no longer claim that a `README.md` sits at the project root (it is in `docs/`). Every JavaScript file now carries the six-section header.

### Fixed

- **Captures of the same site on the same day overwrote each other's identity.** `buildBundle()` built snapshot ids as `snapshot-<site>-<date>` and page ids as `page-<site>-<index>`, with only the website id carrying a unique part. A second crawl (or a second Manual Capture of another page of the same host) therefore produced duplicate snapshot and page ids and the same `records/<site>/<date>/` folder: the home page reported duplicate-id errors, `byId()` returned the first record, and a snapshot listed pages from both crawls. All ids now carry the same unique token as the website id and the folder gets a `-2`, `-3` suffix when the name is taken (`buildBundle(startUrl, crawled, existing)`). Sites already stored by 0.5.0 or earlier with colliding ids are not repaired automatically; delete and re-capture them.
- **Restoring the wrong `.json` file in Replace mode could erase the database.** A bare object with none of the four record arrays was accepted as an empty overlay. `inspect()` now rejects any file that is not a recognised backup, and the test suite asserts the stored data is untouched.
- **Export could write outside the archive folder.** A restored or hand-edited record with a `local_path` such as `../../outside.html` was placed verbatim in the export zip. `buildExportFiles()` now includes only paths that pass `isSafeLocalPath()` and reports how many were left out, and `zip.js` `build()` independently throws for absolute, drive-letter, control-character, duplicate, and `..` names.
- **`isSafeLocalPath()` missed trailing traversal and malformed segments.** `records/..`, `records/a/..`, `records//a`, `records/./a`, colons, and control characters are now rejected through a per-segment check; trailing slashes on valid roots (`records/site/2026-07-16/`) remain accepted, and so does the `archives/` prefix the code already allowed.
- **Relative links resolved against the wrong address after a redirect.** `fetchPage()` now returns the final URL and `crawl()` parses and resolves links against it, treats a page reached through two URLs as one capture, and skips redirects that leave the crawl scope. The start page may itself redirect (for example `http` to `https` or to `www`) and defines the scope afterwards.
- **A hung request stopped the crawl forever, and non-page links were stored as pages.** `fetchPage()` now aborts after 20 seconds with a readable message, rejects non-HTML content types and pages over 1,500,000 characters, and `isCrawlableUrl()` skips `mailto:`, non-http schemes, and links ending in common image, document, archive, media, font, stylesheet, and script extensions before fetching.
- **`deleteArchivedWebsite()` and `clearOverlay()` now return whether the write succeeded** instead of silently ignoring a storage failure.

### Removed

- `AGW.zip.download`, `AGW.exportArchivedWebsite`, `AGW.core.exportOverlay`, `AGW.core.importOverlay`, and `AGW._archiver`; their replacements are `AGW.core.downloadFile` plus `AGW.zip.build`, `AGW.siteExport.exportWebsite`, `AGW.backup.exportBackup` and `AGW.backup.restore`, and the exports of `AGW.crawler`. The private `downloadText` helper in `archiver.js` and the download code in `zip.js` were folded into `AGW.core.downloadFile`.

---

## [0.5.0] - 2026-09-10

The largest release since the Archiver landed. **0.5.0 makes the offline crawled
database portable** — the whole thing can now travel as a single self-describing
JSON file, restored anywhere, fully offline, with zero dependencies — and it
**repairs the documentation layout** that had drifted out of sync during the
0.5.0 development cycle. Until now, crawled sites lived only in the browser's
`localStorage` overlay: durable within one browser, but lost on "clear browsing
data" and impossible to carry to another machine or browser without exporting
each site to a zip and hand-pasting it into the file-backed catalog. This release
closes that gap and consolidates every document under a single canonical
`docs/` tree.

### Added — Backup & Restore (portable JSON)

- **Download Full Backup (.json).** A new panel on the Archiver page serializes
  the whole overlay database (all crawled websites, snapshots, pages, and
  imports) into one versioned JSON file named `airgapped-web-backup-<date>.json`.
  The file carries a self-describing envelope (`format`, `schema`, `exported`
  timestamp, `app_version`) so future versions can recognize and migrate it.
- **Restore from a backup file** with two explicit modes:
  - **Merge** — keeps the current database and adds only records whose IDs are
    not already present; duplicate IDs are skipped and counted.
  - **Replace** — overwrites the entire local database with the backup (guarded
    by a confirmation prompt).
- **Live storage-usage indicator.** The Backup & Restore panel shows the current
  record counts and the approximate number of bytes the overlay occupies in
  `localStorage`, so operators can see how close they are to the browser quota
  before a large crawl.
- **New `core.js` API:** `exportOverlay()` (build the backup envelope),
  `importOverlay(backup, mode)` (merge/replace with an added/skipped report and
  quota-safe write), and `overlayStats()` (counts + byte footprint).

### Changed

- **`core.js`** now centralizes overlay shaping in a `sanitizeOverlay()` helper
  used by `readOverlay()`, restore, and stats, guaranteeing the four record
  arrays are always well-formed regardless of what a backup file contains.
- **Archiver page** gains the Backup & Restore section beneath Stored Archives;
  every crawl, capture, delete, and restore refreshes the storage-usage line.
- **`archiver.js`** adds `formatBytes()` and a `downloadText()` helper used to
  build and deliver the JSON backup entirely client-side.
- **Catalog version** bumped from `0.4.0` to `0.5.0` in
  `archive/catalog/archive-data.js`, with an updated archive description that
  mentions portable backups.

### Fixed

- **Documentation layout drift (the big one).** During the 0.5.0 cycle the docs
  had been duplicated at the repository root *and* under `docs/`, then partially
  reverted, leaving the tree in an inconsistent state where the root copies and
  the `docs/` copies disagreed on version and content. This release removes the
  root-level `architecture.md`, `CHANGELOG.md`, and `import-workflow.md`
  duplicates entirely and establishes `docs/` as the single canonical home for
  all three, all updated to 0.5.0. `README.md` remains the only Markdown file at
  the root.
- **Feature regression recovered.** The Backup & Restore capability that had been
  reverted out of `core.js` and `archiver.js` during the layout cleanup is fully
  restored and re-applied on top of the current tree, so no 0.5.0 work is lost.
- **Restore robustness.** `importOverlay()` accepts either a full backup
  envelope or a bare overlay object, rejects unknown formats and non-JSON input
  with a clear message, and never partially writes: a `localStorage` quota
  failure during restore is caught and reported instead of corrupting the
  database.

### Security

- Backup files contain only the same catalog metadata and already-sandboxed
  captured HTML the app stores locally; import reuses the existing escaping and
  sandboxed-iframe rendering paths, so restoring a file grants a page no new
  ability to execute scripts or reach the host app.

### Docs

- `README.md`, `docs/architecture.md`, and `docs/import-workflow.md` now document
  the backup envelope format, the merge/replace restore modes, and the
  storage-usage indicator. `docs/architecture.md` gains a dedicated
  "4. Backup & Restore" section and an expanded security note covering imported
  files. `docs/import-workflow.md` gains a "Backup & Restore (moving the crawled
  database)" section alongside the automatic and manual import paths.

---

## [0.4.0] - 2026-08-23
A large release that turns AirGapped-Web from a passive, file-backed viewer
(0.3.1) into an active offline web archiver: it can crawl a live site, inline
its assets, store everything in an offline database, browse it with no internet,
and export a crawled site back out to real repository files. Everything below
landed in this single 0.4.0 cycle on top of 0.3.1.

### Added — Website Archiver (offline crawler)
- **New module `app/modules/archiver.js` and page `app/pages/archiver.html`.**
  An in-browser crawler that captures a website into the offline database —
  conceptually an offline-first Wayback Machine.
  - Breadth-first crawl using the browser's built-in `fetch` + `DOMParser`
    (zero dependencies). Follows same-domain links from each captured page.
  - Configurable **maximum page count (1–100)** and a **"stay on the same
    domain"** toggle.
  - Extracts **title**, **meta description**, **visible text** (for search),
    and **outbound links** (for the crawl frontier) from every page.
  - **Live crawl log** panel that streams each fetch, capture, link count,
    asset-inlining result, and any CORS/skip messages.
  - **Manual Capture fallback** for CORS-blocked public sites: paste a page URL
    and its HTML source and archive that single page offline.
  - **Stored Archives manager**: list every crawled site with page counts, and
    Open / Export / Delete / Clear-all controls.

- **Base64 asset inlining (offline rendering fidelity).**
  - New **"Inline images & CSS as base64"** option (on by default).
  - During capture, `<img src>` assets are fetched and rewritten as `data:` URIs
    via `FileReader`, and `<link rel="stylesheet">` files are fetched and inlined
    as `<style>` blocks, so captured pages **look right offline**, not just read
    as text.
  - Inlining is best-effort and CORS-aware: assets that can't be fetched are
    skipped and counted in the log rather than breaking the capture.

- **Export a crawled site back to real repository files.**
  - New **"Export to Files (.zip)"** action on both the Archiver's Stored
    Archives list and the Website detail page.
  - Produces a downloadable `.zip` containing `records/<site>/<date>/*.html`
    (rebuilt from the captured HTML) plus a `catalog-snippet.js` with the
    website/snapshot/page/import objects (in **file-backed form**, without the
    inline HTML) ready to paste into `archive/catalog/archive-data.js`, and a
    `README-EXPORT.txt` with step-by-step instructions.
  - This bridges the automatic overlay database and the permanent, file-backed
    manual import workflow.

- **New module `app/modules/zip.js`** — a tiny, dependency-free ZIP writer
  (STORE method, CRC-32, UTF-8 filenames, correct local + central directory
  records and EOCD) used to build the export download entirely in the browser.

- **Offline database overlay in `core.js`.**
  - Crawled sites are persisted to browser `localStorage` under
    `agw_archive_overlay_v1` and **merged** into `core.getData()`, so they
    appear immediately under Websites, Search, and the Snapshot Viewer with no
    file editing and no page reload logic elsewhere.
  - New storage API: `readOverlay()`, `saveArchivedSite()` (quota-safe, returns
    success), `deleteArchivedWebsite()`, `clearOverlay()`, `isArchivedWebsite()`.

- **Inline content rendering across viewers.**
  - `snapshot-viewer.js` now prefers a captured inline home page and renders it
    with `<iframe srcdoc>`; it falls back to the original local-file iframe for
    file-backed snapshots.
  - `page-detail.js` renders a page's captured `inline_html` the same way when
    present.
  - Both inline frames use a locked-down sandbox (**no** `allow-scripts`, **no**
    `allow-same-origin`) so archived pages can't execute scripts or reach the
    host app.

### Changed
- **`core.getData()`** merges the base file catalog (`window.AGW_DATA`) with the
  localStorage overlay database on every read.
- **`validateData()`** now understands inline records: a page is valid if it has
  `inline_html` **or** a safe `local_path`; crawler snapshots/imports carry an
  `inline` flag that suppresses the "invalid local root path" warning (they are
  database-backed, not file-backed).
- **New `core.pageHasContent()`** helper centralizes the "is this page
  renderable?" check.
- **Navigation** — an **Archiver** link was added to the nav bar on every page
  and on `index.html`, plus a Start-Here entry on the home page. Imports and
  Site Map now reference the Archiver.
- **`website-list.js` / `website-detail.js`** — crawled sites show a
  **"crawled"** badge; the detail page gains **Export to Files** and
  **Delete This Crawled Site** actions.
- **`import-registry.js`** — the Import Workflow panel now documents both the
  automatic (Archiver) and manual (file-backed) paths.
- **Catalog version** bumped from `0.3.1` to `0.4.0` in
  `archive/catalog/archive-data.js`, with an updated archive description.
- **Docs rewritten** — `README.md`, `docs/architecture.md`, and
  `docs/import-workflow.md` now cover the Archiver, the overlay database,
  inline assets, export, and the honest browser limits.

### Fixed
- **Duplicate page filenames.** `buildBundle()` now de-duplicates generated
  page filenames (e.g. two pages with the same title no longer collide on
  `index.html` / `<title>.html`); each gets a unique `-N` suffix.
- **Silent storage failures.** `saveArchivedSite()`/`writeOverlay()` now catch
  `localStorage` quota (and other write) errors and return a success flag; the
  Archiver reports "storage quota exceeded" and suggests fewer pages or turning
  off image inlining, instead of failing silently.
- **Home-page selection for snapshots.** The Snapshot Viewer now explicitly
  picks the first inline page as the offline home view rather than relying on a
  file-path heuristic that never matched crawled records.
- **Page-record links in the Snapshot Viewer** no longer render a broken
  "Open Preserved File" link for inline (database-backed) pages that have no
  on-disk file.
- **Metadata escaping** is applied consistently to all crawled titles,
  descriptions, URLs, and tags before they are inserted into the DOM.

### Security
- Captured HTML is rendered only in a sandboxed iframe **without** script
  execution and **without** same-origin access to the host application.
- The ZIP export is generated fully client-side; nothing is uploaded anywhere.

### Notes / Known limits (browser reality)
- **CORS:** browsers block cross-origin `fetch` for many public sites, so a
  from-`file://` crawler cannot silently crawl arbitrary public sites the way a
  server-side archiver can. The **Manual Capture** panel covers those cases.
- **Asset inlining** is likewise subject to CORS; images/CSS that refuse
  cross-origin fetches are skipped (text, structure, and metadata always
  persist).
- **Storage size:** base64 inlining increases the stored size; very large crawls
  can hit the browser's `localStorage` quota. Use **Export to Files** for
  permanent, unbounded storage in the repo.
- Crawling and inlining touch the network **once** (during capture); all
  browsing afterward is fully offline.
- Fully backward compatible with the existing file-backed manual import workflow
  and the original record schema. Zero dependencies, no build step, still runs
  directly from `file://`.
