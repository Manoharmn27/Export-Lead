/* The 9-stage adjudication console.
 *
 * One panel per stage. Each panel runs the matching endpoint of the gate in
 * app/api.py and shows the record the stage writes. A stage that refuses stops
 * the lot; the panel shows the refusal code and nothing is retried.
 */
(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const base = location.origin;

  const META = [
    { n: 1, short: "Lot identity" },
    { n: 2, short: "Screen, plan" },
    { n: 3, short: "Draw and seal" },
    { n: 4, short: "Mint H0" },
    { n: 5, short: "Custody chain" },
    { n: 6, short: "Lock and extract" },
    { n: 7, short: "Resolve pack" },
    { n: 8, short: "Verdict" },
    { n: 9, short: "Release and bundle" }
  ];

  const state = {
    status: {},   // stage -> "running" | "ok" | "refused"
    results: {},  // stage -> payload
    active: 1,
    busy: false
  };

  /* ------------------------------------------------------------- helpers */

  function esc(value) {
    return String(value === undefined || value === null ? "" : value)
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function enc(value) { return encodeURIComponent(value); }
  function pad(n) { return String(n).padStart(2, "0"); }

  function utcNow() {
    return new Date().toISOString().replace(/\.\d{3}Z$/, "Z");
  }

  function addSeconds(iso, seconds) {
    return new Date(Date.parse(iso) + seconds * 1000).toISOString().replace(/\.\d{3}Z$/, "Z");
  }

  function randHex(bytes) {
    const buf = new Uint8Array(bytes);
    window.crypto.getRandomValues(buf);
    let out = "";
    for (let i = 0; i < buf.length; i++) out += (buf[i] + 0x100).toString(16).slice(1);
    return out.toUpperCase();
  }

  function lotId() { return $("lotId").value.trim(); }

  async function call(method, path, body) {
    const response = await fetch(base + path, {
      method: method,
      headers: { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body)
    });
    const data = await response.json().catch(() => ({}));
    if (!response.ok) {
      const error = new Error(data.detail || data.error || ("HTTP " + response.status));
      error.status = response.status;
      error.payload = data;
      throw error;
    }
    return data;
  }

  function kv(rows) {
    return '<dl class="kv">' + rows.map(([key, value]) =>
      "<dt>" + esc(key) + "</dt><dd>" + esc(value) + "</dd>").join("") + "</dl>";
  }

  /* ------------------------------------------------------------ the runs */

  const RUN = {
    1: async () => {
      const lot = lotId();
      const qty = $("s1LotQty").value.trim() || "18.000";
      const fault = $("s1Fault").value;
      const recordQty = fault === "qty" ? (Number(qty) + 1).toFixed(3) : qty;
      const prodDate = $("s1ProdDate").value || "2026-11-28";
      return call("POST", "/v1/lots", {
        lot_id: lot,
        supplier_id: "SUP-IN-014",
        supplier_name: $("s1Supplier").value.trim() || "Example supplier",
        origin: $("s1Origin").value.trim() || "IN",
        production_date: prodDate,
        lot_qty_mt: qty,
        order_qty_mt: $("s1OrderQty").value.trim() || qty,
        production_record: {
          document: "production-record-" + lot,
          quantity_mt: recordQty,
          bags: parseInt($("s1Bags").value || "0", 10),
          packed_at: prodDate
        },
        buyer_ref: "BUYER-ORDER-88"
      });
    },

    2: async () => {
      const lot = lotId();
      const sampler = $("s2Sampler").value.trim() || "SMP-IN-014";
      const accred = $("s2Accred").value.trim() || "ACCR-2291";
      const fault = $("s2Fault").value;
      const count = Math.max(1, parseInt($("s2Increments").value || "15", 10));
      const positions = ["front", "middle", "rear"];
      const notAfter = fault === "expired"
        ? addSeconds(utcNow(), -86400)
        : addSeconds(utcNow(), 30 * 86400);
      return call("POST", "/v1/lots/" + enc(lot) + "/plans", {
        sampler_id: sampler,
        accred_ref: accred,
        device_id: $("s2Device").value.trim() || "DEV-KEY-8812",
        sampler_is_supplier_contact: fault === "contact",
        sampler_works_at_testing_lab: false,
        device_enrolled: true,
        screen_assertion: { not_after: notAfter, signed_by: "NODE-4" },
        plan: {
          plan_id: "sample_plan_v3",
          lot_id: lot,
          author: sampler,
          basis: "three jars from one lot, spear draw, one jar per sub-sample",
          mode: "composite",
          jars: 3,
          jar_mass_kg: $("s2JarMass").value.trim() || "1.000",
          increments: Array.from({ length: count }, (_, i) => ({
            n: i + 1,
            bag: "BAG-" + String(i + 1).padStart(3, "0"),
            position: positions[i % 3]
          }))
        }
      });
    },

    3: async () => {
      const lot = lotId();
      const fault = $("s3Fault").value;
      const received = utcNow();
      const buyer = $("s3SealBuyer").value.trim();
      const lab = $("s3SealLab").value.trim();
      const reference = $("s3SealRef").value.trim();
      const captured = fault === "clock" ? addSeconds(received, -600) : received;
      const specs = [
        { sub_sample: "BUYER", seal_id: buyer, captured_at: captured },
        { sub_sample: "LAB", seal_id: fault === "dup" ? buyer : lab, captured_at: captured },
        { sub_sample: "REFERENCE", seal_id: reference, captured_at: captured }
      ];
      return call("POST", "/v1/lots/" + enc(lot) + "/capture/envelopes", {
        received_at: received,
        gps: {
          lat: $("s3Lat").value.trim() || "13.08241",
          lon: $("s3Lon").value.trim() || "80.27054",
          accuracy_m: "4"
        },
        envelopes: specs
      });
    },

    4: async () => call("POST", "/v1/lots/" + enc(lotId()) + "/intake/mint-h0", {}),

    5: async () => {
      const lot = lotId();
      const fault = $("s5Fault").value;
      const lab = $("s3SealLab").value.trim();
      const buyer = $("s3SealBuyer").value.trim();
      const baseTime = utcNow();
      const at = (seconds) => addSeconds(baseTime, seconds);
      const times = fault === "back" ? [0, -86400, 0] : [0, 60, 120];
      const desk = fault === "desk" ? buyer : lab;
      return call("POST", "/v1/lots/" + enc(lot) + "/custody/handoffs", {
        handoffs: [
          { actor: "COURIER-11", at: at(times[0]), seal_id: lab,
            ref: $("s5Ref").value.trim() || "WB-77120" },
          { actor: "HUB-CHE", at: at(times[1]), seal_id: lab, ref: "SCAN-9912" },
          { actor: "LAB-DESK", at: at(times[2]), seal_id: lab, ref: "RECEIPT-3381" }
        ],
        lab_receipt: {
          seal_id: desk,
          seal_intact_photo_sha256: sha256.text("photo-of-seal-at-lab-desk|" + lot + "|" + lab),
          received_at: at(times[2]),
          coa: {
            seal_id: desk,
            lab_ref: "LAB-0031",
            lab_accred: "ACCR-LAB-0031",
            scope: "LOT",
            analytes: ["analyte_a", "analyte_b"],
            issued_at: at(times[2])
          }
        }
      });
    },

    6: async () => {
      const lot = lotId();
      const fault = $("s6Fault").value;
      const seal = $("s3SealLab").value.trim();
      const valueA = $("s6ValA").value.trim() || "0.120";
      const valueB = $("s6ValB").value.trim() || "0.000";
      const a = { value: valueA, unit: "mg/kg", state: "present", uncertainty: "0.020" };
      const b = {
        value: valueB,
        unit: "mg/kg",
        state: Number(valueB) === 0 ? "not_detected" : "present",
        uncertainty: "0.000"
      };
      const aRight = fault === "unit" ? Object.assign({}, a, { unit: "µg/kg" }) : a;
      const pdfText = "%PDF-1.4 illustrative certificate " + lot + " seal " + seal +
        " analyte_a " + valueA + " mg/kg analyte_b " + valueB + " mg/kg";
      return call("POST", "/v1/lots/" + enc(lot) + "/coa", {
        coa_pdf_text: pdfText,
        worm: {
          object_lock_id: "worm/" + lot + "/coa.pdf",
          retained_until: addSeconds(utcNow(), 7 * 365 * 86400),
          mode: "COMPLIANCE"
        },
        parsers: [
          { name: "pdfplumber", version: "0.11.4",
            analytes: { seal_id: seal, analyte_a: a, analyte_b: b } },
          { name: "pypdf", version: "5.1.0",
            analytes: { seal_id: seal, analyte_a: aRight, analyte_b: b } }
        ],
        authenticity_grade: fault === "gradeD" ? "D" : "A"
      });
    },

    7: async () => {
      const lot = lotId();
      const fault = $("s7Fault").value;
      const clearance = fault === "nopack"
        ? "2029-01-01T00:00:00Z"
        : ($("s7Clearance").value.trim() || "2027-02-14T00:00:00Z");
      const limitA = $("s7LimitA").value.trim() || "0.500";
      const limitB = $("s7LimitB").value.trim() || "0.100";
      const analytes = {
        analyte_a: { limit: limitA, unit: "mg/kg", comparator: "<=", citation: "demo value, not a legal limit" },
        analyte_b: { limit: limitB, unit: "mg/kg", comparator: "<=", citation: "demo value, not a legal limit" }
      };
      const digest = fault === "nodigest" ? "" : sha256.text("booking-doc|" + lot + "|" + clearance);
      return call("POST", "/v1/lots/" + enc(lot) + "/packs/resolve", {
        packs: [
          { pack_id: "PK-DEMO-ANNEX", version: 2, regime: "EU",
            valid_from: "2025-01-01T00:00:00Z", valid_to: "2025-12-31T00:00:00Z", analytes: analytes },
          { pack_id: "PK-DEMO-ANNEX", version: 3, regime: "EU",
            valid_from: "2026-01-01T00:00:00Z", valid_to: "2027-12-31T00:00:00Z", analytes: analytes }
        ],
        assertion: {
          value_utc: clearance,
          source_doc_sha256: digest,
          signed_by: "BOOKING-ENGINE",
          tolerance_hours: 12
        }
      });
    },

    8: async () => call("POST", "/v1/lots/" + enc(lotId()) + "/verdicts", { evaluated_at: utcNow() }),

    9: async () => {
      const lot = lotId();
      const fault = $("s9Fault").value;
      const release = await call("POST", "/v1/lots/" + enc(lot) + "/release", {
        related_party_disclosure: $("s9Disclosure").value.trim() ||
          "No related party holds an interest in this lot.",
        single_signer: fault === "single",
        kill_switch_pulled: fault === "kill"
      });
      release.verify = await call("GET", "/verify/" + release.token);
      return release;
    }
  };

  /* ------------------------------------------------------------ display */

  const RENDER = {
    1: (p) => kv([
      ["supplier_token", p.lot.supplier_token],
      ["production_record_hash", p.lot.production_record_hash],
      ["lot quantity", p.lot.quantity_mt + " t"],
      ["order quantity", p.lot.order_qty_mt + " t"],
      ["origin / date", p.lot.origin + " · " + p.lot.production_date],
      ["note", p.lot.order_qty_note]
    ]) + '<p class="note">The real supplier name stays in Zone L. The lot carries only the token.</p>',

    2: (p) => kv([
      ["plan_hash", p.plan_hash],
      ["increments", p.increments],
      ["jars", 3],
      ["device", $("s2Device").value.trim()]
    ]) + '<p class="note">The plan is locked before the first bag opens. The gate checks the sampler allow-list, the accreditation and the device before it accepts a plan.</p>',

    3: (p) => '<table class="table"><thead><tr><th>Sub-sample</th><th>Seal</th><th>Skew, s</th><th>Flags</th></tr></thead><tbody>' +
      p.accepted.map((e) =>
        '<tr><td class="m">' + esc(e.sub_sample) + '</td><td class="m">' + esc(e.seal_id) +
        '</td><td>' + esc(e.skew_s) + '</td><td>' + esc((e.flags || []).join(", ") || "none") +
        '</td></tr>').join("") +
      '</tbody></table><p class="note">The phone signed each envelope. It did not mint a root hash.</p>',

    4: (p) => kv([
      ["H0", p.h0],
      ["fields hashed", p.fields],
      ["canonical bytes", p.canonical_bytes],
      ["timestamp anchor key", p.anchor_key]
    ]) + '<p class="note">The gate packs 11 fixed fields with length prefixes and mints the one root digest for the lot.</p>',

    5: (p) => kv([
      ["chain links", p.links],
      ["terminal seal at lab desk", p.lab.receipt.seal_id],
      ["lab reference", p.lab.coa.lab_ref],
      ["lab accreditation", p.lab.coa.lab_accred],
      ["scope", p.lab.coa.scope],
      ["certificate seal", p.lab.coa.seal_id]
    ]) + '<p class="note">Each handoff hashes the link before it. The certificate carries the seal that arrived at the lab desk.</p>',

    6: (p) => kv([
      ["artifact sha-256", p.artifact_digest],
      ["extraction_hash", p.extraction_hash],
      ["parsers", "pdfplumber 0.11.4 ∥ pypdf 5.1.0 (per-field agreement)"],
      ["authenticity grade", "A"],
      ["analyte_a value", $("s6ValA").value.trim() + " mg/kg"],
      ["analyte_b value", $("s6ValB").value.trim() + " mg/kg"]
    ]) + '<p class="note">Values are compared as reported. Uncertainty is stored and never netted.</p>',

    7: (p) => kv([
      ["pack", p.pack_id + " v" + p.version],
      ["pack_hash", p.hash],
      ["regime", p.regime],
      ["effective window", p.valid_from + " → " + p.valid_to],
      ["clearance date (asserted)", p.clearance.value_utc],
      ["assertion digest", p.clearance.source_doc_sha256],
      ["signed by", p.clearance.signed_by + " · tolerance " + p.clearance.tolerance_hours + " h"]
    ]),

    8: (p) => {
      const cls = p.outcome === "PASS" ? "ok" : p.outcome === "BLOCKED" ? "bad" : "warn";
      const head = '<p class="verdict-line"><span class="tag ' + cls + '">' + esc(p.outcome) +
        '</span> <span class="m tiny">reasons: ' +
        esc((p.reason_codes || []).join(", ") || "none") + '</span></p>';
      const rows = p.rows.map((r) => {
        const rcls = r.result === "WITHIN_LIMIT" ? "ok" : r.result === "ABOVE_LIMIT" ? "bad" : "warn";
        return '<tr><td class="m">' + esc(r.analyte) + '</td><td>' + esc(r.state) +
          '</td><td>' + esc(r.unit) + '</td><td><span class="tag ' + rcls + '">' +
          esc(r.result) + '</span></td></tr>';
      }).join("");
      return head +
        '<table class="table"><thead><tr><th>Analyte</th><th>State</th><th>Unit</th><th>Result</th></tr></thead><tbody>' +
        rows + "</tbody></table>" +
        kv([["verdict_hash", p.hash]]) +
        (p.outcome === "BLOCKED"
          ? '<p class="note">BLOCKED is terminal. A new sealed sample is the only exit.</p>'
          : p.outcome === "PASS"
            ? '<p class="note">Only a PASS may proceed to stage 09.</p>'
            : '<p class="note">HOLD goes to a human. Release stays closed.</p>');
    },

    9: (p) => {
      const verify = p.verify || {};
      const checks = (verify.checks || []).map((c) =>
        '<li class="' + (c.ok ? "pass" : "fail") + '"><span>' + (c.ok ? "ok" : "FAIL") + '</span> ' +
        esc(c.name) + (c.note ? ' <em>' + esc(c.note) + '</em>' : "") + '</li>').join("");
      const passed = (verify.checks || []).filter((c) => c.ok).length;
      const total = (verify.checks || []).length;
      const summary = verify.ok
        ? "OFFLINE CHECK · " + passed + "/" + total + " PASSED"
        : "OFFLINE CHECK · " + ((verify.failed || []).length) + " FAILED";
      return kv([
        ["deal token", p.token],
        ["bundle_hash", p.bundle_hash],
        ["verdict", p.verdict],
        ["signatures", (p.signatures || []).join(" + ")],
        ["verify link", p.verify_url]
      ]) +
        (verify.claim ? '<p class="claim">' + esc(verify.claim) + "</p>" : "") +
        '<p class="checkhead m">' + summary + "</p>" +
        "<ul class='checks'>" + checks + "</ul>" +
        '<p class="note">Same checks, without the server: <span class="m">python -m app.verify out/api/' +
        esc(p.token) + '.json</span></p>';
    }
  };

  /* -------------------------------------------------------------- state */

  function buildRail() {
    $("rail").innerHTML = META.map((m) =>
      '<button class="railbtn" type="button" data-go="' + m.n + '">' +
      '<span class="num">' + pad(m.n) + '</span>' +
      '<span class="nm">' + esc(m.short) + '</span>' +
      '<span class="dotmini"></span></button>'
    ).join("") +
      '<p class="railnote">One lot, nine stages. A stage that cannot check its input stops the lot. Nothing is retried.</p>';
    document.querySelectorAll(".railbtn").forEach((btn) => {
      btn.addEventListener("click", () => showStage(Number(btn.dataset.go)));
    });
  }

  function showStage(n) {
    state.active = n;
    document.querySelectorAll("article.stage").forEach((el) => {
      el.hidden = Number(el.dataset.stage) !== n;
    });
    updateRail();
    if (window.scrollY > 80) window.scrollTo({ top: 0 });
  }

  function updateRail() {
    document.querySelectorAll(".railbtn").forEach((btn) => {
      const n = Number(btn.dataset.go);
      btn.classList.toggle("active", n === state.active);
      const dot = btn.querySelector(".dotmini");
      dot.className = "dotmini " + (state.status[n] || "wait");
    });
  }

  function setStatus(n, value) {
    if (value) state.status[n] = value; else delete state.status[n];
    const chip = document.querySelector('[data-chip="' + n + '"]');
    if (chip) {
      chip.className = "chip " + (value === "ok" ? "ok" : value === "refused" ? "refused" : value === "running" ? "running" : "");
      chip.textContent = value === "ok" ? "passed"
        : value === "refused" ? "refused"
        : value === "running" ? "running…" : "pending";
    }
    updateRail();
  }

  function setStateLine(n, text, kind) {
    const node = document.querySelector('[data-state="' + n + '"]');
    if (!node) return;
    node.textContent = text || "";
    node.className = "state" + (kind ? " " + kind : "");
  }

  function renderStage(n, payload, error) {
    const box = document.querySelector('[data-result="' + n + '"]');
    if (!box) return;
    if (error) {
      const p = error.payload || {};
      const code = p.error || "ERROR";
      let text = "Refused at stage " + pad(n) + ": " + code;
      if (code === "STAGE_OUT_OF_ORDER" && p.needs) {
        text = "Refused: run stage " + pad(p.needs) + " first (STAGE_OUT_OF_ORDER)";
      } else if (p.detail) {
        text += " — " + p.detail;
      }
      box.innerHTML =
        '<div class="refusal"><strong>' + esc(text) + "</strong>" +
        (p.note ? '<br><span class="note">' + esc(p.note) + "</span>" : "") +
        '<details><summary>raw JSON</summary><pre class="small">' +
        esc(JSON.stringify(p, null, 2)) + "</pre></details></div>";
      box.hidden = false;
      return;
    }
    if (payload === undefined || payload === null) {
      box.hidden = true;
      box.innerHTML = "";
      return;
    }
    box.innerHTML = RENDER[n](payload) +
      '<details><summary>raw JSON</summary><pre class="small">' +
      esc(JSON.stringify(payload, null, 2)) + "</pre></details>";
    box.hidden = false;
  }

  function setBusy(flag) {
    document.querySelectorAll("button[data-run]").forEach((btn) => { btn.disabled = flag; });
  }

  function updatePreview() {
    const a = $("s6ValA").value.trim() || "?";
    const b = $("s6ValB").value.trim() || "?";
    const la = $("s7LimitA").value.trim() || "?";
    const lb = $("s7LimitB").value.trim() || "?";
    $("s8Preview").textContent =
      "analyte_a " + a + " mg/kg against limit " + la + " mg/kg · analyte_b " +
      b + " mg/kg against limit " + lb + " mg/kg";
  }

  function updateLabSealView() {
    $("s5SealView").textContent = $("s3SealLab").value.trim() || "—";
  }

  function resetFaults() {
    document.querySelectorAll("select[data-fault]").forEach((sel) => { sel.value = ""; });
  }

  /* --------------------------------------------------------------- runs */

  async function runStage(n) {
    if (state.busy) return false;
    state.busy = true;
    setBusy(true);
    setStatus(n, "running");
    setStateLine(n, "running stage " + pad(n) + "…", "");
    try {
      const payload = await RUN[n]();
      state.results[n] = payload;
      setStatus(n, "ok");
      for (let k = n + 1; k <= 9; k++) {
        if (state.status[k] || state.results[k]) {
          delete state.status[k];
          delete state.results[k];
          setStatus(k, null);
          renderStage(k, null);
          setStateLine(k, "", "");
        }
      }
      renderStage(n, payload);
      setStateLine(n, "passed", "ok");
      updatePreview();
      updateLabSealView();
      return true;
    } catch (error) {
      delete state.results[n];
      setStatus(n, "refused");
      renderStage(n, null, error);
      setStateLine(n, "refused", "bad");
      return false;
    } finally {
      state.busy = false;
      setBusy(false);
    }
  }

  async function runAll() {
    if (state.busy) return;
    if (!lotId()) {
      $("runAllState").textContent = "type a lot id first";
      return;
    }
    resetFaults();
    for (let k = 1; k <= 9; k++) {
      delete state.status[k];
      delete state.results[k];
      setStatus(k, null);
      renderStage(k, null);
      setStateLine(k, "", "");
    }
    updatePreview();
    $("runAllBtn").disabled = true;
    $("runAllState").className = "state";
    $("runAllState").textContent = "running 9 stages for " + lotId() + "…";
    for (let n = 1; n <= 9; n++) {
      showStage(n);
      const ok = await runStage(n);
      if (!ok) {
        $("runAllState").className = "state bad";
        $("runAllState").textContent = "stopped at stage " + pad(n) +
          " · read the refusal, fix the input or clear the fault test, then run again";
        $("runAllBtn").disabled = false;
        return;
      }
      $("runAllState").className = "state ok";
      $("runAllState").textContent = n < 9
        ? "stage " + pad(n) + " passed…"
        : "stage 09 passed · bundle ready";
    }
    $("runAllBtn").disabled = false;
  }

  function newSeal(used) {
    for (let attempt = 0; attempt < 20; attempt++) {
      const seal = "SL-" + randHex(2) + "-" + randHex(2);
      if (!used.has(seal)) { used.add(seal); return seal; }
    }
    return "SL-" + randHex(4) + "-" + randHex(4);
  }

  async function startNewLot() {
    const stamp = new Date().toISOString().slice(2, 10).replace(/-/g, "");
    $("lotId").value = "LOT-" + stamp + "-" + randHex(2);
    const used = new Set();
    $("s3SealBuyer").value = newSeal(used);
    $("s3SealLab").value = newSeal(used);
    $("s3SealRef").value = newSeal(used);
    state.status = {};
    state.results = {};
    resetFaults();
    for (let k = 1; k <= 9; k++) {
      setStatus(k, null);
      renderStage(k, null);
      setStateLine(k, "", "");
    }
    updatePreview();
    updateLabSealView();
    $("runAllState").className = "state";
    $("runAllState").textContent = "new lot " + lotId();
    showStage(1);
  }

  /* ---------------------------------------------------------------- boot */

  async function ping() {
    try {
      const health = await call("GET", "/health");
      $("gateDot").classList.add("live");
      const fp = health.keyring && health.keyring.fingerprint ? health.keyring.fingerprint : "?";
      $("gateState").textContent = "gate " + health.version + " · keyring " + fp;
    } catch (error) {
      $("gateDot").classList.remove("live");
      $("gateState").textContent = "gate not reachable";
    }
  }

  function boot() {
    buildRail();
    $("s1ProdDate").value = new Date().toISOString().slice(0, 10);
    document.querySelectorAll("button[data-run]").forEach((btn) => {
      btn.addEventListener("click", () => { runStage(Number(btn.dataset.run)); });
    });
    $("newLotBtn").addEventListener("click", startNewLot);
    $("runAllBtn").addEventListener("click", runAll);
    $("s3SealLab").addEventListener("input", updateLabSealView);
    ["s6ValA", "s6ValB", "s7LimitA", "s7LimitB"].forEach((id) => {
      $(id).addEventListener("input", updatePreview);
    });
    startNewLot();
    ping();
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", boot);
  } else {
    boot();
  }
})();
