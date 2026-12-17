/*
 * File: tests/search.test.js
 *
 * Purpose
 * -------
 * Verifies `app/modules/search.js`: multi-term matching, ranking, excerpts, and empty queries.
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
 * Terms spread across title/text/website fields, missing terms, empty and whitespace queries, pages without text, and case differences.
 *
 * Known limitations
 * -----------------
 * Rendering is not tested here (needs a DOM).
 *
 * Examples
 * --------
 * node --test tests/search.test.js
 */
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { loadApp, emptyCatalog } = require("./helpers/env");

function setup(){
    const data = Object.assign(emptyCatalog(), {
        websites: [{ id: "w1", title: "Field Notes", domain: "notes.test", description: "A lab notebook", tags: ["lab"] }],
        snapshots: [{ id: "s1", website_id: "w1", label: "Spring crawl", description: "" }],
        pages: [
            { id: "p1", website_id: "w1", snapshot_id: "s1", title: "Calibration procedure", summary: "How to calibrate", text: "Use the reference standard before each run.", tags: ["howto"], original_url: "https://notes.test/cal" },
            { id: "p2", website_id: "w1", snapshot_id: "s1", title: "Meeting minutes", summary: "Weekly sync", text: "We discussed the calibration schedule and budget at length.", tags: [], original_url: "https://notes.test/min" },
            { id: "p3", website_id: "w1", snapshot_id: "s1", title: "Empty page", summary: "", tags: [], original_url: "https://notes.test/empty" }
        ]
    });
    return loadApp({ modules: ["core.js", "search.js"], data });
}

test("every term must match, in any order and in any field", () => {
    const { AGW } = setup();
    const ids = q => AGW.searchPages(q, AGW.core.getData()).map(h => h.page.id);
    assert.deepEqual(ids("calibration"), ["p1", "p2"]);
    assert.deepEqual(ids("calibration budget"), ["p2"]);
    assert.deepEqual(ids("budget calibration"), ["p2"]);
    assert.deepEqual(ids("reference lab"), ["p1"]);          // text on the page + tag on its website
    assert.deepEqual(ids("calibration zebra"), []);
    assert.deepEqual(ids("  CALIBRATION   Procedure "), ["p1"]);
});

test("title matches outrank text-only matches", () => {
    const { AGW } = setup();
    const hits = AGW.searchPages("calibration", AGW.core.getData());
    assert.equal(hits[0].page.id, "p1");
    assert.ok(hits[0].score > hits[1].score);
});

test("an empty or blank query lists every page in catalog order", () => {
    const { AGW } = setup();
    for (const q of ["", "   ", null, undefined])
        assert.deepEqual(AGW.searchPages(q, AGW.core.getData()).map(h => h.page.id), ["p1", "p2", "p3"]);
});

test("excerpts appear only when the match is in the page text and are trimmed around it", () => {
    const { AGW } = setup();
    const byId = Object.fromEntries(AGW.searchPages("calibration", AGW.core.getData()).map(h => [h.page.id, h]));
    assert.equal(byId.p1.excerpt, "");
    assert.ok(byId.p2.excerpt.toLowerCase().includes("calibration"));
    const long = loadApp({ modules: ["core.js", "search.js"], data: Object.assign(emptyCatalog(), {
        websites: [{ id: "w" }], snapshots: [{ id: "s", website_id: "w" }],
        pages: [{ id: "p", website_id: "w", snapshot_id: "s", title: "T", text: "x".repeat(300) + " needle " + "y".repeat(300) }] }) });
    const ex = long.AGW.searchPages("needle", long.AGW.core.getData())[0].excerpt;
    assert.ok(ex.includes("needle") && ex.length <= 165 && ex.startsWith("\u2026") && ex.endsWith("\u2026"), ex);
});

test("pageMatchesQuery keeps the single-page helper working", () => {
    const { AGW } = setup();
    const page = AGW.core.getData().pages[1];
    assert.equal(AGW.pageMatchesQuery(page, "budget"), true);
    assert.equal(AGW.pageMatchesQuery(page, "calibration procedure"), false);
});
