/* Prove the phone-side crypto matches the gate. Run: node tools/checksum.mjs
 * Prints JSON; tools/check_crypto.py compares it with hashlib and cryptography.
 */
import fs from "node:fs";

globalThis.self = globalThis;
const load = (path) => (0, eval)(fs.readFileSync(path, "utf8"));
load("app/web/tweetnacl.js");
load("app/web/sha256.js");
load("app/web/phone.js");

const texts = ["", "abc", "turmeric", "SL-9F3C-A71D", "x".repeat(1000)];
const seed = "000102030405060708090a0b0c0d0e0f101112131415161718191a1b1c1d1e1f";

const content = {
  envelope_id: "env-buyer",
  lot_id: "LOT-TURM-01",
  plan_hash: "a".repeat(64),
  sub_sample: "BUYER",
  sampler_id: "SMP-IN-014",
  accred_ref: "ACCR-2291",
  device_id: "DEV-KEY-8812",
  seal_id: "SL-9F3C-A71D",
  seal_photo_sha256: "b".repeat(64),
  increments: [["1", "front"], ["2", "middle"]],
  mass_kg: "1.000",
  gps: { accuracy_m: "4", lat: "13.08241", lon: "80.27054" },
  captured_at: "2026-12-11T08:14:07Z"
};

const out = {
  sha256: Object.fromEntries(texts.map((text) => [text.slice(0, 12) + ":" + text.length, sha256.text(text)])),
  canonical: Phone.canonical(content),
  message_hex: Phone.bytesToHex(Phone.messageBytes("INVICTUS_ENVELOPE_v1", content)),
  public_hex: Phone.publicOf(seed),
  signature_hex: Phone.sign(content, "INVICTUS_ENVELOPE_v1", seed),
  content
};

process.stdout.write(JSON.stringify(out, null, 2));
