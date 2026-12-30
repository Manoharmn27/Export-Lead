/* Simulate the phone against a running gate, with the same JS the app uses.
 *
 *   python -m app.api --port 8088 --keyring keys/keyring.json
 *   node tools/phone_sim.mjs --base http://127.0.0.1:8088
 *
 * It pairs, registers a turmeric lot, fixes a plan, hashes three fake seal
 * photos, signs three envelopes on this side, mints the root, then runs the
 * COA desk path and checks the token. Exit 1 if any call refuses.
 */
import fs from "node:fs";

globalThis.self = globalThis;
const load = (path) => (0, eval)(fs.readFileSync(path, "utf8"));
load("app/web/tweetnacl.js");
load("app/web/sha256.js");
load("app/web/phone.js");

const arg = (name, fallback) => {
  const index = process.argv.indexOf("--" + name);
  return index > 0 ? process.argv[index + 1] : fallback;
};
const base = arg("base", "http://127.0.0.1:8088");
const lot = arg("lot", "LOT-TURM-SIM-01");

const utc = () => new Date().toISOString().replace(/\.\d{3}Z$/, "Z");
const call = (method, path, body) => Phone.api(base, method, path, body);

function fakePhoto(name) {
  const bytes = new TextEncoder().encode("JPEG-stand-in for " + name + " " + "0".repeat(2048));
  return sha256.hex(bytes);
}

