/*
 * File: tests/zip.test.js
 *
 * Purpose
 * -------
 * Verifies the ZIP writer and CRC-32 in `app/modules/zip.js`.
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
 * Unsafe, duplicate, and non-ASCII entry names; empty input.
 *
 * Known limitations
 * -----------------
 * Archives are parsed by a small reader in this file, not by an external unzip tool; `docs/architecture.md` describes the extra manual check.
 *
 * Examples
 * --------
 * node --test tests/zip.test.js
 */
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { loadApp } = require("./helpers/env");
const { readZip } = require("./helpers/zipread");

const enc = s => new TextEncoder().encode(s);

test("crc32 matches the standard check value", () => {
    const { AGW } = loadApp({ modules: ["zip.js"] });
    assert.equal(AGW.zip.crc32(enc("123456789")), 0xCBF43926);
    assert.equal(AGW.zip.crc32(new Uint8Array(0)), 0);
});

test("build produces a readable archive with correct names, contents, and checksums", () => {
    const { AGW } = loadApp({ modules: ["zip.js"] });
    const bytes = AGW.zip.build([
        { name: "records/a/index.html", text: "<p>h\u00e9llo</p>" },
        { name: "catalog-snippet.js", text: "// x" },
        { name: "records/a/\u65e5\u672c.html", text: "" }
    ]);
    const z = readZip(bytes);
    assert.deepEqual(Object.keys(z).sort(), ["catalog-snippet.js", "records/a/index.html", "records/a/\u65e5\u672c.html"].sort());
    assert.equal(z["records/a/index.html"].text, "<p>h\u00e9llo</p>");
    for (const entry of Object.values(z)) assert.equal(AGW.zip.crc32(entry.data), entry.crc);
});

test("build normalizes backslashes and accepts an empty file list", () => {
    const { AGW } = loadApp({ modules: ["zip.js"] });
    assert.deepEqual(Object.keys(readZip(AGW.zip.build([{ name: "records\\a\\b.html", text: "x" }]))), ["records/a/b.html"]);
    assert.equal(Object.keys(readZip(AGW.zip.build([]))).length, 0);
});

test("build refuses names that could escape the extraction folder", () => {
    const { AGW } = loadApp({ modules: ["zip.js"] });
    for (const name of ["../evil.html", "records/../../evil", "/abs/path", "C:/windows/x", "a\\..\\b", "", "   ", "bad\u0000name", null])
        assert.throws(() => AGW.zip.build([{ name, text: "x" }]), /ZIP entry name/, JSON.stringify(name));
});

test("build refuses duplicate entry names", () => {
    const { AGW } = loadApp({ modules: ["zip.js"] });
    assert.throws(() => AGW.zip.build([{ name: "a.txt", text: "1" }, { name: "a\\.txt".replace("\\.", "."), text: "2" }]), /Duplicate ZIP entry/);
});
