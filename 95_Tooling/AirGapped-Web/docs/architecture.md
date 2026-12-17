# AirGapped-Web Architecture Reference

Technical reference for AirGapped-Web v0.6.0.
For project purpose and startup instructions, see README.md in this folder.
For the content registration procedure, see import-workflow.md.

---

## 1. Design Constraints

| Constraint | Consequence |
|---|---|
| Runs from file:// | No server-side application layer is required |
| No dependencies | Pure browser HTML, CSS, and JavaScript; tests use only Node's built-in runner |
| Fully auditable | Small, readable, single-purpose modules |
| Portable | Catalog paths are archive-relative, never machine-specific |
| Long-lived | Open standards and local files remain the foundation |

The Archiver reaches the network only when the user runs a crawl; all browsing is offline.

---

## 2. Modules and Ownership

Every page loads `archive/catalog/archive-data.js`, then `core.js`, then only the modules it needs.

| Module | Owns | Depends on |
|---|---|---|
| `core.js` | Overlay storage, merged data (`getData`), escaping, links, path-safety rules, `downloadFile`, catalog validation | none |
| `zip.js` | Pure ZIP writer (`build`) and `crc32` | none |
| `backup.js` | Backup envelope, checksum, `inspect`, `restore` | `core`, `zip` |
| `crawler.js` | URL rules, `fetchPage`, parsing, asset inlining, `crawl`, `buildBundle` | `core` |
| `site-export.js` | Zip export of one crawled site | `core`, `zip` |
| `archiver.js` | Archiver page UI only | `core`, `crawler`, `backup`, `site-export` |
| `search.js` | Multi-term search, ranking, excerpts, search UI | `core` |
| `website-list.js`, `website-detail.js`, `page-detail.js`, `snapshot-viewer.js`, `sitemap.js`, `import-registry.js`, `archive-summary.js` | One view each | `core` (`website-detail.js` also `site-export`) |

`tests/wiring.test.js` enforces that every page script exists, loads in dependency order, and that every module is loaded by some page.

---

## 3. Data Sources

The application reads from two merged sources via `core.getData()`:

1. **Base catalog** — `archive/catalog/archive-data.js` (`window.AGW_DATA`). Hand-authored, file-backed records.
2. **Overlay database** — browser `localStorage` key `agw_archive_overlay_v1`. Written by the Archiver. Holds crawled websites, snapshots, pages, and imports.

`getData()` concatenates the two so every view (Websites, Search, Snapshot, etc.) sees both without special-casing.

### Storage API (core.js)

| Function | Purpose |
|---|---|
| `readOverlay()` / `writeOverlay(overlay)` | Read the database (always four arrays) / write it (returns `false` on failure) |
| `saveArchivedSite(bundle)` | Append a crawled website+snapshot+pages+import |
| `deleteArchivedWebsite(id)` | Remove a crawled site and its records |
| `clearOverlay()` | Wipe all crawled sites |
| `isArchivedWebsite(id)` | Whether a website came from the overlay |
| `overlayStats()` | Record counts, serialized size, and a usage fraction of an assumed 5,000,000-character budget |

---

## 4. The Archiver

Pipeline (`crawler.js`, driven by `archiver.js`):

```
start URL
-> normalizeUrl()            add scheme if missing
-> crawl() (breadth-first)   fetchPage() + processPage(), scope rules, page cap, Stop
-> buildBundle()             website + snapshot + pages(+inline_html) + import records
-> core.saveArchivedSite()   persist into the overlay database
```

- **fetchPage** aborts after 20 s, rejects non-HTML content types and pages over 1,500,000 characters, and returns the final URL after redirects. Links are resolved against that final URL.
- **Scope**: same domain (a leading `www.` is ignored), optional "start page's folder" restriction, links to images, documents, archives, media, fonts, scripts, and stylesheets are never fetched.
- **Page bytes** are stored on each page record as `inline_html`, so snapshots render offline via `<iframe srcdoc>`. With inlining on, `<script>` elements are removed, small images become `data:` URIs (their `srcset`/`<source>` alternatives are removed), and stylesheets become `<style>` blocks.
- **Search text** (`text`, first 4000 characters) excludes script/style code and separates block elements with spaces.
- **Ids**: `buildBundle(startUrl, crawled, existing)` gives every website, snapshot, page, and import id a shared unique token, and picks `records/<site>/<date>/`, then `-2`, `-3`, ... if that folder name is already used. Repeated captures never collide.
- **CORS fallback**: pages the browser refuses to fetch are logged and skipped; Manual Capture archives one pasted page.
- **Caps**: page count is clamped to 1-100.

