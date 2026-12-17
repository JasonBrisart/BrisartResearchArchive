/*
 * File: tests/backup.test.js
 *
 * Purpose
 * -------
 * Verifies `app/modules/backup.js`: envelope contents, checksum verification, inspect, and merge/replace restore.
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
 * Wrong files, tampered or newer-schema backups, legacy schema-1 backups, malformed records, ids shared with the file catalog, and a full browser quota.
 *
 * Known limitations
 * -----------------
 * The CRC-32 check is for accidental corruption only, so no test claims tamper-proofing.
 *
 * Examples
 * --------
 * node --test tests/backup.test.js
 */
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { loadApp, sampleBundle, shippedCatalog } = require("./helpers/env");

const MODULES = ["core.js", "zip.js", "backup.js"];
const load = o => loadApp(Object.assign({ modules: MODULES }, o || {}));
const roundTrip = envelope => JSON.parse(JSON.stringify(envelope));
// The app is a set of browser globals, so only one environment can be live at a time:
// build any "other machine" backup first, then load the environment under test.
function backupOf(tags){
    const src = load();
    for (const [tag, pages] of tags) src.AGW.core.saveArchivedSite(sampleBundle(tag, pages));
    return roundTrip(src.AGW.backup.exportBackup());
}

test("exportBackup builds a self-describing, checksummed envelope", () => {
    const { AGW } = load({ data: Object.assign(shippedCatalog(), { archive: { version: "9.9.9" } }) });
    AGW.core.saveArchivedSite(sampleBundle("a", 3));
    const env = AGW.backup.exportBackup();
    assert.equal(env.format, "airgapped-web-overlay-backup");
    assert.equal(env.schema, 2);
    assert.equal(env.app_version, "9.9.9");
    assert.deepEqual(env.counts, { websites: 1, snapshots: 1, pages: 3, imports: 1 });
    assert.equal(env.checksum.algorithm, "crc32");
    assert.match(env.checksum.value, /^[0-9a-f]{8}$/);
    assert.equal(env.checksum.value, AGW.backup.checksum(env.overlay));
});

test("a backup survives JSON serialization and restores into an empty database with a verified checksum", () => {
    const text = JSON.stringify(backupOf([["a", 3]]), null, 2);
    const srcOverlay = JSON.parse(text).overlay;
    const dst = load();
    const report = dst.AGW.backup.inspect(JSON.parse(text));
    assert.equal(report.ok, true);
    assert.equal(report.integrity, "verified");
    assert.deepEqual(report.counts, { websites: 1, snapshots: 1, pages: 3, imports: 1 });
    const res = dst.AGW.backup.restore(JSON.parse(text), "merge");
    assert.equal(res.ok, true);
    assert.deepEqual(res.added, { websites: 1, snapshots: 1, pages: 3, imports: 1 });
    assert.deepEqual(dst.AGW.core.readOverlay(), srcOverlay);
    assert.deepEqual(dst.AGW.core.validateData().errors, []);
});

test("merge adds only new ids and counts the duplicates it skips", () => {
    const env = backupOf([["a", 2], ["b", 1]]);
    const { AGW } = load();
    AGW.core.saveArchivedSite(sampleBundle("a", 2));
    const res = AGW.backup.restore(env, "merge");
    assert.equal(res.ok, true);
    assert.deepEqual(res.added, { websites: 1, snapshots: 1, pages: 1, imports: 1 });
    assert.deepEqual(res.skipped, { websites: 1, snapshots: 1, pages: 2, imports: 1 });
    assert.equal(AGW.core.readOverlay().websites.length, 2);
});

test("merge skips ids that already exist in the file-backed catalog", () => {
    const base = shippedCatalog();
    const { AGW } = load({ data: base });
    const clash = sampleBundle("x");
    clash.website.id = base.websites[0].id;
    const res = AGW.backup.restore({ format: AGW.backup.FORMAT, schema: 2, overlay: { websites: [clash.website], snapshots: [], pages: [], imports: [] } }, "merge");
    assert.equal(res.ok, true);
    assert.equal(res.skipped.websites, 1);
    assert.equal(AGW.core.readOverlay().websites.length, 0);
    assert.deepEqual(AGW.core.validateData().errors, []);
});

