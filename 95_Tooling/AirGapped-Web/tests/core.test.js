/*
 * File: tests/core.test.js
 *
 * Purpose
 * -------
 * Verifies `app/modules/core.js`: path safety, link building, overlay storage,
 * catalog merge, statistics, and catalog validation.
 *
 * Communication / relationships
 * -----------------------------
 * Uses `tests/helpers/env.js` to load the real module. Run by
 * `.github/workflows/test-95-airgapped-web.yml` and locally with
 * `node --test tests/*.test.js` from the project folder.
 *
 * Settings / parameters
 * ---------------------
 * None; each test builds its own catalog and storage.
 *
 * Edge cases
 * ----------
 * Covers traversal, scheme, control-character, and encoded-name paths; full
 * storage; duplicate ids; and cross-linked records.
 *
 * Known limitations
 * -----------------
 * Rendering functions need a DOM and are covered by the manual browser check.
 *
 * Examples
 * --------
 * node --test tests/core.test.js
 */
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { loadApp, sampleBundle, shippedCatalog, emptyCatalog } = require("./helpers/env");

test("isSafeLocalPath accepts archive-relative record paths", () => {
    const { AGW } = loadApp();
    for (const p of ["records/site/2026-12-16/index.html", "records/a/b", "archives/x/y.html", "records\\site\\page.html", "records/site/2026-07-16/"])
        assert.equal(AGW.core.isSafeLocalPath(p), true, p);
});

test("isSafeLocalPath rejects traversal, schemes, absolute and malformed paths", () => {
    const { AGW } = loadApp();
    const bad = [
        "", null, undefined, 42, "records", "records/", "/records/a/b", "//evil/x", "../records/a",
        "records/../secret", "records/a/..", "records/./a", "records//a", "records/a/../../b",
        "records\\..\\secret", "http://example.com/records/a", "records/a:b", "C:/records/a", "other/a/b",
        "records/a\u0000b", "records/a\nb", "javascript:alert(1)"
    ];
    for (const p of bad) assert.equal(AGW.core.isSafeLocalPath(p), false, JSON.stringify(p));
});

test("localArchiveLink percent-encodes each segment and refuses unsafe paths", () => {
    const { AGW } = loadApp();
    assert.equal(AGW.core.localArchiveLink("records/my site/a#b.html"), "../../archive/records/my%20site/a%23b.html");
    assert.equal(AGW.core.localArchiveLink("records/site/2026-12-16/"), "../../archive/records/site/2026-12-16");
    assert.equal(AGW.core.localArchiveLink("records/../x"), "");
});

test("snapshotPreferredPage prefers a real index file and skips unsafe paths", () => {
    const { AGW } = loadApp();
    const snapshot = { id: "s", root_path: "records/a/d/" };
    const pages = [
        { local_path: "../evil.html" },
        { local_path: "records/a/d/myindex.html" },
        { local_path: "records/a/d/index.html" }
    ];
    assert.equal(AGW.core.snapshotPreferredPage(snapshot, pages), "../../archive/records/a/d/index.html");
    assert.equal(AGW.core.snapshotPreferredPage(snapshot, [{ local_path: "../evil.html" }]), "../../archive/records/a/d/index.html");
});

test("escapeHtml escapes markup and quotes", () => {
    const { AGW } = loadApp();
    assert.equal(AGW.core.escapeHtml(`<a href="x" onclick='y'>&`), "&lt;a href=&quot;x&quot; onclick=&#039;y&#039;&gt;&amp;");
    assert.equal(AGW.core.escapeHtml(null), "");
});

test("saveArchivedSite and getData merge the overlay after the base catalog", () => {
    const base = shippedCatalog();
    const { AGW } = loadApp({ data: base });
    assert.equal(AGW.core.saveArchivedSite(sampleBundle("a")), true);
    const data = AGW.core.getData();
    assert.equal(data.websites.length, base.websites.length + 1);
    assert.equal(data.websites[0].id, base.websites[0].id);
    assert.equal(AGW.core.isArchivedWebsite("website-a"), true);
    assert.equal(AGW.core.isArchivedWebsite(base.websites[0].id), false);
});

