/*
 * File: app/modules/archiver.js
 *
 * Purpose
 * -------
 * User interface for the Archiver page: crawl form with live log and Stop,
 * Manual Capture, the Stored Archives list, and the Backup & Restore panel.
 * Holds no crawling, storage, or file-format logic of its own.
 *
 * Communication / relationships
 * -----------------------------
 * Delegates to `AGW.crawler` (crawl, processPage, buildBundle), `AGW.core`
 * (storage, stats, download), `AGW.backup` (export, inspect, restore), and
 * `AGW.siteExport` (zip export). Rendered into the element passed to
 * `AGW.renderArchiver(targetId)` by `app/pages/archiver.html`.
 *
 * Settings / parameters
 * ---------------------
 * Crawl form: start URL, maximum pages (1-100), stay on the same domain, stay
 * in the start page's folder, inline images and CSS. All options are read when
 * Start is pressed.
 *
 * Edge cases
 * ----------
 * A crawl stopped with Stop still saves the pages captured so far. Restore
 * buttons stay disabled until the chosen file has been read and passed its
 * integrity check; Replace asks for confirmation showing both record counts.
 * Storage-quota failures are reported and nothing partial is written.
 *
 * Known limitations
 * -----------------
 * Requires a browser with `fetch`, `DOMParser`, `FileReader`, and
 * `localStorage`. Only one crawl runs at a time per page.
 *
 * Examples
 * --------
 * <div id="archiver"></div>
 * <script>AGW.renderArchiver("archiver");</script>
 */
