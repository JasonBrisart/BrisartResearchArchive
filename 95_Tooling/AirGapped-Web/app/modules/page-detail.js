/*
 * File: app/modules/page-detail.js
 *
 * Purpose
 * -------
 * Renders one archived page: its metadata, tags, searchable text, and either the captured copy in a sandboxed frame or a link to the preserved file. Offers a download of the captured HTML.
 *
 * Communication / relationships
 * -----------------------------
 * Reads records through `AGW.core`; downloads through `AGW.core.downloadFile`. Rendered by `app/pages/page.html` via `AGW.renderPageDetail(targetId)`; the page is chosen by the `?id=` query parameter.
 *
 * Settings / parameters
 * ---------------------
 * `?id=<page id>`. Captured HTML renders in an iframe with `sandbox="allow-popups"` (no scripts, no same-origin access).
 *
 * Edge cases
 * ----------
 * Unknown id renders a not-found panel. A page with neither captured HTML nor a safe local path shows an explanatory message instead of a link.
 *
 * Known limitations
 * -----------------
 * Links inside a captured page point at the original addresses, so they do not work offline. The download button appears only for pages with captured HTML.
 *
 * Examples
 * --------
 * page.html?id=page-example-home
 */
(function () {
    "use strict";
    window.AGW = window.AGW || {};
    const core = AGW.core;
    function renderContentAction(page){
        if (page.inline_html){
            const safe = core.escapeHtml(page.inline_html);
            return `
                <h3>Captured Page (offline)</h3>
                <iframe class="viewer-frame viewer-frame-short" srcdoc="${safe}" title="Captured page" sandbox="allow-popups"></iframe>
                <p><button class="button" id="agw-download-page" type="button">Download captured HTML</button></p>`;
        }
        const localHref = core.localArchiveLink(page.local_path);
        if (!localHref) return '<p class="empty">This page has no captured content and no valid local path.</p>';
        return '<p>' + core.renderLink(localHref, 'Open Preserved Page', 'button') + '</p>';
    }
    function renderPageDetail(targetId){
        const target = document.getElementById(targetId); if (!target) return;
        const data = core.getData();
        const page = core.byId(data.pages, core.getQueryParam("id"));
        if (!page){ target.innerHTML = core.renderNotFound("Page not found.", "The selected page does not exist in this archive."); return; }
        const website = core.byId(data.websites, page.website_id);
        const snapshot = core.byId(data.snapshots, page.snapshot_id);
        const websiteTitle = website ? (website.title || website.id) : "Unknown Website";
        const snapshotLabel = snapshot ? (snapshot.label || snapshot.id) : "Unknown Snapshot";
        const backHref = website ? core.websiteLink(website.id) : "websites.html";
        target.innerHTML = `
            <section class="panel">
                <div class="card-meta">${core.escapeHtml(websiteTitle)}</div>
                <h2>${core.escapeHtml(page.title || page.id || "Unnamed Page")}</h2>
                <p>${core.escapeHtml(page.summary)}</p>
                <p><strong>Original URL:</strong> <code>${core.escapeHtml(page.original_url)}</code></p>
                <p><strong>Local path:</strong> <code>${core.escapeHtml(page.local_path)}</code></p>
                <p><strong>Captured:</strong> ${core.escapeHtml(page.captured)}</p>
                <p><strong>Snapshot:</strong> ${core.escapeHtml(snapshotLabel)}</p>
                <h3>Tags</h3>
                <div class="tag-row">${core.renderTags(page.tags)}</div>
                <hr>
                ${renderContentAction(page)}
                <p>${core.renderLink(backHref, 'Back to Website')}</p>
            </section>
            <section class="panel">
                <h2>Searchable Text</h2>
                <p>${core.escapeHtml(page.text || "No searchable text recorded.")}</p>
            </section>`;
        const downloadBtn = document.getElementById("agw-download-page");
        if (downloadBtn) downloadBtn.addEventListener("click", () => {
            const name = core.normalizeLocalPath(page.local_path).split("/").pop() || "page.html";
            core.downloadFile(name, page.inline_html, "text/html");
        });
    }
    AGW.renderPageDetail = renderPageDetail;
})();