async function main() {
  const health = await call("GET", "/health");
  console.log("health        ", health.version, health.keyring.source);

  const pair = await call("POST", "/v1/devices/pair", { label: "sim phone" });
  const mine = Phone.publicOf(pair.seed_hex);
  console.log("pair          ", pair.key_id, pair.device_id, mine === pair.public ? "key matches" : "KEY MISMATCH");
  if (mine !== pair.public) throw new Error("phone key does not match the paired key");

  await call("POST", "/v1/lots", {
    lot_id: lot,
    supplier_id: "SUP-TURM-01",
    supplier_name: "Turmeric supplier",
    origin: "IN",
    production_date: "2026-12-01",
    lot_qty_mt: "18.000",
    order_qty_mt: "18.000",
    production_record: { document: "production-record-" + lot, quantity_mt: "18.000", bags: 500 },
    buyer_ref: "BUYER-ORDER-01",
    now: utc()
  });
  console.log("1 lot         ", lot);

  const plan = await call("POST", `/v1/lots/${lot}/plans`, {
    sampler_id: "SMP-IN-014",
    accred_ref: "ACCR-2291",
    device_id: pair.device_id,
    screen_assertion: { not_after: "2026-12-31T00:00:00Z", signed_by: "GATE" },
    plan: {
      plan_id: "plan-" + lot,
      lot_id: lot,
      author: "SMP-IN-014",
      basis: "three jars, spear draw, one jar per sub-sample",
      mode: "composite",
      jars: 3,
      jar_mass_kg: "1.000",
      increments: [1, 2, 3, 4, 5].map((n) => ({ n, bag: "BAG-00" + n, position: ["front", "middle", "rear"][n % 3] }))
    }
  });
  console.log("2 plan        ", plan.plan_hash.slice(0, 16) + "…");

  const subs = ["BUYER", "LAB", "REFERENCE"];
  const receivedAt = utc();
  const prepared = await call("POST", `/v1/lots/${lot}/capture/prepare`, {
    received_at: receivedAt,
    gps: { lat: "13.08241", lon: "80.27054", accuracy_m: "4" },
    envelopes: subs.map((sub, i) => ({
      sub_sample: sub,
      seal_id: "SL-TURM-" + (i + 1),
      seal_photo_sha256: fakePhoto(sub)
    }))
  });
  console.log("3 prepare     ", prepared.envelopes.length, "envelopes,", prepared.header);

  const signed = prepared.envelopes.map((content) => ({
    ...content,
    key_id: pair.key_id,
    sig: Phone.sign(content, prepared.header, pair.seed_hex)
  }));
  console.log("  signature   ", signed[0].sig.slice(0, 32) + "…", "on this side");

  const accepted = await call("POST", `/v1/lots/${lot}/capture/envelopes`, {
    received_at: receivedAt,
    gps: { lat: "13.08241", lon: "80.27054", accuracy_m: "4" },
    envelopes: signed
  });
  console.log("  accepted    ", accepted.accepted.map((e) => e.seal_id + (e.flags.length ? " " + e.flags : "")).join(", "));

  const root = await call("POST", `/v1/lots/${lot}/intake/mint-h0`, {});
  console.log("4 mint H0     ", root.h0);

  const seal = "SL-TURM-3";
  const coaBytes = new TextEncoder().encode("%PDF-1.4 COA for " + lot + " seal " + seal);
  const coaDigest = sha256.hex(coaBytes);
  const b64 = Buffer.from(coaBytes).toString("base64");
  await call("POST", `/v1/lots/${lot}/custody/handoffs`, {
    handoffs: [
      { actor: "COURIER", at: utc(), seal_id: seal, ref: "WB-1" },
      { actor: "HUB", at: utc(), seal_id: seal, ref: "SCAN-1" },
      { actor: "LAB-DESK", at: utc(), seal_id: seal, ref: "RECEIPT-1" }
    ],
    lab_receipt: {
      seal_id: seal,
      seal_intact_photo_sha256: coaDigest,
      received_at: utc(),
      coa: { seal_id: seal, lab_ref: "LAB-1", lab_accred: "ACCR-LAB-1", scope: "LOT",
             analytes: ["analyte_a", "analyte_b"], issued_at: utc() }
    }
  });
  console.log("5 custody     3 links, certificate sha256", coaDigest.slice(0, 16) + "…");

  const analytes = {
    seal_id: seal,
    analyte_a: { value: "0.120", unit: "mg/kg", state: "present", uncertainty: "0.020" },
    analyte_b: { value: "0.000", unit: "mg/kg", state: "not_detected", uncertainty: "0.000" }
  };
  const extraction = await call("POST", `/v1/lots/${lot}/coa`, {
    coa_pdf_base64: b64,
    worm: { object_lock_id: "worm/" + lot + "/coa", retained_until: "2033-12-11T00:00:00Z", mode: "COMPLIANCE" },
    parsers: [
      { name: "pdfplumber", version: "0.11.4", analytes },
      { name: "pypdf", version: "5.1.0", analytes }
    ],
    authenticity_grade: "A"
  });
  console.log("6 extract     ", extraction.extraction_hash.slice(0, 16) + "…");

  const pack = await call("POST", `/v1/lots/${lot}/packs/resolve`, {
    packs: [{
      pack_id: "PK-TURMERIC-DEMO", version: 1, regime: "EU",
      valid_from: "2026-01-01T00:00:00Z", valid_to: "2027-12-31T00:00:00Z",
      analytes: {
        analyte_a: { limit: "0.500", unit: "mg/kg", comparator: "<=", citation: "demo value" },
        analyte_b: { limit: "0.100", unit: "mg/kg", comparator: "<=", citation: "demo value" }
      }
    }],
    assertion: { value_utc: "2027-02-14T00:00:00Z", source_doc_sha256: "c".repeat(64),
                 signed_by: "BOOKING-ENGINE", tolerance_hours: 12 }
  });
  console.log("7 pack        ", pack.pack_id, "v" + pack.version);

  const verdict = await call("POST", `/v1/lots/${lot}/verdicts`, { evaluated_at: utc() });
  console.log("8 verdict     ", verdict.outcome, JSON.stringify(verdict.reason_codes));

  const release = await call("POST", `/v1/lots/${lot}/release`, {
    related_party_disclosure: "No related party holds an interest in this lot."
  });
  console.log("9 release     ", release.token, release.signatures.join("+"));

  const report = await call("GET", "/verify/" + release.token);
  console.log("verify        ", report.ok ? "PASS" : "FAIL", report.checks.length, "checks", "verdict", report.verdict);
  if (!report.ok) console.log("failed", report.failed);
  console.log("claim        ", report.claim);
  return report.ok ? 0 : 1;
}

process.exit(await main());