test("deleteArchivedWebsite removes every record that belongs to the site only", () => {
    const { AGW } = loadApp();
    AGW.core.saveArchivedSite(sampleBundle("a"));
    AGW.core.saveArchivedSite(sampleBundle("b"));
    AGW.core.deleteArchivedWebsite("website-a");
    const o = AGW.core.readOverlay();
    assert.deepEqual(o.websites.map(w => w.id), ["website-b"]);
    assert.ok(o.pages.every(p => p.website_id === "website-b"));
    assert.equal(o.snapshots.length, 1);
    assert.equal(o.imports.length, 1);
});

test("writes report failure instead of throwing when storage is full", () => {
    const { AGW } = loadApp({ quotaChars: 200 });
    assert.equal(AGW.core.saveArchivedSite(sampleBundle("a", 5)), false);
    assert.deepEqual(AGW.core.readOverlay().websites, []);
});

test("a corrupt overlay reads as empty rather than throwing", () => {
    const { AGW, storage } = loadApp();
    storage.setItem("agw_archive_overlay_v1", "{not json");
    assert.deepEqual(AGW.core.readOverlay(), { websites: [], snapshots: [], pages: [], imports: [] });
});

test("overlayStats reports counts and a usage fraction capped at 1", () => {
    const { AGW } = loadApp();
    AGW.core.saveArchivedSite(sampleBundle("a", 3));
    const st = AGW.core.overlayStats();
    assert.deepEqual([st.websites, st.snapshots, st.pages, st.imports], [1, 1, 3, 1]);
    assert.ok(st.bytes > 0 && st.quotaFraction > 0 && st.quotaFraction <= 1);
});

test("the shipped example catalog validates with no errors or warnings", () => {
    const { AGW } = loadApp({ data: shippedCatalog() });
    const v = AGW.core.validateData();
    assert.deepEqual(v.errors, []);
    assert.deepEqual(v.warnings, []);
});

test("a stored crawled site validates cleanly alongside the base catalog", () => {
    const { AGW } = loadApp({ data: shippedCatalog() });
    AGW.core.saveArchivedSite(sampleBundle("a"));
    const v = AGW.core.validateData();
    assert.deepEqual(v.errors, []);
    assert.deepEqual(v.warnings, []);
});

test("validateData flags duplicate ids across catalog and overlay", () => {
    const { AGW } = loadApp({ data: shippedCatalog() });
    const dup = sampleBundle("a");
    dup.snapshot.id = shippedCatalog().snapshots[0].id;
    AGW.core.saveArchivedSite(dup);
    assert.ok(AGW.core.validateData().errors.some(e => e.startsWith("Duplicate snapshot ID")));
});

test("validateData flags a page whose snapshot belongs to a different website", () => {
    const { AGW } = loadApp();
    const a = sampleBundle("a"), b = sampleBundle("b");
    a.pages[0].snapshot_id = "snapshot-b";
    AGW.core.saveArchivedSite(a); AGW.core.saveArchivedSite(b);
    const v = AGW.core.validateData();
    assert.ok(v.errors.some(e => e.includes("page-a-0") && e.includes("its snapshot belongs to website")), v.errors.join("\n"));
});

test("validateData warns about a page with no content and no safe path", () => {
    const { AGW } = loadApp();
    const a = sampleBundle("a");
    a.pages[0].inline_html = ""; a.pages[0].local_path = "../escape.html";
    a.website.snapshot_ids = ["snapshot-a"];
    AGW.core.saveArchivedSite(a);
    const v = AGW.core.validateData();
    assert.ok(v.warnings.some(w => w.includes("no inline content and no valid local path")));
    assert.equal(v.errors.length, 0);
});

test("validateData reports records missing ids and dangling references", () => {
    const { AGW } = loadApp({ data: Object.assign(emptyCatalog(), { pages: [{ title: "no id" }, { id: "p", website_id: "w", snapshot_id: "s", local_path: "records/a/b.html" }] }) });
    const v = AGW.core.validateData();
    assert.ok(v.errors.includes("A page record is missing an ID."));
    assert.ok(v.errors.some(e => e.includes("references missing website w")));
    assert.ok(v.errors.some(e => e.includes("references missing snapshot s")));
});
