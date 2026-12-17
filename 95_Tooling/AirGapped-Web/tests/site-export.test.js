/*
 * File: tests/site-export.test.js
 *
 * Purpose
 * -------
 * Verifies `app/modules/site-export.js`: what goes into an exported site zip.
 *
 * Communication / relationships
 * -----------------------------
 * Uses `tests/helpers/env.js` to load the real modules. Run by
 * `.github/workflows/test-95-airgapped-web.yml` and locally with
 * `node --test tests/*.test.js` from the project folder.
 *
 * Settings / parameters
 * ---------------------
 * None; each test loads a fresh app and storage.
 *
 * Edge cases
 * ----------
 * Stored paths that would escape the archive folder (for example from a restored backup), a site with nothing exportable, and an unknown website.
 *
 * Known limitations
 * -----------------
 * The browser download itself is stubbed; `AGW.core.downloadFile` is covered by the manual browser check.
 *
 * Examples
 * --------
 * node --test tests/site-export.test.js
 */
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { loadApp, sampleBundle } = require("./helpers/env");
const { readZip } = require("./helpers/zipread");

function setup(){
    const env = loadApp({ modules: ["core.js", "zip.js", "site-export.js"] });
    const downloads = [];
    env.AGW.core.downloadFile = (name, data, mime) => downloads.push({ name, data, mime });
    return Object.assign(env, { downloads });
}

test("exportWebsite zips every page, a file-backed catalog snippet, and instructions", () => {
    const { AGW, downloads } = setup();
    AGW.core.saveArchivedSite(sampleBundle("a", 3));
    const result = AGW.siteExport.exportWebsite(AGW.core.readOverlay().websites[0]);
    assert.equal(result.ok, true);
    assert.equal(result.files, 3);
    assert.equal(downloads.length, 1);
    assert.equal(downloads[0].name, "a-test-export.zip");
    assert.equal(downloads[0].mime, "application/zip");
    const z = readZip(downloads[0].data);
    assert.deepEqual(Object.keys(z).sort(), [
        "README-EXPORT.txt", "catalog-snippet.js",
        "records/a/2026-12-16/index.html", "records/a/2026-12-16/p1.html", "records/a/2026-12-16/p2.html"
    ].sort());
    assert.equal(z["records/a/2026-12-16/index.html"].text, "<p>hello a 0</p>");
    assert.ok(!z["catalog-snippet.js"].text.includes("inline_html"), "snippet is in file-backed form");
    assert.ok(z["catalog-snippet.js"].text.includes('"id": "page-a-2"'));
});

test("pages with unsafe stored paths are left out and reported, never written to the zip", () => {
    const { AGW, downloads } = setup();
    const b = sampleBundle("a", 3);
    b.pages[1].local_path = "../../outside/evil.html";
    b.pages[2].local_path = "C:/windows/evil.html";
    AGW.core.saveArchivedSite(b);
    const result = AGW.siteExport.exportWebsite(AGW.core.readOverlay().websites[0]);
    assert.equal(result.ok, true);
    assert.equal(result.skipped, 2);
    assert.match(result.message, /2 page\(s\) with unsafe paths were left out/);
    const names = Object.keys(readZip(downloads[0].data));
    assert.ok(names.every(n => !n.includes("..") && !n.includes(":")), names.join(", "));
    assert.ok(!names.some(n => n.includes("evil")));
});

test("a site with nothing exportable downloads nothing and says why", () => {
    const { AGW, downloads } = setup();
    const b = sampleBundle("a", 1);
    b.pages[0].local_path = "../x.html";
    AGW.core.saveArchivedSite(b);
    const result = AGW.siteExport.exportWebsite(AGW.core.readOverlay().websites[0]);
    assert.equal(result.ok, false);
    assert.match(result.message, /Nothing to export.*unsafe/);
    assert.equal(downloads.length, 0);
    assert.equal(AGW.siteExport.exportWebsite(null).ok, false);
});
