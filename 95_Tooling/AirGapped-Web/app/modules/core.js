/*
 * File: app/modules/core.js
 *
 * Purpose
 * -------
 * Foundation module for every AirGapped-Web page. Owns the browser-storage
 * overlay database (crawled sites), the merged view of the file-backed
 * catalog plus that overlay (`getData`), HTML escaping, link builders, the
 * local-path safety rules, file download, and catalog validation.
 *
 * Communication / relationships
 * -----------------------------
 * Loaded first on every page, after `archive/catalog/archive-data.js`, which
 * supplies `window.AGW_DATA`. Every other module reads `AGW.core`. The
 * crawler writes through `saveArchivedSite`; `backup.js` restores through
 * `readOverlay`, `writeOverlay`, and `sanitizeOverlay`; viewers read through
 * `getData` and the `website*` / `snapshot*` helpers. This file calls no other
 * AirGapped-Web module.
 *
 * Settings / parameters
 * ---------------------
 * `STORAGE_KEY` (`agw_archive_overlay_v1`) names the localStorage entry.
 * `QUOTA_ESTIMATE_CHARS` is the assumed localStorage budget used only for the
 * usage meter; browsers do not expose the real limit.
 *
 * Edge cases
 * ----------
 * Unreadable or corrupt overlay JSON reads as an empty overlay. Writes return
 * `false` instead of throwing when storage is full or disabled. Paths are
 * accepted only when they stay under `records/` or `archives/` with no `.`,
 * `..`, empty, drive-letter, or control-character segments.
 *
 * Known limitations
 * -----------------
 * localStorage is synchronous and small (commonly about 5 million characters
 * per origin), and the whole overlay is rewritten on every save. The quota
 * estimate is an assumption, not a measurement.
 *
 * Examples
 * --------
 * const data = AGW.core.getData();
 * AGW.core.isSafeLocalPath("records/site/2026-12-16/index.html"); // true
 * AGW.core.isSafeLocalPath("records/../secret.txt");              // false
 */
