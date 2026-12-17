/*
 * File: tests/crawler.test.js
 *
 * Purpose
 * -------
 * Verifies `app/modules/crawler.js`: URL rules, fetching, the crawl loop, and catalog record building.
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
 * Redirects, duplicate and out-of-scope pages, binary links, failures, timeouts, non-HTML and oversized responses, user stop, page-limit clamping, and same-day repeat captures.
 *
 * Known limitations
 * -----------------
 * HTML parsing and asset inlining need a DOM and are checked in a real browser (see `docs/architecture.md`); the crawl loop is tested with injected fetch and parse steps.
 *
 * Examples
 * --------
 * node --test tests/crawler.test.js
 */
"use strict";
const test = require("node:test");
const assert = require("node:assert/strict");
const { loadApp } = require("./helpers/env");

const load = o => loadApp(Object.assign({ modules: ["core.js", "crawler.js"] }, o || {}));

// A fake website: { url: { title, links: [...] } }, plus optional redirects.
function fakeWeb(site, redirects){
    const calls = { fetched: [], processed: [] };
    const fetchPage = async url => {
        calls.fetched.push(url);
        if (!site[(redirects && redirects[url]) || url]) throw new Error("HTTP 404");
        return { html: "raw", url: (redirects && redirects[url]) || url };
    };
    const processPage = async (html, finalUrl) => {
        calls.processed.push(finalUrl);
        const page = site[finalUrl];
        return { meta: { title: page.title || "", description: page.description || "", text: page.text || "", links: page.links || [] }, html: "<p>" + finalUrl + "</p>" };
    };
    return { fetchPage, processPage, calls };
}
const run = (AGW, start, opts, web) => AGW.crawler.crawl(start, opts, () => {}, { fetchPage: web.fetchPage, processPage: web.processPage });

test("URL helpers normalize, slugify, and compare hosts ignoring www", () => {
    const { AGW } = load();
    const c = AGW.crawler;
    assert.equal(c.normalizeUrl("example.com/a"), "https://example.com/a");
    assert.equal(c.normalizeUrl("//cdn.test/x"), "https://cdn.test/x");
    assert.equal(c.normalizeUrl("  http://a.test  "), "http://a.test");
    assert.equal(c.normalizeUrl(""), "");
    assert.equal(c.slugify("Hello, World! \u2013 Page #1"), "hello-world-page-1");
    assert.equal(c.slugify(""), "site");
    assert.equal(c.sameDomain("https://www.a.test/x", "http://A.test/y"), true);
    assert.equal(c.sameDomain("https://a.test", "https://b.test"), false);
    assert.equal(c.sameDomain("https://a.test", "not a url"), false);
    assert.equal(c.resolveLink("../x#frag", "https://a.test/d/e/f.html"), "https://a.test/d/x");
});

test("isCrawlableUrl keeps pages and drops non-http schemes and file-like resources", () => {
    const { AGW } = load();
    for (const u of ["https://a.test/", "https://a.test/docs/guide", "http://a.test/page.html", "https://a.test/a.php?x=1"]) assert.equal(AGW.crawler.isCrawlableUrl(u), true, u);
    for (const u of ["mailto:a@b.test", "ftp://a.test/x", "javascript:void(0)", "https://a.test/logo.PNG", "https://a.test/f.pdf", "https://a.test/a.zip", "https://a.test/app.js", "https://a.test/s.css", "garbage"]) assert.equal(AGW.crawler.isCrawlableUrl(u), false, u);
});

test("scopePrefix and inScope implement the stay-in-folder rule", () => {
    const { AGW } = load();
    const c = AGW.crawler;
    assert.equal(c.scopePrefix("https://a.test/docs/guide/page.html"), "/docs/guide/");
    assert.equal(c.scopePrefix("https://a.test/docs/"), "/docs/");
    assert.equal(c.scopePrefix("https://a.test/index.html"), "");
    assert.equal(c.scopePrefix("https://a.test"), "");
    assert.equal(c.inScope("https://a.test/docs/x", "https://a.test/docs/", true, "/docs/"), true);
    assert.equal(c.inScope("https://a.test/blog/x", "https://a.test/docs/", true, "/docs/"), false);
    assert.equal(c.inScope("https://b.test/docs/x", "https://a.test/docs/", true, "/docs/"), false);
    assert.equal(c.inScope("https://b.test/docs/x", "https://a.test/docs/", false, "/docs/"), true);
});

test("crawl is breadth-first, captures each page once, and respects the page limit", async () => {
    const { AGW } = load();
    const web = fakeWeb({
        "https://a.test/": { title: "Home", links: ["https://a.test/1", "https://a.test/2", "https://a.test/"] },
        "https://a.test/1": { title: "One", links: ["https://a.test/3", "https://a.test/2"] },
        "https://a.test/2": { title: "Two", links: [] },
        "https://a.test/3": { title: "Three", links: [] }
    });
    const out = await run(AGW, "https://a.test/", { maxPages: 3 }, web);
    assert.deepEqual(out.pages.map(p => p.url), ["https://a.test/", "https://a.test/1", "https://a.test/2"]);
    assert.deepEqual(web.calls.fetched, ["https://a.test/", "https://a.test/1", "https://a.test/2"]);
    assert.equal(out.failed, 0);
    assert.equal(out.stopped, false);
});

