/*
 * File: app/modules/crawler.js
 *
 * Purpose
 * -------
 * Everything the Archiver does that is not user interface: URL rules, fetching
 * with a timeout and content checks, HTML parsing, asset inlining, the
 * breadth-first crawl loop, and turning captured pages into catalog records.
 *
 * Communication / relationships
 * -----------------------------
 * `archiver.js` calls `crawl`, `processPage`, and `buildBundle`, then hands the
 * bundle to `AGW.core.saveArchivedSite`. `buildBundle` reads existing records
 * (the `existing` argument, normally `AGW.core.getData()`) so that new ids and
 * folder names never collide with stored ones. The network is touched only by
 * `fetchPage`, `fetchAsDataUri`, and `inlineAssets`.
 *
 * Settings / parameters
 * ---------------------
 * `crawl(startUrl, opts, log, deps)`: `opts.maxPages` (clamped 1-100),
 * `opts.sameDomainOnly` (default true; `www.` is ignored when comparing),
 * `opts.stayInFolder` (only follow links under the start page's folder),
 * `opts.inlineAssets`, `opts.shouldStop()`, `opts.timeoutMs`. `deps.fetchPage`
 * and `deps.processPage` replace the network and DOM steps in tests.
 *
 * Edge cases
 * ----------
 * Non-HTML responses, binary-looking links, oversized pages, timeouts, and
 * failed fetches are logged and skipped without ending the crawl. Relative
 * links are resolved against the final URL after redirects, and a page reached
 * by two URLs is captured once. Scripts are stripped from pages captured with
 * asset inlining on, and script/style text is excluded from the search text,
 * with a space inserted between neighbouring block elements.
 *
 * Known limitations
 * -----------------
 * Browsers block cross-origin `fetch` for most public sites (CORS); use Manual
 * Capture there. Assets referenced from inside CSS (fonts, background images)
 * and images above the size cap are not inlined. No robots.txt handling, no
 * login or JavaScript-rendered content.
 *
 * Examples
 * --------
 * const out = await AGW.crawler.crawl("https://example.com", { maxPages: 5 }, console.log);
 * const bundle = AGW.crawler.buildBundle("https://example.com", out.pages, AGW.core.getData());
 */