(function () {
    "use strict";
    window.AGW = window.AGW || {};

    // ---- Storage overlay -------------------------------------------------
    // Crawled sites are written here so they appear in the app immediately,
    // with zero file editing and zero dependencies.
    const STORAGE_KEY = "agw_archive_overlay_v1";
    const QUOTA_ESTIMATE_CHARS = 5000000;
    const RECORD_TYPES = ["websites", "snapshots", "pages", "imports"];

    function emptyOverlay(){ return { websites: [], snapshots: [], pages: [], imports: [] }; }

    // Coerce an arbitrary parsed value into the four-array overlay shape.
    function sanitizeOverlay(raw){
        const o = raw && typeof raw === "object" ? raw : {};
        const out = {};
        for (const type of RECORD_TYPES) out[type] = Array.isArray(o[type]) ? o[type] : [];
        return out;
    }
    function readOverlay(){
        try {
            const raw = window.localStorage.getItem(STORAGE_KEY);
            if (!raw) return emptyOverlay();
            return sanitizeOverlay(JSON.parse(raw));
        } catch (e) { return emptyOverlay(); }
    }
    // Returns true on success, false if storage failed (e.g. quota exceeded).
    function writeOverlay(overlay){
        try {
            window.localStorage.setItem(STORAGE_KEY, JSON.stringify(overlay));
            return true;
        } catch (e) {
            return false;
        }
    }
    // Merge a fully-formed archived site (website + snapshot + pages + import)
    // into the overlay database. Returns true on success, false on failure.
    function saveArchivedSite(bundle){
        const overlay = readOverlay();
        if (bundle.website) overlay.websites.push(bundle.website);
        if (bundle.snapshot) overlay.snapshots.push(bundle.snapshot);
        if (Array.isArray(bundle.pages)) for (const p of bundle.pages) overlay.pages.push(p);
        if (bundle.import) overlay.imports.push(bundle.import);
        return writeOverlay(overlay);
    }
    function deleteArchivedWebsite(websiteId){
        const overlay = readOverlay();
        overlay.pages = overlay.pages.filter(p => p && p.website_id !== websiteId);
        overlay.snapshots = overlay.snapshots.filter(s => s && s.website_id !== websiteId);
        overlay.imports = overlay.imports.filter(i => i && i.website_id !== websiteId);
        overlay.websites = overlay.websites.filter(w => w && w.id !== websiteId);
        return writeOverlay(overlay);
    }
    function clearOverlay(){ return writeOverlay(emptyOverlay()); }
    function isArchivedWebsite(id){
        return readOverlay().websites.some(w => w && w.id === id);
    }
    // Record counts plus the serialized size of the overlay, for the usage meter.
    function overlayStats(){
        const overlay = readOverlay();
        let chars = 0;
        try { chars = JSON.stringify(overlay).length; } catch (e) { chars = 0; }
        return {
            websites: overlay.websites.length,
            snapshots: overlay.snapshots.length,
            pages: overlay.pages.length,
            imports: overlay.imports.length,
            bytes: chars,
            quotaEstimate: QUOTA_ESTIMATE_CHARS,
            quotaFraction: Math.min(1, chars / QUOTA_ESTIMATE_CHARS)
        };
    }

    // ---- Data access (base catalog + overlay merged) ---------------------
    function getBaseCatalog() {
        const source = window.AGW_DATA || {};
        return {
            archive: source.archive && typeof source.archive === "object" ? source.archive : {},
            websites: Array.isArray(source.websites) ? source.websites : [],
            snapshots: Array.isArray(source.snapshots) ? source.snapshots : [],
            pages: Array.isArray(source.pages) ? source.pages : [],
            imports: Array.isArray(source.imports) ? source.imports : []
        };
    }
    function getData() {
        const base = getBaseCatalog();
        const overlay = readOverlay();
        return {
            archive: base.archive,
            websites: base.websites.concat(overlay.websites),
            snapshots: base.snapshots.concat(overlay.snapshots),
            pages: base.pages.concat(overlay.pages),
            imports: base.imports.concat(overlay.imports)
        };
    }
    function escapeHtml(value) {
        if (value === null || value === undefined) return "";
        return String(value)
            .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
            .replace(/"/g, "&quot;").replace(/'/g, "&#039;");
    }
    function byId(items, id) {
        if (!Array.isArray(items) || !id) return null;
        for (const item of items) if (item && item.id === id) return item;
        return null;
    }
    function getQueryParam(name) { return new URLSearchParams(window.location.search).get(name); }
    function normalize(value) { return String(value || "").trim().toLowerCase(); }
    function websiteLink(id){ return "website.html?id=" + encodeURIComponent(id || ""); }
    function pageLink(id){ return "page.html?id=" + encodeURIComponent(id || ""); }
    function snapshotLink(id){ return "snapshot.html?id=" + encodeURIComponent(id || ""); }
    function snapshotPages(sid){ return getData().pages.filter(p => p && p.snapshot_id === sid); }
    function websiteSnapshots(wid){ return getData().snapshots.filter(s => s && s.website_id === wid); }
    function websitePages(wid){ return getData().pages.filter(p => p && p.website_id === wid); }
    function websiteImports(wid){ return getData().imports.filter(i => i && i.website_id === wid); }
    function renderLink(href, label, className, target){
        const safeHref = escapeHtml(href || "#");
        const safeLabel = escapeHtml(label || href || "Link");
        const cls = className ? ' class="' + escapeHtml(className) + '"' : "";
        const tgt = target ? ' target="' + escapeHtml(target) + '" rel="noopener noreferrer"' : "";
        return '<a href="' + safeHref + '"' + cls + tgt + '>' + safeLabel + '</a>';
    }
    function renderTags(tags){
        if (!Array.isArray(tags) || tags.length === 0) return '<span class="empty">No tags recorded.</span>';
        return tags.map(t => '<span class="tag">' + escapeHtml(t) + '</span>').join("");
    }
    function renderNotFound(title, message){
        return '<section class="panel"><h2>' + escapeHtml(title) + '</h2><p>' + escapeHtml(message) +
               '</p><p><a href="../../index.html">Return to Home</a></p></section>';
    }

    // ---- Local path rules ------------------------------------------------
    function normalizeLocalPath(path){ if (typeof path !== "string") return ""; return path.trim().replace(/\\/g, "/"); }
    // A safe path is archive-relative, begins with records/ or archives/, has
    // at least one more segment, and contains no traversal or scheme tricks.
    function isSafeLocalPath(path){
        let p = normalizeLocalPath(path);
        if (!p) return false;
        if (p.endsWith("/")) p = p.slice(0, -1);
        if (/[\u0000-\u001f\u007f:]/.test(p)) return false;
        const segments = p.split("/");
        if (segments.length < 2) return false;
        if (segments[0] !== "records" && segments[0] !== "archives") return false;
        for (const seg of segments) if (seg === "" || seg === "." || seg === "..") return false;
        return true;
    }
    // Build a link from a page under app/pages/ to a file under archive/.
    // Each segment is percent-encoded so names containing #, ?, or spaces work.
    function localArchiveLink(path){
        if (!isSafeLocalPath(path)) return "";
        const segments = normalizeLocalPath(path).replace(/\/+$/, "").split("/");
        return "../../archive/" + segments.map(encodeURIComponent).join("/");
    }
    // A page is "renderable" if it has inline captured HTML OR a safe local path.
    function pageHasContent(page){
        return !!(page && (page.inline_html || isSafeLocalPath(page.local_path)));
    }
    function stripTrailingSlash(path){ return normalizeLocalPath(path).replace(/\/+$/, ""); }
    function snapshotIndexPath(snapshot){
        if (!snapshot || !snapshot.root_path) return "";
        return localArchiveLink(stripTrailingSlash(snapshot.root_path) + "/index.html");
    }
    function isIndexFile(path){
        const base = normalizeLocalPath(path).split("/").pop().toLowerCase();
        return base === "index.html" || base === "index.htm";
    }
    function snapshotPreferredPage(snapshot, pages){
        if (!snapshot) return "";
        const list = Array.isArray(pages) ? pages : snapshotPages(snapshot.id);
        const linkable = list.filter(p => p && localArchiveLink(p.local_path));
        const index = linkable.find(p => isIndexFile(p.local_path));
        if (index) return localArchiveLink(index.local_path);
        if (linkable.length > 0) return localArchiveLink(linkable[0].local_path);
        return snapshotIndexPath(snapshot);
    }

    // ---- Download --------------------------------------------------------
    // Deliver text or bytes to the user as a file, entirely client-side.
    function downloadFile(filename, data, mime){
        const blob = new Blob([data], { type: mime || "application/octet-stream" });
        const url = URL.createObjectURL(blob);
        const a = document.createElement("a");
        a.href = url;
        a.download = filename || "download";
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        setTimeout(() => URL.revokeObjectURL(url), 1000);
    }

    // ---- Validation ------------------------------------------------------
    function collectIds(items, recordType, errors){
        const ids = new Set();
        for (const item of items) {
            if (!item || typeof item.id !== "string" || !item.id.trim()) { errors.push("A " + recordType + " record is missing an ID."); continue; }
            if (ids.has(item.id)) errors.push("Duplicate " + recordType + " ID: " + item.id + ".");
            ids.add(item.id);
        }
        return ids;
    }
    function validateData(){
        const data = getData(); const errors = []; const warnings = [];
        const websiteIds = collectIds(data.websites, "website", errors);
        const snapshotIds = collectIds(data.snapshots, "snapshot", errors);
        const pageIds = collectIds(data.pages, "page", errors);
        collectIds(data.imports, "import", errors);
        const snapshotById = new Map(); for (const s of data.snapshots) if (s && s.id && !snapshotById.has(s.id)) snapshotById.set(s.id, s);
        const pageById = new Map(); for (const p of data.pages) if (p && p.id && !pageById.has(p.id)) pageById.set(p.id, p);
        for (const w of data.websites) { if (!w || !w.id) continue;
            if (Array.isArray(w.snapshot_ids)) for (const sid of w.snapshot_ids) {
                if (!snapshotIds.has(sid)) errors.push("Website " + w.id + " references missing snapshot " + sid + ".");
                else if (snapshotById.get(sid).website_id !== w.id) warnings.push("Website " + w.id + " lists snapshot " + sid + ", which belongs to website " + String(snapshotById.get(sid).website_id || "") + ".");
            } }
        for (const s of data.snapshots) { if (!s || !s.id) continue;
            if (!websiteIds.has(s.website_id)) errors.push("Snapshot " + s.id + " references missing website " + String(s.website_id || "") + ".");
            if (Array.isArray(s.page_ids)) for (const pid of s.page_ids) {
                if (!pageIds.has(pid)) errors.push("Snapshot " + s.id + " references missing page " + pid + ".");
                else if (pageById.get(pid).snapshot_id !== s.id) warnings.push("Snapshot " + s.id + " lists page " + pid + ", which belongs to snapshot " + String(pageById.get(pid).snapshot_id || "") + ".");
            }
            if (!isSafeLocalPath(s.root_path) && !s.inline) warnings.push("Snapshot " + s.id + " has an invalid local root path."); }
        for (const p of data.pages) { if (!p || !p.id) continue;
            if (!websiteIds.has(p.website_id)) errors.push("Page " + p.id + " references missing website " + String(p.website_id || "") + ".");
            if (!snapshotIds.has(p.snapshot_id)) errors.push("Page " + p.id + " references missing snapshot " + String(p.snapshot_id || "") + ".");
            else if (snapshotById.get(p.snapshot_id).website_id !== p.website_id) errors.push("Page " + p.id + " belongs to website " + String(p.website_id || "") + " but its snapshot belongs to website " + String(snapshotById.get(p.snapshot_id).website_id || "") + ".");
            if (!pageHasContent(p)) warnings.push("Page " + p.id + " has no inline content and no valid local path."); }
        for (const i of data.imports) { if (!i || !i.id) continue;
            if (!websiteIds.has(i.website_id)) errors.push("Import " + i.id + " references missing website " + String(i.website_id || "") + ".");
            if (!snapshotIds.has(i.snapshot_id)) errors.push("Import " + i.id + " references missing snapshot " + String(i.snapshot_id || "") + ".");
            else if (snapshotById.get(i.snapshot_id).website_id !== i.website_id) warnings.push("Import " + i.id + " points at snapshot " + i.snapshot_id + ", which belongs to a different website.");
            if (!isSafeLocalPath(i.root_path) && !i.inline) warnings.push("Import " + i.id + " has an invalid local root path."); }
        return { valid: errors.length === 0, errors, warnings };
    }
    AGW.core = {
        getData, getBaseCatalog, escapeHtml, byId, getQueryParam, normalize, websiteLink, pageLink, snapshotLink,
        snapshotPages, websiteSnapshots, websitePages, websiteImports, renderLink, renderTags, renderNotFound,
        normalizeLocalPath, isSafeLocalPath, localArchiveLink, pageHasContent,
        snapshotIndexPath, snapshotPreferredPage, validateData, downloadFile,
        // storage overlay API
        readOverlay, writeOverlay, sanitizeOverlay, saveArchivedSite, deleteArchivedWebsite, clearOverlay,
        isArchivedWebsite, overlayStats, RECORD_TYPES
    };
})();
