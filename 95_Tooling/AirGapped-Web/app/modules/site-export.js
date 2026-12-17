/*
 * File: app/modules/site-export.js
 *
 * Purpose
 * -------
 * Turns one crawled site from the browser overlay into a downloadable .zip of
 * real repository files: `records/<site>/<date>/*.html` plus a
 * `catalog-snippet.js` and `README-EXPORT.txt`, so a crawl can be promoted into
 * the permanent file-backed catalog.
 *
 * Communication / relationships
 * -----------------------------
 * Called by `archiver.js` (Stored Archives list) and `website-detail.js`
 * (Website page). Reads the overlay through `AGW.core.readOverlay`, builds the
 * archive with `AGW.zip.build`, and delivers it with `AGW.core.downloadFile`.
 *
 * Settings / parameters
 * ---------------------
 * `exportWebsite(website)` takes a website record from the overlay and returns
 * `{ ok, message, files, skipped }`. `buildExportFiles(website, overlay)` is
 * the pure half used by tests.
 *
 * Edge cases
 * ----------
 * Pages whose `local_path` fails `AGW.core.isSafeLocalPath` (for example a
 * restored backup containing `../` paths) are left out of the zip and counted
 * in `skipped`, so an export can never write outside the archive folder. A site
 * with no exportable pages returns `ok: false` and downloads nothing.
 *
 * Known limitations
 * -----------------
 * Text-only: pages are exported from their stored HTML, with whatever assets
 * were inlined at capture time. ZIP64 is not supported (see `zip.js`).
 *
 * Examples
 * --------
 * const result = AGW.siteExport.exportWebsite(website);
 * if (!result.ok) console.log(result.message);
 */
(function () {
    "use strict";
    window.AGW = window.AGW || {};
    const core = AGW.core;

    function zipNameFor(website){
        const slug = String(website.domain || website.title || "site").toLowerCase()
            .replace(/[^a-z0-9]+/g, "-").replace(/(^-+|-+$)/g, "").slice(0, 60) || "site";
        return slug + "-export.zip";
    }

    // Pure: choose exportable records and build the file list for the zip.
    function buildExportFiles(website, overlay){
        const snapshots = overlay.snapshots.filter(s => s && s.website_id === website.id);
        const allPages = overlay.pages.filter(p => p && p.website_id === website.id);
        const imports = overlay.imports.filter(i => i && i.website_id === website.id);
        const pages = allPages.filter(p => core.isSafeLocalPath(p.local_path));
        const skipped = allPages.length - pages.length;
        const files = [];
        for (const p of pages){
            files.push({ name: core.normalizeLocalPath(p.local_path), text: p.inline_html || "<!-- no captured html -->" });
        }
        // Catalog objects in file-backed form (no inline_html).
        const stripPage = p => ({
            id: p.id, website_id: p.website_id, snapshot_id: p.snapshot_id,
            title: p.title, original_url: p.original_url, local_path: p.local_path,
            summary: p.summary, captured: p.captured, tags: p.tags, text: p.text
        });
        const stripSnap = s => ({
            id: s.id, website_id: s.website_id, label: s.label, captured: s.captured,
            root_path: s.root_path, description: s.description, page_ids: s.page_ids
        });
        const stripImp = i => ({
            id: i.id, website_id: i.website_id, snapshot_id: i.snapshot_id, label: i.label,
            imported: i.imported, source_type: i.source_type, source_note: i.source_note,
            root_path: i.root_path, status: i.status
        });
        const snippet =
            "// Paste these into the matching arrays in archive/catalog/archive-data.js\n" +
            "// websites:\n" + JSON.stringify(website, null, 4) + ",\n\n" +
            "// snapshots:\n" + snapshots.map(s => JSON.stringify(stripSnap(s), null, 4)).join(",\n") + ",\n\n" +
            "// pages:\n" + pages.map(p => JSON.stringify(stripPage(p), null, 4)).join(",\n") + ",\n\n" +
            "// imports:\n" + imports.map(i => JSON.stringify(stripImp(i), null, 4)).join(",\n") + ",\n";
        files.push({ name: "catalog-snippet.js", text: snippet });
        files.push({ name: "README-EXPORT.txt", text:
            "AirGapped-Web export for: " + (website.title || website.id) + "\n" +
            "Original URL: " + (website.original_url || "") + "\n\n" +
            "1. Copy the 'records/...' folder into your project's archive/ directory.\n" +
            "2. Open catalog-snippet.js and paste each block into the matching array\n" +
            "   in archive/catalog/archive-data.js.\n" +
            "3. Open index.html and confirm Catalog status: Valid.\n" });
        return { files, pageCount: pages.length, skipped };
    }

    function exportWebsite(website){
        if (!website || !website.id) return { ok: false, message: "No website selected.", files: 0, skipped: 0 };
        const built = buildExportFiles(website, core.readOverlay());
        if (built.pageCount === 0){
            const why = built.skipped ? " (" + built.skipped + " page(s) were skipped because their stored paths are unsafe)" : "";
            return { ok: false, message: "Nothing to export for that site" + why + ".", files: 0, skipped: built.skipped };
        }
        let bytes;
        try { bytes = AGW.zip.build(built.files); }
        catch (e) { return { ok: false, message: "Export failed: " + e.message, files: 0, skipped: built.skipped }; }
        core.downloadFile(zipNameFor(website), bytes, "application/zip");
        const note = built.skipped ? " " + built.skipped + " page(s) with unsafe paths were left out." : "";
        return { ok: true, message: "Exported " + built.pageCount + " page(s) to " + zipNameFor(website) + "." + note, files: built.pageCount, skipped: built.skipped };
    }

    AGW.siteExport = { exportWebsite, buildExportFiles, zipNameFor };
})();