test("crawl clamps the page limit to 1..100 and treats junk as the default", async () => {
    const { AGW } = load();
    const site = {};
    for (let i = 0; i < 150; i++) site["https://a.test/" + i] = { links: ["https://a.test/" + (i + 1)] };
    site["https://a.test/"] = { links: ["https://a.test/0"] };
    const big = await run(AGW, "https://a.test/", { maxPages: 500 }, fakeWeb(site));
    assert.equal(big.pages.length, 100);
    assert.equal((await run(AGW, "https://a.test/", { maxPages: 0 }, fakeWeb(site))).pages.length, 10);
    assert.equal((await run(AGW, "https://a.test/", { maxPages: -5 }, fakeWeb(site))).pages.length, 1);
    assert.equal((await run(AGW, "https://a.test/", { maxPages: "x" }, fakeWeb(site))).pages.length, 10);
});

test("crawl stays on the same site (www ignored), skips binaries, and can leave the site when allowed", async () => {
    const { AGW } = load();
    const links = ["https://www.a.test/in", "https://other.test/out", "https://a.test/pic.png", "https://a.test/paper.pdf"];
    const mk = () => fakeWeb({
        "https://a.test/": { links },
        "https://www.a.test/in": { links: [] },
        "https://other.test/out": { links: [] }
    });
    const same = await run(AGW, "https://a.test/", { maxPages: 10 }, mk());
    assert.deepEqual(same.pages.map(p => p.url), ["https://a.test/", "https://www.a.test/in"]);
    const open = await run(AGW, "https://a.test/", { maxPages: 10, sameDomainOnly: false }, mk());
    assert.deepEqual(open.pages.map(p => p.url), ["https://a.test/", "https://www.a.test/in", "https://other.test/out"]);
});

test("crawl with stayInFolder ignores links outside the start page's folder", async () => {
    const { AGW } = load();
    const mk = () => fakeWeb({
        "https://a.test/docs/guide/": { links: ["https://a.test/docs/guide/two", "https://a.test/docs/", "https://a.test/blog/post"] },
        "https://a.test/docs/guide/two": { links: [] },
        "https://a.test/docs/": { links: [] },
        "https://a.test/blog/post": { links: [] }
    });
    const scoped = await run(AGW, "https://a.test/docs/guide/", { maxPages: 10, stayInFolder: true }, mk());
    assert.deepEqual(scoped.pages.map(p => p.url), ["https://a.test/docs/guide/", "https://a.test/docs/guide/two"]);
    const whole = await run(AGW, "https://a.test/docs/guide/", { maxPages: 10 }, mk());
    assert.equal(whole.pages.length, 4);
});

test("crawl logs failures, counts them, and keeps going", async () => {
    const { AGW } = load();
    const lines = [];
    const web = fakeWeb({ "https://a.test/": { links: ["https://a.test/missing", "https://a.test/ok"] }, "https://a.test/ok": { links: [] } });
    const out = await AGW.crawler.crawl("https://a.test/", { maxPages: 5 }, l => lines.push(l), web);
    assert.deepEqual(out.pages.map(p => p.url), ["https://a.test/", "https://a.test/ok"]);
    assert.equal(out.failed, 1);
    assert.ok(lines.some(l => l.includes("Skipped (HTTP 404)")));
});

test("after a redirect the final URL is used for parsing, and a page reached twice is captured once", async () => {
    const { AGW } = load();
    const web = fakeWeb({
        "https://www.a.test/home/": { title: "Home", links: ["https://www.a.test/old", "https://www.a.test/new"] },
        "https://www.a.test/new": { title: "New", links: [] }
    }, { "http://a.test": "https://www.a.test/home/", "http://a.test/": "https://www.a.test/home/", "https://www.a.test/old": "https://www.a.test/new" });
    const out = await run(AGW, "http://a.test", { maxPages: 10 }, web);
    assert.deepEqual(out.pages.map(p => p.url), ["https://www.a.test/home/", "https://www.a.test/new"]);
    assert.equal(web.calls.processed[0], "https://www.a.test/home/");
});

test("a redirect that leaves the crawl scope is skipped", async () => {
    const { AGW } = load();
    const web = fakeWeb({
        "https://a.test/": { links: ["https://a.test/go"] },
        "https://elsewhere.test/landing": { title: "Elsewhere", links: [] }
    }, { "https://a.test/go": "https://elsewhere.test/landing" });
    const out = await run(AGW, "https://a.test/", { maxPages: 10 }, web);
    assert.deepEqual(out.pages.map(p => p.url), ["https://a.test/"]);
});