(function () {
    "use strict";
    window.AGW = window.AGW || {};
    const core = AGW.core;
    const crawler = AGW.crawler;

    // Human-readable size for the storage indicator (values are characters, which is how localStorage counts).
    function formatBytes(n){
        if (!n || n < 1024) return (n || 0) + " B";
        if (n < 1024 * 1024) return (n / 1024).toFixed(1) + " KB";
        return (n / (1024 * 1024)).toFixed(2) + " MB";
    }

    function renderArchiver(targetId){
        const target = document.getElementById(targetId);
        if (!target) return;
        target.innerHTML = `
            <section class="panel">
                <h2>Website Archiver</h2>
                <p>Crawl a website and store every reachable page &mdash; with its metadata &mdash; directly into your offline database. Captured pages then appear under <a href="websites.html">Websites</a>, <a href="search.html">Search</a>, and the Snapshot Viewer, and open with no internet connection.</p>
                <label for="agw-arc-url">Start URL</label>
                <input id="agw-arc-url" class="search-box" type="url" autocomplete="off" placeholder="https://example.com">
                <label for="agw-arc-max">Maximum pages to crawl (1&ndash;100)</label>
                <input id="agw-arc-max" class="search-box" type="number" min="1" max="100" value="10">
                <p><label class="check"><input id="agw-arc-same" type="checkbox" checked> Stay on the same domain</label></p>
                <p><label class="check"><input id="agw-arc-folder" type="checkbox"> Only follow links under the start page's folder</label></p>
                <p><label class="check"><input id="agw-arc-inline" type="checkbox" checked> Inline images &amp; CSS as base64 (view offline; scripts are removed)</label></p>
                <p>
                    <button id="agw-arc-start" class="button" type="button">Start Crawl &amp; Archive</button>
                    <button id="agw-arc-stop" class="button" type="button" disabled>Stop</button>
                </p>
                <p class="empty">Note: browsers block cross-origin crawling of many public sites. If a fetch fails, use the manual capture below.</p>
            </section>
            <section class="panel">
                <h2>Crawl Log</h2>
                <pre id="agw-arc-log" class="log-box" role="log" aria-live="polite">Idle.</pre>
            </section>
            <section class="panel">
                <h2>Manual Capture (fallback)</h2>
                <p>If a site is CORS-blocked, open it in your browser, copy its page source (Ctrl+U &rarr; Ctrl+A &rarr; Ctrl+C), paste it here with the page URL, and archive that single page offline.</p>
                <label for="agw-man-url">Page URL</label>
                <input id="agw-man-url" class="search-box" type="url" autocomplete="off" placeholder="https://example.com/">
                <label for="agw-man-html">Page source (HTML)</label>
                <textarea id="agw-man-html" class="search-box mono" placeholder="Paste full page HTML here..."></textarea>
                <p><button id="agw-man-save" class="button" type="button">Archive This Page</button></p>
            </section>
            <section class="panel">
                <h2>Stored Archives</h2>
                <div id="agw-arc-stored"></div>
            </section>
            <section class="panel">
                <h2>Backup &amp; Restore</h2>
                <p>Your crawled sites live only in this browser's local database. Back the whole thing up to a single portable <code>.json</code> file so you can move it to another machine or browser, keep it on a USB stick, or recover after clearing browser data &mdash; all fully offline. Each backup carries a checksum so a damaged copy is caught before it is restored.</p>
                <p id="agw-backup-stats" class="card-meta"></p>
                <p class="meter-row"><progress id="agw-backup-meter" max="1" value="0"></progress> <span id="agw-backup-meter-label" class="card-meta"></span></p>
                <p><button id="agw-backup-export" class="button" type="button">Download Full Backup (.json)</button></p>
                <hr>
                <label for="agw-backup-file">Restore from a backup file</label>
                <input id="agw-backup-file" class="search-box" type="file" accept=".json,application/json">
                <p id="agw-backup-summary" class="empty" aria-live="polite">Choose a backup file to see what it contains.</p>
                <p>
                    <button id="agw-backup-merge" class="button" type="button" disabled>Merge into Database</button>
                    <button id="agw-backup-replace" class="button" type="button" disabled>Replace Database</button>
                </p>
                <p class="empty">Merge keeps your current sites and adds only records with new IDs. Replace overwrites the entire local database with the backup.</p>
            </section>`;
        const urlInput = document.getElementById("agw-arc-url");
        const maxInput = document.getElementById("agw-arc-max");
        const sameInput = document.getElementById("agw-arc-same");
        const folderInput = document.getElementById("agw-arc-folder");
        const inlineInput = document.getElementById("agw-arc-inline");
        const startBtn = document.getElementById("agw-arc-start");
        const stopBtn = document.getElementById("agw-arc-stop");
        const logEl = document.getElementById("agw-arc-log");
        const manUrl = document.getElementById("agw-man-url");
        const manHtml = document.getElementById("agw-man-html");
        const manSave = document.getElementById("agw-man-save");
        const storedEl = document.getElementById("agw-arc-stored");
        const backupStatsEl = document.getElementById("agw-backup-stats");
        const meterEl = document.getElementById("agw-backup-meter");
        const meterLabelEl = document.getElementById("agw-backup-meter-label");
        const backupExportBtn = document.getElementById("agw-backup-export");
        const backupFileInput = document.getElementById("agw-backup-file");
        const backupSummaryEl = document.getElementById("agw-backup-summary");
        const backupMergeBtn = document.getElementById("agw-backup-merge");
        const backupReplaceBtn = document.getElementById("agw-backup-replace");
        let logBuffer = "";
        let stopRequested = false;
        let pendingBackup = null;   // { name, parsed, report } once a file has been read and checked
        function log(line){ logBuffer += line + "\n"; logEl.textContent = logBuffer; logEl.scrollTop = logEl.scrollHeight; }
        function resetLog(){ logBuffer = ""; logEl.textContent = ""; }
        function refreshBackupStats(){
            const st = core.overlayStats();
            backupStatsEl.textContent =
                st.websites + " site(s), " + st.pages + " page(s), " + st.snapshots +
                " snapshot(s), " + st.imports + " import(s) \u2014 " + formatBytes(st.bytes) + " stored locally";
            meterEl.value = st.quotaFraction;
            const pct = st.quotaFraction * 100;
            const shown = pct > 0 && pct < 1 ? "under 1%" : "about " + Math.round(pct) + "%";
            meterLabelEl.textContent = shown + " of an assumed " + st.quotaEstimate.toLocaleString() + "-character browser limit (estimate)" +
                (pct >= 80 ? " \u2014 nearly full: back up or export soon" : "");
        }
        function refreshStored(){
            const overlay = core.readOverlay();
            if (!overlay.websites.length){ storedEl.innerHTML = '<p class="empty">No crawled sites stored yet.</p>'; refreshBackupStats(); return; }
            let html = '<ul class="record-list">';
            for (const w of overlay.websites){
                if (!w) continue;
                const pageCount = overlay.pages.filter(p => p && p.website_id === w.id).length;
                html += '<li><strong>' + core.escapeHtml(w.title || w.id) + '</strong> &middot; ' +
                    pageCount + ' page(s)<br>' +
                    '<code>' + core.escapeHtml(w.original_url || "") + '</code><br>' +
                    core.renderLink(core.websiteLink(w.id), "Open") + ' &middot; ' +
                    '<a href="#" data-export="' + core.escapeHtml(w.id) + '">Export to files (.zip)</a> &middot; ' +
                    '<a href="#" data-del="' + core.escapeHtml(w.id) + '">Delete</a></li>';
            }
            html += '</ul><p><button class="button" id="agw-clear-all" type="button">Clear all crawled sites</button></p>';
            storedEl.innerHTML = html;
            const clearBtn = document.getElementById("agw-clear-all");
            if (clearBtn) clearBtn.addEventListener("click", () => {
                if (window.confirm("Delete ALL crawled sites from the offline database?")){ core.clearOverlay(); refreshStored(); }
            });
            storedEl.querySelectorAll("a[data-del]").forEach(a => {
                a.addEventListener("click", (e) => {
                    e.preventDefault();
                    if (!window.confirm("Delete this crawled site from the offline database?")) return;
                    core.deleteArchivedWebsite(a.getAttribute("data-del"));
                    refreshStored();
                });
            });
            storedEl.querySelectorAll("a[data-export]").forEach(a => {
                a.addEventListener("click", (e) => {
                    e.preventDefault();
                    const w = core.byId(core.readOverlay().websites, a.getAttribute("data-export"));
                    log(AGW.siteExport.exportWebsite(w).message);
                });
            });
            refreshBackupStats();
        }
        startBtn.addEventListener("click", async () => {
            const start = crawler.normalizeUrl(urlInput.value);
            if (!/^https?:\/\//i.test(start)){ log("Enter a valid http:// or https:// URL."); return; }
            resetLog();
            stopRequested = false;
            startBtn.disabled = true; stopBtn.disabled = false;
            log("Starting crawl at " + start);
            try {
                const out = await crawler.crawl(start, {
                    maxPages: parseInt(maxInput.value, 10) || 10,
                    sameDomainOnly: sameInput.checked,
                    stayInFolder: folderInput.checked,
                    inlineAssets: inlineInput.checked,
                    shouldStop: () => stopRequested
                }, log);
                if (!out.pages.length){
                    log("No pages captured. The site likely blocks cross-origin fetches \u2014 use Manual Capture below.");
                } else {
                    const bundle = crawler.buildBundle(start, out.pages, core.getData());
                    const ok = core.saveArchivedSite(bundle);
                    log("");
                    if (ok){
                        log("Archived " + out.pages.length + " page(s) into the offline database" + (out.failed ? " (" + out.failed + " skipped)." : "."));
                        log("Website ID: " + bundle.website.id);
                        log("Open it under Websites, or view the snapshot to browse offline.");
                    } else {
                        log("\u2717 Could not save: browser storage quota exceeded.");
                        log("  Try again with fewer pages or with image inlining turned off.");
                    }
                    refreshStored();
                }
            } catch (e) {
                log("Crawl error: " + e.message);
            } finally {
                startBtn.disabled = false; stopBtn.disabled = true;
            }
        });
        stopBtn.addEventListener("click", () => { stopRequested = true; stopBtn.disabled = true; log("Stop requested; finishing the current page..."); });
        manSave.addEventListener("click", async () => {
            const url = crawler.normalizeUrl(manUrl.value);
            const html = manHtml.value;
            if (!/^https?:\/\//i.test(url)){ log("Manual capture: enter a valid URL."); return; }
            if (!html.trim()){ log("Manual capture: paste the page HTML first."); return; }
            resetLog();
            log("Processing manual capture: " + url);
            const processed = await crawler.processPage(html, url, inlineInput.checked, log);
            const bundle = crawler.buildBundle(url, [{
                url, html: processed.html,
                title: processed.meta.title, description: processed.meta.description, text: processed.meta.text
            }], core.getData());
            const ok = core.saveArchivedSite(bundle);
            if (ok){
                log("Manually archived: " + (processed.meta.title || url));
                log("Website ID: " + bundle.website.id);
                manUrl.value = ""; manHtml.value = "";
            } else {
                log("\u2717 Could not save: browser storage quota exceeded.");
            }
            refreshStored();
        });
        // ---- Backup & Restore handlers -----------------------------------
        function setRestoreEnabled(on){ backupMergeBtn.disabled = !on; backupReplaceBtn.disabled = !on; }
        function describeReport(name, r){
            const c = r.counts;
            const integrity = r.integrity === "verified" ? "integrity verified"
                : "no checksum in this file (made by an older version), so integrity could not be checked";
            return name + ": " + c.websites + " site(s), " + c.pages + " page(s), " + c.snapshots + " snapshot(s), " +
                c.imports + " import(s)" + (r.exported ? ", exported " + r.exported : "") +
                (r.appVersion ? " by version " + r.appVersion : "") + " \u2014 " + integrity + ".";
        }
        backupFileInput.addEventListener("change", () => {
            pendingBackup = null; setRestoreEnabled(false);
            const file = backupFileInput.files && backupFileInput.files[0];
            if (!file){ backupSummaryEl.textContent = "Choose a backup file to see what it contains."; return; }
            const reader = new FileReader();
            reader.onload = () => {
                let parsed;
                try { parsed = JSON.parse(reader.result); }
                catch (e) { backupSummaryEl.textContent = "\u2717 " + file.name + " is not valid JSON."; return; }
                const report = AGW.backup.inspect(parsed);
                if (!report.ok){ backupSummaryEl.textContent = "\u2717 " + report.error; return; }
                pendingBackup = { name: file.name, parsed: parsed, report: report };
                backupSummaryEl.textContent = describeReport(file.name, report);
                setRestoreEnabled(true);
            };
            reader.onerror = () => { backupSummaryEl.textContent = "\u2717 Could not read the selected file."; };
            reader.readAsText(file);
        });
        function reportRestore(result){
            if (!result.ok){ log("\u2717 Restore failed: " + result.error); return; }
            const a = result.added;
            log("Restore (" + result.mode + ") complete: added " +
                a.websites + " site(s), " + a.snapshots + " snapshot(s), " +
                a.pages + " page(s), " + a.imports + " import(s).");
            if (result.mode === "merge"){
                const s = result.skipped;
                const dupes = s.websites + s.snapshots + s.pages + s.imports;
                if (dupes) log("  Skipped " + dupes + " record(s) whose IDs already exist.");
            }
            if (result.invalid) log("  Ignored " + result.invalid + " malformed record(s) without an ID.");
        }
        function runRestore(mode){
            if (!pendingBackup){ log("Select a backup .json file first."); return; }
            if (mode === "replace"){
                const now = core.overlayStats();
                const incoming = pendingBackup.report.counts;
                if (!window.confirm("Replace the ENTIRE local database?\n\nCurrent: " + now.websites + " site(s), " + now.pages + " page(s).\nBackup: " + incoming.websites + " site(s), " + incoming.pages + " page(s).\n\nCurrent crawled sites will be overwritten.")) return;
            }
            resetLog();
            log("Restoring from " + pendingBackup.name + " (" + mode + ")...");
            reportRestore(AGW.backup.restore(pendingBackup.parsed, mode));
            backupFileInput.value = ""; pendingBackup = null; setRestoreEnabled(false);
            backupSummaryEl.textContent = "Choose a backup file to see what it contains.";
            refreshStored();
        }
        backupExportBtn.addEventListener("click", () => {
            const st = core.overlayStats();
            if (!st.websites){ log("Nothing to back up yet \u2014 crawl or capture a site first."); return; }
            const backup = AGW.backup.exportBackup();
            core.downloadFile("airgapped-web-backup-" + crawler.today() + ".json", JSON.stringify(backup, null, 2), "application/json");
            log("Downloaded full database backup (" + st.websites + " site(s), " + formatBytes(st.bytes) + ", checksum " + backup.checksum.value + ").");
        });
        backupMergeBtn.addEventListener("click", () => runRestore("merge"));
        backupReplaceBtn.addEventListener("click", () => runRestore("replace"));
        refreshStored();
    }
    AGW.renderArchiver = renderArchiver;
})();