Testable pieces are exposed on `AGW.crawler`; `crawl()` accepts `deps.fetchPage` and `deps.processPage` so the loop can be tested without a network or DOM.

---

## 5. Backup & Restore (backup.js)

The overlay lives only in `localStorage`, which is per-browser and cleared with browsing data. Backup & Restore makes it portable without a server.

### Backup envelope (schema 2)

```json
{
  "format": "airgapped-web-overlay-backup",
  "schema": 2,
  "exported": "<ISO-8601 timestamp>",
  "app_version": "<archive.version>",
  "counts": { "websites": 0, "snapshots": 0, "pages": 0, "imports": 0 },
  "checksum": { "algorithm": "crc32", "value": "<8 hex digits>" },
  "overlay": { "websites": [], "snapshots": [], "pages": [], "imports": [] }
}
```

`checksum.value` is the CRC-32 of the compact `JSON.stringify` of `overlay`. It detects accidental damage such as truncation or a bad copy; it does not authenticate the file or detect deliberate tampering.

### Reading a file

- `inspect(parsed)` validates without touching storage: an object with the right `format` (or a bare overlay with at least one of the four arrays), a schema not newer than 2, and a matching checksum when one is present. Schema 1 files (0.5.0) have no checksum and are accepted with `integrity: "none"`. Any other JSON file is rejected.
- `restore(parsed, mode)` accepts only what `inspect` accepts, drops records that are not objects with a non-empty string `id` (reported as `invalid`), then:
  - **merge** (default) adds records whose ids are not already in the overlay **or** the file-backed catalog; skipped duplicates are counted.
  - **replace** overwrites the whole overlay.
- A storage-quota failure returns `ok: false` and leaves the existing database unchanged.

The Archiver page runs `inspect` as soon as a file is chosen and enables Merge/Replace only for a file that passed.

---

## 6. Record Schema Additions

Backward compatible additions used by crawled records:

- **page.inline_html** — the captured HTML string. `core.pageHasContent()` treats a page as renderable if it has `inline_html` OR a safe `local_path`.
- **snapshot.inline / import.inline** — flags that suppress the "invalid local root path" warning for crawler records (which are database-backed, not file-backed).

The manual file-backed schema is unchanged.

### Validation (`core.validateData`)

Errors: missing or duplicate ids, references to missing records, and a page whose snapshot belongs to a different website. Warnings: no usable content or path, an invalid root path on a non-inline record, and website/snapshot/page/import lists that point at records belonging elsewhere.

---

## 7. Path Rules

`isSafeLocalPath(path)` accepts a path only if, after converting `\` to `/` and ignoring one trailing `/`, it has at least two segments, starts with `records` or `archives`, and has no empty, `.`, or `..` segment, no `:`, and no control characters. `localArchiveLink(path)` percent-encodes each segment. The same rule gates which pages a zip export may contain, and `zip.js` independently refuses unsafe entry names.

---

## 8. Rendering Inline Content and Security Model

- `snapshot-viewer.js` and `page-detail.js` render captured HTML with `<iframe srcdoc="..." sandbox="allow-popups">`: no scripts, no same-origin access, no top navigation.
- File-backed snapshots keep their `allow-same-origin allow-forms allow-popups` sandbox (still no scripts).
- All metadata is escaped with `escapeHtml()` before insertion.
- Backup files carry only the same metadata and already-sandboxed HTML the app stores; restore validates and filters records before writing, and export refuses unsafe paths.

---

## 9. Testing

Automated (no dependencies; Node 20 or newer):

```text
cd 95_Tooling/AirGapped-Web
node --test tests/*.test.js
```

`tests/helpers/env.js` evaluates the real files from `app/modules/` against an in-memory `localStorage`. The same command runs in `.github/workflows/test-95-airgapped-web.yml`, which also parses every module with `node --check`.

Not covered by automation, and checked by hand in a real browser after changes to these areas: `processPage` / `inlineAssets` (need a DOM), the `render*` functions, and file download. A repeatable manual pass: serve a small site with CORS headers, crawl it from `app/pages/archiver.html` opened over `file://`, then view the snapshot, search, export, back up, and restore.

---

## 10. Architectural Boundary

Still a static browser application: no server, no database engine, no build system, no package manager. The overlay "database" is plain JSON in localStorage and its backup is plain JSON on disk. The only network activity is user-initiated crawling.