test("replace overwrites the whole overlay", () => {
    const env = backupOf([["new", 1]]);
    const { AGW } = load();
    AGW.core.saveArchivedSite(sampleBundle("old", 4));
    const res = AGW.backup.restore(env, "replace");
    assert.equal(res.ok, true);
    assert.deepEqual(AGW.core.readOverlay().websites.map(w => w.id), ["website-new"]);
    assert.equal(AGW.core.readOverlay().pages.length, 1);
});

test("a JSON file that is not a backup is rejected and never wipes the database", () => {
    const { AGW } = load();
    AGW.core.saveArchivedSite(sampleBundle("a", 2));
    for (const wrong of [{}, { name: "package.json", version: "1.0.0" }, [], [1, 2], "text", 7, null, { format: "airgapped-web-overlay-backup" }, { overlay: "nope", format: "airgapped-web-overlay-backup" }]) {
        const res = AGW.backup.restore(wrong, "replace");
        assert.equal(res.ok, false, JSON.stringify(wrong));
    }
    assert.equal(AGW.core.readOverlay().pages.length, 2);
});

test("an unrecognized format or a newer schema is rejected with a clear message", () => {
    const { AGW } = load();
    assert.match(AGW.backup.restore({ format: "something-else", overlay: {} }, "merge").error, /Unrecognized backup format/);
    assert.match(AGW.backup.restore({ format: AGW.backup.FORMAT, schema: 3, overlay: {} }, "merge").error, /newer/);
});

test("a damaged backup fails its integrity check and changes nothing", () => {
    const env = backupOf([["a", 2]]);
    env.overlay.pages[0].title = "tampered or truncated in transit";
    const dst = load(); dst.AGW.core.saveArchivedSite(sampleBundle("keep", 1));
    const report = dst.AGW.backup.inspect(env);
    assert.equal(report.ok, false);
    assert.equal(report.integrity, "mismatch");
    const res = dst.AGW.backup.restore(env, "replace");
    assert.equal(res.ok, false);
    assert.match(res.error, /integrity check/);
    assert.deepEqual(dst.AGW.core.readOverlay().websites.map(w => w.id), ["website-keep"]);
});

test("legacy schema-1 backups without a checksum and bare overlay objects still restore", () => {
    const { AGW } = load();
    const legacy = { format: "airgapped-web-overlay-backup", schema: 1, exported: "2026-09-10T00:00:00Z", app_version: "0.5.0", overlay: { websites: [sampleBundle("a").website], snapshots: [], pages: [], imports: [] } };
    const report = AGW.backup.inspect(legacy);
    assert.equal(report.ok, true);
    assert.equal(report.integrity, "none");
    assert.equal(report.schema, 1);
    assert.equal(AGW.backup.restore(legacy, "merge").added.websites, 1);
    const bare = { websites: [sampleBundle("b").website], snapshots: [], pages: [], imports: [] };
    assert.equal(AGW.backup.restore(bare, "merge").ok, true);
    assert.equal(AGW.core.readOverlay().websites.length, 2);
});

test("records without a string id are dropped and counted, not stored", () => {
    const { AGW } = load();
    const overlay = { websites: [sampleBundle("a").website, { title: "no id" }, "string", 5, null, { id: "" }, { id: 7 }], snapshots: [], pages: [], imports: [] };
    const res = AGW.backup.restore({ format: AGW.backup.FORMAT, schema: 2, overlay }, "replace");
    assert.equal(res.ok, true);
    assert.equal(res.invalid, 6);
    assert.deepEqual(AGW.core.readOverlay().websites.map(w => w.id), ["website-a"]);
});

test("a storage quota failure during restore reports an error and leaves the database untouched", () => {
    const env = backupOf([["big", 6]]);
    const dst = load({ quotaChars: 400 });
    dst.AGW.core.saveArchivedSite({ website: { id: "w", snapshot_ids: [] } });
    const before = JSON.stringify(dst.AGW.core.readOverlay());
    const res = dst.AGW.backup.restore(env, "replace");
    assert.equal(res.ok, false);
    assert.match(res.error, /quota/);
    assert.equal(JSON.stringify(dst.AGW.core.readOverlay()), before);
});
