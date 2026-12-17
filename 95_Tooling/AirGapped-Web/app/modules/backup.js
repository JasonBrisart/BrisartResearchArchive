/*
 * File: app/modules/backup.js
 *
 * Purpose
 * -------
 * Owns the portable backup file for the crawled-site database: building the
 * versioned envelope, fingerprinting it with CRC-32, inspecting a chosen file
 * before anything is changed, and restoring it by merge or replace.
 *
 * Communication / relationships
 * -----------------------------
 * Reads and writes the overlay through `AGW.core` (`readOverlay`,
 * `writeOverlay`, `getBaseCatalog`, `RECORD_TYPES`) and fingerprints through
 * `AGW.zip.crc32`. Called only by `archiver.js` (Backup & Restore panel). The
 * file format is documented in `docs/architecture.md`.
 *
 * Settings / parameters
 * ---------------------
 * `FORMAT` is `airgapped-web-overlay-backup`. `SCHEMA` is 2. Schema 1 files
 * (0.5.0, no checksum) remain readable. `restore(parsed, mode)` takes mode
 * `"merge"` (default) or `"replace"`.
 *
 * Edge cases
 * ----------
 * A JSON file that is not a backup (no recognised format and none of the four
 * record arrays) is rejected, so choosing the wrong `.json` can never wipe the
 * database in replace mode. A checksum mismatch, an unknown format, or a schema
 * newer than this build rejects the file. Records without a string `id` are
 * dropped and counted in `invalid`. Merge also skips ids already present in
 * the file-backed catalog. A storage failure leaves the existing database
 * untouched.
 *
 * Known limitations
 * -----------------
 * CRC-32 detects accidental corruption and truncation from copying; it is not
 * a signature and does not detect deliberate tampering. Backups can only be as
 * large as the localStorage overlay they were taken from.
 *
 * Examples
 * --------
 * const envelope = AGW.backup.exportBackup();
 * const report = AGW.backup.inspect(JSON.parse(text));   // { ok, counts, integrity }
 * const result = AGW.backup.restore(JSON.parse(text), "merge");
 */
(function () {
    "use strict";
    window.AGW = window.AGW || {};
    const core = AGW.core;

    const FORMAT = "airgapped-web-overlay-backup";
    const SCHEMA = 2;

    function zeroCounts(){ return { websites: 0, snapshots: 0, pages: 0, imports: 0 }; }
    function isPlainObject(v){ return !!v && typeof v === "object" && !Array.isArray(v); }

    // CRC-32 (8 hex digits) over the compact JSON of an overlay object.
    function checksum(overlay){
        const bytes = new TextEncoder().encode(JSON.stringify(overlay));
        return (AGW.zip.crc32(bytes) >>> 0).toString(16).padStart(8, "0");
    }
    function countOverlay(overlay){
        const counts = zeroCounts();
        for (const type of core.RECORD_TYPES) counts[type] = Array.isArray(overlay[type]) ? overlay[type].length : 0;
        return counts;
    }

    // Build a versioned, self-checking backup envelope around the overlay.
    function exportBackup(){
        const source = window.AGW_DATA || {};
        const appVersion = (source.archive && source.archive.version) || "unknown";
        const overlay = core.readOverlay();
        return {
            format: FORMAT,
            schema: SCHEMA,
            exported: new Date().toISOString(),
            app_version: appVersion,
            counts: countOverlay(overlay),
            checksum: { algorithm: "crc32", value: checksum(overlay) },
            overlay: overlay
        };
    }

    function fail(error, extra){ return Object.assign({ ok: false, error: error }, extra || {}); }

    // Validate the outer shape and integrity without touching storage.
    // Returns { ok, error } on failure, or { ok, overlay, schema, exported, appVersion, counts, integrity }.
    function inspect(backup){
        if (!isPlainObject(backup)) return fail("The backup file is empty or not a JSON object.");
        if (backup.format !== undefined && backup.format !== FORMAT)
            return fail("Unrecognized backup format: " + String(backup.format) + ".");
        if (typeof backup.schema === "number" && backup.schema > SCHEMA)
            return fail("This backup uses schema " + backup.schema + ", which is newer than this version of AirGapped-Web understands (schema " + SCHEMA + ").");
        let overlay;
        if (backup.overlay !== undefined){
            if (!isPlainObject(backup.overlay)) return fail("The backup's overlay section is not an object.");
            overlay = backup.overlay;
        } else if (backup.format === FORMAT){
            return fail("The backup has no overlay section.");
        } else if (core.RECORD_TYPES.some(t => Array.isArray(backup[t]))){
            overlay = backup;
        } else {
            return fail("This JSON file is not an AirGapped-Web backup.");
        }
        let integrity = "none";
        if (isPlainObject(backup.checksum) && backup.checksum.algorithm === "crc32" && typeof backup.checksum.value === "string"){
            const actual = checksum(overlay);
            if (actual !== backup.checksum.value.toLowerCase())
                return fail("The backup failed its integrity check (expected " + backup.checksum.value + ", computed " + actual + "). The file is damaged or incomplete.", { integrity: "mismatch" });
            integrity = "verified";
        }
        return {
            ok: true,
            error: "",
            overlay: overlay,
            schema: typeof backup.schema === "number" ? backup.schema : 1,
            exported: typeof backup.exported === "string" ? backup.exported : "",
            appVersion: typeof backup.app_version === "string" ? backup.app_version : "",
            counts: countOverlay(overlay),
            integrity: integrity
        };
    }

    // Keep only well-formed records: objects with a non-empty string id.
    function cleanRecords(list){
        const kept = []; let invalid = 0;
        for (const item of Array.isArray(list) ? list : []){
            if (isPlainObject(item) && typeof item.id === "string" && item.id.trim()) kept.push(item);
            else invalid++;
        }
        return { kept, invalid };
    }

    // Restore a backup into the database. mode "merge" (default) adds only new
    // ids; mode "replace" overwrites the overlay. Returns
    // { ok, error, mode, added, skipped, invalid }.
    function restore(backup, mode){
        const useMode = mode === "replace" ? "replace" : "merge";
        const added = zeroCounts(), skipped = zeroCounts();
        const report = inspect(backup);
        if (!report.ok) return { ok: false, error: report.error, mode: useMode, added, skipped, invalid: 0 };

        const incoming = {}; let invalid = 0;
        for (const type of core.RECORD_TYPES){
            const cleaned = cleanRecords(report.overlay[type]);
            incoming[type] = cleaned.kept; invalid += cleaned.invalid;
        }

        let result;
        if (useMode === "replace"){
            result = incoming;
            for (const type of core.RECORD_TYPES) added[type] = incoming[type].length;
        } else {
            result = core.readOverlay();
            const base = core.getBaseCatalog();
            for (const type of core.RECORD_TYPES){
                const ids = new Set();
                for (const item of result[type]) if (item && item.id) ids.add(item.id);
                for (const item of base[type]) if (item && item.id) ids.add(item.id);
                for (const item of incoming[type]){
                    if (ids.has(item.id)){ skipped[type]++; continue; }
                    result[type].push(item);
                    ids.add(item.id);
                    added[type]++;
                }
            }
        }
        if (!core.writeOverlay(result))
            return { ok: false, error: "Could not save: browser storage quota exceeded. The existing database was not changed.", mode: useMode, added: zeroCounts(), skipped, invalid };
        return { ok: true, error: "", mode: useMode, added, skipped, invalid };
    }

    AGW.backup = { FORMAT, SCHEMA, checksum, exportBackup, inspect, restore };
})();
