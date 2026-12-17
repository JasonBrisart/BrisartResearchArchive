/*
 * File: app/modules/zip.js
 *
 * Purpose
 * -------
 * Dependency-free ZIP writer (STORE method, no compression) and CRC-32.
 * Pure functions only: no DOM, no storage, no downloads.
 *
 * Communication / relationships
 * -----------------------------
 * `site-export.js` calls `AGW.zip.build` to bundle a crawled site; `backup.js`
 * calls `AGW.zip.crc32` to fingerprint backup contents. Delivery to the user is
 * `AGW.core.downloadFile`, so this module can run unchanged under Node tests.
 *
 * Settings / parameters
 * ---------------------
 * `build(files)` takes `[{ name, text }]`. Names use forward slashes and are
 * stored as UTF-8. `crc32(bytes)` takes a `Uint8Array` and returns an unsigned
 * 32-bit integer.
 *
 * Edge cases
 * ----------
 * `build` throws for empty, absolute, drive-letter, control-character, or
 * `..`-containing names (zip-slip protection), for duplicate names, for more
 * than 65535 entries, and for any size that would need ZIP64.
 *
 * Known limitations
 * -----------------
 * No compression and no ZIP64, so archives are limited to 4 GiB in total and
 * 65535 entries. Entry timestamps use the local clock at build time. Only text
 * entries are supported.
 *
 * Examples
 * --------
 * const bytes = AGW.zip.build([{ name: "records/a/index.html", text: "<p>hi</p>" }]);
 * AGW.zip.crc32(new TextEncoder().encode("123456789")); // 0xCBF43926
 */
(function () {
    "use strict";
    window.AGW = window.AGW || {};

    const MAX_ENTRIES = 0xFFFF;
    const MAX_BYTES = 0xFFFFFFFF;

    let CRC_TABLE = null;
    function crcTable(){
        if (CRC_TABLE) return CRC_TABLE;
        const table = new Uint32Array(256);
        for (let n = 0; n < 256; n++){
            let c = n;
            for (let k = 0; k < 8; k++){
                c = (c & 1) ? (0xEDB88320 ^ (c >>> 1)) : (c >>> 1);
            }
            table[n] = c >>> 0;
        }
        CRC_TABLE = table;
        return table;
    }
    function crc32(bytes){
        const table = crcTable();
        let crc = 0xFFFFFFFF;
        for (let i = 0; i < bytes.length; i++){
            crc = (crc >>> 8) ^ table[(crc ^ bytes[i]) & 0xFF];
        }
        return (crc ^ 0xFFFFFFFF) >>> 0;
    }
    function strToUtf8(str){
        return new TextEncoder().encode(str);
    }
    function u16(n){ return [n & 0xFF, (n >>> 8) & 0xFF]; }
    function u32(n){ return [n & 0xFF, (n >>> 8) & 0xFF, (n >>> 16) & 0xFF, (n >>> 24) & 0xFF]; }

    // DOS date/time from a JS Date.
    function dosTime(d){
        const t = ((d.getHours() & 0x1F) << 11) | ((d.getMinutes() & 0x3F) << 5) | ((Math.floor(d.getSeconds() / 2)) & 0x1F);
        return t & 0xFFFF;
    }
    function dosDate(d){
        const dt = (((d.getFullYear() - 1980) & 0x7F) << 9) | (((d.getMonth() + 1) & 0x0F) << 5) | (d.getDate() & 0x1F);
        return dt & 0xFFFF;
    }

    // Normalize and validate an entry name; throws for anything that could
    // escape the extraction folder or is otherwise not a plain relative path.
    function checkName(rawName){
        if (typeof rawName !== "string" || !rawName.trim()) throw new Error("ZIP entry name is empty.");
        const name = rawName.replace(/\\/g, "/");
        if (/[\u0000-\u001f\u007f]/.test(name)) throw new Error("ZIP entry name contains control characters: " + JSON.stringify(rawName));
        if (name.startsWith("/") || /^[A-Za-z]:/.test(name)) throw new Error("ZIP entry name must be relative: " + rawName);
        for (const seg of name.split("/")) if (seg === "..") throw new Error("ZIP entry name must not contain '..': " + rawName);
        return name;
    }

    // files: [{ name: "path/in/zip.txt", text: "..." }]  ->  Uint8Array
    function build(files){
        if (!Array.isArray(files)) throw new Error("build() expects an array of files.");
        if (files.length > MAX_ENTRIES) throw new RangeError("Too many files for a ZIP without ZIP64 (" + files.length + ").");
        const now = new Date();
        const dtime = dosTime(now);
        const ddate = dosDate(now);
        const localParts = [];
        const central = [];
        const seen = new Set();
        let offset = 0;

        for (const file of files){
            const name = checkName(file && file.name);
            if (seen.has(name)) throw new Error("Duplicate ZIP entry name: " + name);
            seen.add(name);
            const nameBytes = strToUtf8(name);
            const dataBytes = strToUtf8(file.text != null ? file.text : "");
            const crc = crc32(dataBytes);
            const size = dataBytes.length;
            if (size > MAX_BYTES || offset + size > MAX_BYTES) throw new RangeError("ZIP would exceed 4 GiB; ZIP64 is not supported.");

            // Local file header
            const local = [].concat(
                u32(0x04034b50),          // signature
                u16(20),                  // version needed
                u16(0x0800),              // flags: UTF-8 filename
                u16(0),                   // method: store
                u16(dtime), u16(ddate),   // mod time/date
                u32(crc),                 // crc32
                u32(size),                // compressed size
                u32(size),                // uncompressed size
                u16(nameBytes.length),    // filename length
                u16(0)                    // extra length
            );
            const localHeader = new Uint8Array(local);
            localParts.push(localHeader, nameBytes, dataBytes);

            // Central directory record
            const cen = [].concat(
                u32(0x02014b50),          // signature
                u16(20),                  // version made by
                u16(20),                  // version needed
                u16(0x0800),              // flags
                u16(0),                   // method
                u16(dtime), u16(ddate),
                u32(crc),
                u32(size),
                u32(size),
                u16(nameBytes.length),
                u16(0),                   // extra length
                u16(0),                   // comment length
                u16(0),                   // disk number start
                u16(0),                   // internal attrs
                u32(0),                   // external attrs
                u32(offset)               // local header offset
            );
            central.push({ header: new Uint8Array(cen), name: nameBytes });

            offset += localHeader.length + nameBytes.length + dataBytes.length;
        }

        // Assemble central directory
        const centralParts = [];
        let centralSize = 0;
        for (const c of central){
            centralParts.push(c.header, c.name);
            centralSize += c.header.length + c.name.length;
        }
        const centralOffset = offset;
        if (centralOffset + centralSize > MAX_BYTES) throw new RangeError("ZIP would exceed 4 GiB; ZIP64 is not supported.");

        const end = new Uint8Array([].concat(
            u32(0x06054b50),              // EOCD signature
            u16(0), u16(0),               // disk numbers
            u16(central.length),          // entries on this disk
            u16(central.length),          // total entries
            u32(centralSize),             // central dir size
            u32(centralOffset),           // central dir offset
            u16(0)                        // comment length
        ));

        // Concatenate everything
        const chunks = localParts.concat(centralParts, [end]);
        let total = 0;
        for (const c of chunks) total += c.length;
        const out = new Uint8Array(total);
        let pos = 0;
        for (const c of chunks){ out.set(c, pos); pos += c.length; }
        return out;
    }

    AGW.zip = { build, crc32 };
})();
