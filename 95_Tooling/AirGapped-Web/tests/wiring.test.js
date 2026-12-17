/*
 * File: tests/wiring.test.js
 *
 * Purpose
 * -------
 * Guards project-level consistency: each page loads existing scripts with `core.js` before its dependents, every module is used by some page, and the catalog version matches the newest changelog entry.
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
 * A module added but never loaded, a script path that no longer exists, a dependency loaded out of order, and a version bumped in only one place.
 *
 * Known limitations
 * -----------------
 * Checks file contents only; it does not run the pages.
 *
 * Examples
 * --------
 * node --test tests/wiring.test.js
 */
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const { ROOT, MODULES_DIR, shippedCatalog } = require("./helpers/env");

const PAGES_DIR = path.join(ROOT, "app", "pages");
const htmlFiles = [path.join(ROOT, "index.html")].concat(fs.readdirSync(PAGES_DIR).filter(f => f.endsWith(".html")).map(f => path.join(PAGES_DIR, f)));
const scriptsOf = file => [...fs.readFileSync(file, "utf8").matchAll(/<script src="([^"]+)"><\/script>/g)].map(m => path.resolve(path.dirname(file), m[1]));

// Modules that must already be loaded for a module to initialize.
const REQUIRES = {
    "backup.js": ["core.js", "zip.js"],
    "crawler.js": ["core.js"],
    "site-export.js": ["core.js", "zip.js"],
    "archiver.js": ["core.js", "backup.js", "crawler.js", "site-export.js", "zip.js"],
    "website-detail.js": ["core.js", "site-export.js"],
    "page-detail.js": ["core.js"], "search.js": ["core.js"], "sitemap.js": ["core.js"], "website-list.js": ["core.js"],
    "import-registry.js": ["core.js"], "archive-summary.js": ["core.js"], "snapshot-viewer.js": ["core.js"]
};

test("every script tag points at a file that exists", () => {
    for (const file of htmlFiles) for (const script of scriptsOf(file)) assert.ok(fs.existsSync(script), path.basename(file) + " -> " + script);
});

test("each page loads the catalog first, then core.js, then its dependencies in order", () => {
    for (const file of htmlFiles){
        const names = scriptsOf(file).map(s => path.basename(s));
        assert.equal(names[0], "archive-data.js", path.basename(file));
        assert.equal(names[1], "core.js", path.basename(file));
        names.forEach((name, i) => {
            for (const dep of REQUIRES[name] || []) assert.ok(names.indexOf(dep) !== -1 && names.indexOf(dep) < i, path.basename(file) + ": " + name + " needs " + dep + " first");
        });
    }
});

test("every module file is loaded by at least one page and has a declared dependency entry", () => {
    const loaded = new Set(htmlFiles.flatMap(scriptsOf).map(s => path.basename(s)));
    for (const file of fs.readdirSync(MODULES_DIR)){
        assert.ok(loaded.has(file), file + " is never loaded by any page");
        if (file !== "core.js" && file !== "zip.js") assert.ok(REQUIRES[file], file + " has no entry in REQUIRES");
    }
});

test("the catalog version equals the newest changelog entry's version", () => {
    const log = fs.readFileSync(path.join(ROOT, "docs", "CHANGELOG.md"), "utf8");
    const newest = /^## \[(\d+\.\d+\.\d+)\]/m.exec(log);
    assert.ok(newest, "no version heading found in CHANGELOG.md");
    assert.equal(shippedCatalog().archive.version, newest[1]);
});

test("docs mention the version they describe", () => {
    const version = shippedCatalog().archive.version;
    const arch = fs.readFileSync(path.join(ROOT, "docs", "architecture.md"), "utf8");
    assert.ok(arch.includes("v" + version), "architecture.md should name v" + version);
});
