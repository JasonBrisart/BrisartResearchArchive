/*
 * File: app/modules/search.js
 *
 * Purpose
 * -------
 * Local full-text search over every archived page: multi-word queries, simple
 * relevance ranking, and a short excerpt showing where the text matched.
 *
 * Communication / relationships
 * -----------------------------
 * Reads pages, websites, and snapshots from `AGW.core.getData()`. Rendered by
 * `app/pages/search.html` through `AGW.renderSearch(inputId, resultsId)`.
 * `AGW.searchPages` and `AGW.pageMatchesQuery` are the pure entry points used
 * by tests.
 *
 * Settings / parameters
 * ---------------------
 * Query: whitespace-separated terms, case-insensitive. Every term must appear
 * somewhere in the page, its website, or its snapshot. The optional `?q=`
 * query-string parameter pre-fills the box. Scores weight title 5, tags 3,
 * URL 2, summary 2, page text 1 per term.
 *
 * Edge cases
 * ----------
 * An empty query lists every page in catalog order. Pages with no text still
 * match on their metadata. Ties keep catalog order.
 *
 * Known limitations
 * -----------------
 * Substring matching only: no stemming, phrase quotes, or typo tolerance.
 * Page text is the first 4000 characters captured at crawl time.
 *
 * Examples
 * --------
 * AGW.searchPages("offline example", AGW.core.getData());  // [{ page, score, excerpt }]
 * search.html?q=offline+example
 */
(function () {
    "use strict";
    window.AGW = window.AGW || {};
    const core = AGW.core;
    const EXCERPT_CHARS = 160;
    function tokenize(query){ return core.normalize(query).split(/\s+/).filter(Boolean); }
    function joinTags(tags){ return Array.isArray(tags) ? tags.join(" ") : ""; }
    function fieldsFor(page, website, snapshot){
        return {
            title: core.normalize(page.title),
            tags: core.normalize(joinTags(page.tags)),
            url: core.normalize([page.original_url, page.local_path].join(" ")),
            summary: core.normalize(page.summary),
            text: core.normalize(page.text),
            context: core.normalize([
                page.id, website ? website.id : "", website ? website.title : "", website ? website.domain : "",
                website ? website.description : "", website ? joinTags(website.tags) : "",
                snapshot ? snapshot.id : "", snapshot ? snapshot.label : "", snapshot ? snapshot.description : ""
            ].join(" "))
        };
    }
    const WEIGHTS = { title: 5, tags: 3, url: 2, summary: 2, text: 1, context: 0 };
    // Returns the score (0 = no match) for a page, or -1 when any term is missing.
    function scorePage(fields, terms){
        let score = 0;
        for (const term of terms){
            let found = false;
            for (const key of Object.keys(WEIGHTS)){
                if (fields[key].includes(term)){ found = true; score += WEIGHTS[key]; }
            }
            if (!found) return -1;
        }
        return score;
    }
    function excerptFor(text, terms){
        const source = String(text || "");
        if (!source) return "";
        const lower = source.toLowerCase();
        let at = -1;
        for (const term of terms){
            const i = lower.indexOf(term);
            if (i !== -1 && (at === -1 || i < at)) at = i;
        }
        if (at === -1) return "";
        const start = Math.max(0, at - 40);
        const end = Math.min(source.length, start + EXCERPT_CHARS);
        return (start > 0 ? "\u2026" : "") + source.slice(start, end).trim() + (end < source.length ? "\u2026" : "");
    }
    // Pure: returns [{ page, score, excerpt }] best match first.
    function searchPages(query, data){
        const terms = tokenize(query);
        const pages = Array.isArray(data.pages) ? data.pages.filter(Boolean) : [];
        if (terms.length === 0) return pages.map(page => ({ page, score: 0, excerpt: "" }));
        const results = [];
        pages.forEach((page, order) => {
            const fields = fieldsFor(page, core.byId(data.websites, page.website_id), core.byId(data.snapshots, page.snapshot_id));
            const score = scorePage(fields, terms);
            if (score < 0) return;
            const inMetadata = terms.every(t => fields.title.includes(t) || fields.summary.includes(t));
            results.push({ page, score, order, excerpt: inMetadata ? "" : excerptFor(page.text, terms) });
        });
        results.sort((a, b) => b.score - a.score || a.order - b.order);
        return results.map(r => ({ page: r.page, score: r.score, excerpt: r.excerpt }));
    }
    function renderSearchResult(hit, website){
        const page = hit.page;
        const domain = website ? (website.domain || "Unknown domain") : "Unknown Website";
        const websiteTitle = website ? (website.title || website.id) : "Unknown Website";
        const websiteDisplay = website ? core.renderLink(core.websiteLink(website.id), websiteTitle) : core.escapeHtml(websiteTitle);
        return `
            <article class="card">
                <div class="card-meta">${core.escapeHtml(domain)}</div>
                <h2>${core.renderLink(core.pageLink(page.id), page.title || page.id || "Unnamed Page")}</h2>
                <p>${core.escapeHtml(page.summary)}</p>
                ${hit.excerpt ? '<p class="excerpt">' + core.escapeHtml(hit.excerpt) + '</p>' : ""}
                <p><strong>Website:</strong> ${websiteDisplay}</p>
                <p><strong>Original URL:</strong> <code>${core.escapeHtml(page.original_url)}</code></p>
                <p><strong>Captured:</strong> ${core.escapeHtml(page.captured)}</p>
                <div class="tag-row">${core.renderTags(page.tags)}</div>
            </article>`;
    }
    function renderSearch(inputId, resultsId){
        const input = document.getElementById(inputId);
        const results = document.getElementById(resultsId);
        if (!input || !results) return;
        const data = core.getData();
        const preset = core.getQueryParam("q");
        if (preset) input.value = preset;
        function runSearch(){
            const hits = searchPages(input.value, data);
            if (hits.length === 0){ results.innerHTML = '<p class="empty">No archived pages found.</p>'; return; }
            let html = '<p class="result-count" aria-live="polite">' + hits.length + ' archived page(s) found.</p>';
            for (const hit of hits) html += renderSearchResult(hit, core.byId(data.websites, hit.page.website_id));
            results.innerHTML = html;
        }
        input.addEventListener("input", runSearch);
        runSearch();
    }
    AGW.searchPages = searchPages;
    AGW.pageMatchesQuery = function (page, query){
        const data = core.getData();
        return searchPages(query, { websites: data.websites, snapshots: data.snapshots, pages: [page] }).length > 0;
    };
    AGW.renderSearch = renderSearch;
})();