test("shouldStop ends the crawl early and is reported", async () => {
    const { AGW } = load();
    const web = fakeWeb({ "https://a.test/": { links: ["https://a.test/1", "https://a.test/2"] }, "https://a.test/1": {}, "https://a.test/2": {} });
    let n = 0;
    const out = await run(AGW, "https://a.test/", { maxPages: 10, shouldStop: () => n++ >= 1 }, web);
    assert.equal(out.pages.length, 1);
    assert.equal(out.stopped, true);
});

// ---- fetchPage --------------------------------------------------------------
const response = (over) => Object.assign({
    ok: true, status: 200, url: "https://a.test/final",
    headers: { get: name => (name === "content-type" ? "text/html; charset=utf-8" : null) },
    text: async () => "<html></html>"
}, over || {});

test("fetchPage returns the html and the final URL after redirects", async () => {
    const { AGW } = load();
    const got = await AGW.crawler.fetchPage("https://a.test/start", { fetchImpl: async () => response() });
    assert.deepEqual(got, { html: "<html></html>", url: "https://a.test/final" });
});

test("fetchPage rejects HTTP errors, non-HTML types, and oversized pages with readable messages", async () => {
    const { AGW } = load();
    const f = over => AGW.crawler.fetchPage("https://a.test/x", { fetchImpl: async () => response(over) });
    await assert.rejects(f({ ok: false, status: 503 }), /HTTP 503/);
    await assert.rejects(f({ headers: { get: () => "application/pdf" } }), /not an HTML page \(application\/pdf\)/);
    await assert.rejects(f({ text: async () => "x".repeat(1500001) }), /page larger than/);
    assert.equal((await f({ headers: { get: () => null } })).html, "<html></html>");
    assert.equal((await f({ headers: { get: () => "application/xhtml+xml" } })).html, "<html></html>");
});

test("fetchPage times out a request that never completes", async () => {
    const { AGW } = load();
    const hang = (url, init) => new Promise((resolve, reject) => {
        init.signal.addEventListener("abort", () => { const e = new Error("aborted"); e.name = "AbortError"; reject(e); });
    });
    await assert.rejects(AGW.crawler.fetchPage("https://a.test/slow", { fetchImpl: hang, timeoutMs: 20 }), /timed out after/);
});

// ---- buildBundle ------------------------------------------------------------
const crawled = (n) => Array.from({ length: n }, (_, i) => ({ url: "https://a.test/" + i, html: "<p>" + i + "</p>", title: i === 2 ? "Same" : (i === 3 ? "Same" : "T" + i), description: "", text: "body " + i }));

test("buildBundle makes a self-consistent bundle with unique page file names", () => {
    const { AGW } = load();
    const b = AGW.crawler.buildBundle("https://a.test/", crawled(5), null);
    assert.equal(b.pages.length, 5);
    assert.equal(b.pages[0].local_path.endsWith("/index.html"), true);
    const names = b.pages.map(p => p.local_path);
    assert.equal(new Set(names).size, 5);
    assert.deepEqual(b.snapshot.page_ids, b.pages.map(p => p.id));
    assert.ok(b.pages.every(p => p.snapshot_id === b.snapshot.id && p.website_id === b.website.id));
    assert.deepEqual(b.website.snapshot_ids, [b.snapshot.id]);
    assert.ok(b.pages.every(p => AGW.core.isSafeLocalPath(p.local_path)));
});

test("capturing the same site twice on one day never collides on ids or folders", () => {
    const { AGW } = load();
    for (let i = 0; i < 3; i++){
        const bundle = AGW.crawler.buildBundle("https://a.test/", crawled(2), AGW.core.getData());
        assert.equal(AGW.core.saveArchivedSite(bundle), true);
    }
    const o = AGW.core.readOverlay();
    for (const type of ["websites", "snapshots", "pages", "imports"]) assert.equal(new Set(o[type].map(r => r.id)).size, o[type].length, type);
    assert.equal(new Set(o.snapshots.map(s => s.root_path)).size, 3);
    const v = AGW.core.validateData();
    assert.deepEqual(v.errors, []);
    assert.deepEqual(v.warnings, []);
    assert.ok(o.snapshots[1].root_path.endsWith("-2/") && o.snapshots[2].root_path.endsWith("-3/"));
});

test("manual captures of several pages from one site stay separate and valid", () => {
    const { AGW } = load();
    for (const n of [1, 2]) AGW.core.saveArchivedSite(AGW.crawler.buildBundle("https://a.test/p" + n, [{ url: "https://a.test/p" + n, html: "<p/>", title: "P" + n, description: "", text: "" }], AGW.core.getData()));
    assert.deepEqual(AGW.core.validateData().errors, []);
    assert.equal(AGW.core.readOverlay().pages.length, 2);
});
