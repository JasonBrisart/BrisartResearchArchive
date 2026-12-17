/*
 * File: tests/helpers/zipread.js
 *
 * Purpose
 * -------
 * Tiny ZIP reader for tests: walks the central directory of an archive built by
 * `AGW.zip.build` and returns each entry's name, text, bytes, and stored CRC.
 *
 * Communication / relationships
 * -----------------------------
 * Required by `tests/zip.test.js` and `tests/site-export.test.js`. Independent
 * of the code under test, so a writer bug cannot hide behind a matching reader
 * bug in the same module.
 *
 * Settings / parameters
 * ---------------------
 * `readZip(bytes)` takes a `Uint8Array` and returns `{ [name]: { text, crc, size, data } }`.
 *
 * Edge cases
 * ----------
 * Asserts that the end-of-central-directory record and every header signature
 * are present, so a malformed archive fails the test with a clear message.
 *
 * Known limitations
 * -----------------
 * Reads only STORE-method archives without ZIP64, which is all `zip.js` writes.
 *
 * Examples
 * --------
 * const entries = readZip(AGW.zip.build([{ name: "a.txt", text: "x" }]));
 */
"use strict";
const assert = require("node:assert/strict");

function readZip(bytes){
    const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    let eocd = -1;
    for (let i = bytes.length - 22; i >= 0; i--) if (dv.getUint32(i, true) === 0x06054b50) { eocd = i; break; }
    assert.notEqual(eocd, -1, "end-of-central-directory record");
    const count = dv.getUint16(eocd + 10, true);
    let pos = dv.getUint32(eocd + 16, true);
    const out = {};
    for (let n = 0; n < count; n++){
        assert.equal(dv.getUint32(pos, true), 0x02014b50);
        const crc = dv.getUint32(pos + 16, true), size = dv.getUint32(pos + 24, true);
        const nameLen = dv.getUint16(pos + 28, true), extraLen = dv.getUint16(pos + 30, true), commentLen = dv.getUint16(pos + 32, true);
        const localAt = dv.getUint32(pos + 42, true);
        const name = new TextDecoder().decode(bytes.subarray(pos + 46, pos + 46 + nameLen));
        assert.equal(dv.getUint32(localAt, true), 0x04034b50);
        const lNameLen = dv.getUint16(localAt + 26, true), lExtraLen = dv.getUint16(localAt + 28, true);
        const dataAt = localAt + 30 + lNameLen + lExtraLen;
        const data = bytes.subarray(dataAt, dataAt + size);
        out[name] = { text: new TextDecoder().decode(data), crc, size, data };
        pos += 46 + nameLen + extraLen + commentLen;
    }
    return out;
}


module.exports = { readZip };
