/* What the phone does, in one place, so the page and the node check share it.
 *
 *   1. hash the photo bytes with SHA-256 (sha256.js, no browser crypto needed)
 *   2. ask the gate for the exact envelope it will hash (POST .../capture/prepare)
 *   3. sign that envelope with the paired device key (Ed25519, tweetnacl.js)
 *   4. send the signed envelope back; the gate only checks it
 *
 * The photo never leaves the phone. Only its 64-character digest does.
 */
(function (root) {
  "use strict";

  function utf8(text) {
    return new TextEncoder().encode(text);
  }

  function bytesToHex(bytes) {
    var out = "";
    for (var i = 0; i < bytes.length; i++) out += (bytes[i] + 0x100).toString(16).slice(1);
    return out;
  }

  function hexToBytes(hex) {
    var clean = String(hex).trim().toLowerCase();
    if (!/^[0-9a-f]+$/.test(clean) || clean.length % 2) throw new Error("not hex");
    var out = new Uint8Array(clean.length / 2);
    for (var i = 0; i < out.length; i++) out[i] = parseInt(clean.slice(i * 2, i * 2 + 2), 16);
    return out;
  }

  /* Canonical JSON: keys sorted, no spaces. Same bytes as app/canon.py. */
  function canonical(value) {
    if (value === null || typeof value === "boolean" || typeof value === "number") {
      return JSON.stringify(value);
    }
    if (typeof value === "string") return JSON.stringify(value);
    if (Array.isArray(value)) return "[" + value.map(canonical).join(",") + "]";
    if (typeof value === "object") {
      return "{" + Object.keys(value).sort().map(function (key) {
        return JSON.stringify(key) + ":" + canonical(value[key]);
      }).join(",") + "}";
    }
    throw new Error("cannot canonicalise " + typeof value);
  }

  function messageBytes(header, content) {
    var head = utf8(header);
    var body = utf8(canonical(content));
    var out = new Uint8Array(head.length + 1 + body.length);
    out.set(head, 0);
    out[head.length] = 0;
    out.set(body, head.length + 1);
    return out;
  }

  function sign(content, header, seedHex) {
    var pair = nacl.sign.keyPair.fromSeed(hexToBytes(seedHex));
    var signature = nacl.sign.detached(messageBytes(header, content), pair.secretKey);
    return bytesToHex(signature);
  }

  function publicOf(seedHex) {
    return bytesToHex(nacl.sign.keyPair.fromSeed(hexToBytes(seedHex)).publicKey);
  }

  async function api(base, method, path, body) {
    var response = await fetch(base + path, {
      method: method,
      headers: { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body)
    });
    var data = await response.json().catch(function () { return {}; });
    if (!response.ok) {
      var error = new Error(data.error || data.detail || ("HTTP " + response.status));
      error.status = response.status;
      error.payload = data;
      throw error;
    }
    return data;
  }

  function fileHex(file) {
    return file.arrayBuffer().then(function (buffer) {
      return root.sha256.hex(new Uint8Array(buffer));
    });
  }

  function fileBase64(file) {
    return file.arrayBuffer().then(function (buffer) {
      var bytes = new Uint8Array(buffer);
      var binary = "";
      for (var i = 0; i < bytes.length; i += 4096) {
        binary += String.fromCharCode.apply(null, bytes.subarray(i, i + 4096));
      }
      return btoa(binary);
    });
  }

  root.Phone = {
    utf8: utf8,
    bytesToHex: bytesToHex,
    hexToBytes: hexToBytes,
    canonical: canonical,
    messageBytes: messageBytes,
    sign: sign,
    publicOf: publicOf,
    api: api,
    fileHex: fileHex,
    fileBase64: fileBase64
  };
})(typeof globalThis === "undefined" ? window : globalThis);
