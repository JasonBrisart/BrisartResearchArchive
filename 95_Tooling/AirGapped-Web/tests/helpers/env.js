/*
 * File: tests/helpers/env.js
 *
 * Purpose
 * -------
 * Loads the browser-style AirGapped-Web scripts into Node so their logic can be
 * tested without a browser: provides `window`, an in-memory `localStorage`, and
 * a catalog (`AGW_DATA`), then evaluates the real files from `app/modules/`.
 *
 * Communication / relationships
 * -----------------------------
 * Required by every `tests/*.test.js` file. Evaluates the unmodified module
 * sources with `vm.runInThisContext`, so tests exercise exactly the code that
 * ships. No third-party packages are used.
 *
 * Settings / parameters
 * ---------------------
 * `loadApp({ modules, data, quotaChars })`: `modules` lists file names under
 * `app/modules/` in load order; `data` replaces `window.AGW_DATA`;
 * `quotaChars` makes `localStorage.setItem` throw once the stored value would
 * exceed that many characters (simulates a full browser quota).
 *
 * Edge cases
 * ----------
 * Each call resets `AGW` and storage, so tests never share state. Because the
 * app is made of browser globals, only one environment is live at a time: a
 * test that needs a backup "from another machine" must build it first, then
 * load the environment under test. DOM-only
 * functions (`processPage`, `inlineAssets`, the `render*` functions) are not
 * loaded into behaviour here; they are covered by the manual browser check
 * described in `docs/architecture.md`.
 *
 * Known limitations
 * -----------------
 * Node's `Blob`, `URL`, and `TextEncoder` stand in for the browser's; there is
 * no DOM, so `document`-using code paths are stubbed or skipped.
 *
 * Examples
 * --------
 * const { AGW } = loadApp({ modules: ["core.js", "zip.js", "backup.js"] });
 */
"use strict";
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");

const ROOT = path.resolve(__dirname, "..", "..");
const MODULES_DIR = path.join(ROOT, "app", "modules");

function memoryStorage(quotaChars){
    const map = new Map();
    return {
        getItem(k){ return map.has(k) ? map.get(k) : null; },
        setItem(k, v){
            if (quotaChars && String(v).length > quotaChars) throw new Error("QuotaExceededError");
            map.set(k, String(v));
        },
        removeItem(k){ map.delete(k); },
        clear(){ map.clear(); }
    };
}

function define(name, value){
    Object.defineProperty(globalThis, name, { value, configurable: true, writable: true });
}

function loadApp(options){
    const o = options || {};
    const modules = o.modules || ["core.js"];
    define("window", globalThis);
    define("localStorage", memoryStorage(o.quotaChars));
    define("location", { search: o.search || "" });
    define("AGW_DATA", o.data === undefined ? emptyCatalog() : o.data);
    delete globalThis.AGW;
    for (const file of modules){
        const full = path.join(MODULES_DIR, file);
        vm.runInThisContext(fs.readFileSync(full, "utf8"), { filename: full });
    }
    return { AGW: globalThis.AGW, storage: globalThis.localStorage };
}

function emptyCatalog(){
    return { archive: { version: "0.0.0" }, websites: [], snapshots: [], pages: [], imports: [] };
}

// Minimal, valid crawled-site bundle (website + snapshot + pages + import) for tests.
function sampleBundle(tag, pageCount){
    const t = tag || "a";
    const n = pageCount || 2;
    const pages = [];
    for (let i = 0; i < n; i++){
        pages.push({
            id: "page-" + t + "-" + i, website_id: "website-" + t, snapshot_id: "snapshot-" + t,
            title: "Page " + i + " of " + t, original_url: "https://" + t + ".test/" + i,
            local_path: "records/" + t + "/2026-12-16/" + (i === 0 ? "index" : "p" + i) + ".html",
            inline_html: "<p>hello " + t + " " + i + "</p>", summary: "Summary " + i,
            captured: "2026-12-16", tags: ["archived"], text: "text body " + t + " " + i
        });
    }
    return {
        website: { id: "website-" + t, title: "Site " + t, original_url: "https://" + t + ".test/", domain: t + ".test", description: "d", tags: ["archived"], snapshot_ids: ["snapshot-" + t] },
        snapshot: { id: "snapshot-" + t, website_id: "website-" + t, label: "Crawl " + t, captured: "2026-12-16", root_path: "records/" + t + "/2026-12-16/", inline: true, description: "s", page_ids: pages.map(p => p.id) },
        pages: pages,
        import: { id: "import-" + t, website_id: "website-" + t, snapshot_id: "snapshot-" + t, label: "Import " + t, imported: "2026-12-16", source_type: "in-browser-crawler", inline: true, source_note: "n", root_path: "records/" + t + "/2026-12-16/", status: "active" }
    };
}

// Read the real catalog file so tests can validate the shipped example data.
function shippedCatalog(){
    const full = path.join(ROOT, "archive", "catalog", "archive-data.js");
    const sandbox = {};
    vm.runInNewContext(fs.readFileSync(full, "utf8"), Object.assign(sandbox, { window: sandbox }));
    return JSON.parse(JSON.stringify(sandbox.AGW_DATA));
}

module.exports = { loadApp, sampleBundle, emptyCatalog, shippedCatalog, ROOT, MODULES_DIR };