(function () {
    "use strict";
    window.AGW = window.AGW || {};
    const core = AGW.core;

    const MAX_PAGES = 100;
    const DEFAULT_TIMEOUT_MS = 20000;
    const MAX_PAGE_CHARS = 1500000;
    const MAX_ASSET_BYTES = 1000000;
    const BLOCK_ELEMENTS = "address,article,aside,blockquote,br,dd,div,dl,dt,fieldset,figcaption,figure,footer,form,h1,h2,h3,h4,h5,h6,header,hr,li,main,nav,ol,p,pre,section,table,td,th,tr,ul";
    const SKIP_EXTENSIONS = /\.(?:jpe?g|png|gif|webp|svg|ico|bmp|avif|pdf|zip|rar|7z|gz|tgz|tar|exe|msi|dmg|iso|mp3|mp4|m4a|webm|mkv|avi|mov|wav|ogg|woff2?|ttf|otf|eot|css|js|mjs|json|xml|csv|docx?|xlsx?|pptx?)$/i;

    // ---- URL helpers -----------------------------------------------------
    function normalizeUrl(raw) {
        const value = String(raw || "").trim();
        if (!value) return "";
        if (/^https?:\/\//i.test(value)) return value;
        if (/^\/\//.test(value)) return "https:" + value;
        return "https://" + value;
    }
    function parseUrl(u){ try { return new URL(u); } catch (e) { return null; } }
    function hostKey(hostname){ return String(hostname || "").toLowerCase().replace(/^www\./, ""); }
    function sameDomain(a, b){
        const ua = parseUrl(a), ub = parseUrl(b);
        return !!(ua && ub && hostKey(ua.hostname) === hostKey(ub.hostname));
    }
    function resolveLink(href, base){
        try { const u = new URL(href, base); u.hash = ""; return u.href; } catch (e) { return ""; }
    }
    function slugify(value){
        return String(value || "").toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/(^-+|-+$)/g, "").slice(0, 60) || "site";
    }
    function today(){
        const d = new Date();
        const p = n => String(n).padStart(2, "0");
        return d.getFullYear() + "-" + p(d.getMonth() + 1) + "-" + p(d.getDate());
    }
    function uniqueToken(){
        return Date.now().toString(36) + Math.floor(Math.random() * 46656).toString(36).padStart(3, "0");
    }
    // http(s) only, and not an obvious non-page resource such as an image or PDF.
    function isCrawlableUrl(url){
        const u = parseUrl(url);
        if (!u || (u.protocol !== "http:" && u.protocol !== "https:")) return false;
        return !SKIP_EXTENSIONS.test(u.pathname);
    }
    // Folder part of a URL path ("/docs/guide/page.html" -> "/docs/guide/");
    // "" means the whole site (no folder restriction).
    function scopePrefix(url){
        const u = parseUrl(url);
        if (!u) return "";
        const path = u.pathname;
        const folder = path.endsWith("/") ? path : path.slice(0, path.lastIndexOf("/") + 1);
        return folder === "/" ? "" : folder;
    }
    function inScope(link, root, sameOnly, folder){
        if (sameOnly && !sameDomain(link, root)) return false;
        if (folder){
            const u = parseUrl(link);
            if (!u || !u.pathname.startsWith(folder)) return false;
        }
        return true;
    }

    // ---- Asset inlining --------------------------------------------------
    // Fetch a binary asset and return a data: URI. Subject to CORS like any
    // browser fetch; callers treat failure as "leave the asset remote".
    async function fetchAsDataUri(url){
        const res = await fetch(url, { redirect: "follow" });
        if (!res.ok) throw new Error("HTTP " + res.status);
        const blob = await res.blob();
        if (blob.size > MAX_ASSET_BYTES) throw new Error("asset larger than " + MAX_ASSET_BYTES + " bytes");
        return await new Promise((resolve, reject) => {
            const reader = new FileReader();
            reader.onload = () => resolve(reader.result);
            reader.onerror = () => reject(new Error("read failed"));
            reader.readAsDataURL(blob);
        });
    }
    // Inline <img src> and <link rel=stylesheet> in place; returns counts for the log.
    async function inlineAssets(doc, pageUrl, log){
        let imgOk = 0, imgFail = 0, cssOk = 0, cssFail = 0;
        const imgs = Array.from(doc.querySelectorAll("img[src]"));
        for (const img of imgs){
            const src = img.getAttribute("src");
            if (!src || src.startsWith("data:")) continue;
            const abs = resolveLink(src, pageUrl);
            if (!/^https?:\/\//i.test(abs)) continue;
            try {
                img.setAttribute("src", await fetchAsDataUri(abs));
                // Browsers prefer srcset/<source> over src; drop them so the inlined copy is what renders offline.
                img.removeAttribute("srcset");
                img.removeAttribute("sizes");
                if (img.parentNode && img.parentNode.nodeName === "PICTURE")
                    img.parentNode.querySelectorAll("source").forEach(s => s.remove());
                imgOk++;
            }
            catch (e) { imgFail++; }
        }
        const links = Array.from(doc.querySelectorAll('link[rel~="stylesheet"][href]'));
        for (const link of links){
            const href = link.getAttribute("href");
            if (!href) continue;
            const abs = resolveLink(href, pageUrl);
            if (!/^https?:\/\//i.test(abs)) continue;
            try {
                const res = await fetch(abs, { redirect: "follow" });
                if (!res.ok) throw new Error("HTTP " + res.status);
                const cssText = await res.text();
                const style = doc.createElement("style");
                style.textContent = cssText;
                link.parentNode.replaceChild(style, link);
                cssOk++;
            } catch (e) { cssFail++; }
        }
        if (imgs.length || links.length){
            log("    assets: " + imgOk + "/" + imgs.length + " images, " +
                cssOk + "/" + links.length + " stylesheets inlined" +
                ((imgFail + cssFail) ? " (" + (imgFail + cssFail) + " blocked or too large)" : ""));
        }
        return { imgOk, imgFail, cssOk, cssFail };
    }

    // ---- HTML parsing ----------------------------------------------------
    function extractMeta(doc, pageUrl){
        const titleEl = doc.querySelector("title");
        const title = titleEl ? (titleEl.textContent || "").trim() : "";
        const metaDesc = doc.querySelector('meta[name="description"]');
        const description = metaDesc ? (metaDesc.getAttribute("content") || "").trim() : "";
        let text = "";
        if (doc.body){
            const body = doc.body.cloneNode(true);
            body.querySelectorAll("script,style,noscript,template").forEach(n => n.remove());
            // textContent glues neighbouring blocks together ("WelcomeHello"); add a space after each block-level element.
            body.querySelectorAll(BLOCK_ELEMENTS).forEach(n => n.after(" "));
            text = (body.textContent || "").replace(/\s+/g, " ").trim().slice(0, 4000);
        }
        const links = [];
        for (const a of doc.querySelectorAll("a[href]")){
            const abs = resolveLink(a.getAttribute("href"), pageUrl);
            if (/^https?:\/\//i.test(abs)) links.push(abs);
        }
        return { title, description, text, links };
    }
    function serializeDoc(doc){
        const dt = doc.doctype ? "<!DOCTYPE html>\n" : "";
        return dt + (doc.documentElement ? doc.documentElement.outerHTML : "");
    }
    // Parse text into a doc, optionally inline assets, return meta + final html.
    async function processPage(htmlText, pageUrl, inline, log){
        const doc = new DOMParser().parseFromString(htmlText, "text/html");
        const meta = extractMeta(doc, pageUrl);
        if (inline){
            doc.querySelectorAll("script").forEach(s => s.remove());
            try { await inlineAssets(doc, pageUrl, log); }
            catch (e) { log("    asset inlining error: " + e.message); }
        }
        const html = inline ? serializeDoc(doc) : htmlText;
        return { meta, html };
    }

    // ---- Fetching --------------------------------------------------------
    // Returns { html, url } where url is the final address after redirects.
    // Throws a readable Error for HTTP errors, non-HTML content, oversized
    // bodies, and timeouts.
    async function fetchPage(url, options){
        const o = options || {};
        const doFetch = o.fetchImpl || ((u, init) => fetch(u, init));
        const timeoutMs = o.timeoutMs > 0 ? o.timeoutMs : DEFAULT_TIMEOUT_MS;
        const controller = typeof AbortController !== "undefined" ? new AbortController() : null;
        const timer = setTimeout(() => { if (controller) controller.abort(); }, timeoutMs);
        try {
            const res = await doFetch(url, { redirect: "follow", signal: controller ? controller.signal : undefined });
            if (!res.ok) throw new Error("HTTP " + res.status);
            const type = (res.headers && res.headers.get && res.headers.get("content-type")) || "";
            if (type && !/html|xml/i.test(type)) throw new Error("not an HTML page (" + type.split(";")[0].trim() + ")");
            const html = await res.text();
            if (html.length > MAX_PAGE_CHARS) throw new Error("page larger than " + MAX_PAGE_CHARS + " characters");
            return { html: html, url: res.url || url };
        } catch (e) {
            if (e && e.name === "AbortError") throw new Error("timed out after " + Math.round(timeoutMs / 1000) + "s");
            throw e;
        } finally {
            clearTimeout(timer);
        }
    }

    // ---- The crawl loop --------------------------------------------------
    // Returns { pages, failed, stopped }. Each page is
    // { url, html, title, description, text }.
    async function crawl(startUrl, opts, log, deps){
        const o = opts || {};
        const d = deps || {};
        const say = typeof log === "function" ? log : function () {};
        const doFetch = d.fetchPage || (u => fetchPage(u, { timeoutMs: o.timeoutMs }));
        const doProcess = d.processPage || processPage;
        const maxPages = Math.max(1, Math.min(Math.floor(o.maxPages) || 10, MAX_PAGES));
        const sameOnly = o.sameDomainOnly !== false;
        const inline = !!o.inlineAssets;
        const shouldStop = typeof o.shouldStop === "function" ? o.shouldStop : () => false;
        const first = resolveLink(startUrl, startUrl) || startUrl;
        const seen = new Set();
        const queued = new Set([first]);
        const queue = [first];
        const pages = [];
        let failed = 0, stopped = false;
        let root = first;
        let folder = o.stayInFolder ? scopePrefix(first) : "";

        while (queue.length && pages.length < maxPages){
            if (shouldStop()){ stopped = true; say("Stopped by user."); break; }
            const url = queue.shift();
            if (seen.has(url)) continue;
            seen.add(url);
            say("[" + (pages.length + 1) + "/" + maxPages + "] Fetching: " + url);
            let got;
            try {
                got = await doFetch(url);
            } catch (e) {
                failed++;
                say("  \u2717 Skipped (" + e.message + ").");
                continue;
            }
            const finalUrl = resolveLink(got.url || url, url) || url;
            if (finalUrl !== url){
                if (seen.has(finalUrl)){ say("  Redirected to an address already captured; skipped."); continue; }
                seen.add(finalUrl);
                if (pages.length > 0 && !inScope(finalUrl, root, sameOnly, folder)){ say("  Redirected outside the crawl scope (" + finalUrl + "); skipped."); continue; }
            }
            if (pages.length === 0){
                root = finalUrl;                                   // the start page may redirect (http->https, www)
                folder = o.stayInFolder ? scopePrefix(finalUrl) : "";
            }
            const processed = await doProcess(got.html, finalUrl, inline, say);
            pages.push({
                url: finalUrl, html: processed.html,
                title: processed.meta.title, description: processed.meta.description, text: processed.meta.text
            });
            say("  \u2713 Captured: " + (processed.meta.title || finalUrl) + " (" + processed.meta.links.length + " links found)");
            for (const raw of processed.meta.links){
                const link = resolveLink(raw, finalUrl);
                if (!link || seen.has(link) || queued.has(link)) continue;
                if (!isCrawlableUrl(link) || !inScope(link, root, sameOnly, folder)) continue;
                queued.add(link);
                queue.push(link);
            }
        }
        return { pages, failed, stopped };
    }

    // ---- Build catalog records from a completed crawl --------------------
    // `existing` is the current merged data ({ snapshots, imports, ... }); it
    // is used only to keep the on-disk folder name unique. Ids always carry a
    // unique token, so two captures of one site on the same day never collide.
    function buildBundle(startUrl, crawled, existing){
        const host = (parseUrl(startUrl) || {}).hostname || "site";
        const date = today();
        const siteSlug = slugify(host);
        const token = uniqueToken();
        const websiteId = "website-" + siteSlug + "-" + token;
        const snapshotId = "snapshot-" + siteSlug + "-" + date + "-" + token;
        const usedRoots = new Set();
        const ex = existing || {};
        for (const list of [ex.snapshots, ex.imports])
            for (const rec of Array.isArray(list) ? list : []) if (rec && rec.root_path) usedRoots.add(core.normalizeLocalPath(rec.root_path).replace(/\/+$/, ""));
        let rootBase = "records/" + siteSlug + "/" + date;
        let root = rootBase;
        for (let n = 2; usedRoots.has(root); n++) root = rootBase + "-" + n;
        root += "/";
        const usedNames = {};
        const pages = crawled.map((c, idx) => {
            const isHome = idx === 0;
            const base = isHome ? "index" : (slugify(c.title || ("page-" + idx)));
            let name = base + ".html";
            let n = 1;
            while (usedNames[name]) { name = base + "-" + n + ".html"; n++; }
            usedNames[name] = true;
            return {
                id: "page-" + siteSlug + "-" + token + "-" + idx,
                website_id: websiteId,
                snapshot_id: snapshotId,
                title: c.title || c.url,
                original_url: c.url,
                local_path: root + name,
                inline_html: c.html,
                summary: c.description || (c.text ? c.text.slice(0, 160) : "Archived page."),
                captured: date,
                tags: ["archived", host],
                text: c.text || ""
            };
        });
        const website = {
            id: websiteId,
            title: (crawled[0] && crawled[0].title) || host,
            original_url: startUrl,
            domain: host,
            description: (crawled[0] && crawled[0].description) || ("Archived copy of " + host + "."),
            tags: ["archived", host, "offline"],
            snapshot_ids: [snapshotId]
        };
        const snapshot = {
            id: snapshotId,
            website_id: websiteId,
            label: "Crawl of " + host + " (" + date + ")",
            captured: date,
            root_path: root,
            inline: true,
            description: "Automatically crawled snapshot of " + host + ". " + pages.length + " page(s) captured.",
            page_ids: pages.map(p => p.id)
        };
        const importRecord = {
            id: "import-" + siteSlug + "-" + date + "-" + token,
            website_id: websiteId,
            snapshot_id: snapshotId,
            label: "Crawler import of " + host,
            imported: date,
            source_type: "in-browser-crawler",
            inline: true,
            source_note: "Captured with the AirGapped-Web Archiver from " + startUrl + ".",
            root_path: root,
            status: "active"
        };
        return { website, snapshot, pages, import: importRecord };
    }

    AGW.crawler = {
        normalizeUrl, sameDomain, resolveLink, slugify, isCrawlableUrl, scopePrefix, inScope,
        fetchPage, processPage, extractMeta, crawl, buildBundle, today
    };
})();
