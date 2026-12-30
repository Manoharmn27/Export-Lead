/* The sampler screen. Browser only. */
(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const base = location.origin;
  const store = {
    get: (key) => { try { return JSON.parse(localStorage.getItem(key)); } catch (e) { return null; } },
    set: (key, value) => localStorage.setItem(key, JSON.stringify(value))
  };

  const state = {
    pair: store.get("invictus.pair"),
    lot: store.get("invictus.lot"),
    plan: store.get("invictus.plan"),
    photos: { BUYER: null, LAB: null, REFERENCE: null },
    gps: null,
    subSamples: [
      { name: "BUYER", title: "Buyer jar", note: "stays with the buyer's agent" },
      { name: "LAB", title: "Lab jar", note: "goes to the testing lab" },
      { name: "REFERENCE", title: "Reference jar", note: "held by the gate" }
    ]
  };

  function say(id, text, kind) {
    const node = $(id);
    node.textContent = text;
    node.className = "state" + (kind ? " " + kind : "");
  }

  function utcNow() { return new Date().toISOString().replace(/\.\d{3}Z$/, "Z"); }

  async function call(method, path, body) {
    return Phone.api(base, method, path, body);
  }

  /* ---------------------------------------------------------------- tabs */
  document.querySelectorAll(".tabs button").forEach((button) => {
    button.addEventListener("click", () => {
      document.querySelectorAll(".tabs button").forEach((b) => b.classList.toggle("on", b === button));
      ["sample", "lab", "verify"].forEach((name) => {
        $("tab-" + name).hidden = name !== button.dataset.tab;
      });
    });
  });

  /* --------------------------------------------------------------- gate */
  async function ping() {
    try {
      const health = await call("GET", "/health");
      $("gateDot").classList.add("live");
      $("gateState").textContent = "gate " + health.version;
    } catch (error) {
      $("gateDot").classList.remove("live");
      $("gateState").textContent = "gate not reachable";
    }
  }

  /* --------------------------------------------------------------- pair */
  async function pair() {
    try {
      say("pairState", "pairing…");
      const result = await call("POST", "/v1/devices/pair", { label: $("pairLabel").value || "phone" });
      state.pair = { keyId: result.key_id, seed: result.seed_hex, deviceId: result.device_id };
      store.set("invictus.pair", state.pair);
      const mine = Phone.publicOf(result.seed_hex);
      say("pairState",
        "paired · " + result.key_id + " · device " + result.device_id +
        (mine === result.public ? " · key matches" : " · KEY MISMATCH"), "ok");
    } catch (error) {
      say("pairState", "pairing failed: " + error.message, "bad");
    }
  }

  /* ---------------------------------------------------------------- lot */
  async function registerLot() {
    try {
      say("lotState", "registering…");
      const lotId = $("lotId").value.trim();
      const result = await call("POST", "/v1/lots", {
        lot_id: lotId,
        supplier_id: "SUP-" + lotId.slice(-6),
        supplier_name: $("supplierName").value.trim() || "supplier",
        origin: "IN",
        production_date: $("prodDate").value || new Date().toISOString().slice(0, 10),
        lot_qty_mt: $("lotQty").value.trim(),
        order_qty_mt: $("orderQty").value.trim(),
        production_record: {
          document: "production-record-" + lotId,
          quantity_mt: $("lotQty").value.trim(),
          bags: parseInt($("bags").value || "0", 10)
        },
        buyer_ref: "BUYER-ORDER-01",
        now: utcNow()
      });
      state.lot = { id: lotId, token: result.lot.supplier_token };
      store.set("invictus.lot", state.lot);
      say("lotState", "registered · supplier token " + result.lot.supplier_token.slice(0, 12) + "…", "ok");
    } catch (error) {
      say("lotState", "refused: " + error.message, "bad");
    }
  }

  /* --------------------------------------------------------------- plan */
  async function fixPlan() {
    if (!state.pair) { say("planState", "pair this phone first", "bad"); return; }
    const lotId = $("lotId").value.trim();
    const count = Math.max(1, parseInt($("increments").value || "5", 10));
    try {
      say("planState", "fixing the plan…");
      const result = await call("POST", "/v1/lots/" + encodeURIComponent(lotId) + "/plans", {
        sampler_id: $("samplerId").value.trim(),
        accred_ref: $("accred").value.trim(),
        device_id: state.pair.deviceId,
        sampler_is_supplier_contact: false,
        sampler_works_at_testing_lab: false,
        device_enrolled: true,
        screen_assertion: { not_after: "2026-12-31T00:00:00Z", signed_by: "GATE" },
        plan: {
          plan_id: "plan-" + lotId,
          lot_id: lotId,
          author: $("samplerId").value.trim(),
          basis: "three jars from one lot, spear draw, one jar per sub-sample",
          mode: "composite",
          jars: 3,
          jar_mass_kg: $("jarMass").value.trim(),
          increments: Array.from({ length: count }, (_, i) => ({
            n: i + 1,
            bag: "BAG-" + String(i + 1).padStart(3, "0"),
            position: ["front", "middle", "rear"][i % 3]
          }))
        }
      });
      state.plan = { hash: result.plan_hash };
      store.set("invictus.plan", state.plan);
      say("planState", "plan fixed · " + result.plan_hash.slice(0, 16) + "…", "ok");
    } catch (error) {
      say("planState", "refused: " + error.message, "bad");
    }
  }

  /* ------------------------------------------------------------ capture */
  function buildCaptureCards() {
    const host = $("captureCards");
    host.innerHTML = "";
    state.subSamples.forEach((sub) => {
      const card = document.createElement("div");
      card.className = "jar";
      card.innerHTML =
        '<div class="jarHead"><strong>' + sub.title + '</strong><span>' + sub.note + '</span></div>' +
        '<label>Seal number <input data-seal="' + sub.name + '" inputmode="text" autocomplete="off" placeholder="SL-…"></label>' +
        '<div class="shots">' +
        '  <label class="shot"><input type="file" accept="image/*" capture="environment" data-photo="' + sub.name + '">' +
        '    <span>Photograph the closed seal</span><img alt="" data-preview="' + sub.name + '" hidden></label>' +
        '</div>' +
        '<p class="digest" data-digest="' + sub.name + '">no photo yet</p>';
      host.appendChild(card);
    });

    host.querySelectorAll("input[data-photo]").forEach((input) => {
      input.addEventListener("change", async () => {
        const name = input.dataset.photo;
        const file = input.files[0];
        if (!file) return;
        const image = host.querySelector('img[data-preview="' + name + '"]');
        image.src = URL.createObjectURL(file);
        image.hidden = false;
        state.photos[name] = { file: file, hex: null };
        const hex = await Phone.fileHex(file);
        state.photos[name].hex = hex;
        host.querySelector('p[data-digest="' + name + '"]').textContent =
          "SHA-256 " + hex.slice(0, 24) + "…  ·  " + Math.round(file.size / 1024) + " KB";
        checkSealReady();
      });
    });
  }

  function checkSealReady() {
    const seals = [];
    document.querySelectorAll("input[data-seal]").forEach((input) => seals.push(input.value.trim()));
    const photos = state.subSamples.map((s) => state.photos[s.name] && state.photos[s.name].hex);
    const ready = seals.every(Boolean) && photos.every(Boolean) &&
      new Set(seals).size === seals.length && new Set(photos).size === photos.length;
    $("sealBtn").disabled = !ready;
    return ready;
  }

  function watchGps() {
    if (!navigator.geolocation) { say("sealState", "this phone reports no location"); return; }
    navigator.geolocation.watchPosition((fix) => {
      state.gps = {
        lat: fix.coords.latitude.toFixed(5),
        lon: fix.coords.longitude.toFixed(5),
        accuracy_m: String(Math.round(fix.coords.accuracy || 0))
      };
    }, () => { state.gps = null; }, { enableHighAccuracy: true, maximumAge: 5000 });
    setTimeout(() => { if (!state.gps) $("gpsManual").hidden = false; }, 8000);
  }

  async function sealAndSend() {
    if (!state.pair) { say("sealState", "pair this phone first", "bad"); return; }
    if (!state.plan) { say("sealState", "fix the plan first", "bad"); return; }
    if (!checkSealReady()) { say("sealState", "every jar needs a photo and a seal number", "bad"); return; }
    let gps = state.gps;
    let typed = false;
    if (!gps) {
      const lat = $("gpsLat").value.trim();
      const lon = $("gpsLon").value.trim();
      if (!lat || !lon) {
        $("gpsManual").hidden = false;
        say("sealState", "no location fix yet; wait, or type the coordinates", "bad");
        return;
      }
      gps = { lat: Number(lat).toFixed(5), lon: Number(lon).toFixed(5),
              accuracy_m: ($("gpsAcc").value.trim() || "50") };
      typed = true;
    }

    const lotId = $("lotId").value.trim();
    const receivedAt = utcNow();
    try {
      $("sealBtn").disabled = true;
      say("sealState", "hashing and signing on the phone…");

      const specs = state.subSamples.map((sub) => ({
        sub_sample: sub.name,
        seal_id: document.querySelector('input[data-seal="' + sub.name + '"]').value.trim(),
        seal_photo_sha256: state.photos[sub.name].hex
      }));

      const prepared = await call("POST", "/v1/lots/" + encodeURIComponent(lotId) + "/capture/prepare", {
        received_at: receivedAt,
        gps: gps,
        envelopes: specs
      });

      const signed = prepared.envelopes.map((content) => ({
        ...content,
        key_id: state.pair.keyId,
        sig: Phone.sign(content, prepared.header, state.pair.seed)
      }));

      await call("POST", "/v1/lots/" + encodeURIComponent(lotId) + "/capture/envelopes", {
        received_at: receivedAt,
        gps: gps,
        envelopes: signed
      });

      const root = await call("POST", "/v1/lots/" + encodeURIComponent(lotId) + "/intake/mint-h0", {});
      $("receipt").textContent =
        "lot          " + lotId + "\n" +
        "root hash    " + root.h0 + "\n" +
        "fields       " + root.fields + "\n" +
        "date         " + receivedAt + "\n" +
        "location     " + state.gps.lat + "," + state.gps.lon + " ±" + state.gps.accuracy_m + " m\n" +
        "seals        " + specs.map((s) => s.seal_id).join("  ") + "\n" +
        "signatures   3 envelopes, device key " + state.pair.keyId;
      $("receiptCard").hidden = false;
      say("sealState", "sealed. root hash minted at the gate.", "ok");
    } catch (error) {
      const stage = error.payload && error.payload.stage ? " at stage " + error.payload.stage : "";
      say("sealState", "refused" + stage + ": " + error.message, "bad");
      $("sealBtn").disabled = false;
    }
  }

  /* ----------------------------------------------------------------- lab */
  function parsers(seal, valueA, valueB) {
    const analytes = {
      seal_id: seal,
      analyte_a: { value: valueA, unit: "mg/kg", state: "present", uncertainty: "0.020" },
      analyte_b: { value: valueB, unit: "mg/kg", state: valueB === "0.000" ? "not_detected" : "present", uncertainty: "0.000" }
    };
    return [
      { name: "pdfplumber", version: "0.11.4", analytes: analytes },
      { name: "pypdf", version: "5.1.0", analytes: analytes }
    ];
  }

  async function runGate() {
    const lotId = $("labLot").value.trim();
    const seal = $("labSeal").value.trim();
    const file = $("coaFile").files[0];
    const log = (text) => { $("labLog").textContent += text + "\n"; };
    if (!seal) { say("labState", "type the seal number from the certificate", "bad"); return; }
    if (!file) { say("labState", "choose the certificate file", "bad"); return; }

    try {
      $("labLog").textContent = "";
      say("labState", "reading the certificate…");
      const digest = await Phone.fileHex(file);
      log("certificate sha256  " + digest);
      const base64 = await Phone.fileBase64(file);

      const now = utcNow();
      await call("POST", "/v1/lots/" + encodeURIComponent(lotId) + "/custody/handoffs", {
        handoffs: [
          { actor: "COURIER", at: now, seal_id: seal, ref: "WB-1" },
          { actor: "HUB", at: now, seal_id: seal, ref: "SCAN-1" },
          { actor: "LAB-DESK", at: now, seal_id: seal, ref: "RECEIPT-1" }
        ],
        lab_receipt: {
          seal_id: seal,
          seal_intact_photo_sha256: digest,
          received_at: now,
          coa: {
            seal_id: seal, lab_ref: "LAB-1", lab_accred: "ACCR-LAB-1", scope: "LOT",
            analytes: ["analyte_a", "analyte_b"], issued_at: now
          }
        }
      });
      log("stage 5  custody chain written");

      const extraction = await call("POST", "/v1/lots/" + encodeURIComponent(lotId) + "/coa", {
        coa_pdf_base64: base64,
        worm: { object_lock_id: "worm/" + lotId + "/coa", retained_until: "2033-12-11T00:00:00Z", mode: "COMPLIANCE" },
        parsers: parsers(seal, $("valueA").value.trim(), $("valueB").value.trim()),
        authenticity_grade: "A"
      });
      log("stage 6  two parsers agree · " + extraction.extraction_hash.slice(0, 16) + "…");

      const pack = await call("POST", "/v1/lots/" + encodeURIComponent(lotId) + "/packs/resolve", {
        packs: [{
          pack_id: "PK-TURMERIC-DEMO", version: 1, regime: "EU",
          valid_from: "2026-01-01T00:00:00Z", valid_to: "2027-12-31T00:00:00Z",
          analytes: {
            analyte_a: { limit: $("limitA").value.trim(), unit: "mg/kg", comparator: "<=", citation: "demo value, not a legal limit" },
            analyte_b: { limit: $("limitB").value.trim(), unit: "mg/kg", comparator: "<=", citation: "demo value, not a legal limit" }
          }
        }],
        assertion: {
          value_utc: $("clearance").value.trim(),
          source_doc_sha256: "c".repeat(64),
          signed_by: "BOOKING-ENGINE", tolerance_hours: 12
        }
      });
      log("stage 7  pack " + pack.pack_id + " v" + pack.version);

      const verdict = await call("POST", "/v1/lots/" + encodeURIComponent(lotId) + "/verdicts", { evaluated_at: utcNow() });
      log("stage 8  verdict " + verdict.outcome + " " + JSON.stringify(verdict.reason_codes));

      const release = await call("POST", "/v1/lots/" + encodeURIComponent(lotId) + "/release", {
        related_party_disclosure: "No related party holds an interest in this lot."
      });
      log("stage 9  token " + release.token);
      $("token").value = release.token;
      say("labState", "bundled. token " + release.token + " · verdict " + release.verdict, "ok");
    } catch (error) {
      const stage = error.payload && error.payload.stage ? " at stage " + error.payload.stage : "";
      log("refused" + stage + ": " + error.message + (error.payload ? " " + JSON.stringify(error.payload) : ""));
      say("labState", "refused" + stage + ": " + error.message, "bad");
    }
  }

  /* -------------------------------------------------------------- verify */
  async function verify() {
    const token = $("token").value.trim();
    try {
      say("verifyState", "checking…");
      const report = await call("GET", "/verify/" + encodeURIComponent(token));
      const rows = report.checks.map((check) =>
        '<li class="' + (check.ok ? "pass" : "fail") + '"><span>' + (check.ok ? "ok" : "FAIL") +
        '</span> ' + check.name + (check.note ? ' <em>' + check.note + '</em>' : "") + "</li>").join("");
      $("verifyOut").innerHTML =
        '<p class="claim">' + report.claim + "</p>" +
        '<p class="mono small">bundle ' + report.bundle_hash + "</p>" +
        "<ul class='checks'>" + rows + "</ul>";
      say("verifyState",
        report.ok ? "every check passed · verdict " + report.verdict
                  : report.failed.length + " check(s) failed: " + report.failed.join(", "),
        report.ok ? "ok" : "bad");
    } catch (error) {
      say("verifyState", "cannot check: " + error.message, "bad");
    }
  }

  /* ---------------------------------------------------------------- boot */
  function boot() {
    buildCaptureCards();
    watchGps();
    ping();
    $("capturedAt").value = utcNow();
    setInterval(() => { $("capturedAt").value = utcNow(); }, 1000);
    $("prodDate").value = new Date().toISOString().slice(0, 10);

    if (state.pair) {
      say("pairState", "paired as " + state.pair.keyId + " · device " + state.pair.deviceId, "ok");
      $("pairBtn").textContent = "Pair again (new key)";
    }
    if (state.lot) $("lotId").value = state.lot.id;
    $("labLot").value = $("lotId").value;

    $("pairBtn").addEventListener("click", pair);
    $("lotBtn").addEventListener("click", registerLot);
    $("planBtn").addEventListener("click", fixPlan);
    $("sealBtn").addEventListener("click", sealAndSend);
    $("labBtn").addEventListener("click", runGate);
    $("verifyBtn").addEventListener("click", verify);
    document.addEventListener("input", (event) => {
      if (event.target.matches("input[data-seal]")) checkSealReady();
    });

    if ("serviceWorker" in navigator) {
      navigator.serviceWorker.register("/app/sw.js", { scope: "/app/" }).catch(() => {});
    }
  }

  boot();
})();
