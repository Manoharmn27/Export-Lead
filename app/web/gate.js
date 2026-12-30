(function () {
  "use strict";

  const $ = (id) => document.getElementById(id);
  const base = location.origin;

  const STAGES_META = [
    { n: 1, title: "Lot identity", zone: "Zone L • Node 4", owner: "Pareekshith" },
    { n: 2, title: "Screen & plan", zone: "Zone L • Node 4", owner: "Pareekshith" },
    { n: 3, title: "Draw & seal", zone: "Zone L • Node 1", owner: "Sampler / Pareekshith" },
    { n: 4, title: "Mint H0", zone: "Zone R • Node 0", owner: "Manohar MN" },
    { n: 5, title: "Custody chain", zone: "Zone L • Node 4", owner: "Pareekshith" },
    { n: 6, title: "WORM & extract", zone: "Zone C • Node 5", owner: "Rakshith Sindhe E" },
    { n: 7, title: "Resolve pack", zone: "Zone C • Node 2", owner: "Trisha JM" },
    { n: 8, title: "Verdict table", zone: "Zone C • N5 & N2", owner: "Rakshith & Trisha JM" },
    { n: 9, title: "Release & bundle", zone: "Zone R/C • N0 & N6", owner: "Manohar MN & Sayed" }
  ];

  const appState = {
    activeStage: 1,
    stageStatus: {},
    lotDetail: null,
    architecture: null,
    killSwitch: { pulled: false },
    lastOutput: null,
    uploadedCoaBase64: null
  };

  const utcNow = () => new Date().toISOString().replace(/\.\d{3}Z$/, "Z");
  const addSec = (iso, s) => new Date(Date.parse(iso) + s * 1000).toISOString().replace(/\.\d{3}Z$/, "Z");

  function esc(v) {
    return String(v === undefined || v === null ? "" : v)
      .replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
  }

  async function api(method, path, body) {
    const res = await fetch(base + path, {
      method,
      headers: { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body)
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) {
      const err = new Error(data.detail || data.error || ("HTTP " + res.status));
      err.status = res.status;
      err.payload = data;
      throw err;
    }
    return data;
  }

  function setBanner(msg, tone) {
    const b = $("actionBanner");
    b.className = "banner" + (tone ? " " + tone : "");
    b.innerHTML = msg;
  }

  function showOutput(obj) {
    appState.lastOutput = obj;
    $("stageOutput").textContent = JSON.stringify(obj, null, 2);
  }

  window.switchView = function (name) {
    ["workbench", "zones", "verifier", "ledger"].forEach((k) => {
      $("view-" + k).classList.toggle("hidden", k !== name);
      $("tabBtn-" + k).classList.toggle("active", k === name);
    });
    if (name === "zones") { loadZones(); loadIncidents(); }
    if (name === "ledger") { loadLedger(); }
  };

  async function refreshHealth() {
    try {
      const h = await api("GET", "/health");
      $("pillHealth").textContent = "GATE: ONLINE (" + h.version + ")";
      $("pillHealth").className = "pill mono ok";

      const sep = h.key_separation && h.key_separation.separated;
      $("pillKeys").textContent = sep ? "3-KEY SEPARATION: OK" : "3-KEY COLLAPSE";
      $("pillKeys").className = "pill mono " + (sep ? "ok" : "warn");

      appState.killSwitch = h.kill_switch || { pulled: false };
      renderKillPill();
    } catch (e) {
      $("pillHealth").textContent = "GATE: OFFLINE";
      $("pillHealth").className = "pill mono bad";
    }
  }

  function renderKillPill() {
    const pulled = Boolean(appState.killSwitch && appState.killSwitch.pulled);
    $("pillKill").textContent = pulled ? "KILL SWITCH: PULLED" : "KILL SWITCH: ARMED";
    $("pillKill").className = "pill mono " + (pulled ? "bad" : "ok");
    $("btnKillToggle").textContent = pulled ? "Clear Kill Switch" : "Pull Kill Switch";
    $("btnKillToggle").className = pulled ? "btn success" : "btn danger";
  }

  async function loadLotsList(selectId) {
    const res = await api("GET", "/v1/lots");
    const sel = $("lotSelect");
    const lots = res.lots || [];
    sel.innerHTML = '<option value="">— new / type Lot ID —</option>' +
      lots.map((l) => `<option value="${esc(l.lot_id)}">${esc(l.lot_id)} (${esc(l.lifecycle)} • S${l.stage})</option>`).join("");
    if (selectId && lots.some((l) => l.lot_id === selectId)) {
      sel.value = selectId;
    }
  }

  window.onSelectLot = async function (lotId) {
    if (!lotId) return;
    $("activeLotId").value = lotId;
    await refreshLotDetail();
  };

  window.newLotId = function () {
    const id = "LOT-TURM-" + Math.floor(100 + Math.random() * 900);
    $("activeLotId").value = id;
    $("lotSelect").value = "";
    appState.lotDetail = null;
    appState.stageStatus = {};
    appState.activeStage = 1;
    $("pillLifecycle").textContent = "LIFECYCLE: NEW";
    $("pillLifecycle").className = "pill mono";
    $("pillVerdict").textContent = "VERDICT: —";
    $("pillVerdict").className = "pill mono";
    $("btnDownloadBundle").classList.add("hidden");
    $("btnJumpVerify").classList.add("hidden");
    $("postReleaseBox").classList.add("hidden");
    showOutput({ lot_id: id, status: "ready to register at Stage 01" });
    renderStepper();
    renderStageForm();
  };

  async function refreshLotDetail() {
    const lot = $("activeLotId").value.trim();
    if (!lot) return;
    try {
      const detail = await api("GET", "/v1/lots/" + encodeURIComponent(lot) + "/detail");
      appState.lotDetail = detail;
      appState.stageStatus = {};
      for (let i = 1; i <= 9; i++) {
        if (i <= detail.stage) appState.stageStatus[i] = "ok";
      }
      if (detail.lifecycle === "BLOCKED") appState.stageStatus[8] = "blocked";
      if (detail.lifecycle === "HOLD" || detail.lifecycle === "CONFLICT_ESCALATE") {
        appState.stageStatus[Math.min(9, detail.stage + 1)] = "refused";
      }
      $("pillLifecycle").textContent = "LIFECYCLE: " + detail.lifecycle;
      $("pillLifecycle").className = "pill mono " + (
        ["RELEASED", "SETTLED", "SETTLEMENT_READY", "ADJUDICATED"].includes(detail.lifecycle) ? "ok" :
        detail.lifecycle === "BLOCKED" ? "bad" :
        ["HOLD", "CONFLICT_ESCALATE", "REEVALUATION_REQUIRED"].includes(detail.lifecycle) ? "warn" : ""
      );
      const outcome = (detail.state.verdict || {}).outcome;
      $("pillVerdict").textContent = "VERDICT: " + (outcome || "—");
      $("pillVerdict").className = "pill mono " + (outcome === "PASS" ? "ok" : outcome === "HOLD" ? "warn" : outcome === "BLOCKED" ? "bad" : "");

      const hasBundle = Boolean(detail.bundle && detail.token);
      $("btnDownloadBundle").classList.toggle("hidden", !hasBundle);
      $("btnJumpVerify").classList.toggle("hidden", !hasBundle);
      $("postReleaseBox").classList.toggle("hidden", !hasBundle);

      renderStepper();
      renderZonesFromDetail(detail);
    } catch (_) {
      // Lot not created yet
    }
  }

  function renderStepper() {
    $("stepper").innerHTML = STAGES_META.map((s) => {
      const st = appState.stageStatus[s.n] || "pending";
      const cls = ["step-tile", st, appState.activeStage === s.n ? "active" : ""].join(" ");
      return `
        <button class="${cls}" onclick="selectStage(${s.n})">
          <div class="step-top mono">
            <span class="step-num">0${s.n}</span>
            <span class="step-badge">${st.toUpperCase()}</span>
          </div>
          <div class="step-title">${esc(s.title)}</div>
          <div class="step-owner mono">${esc(s.owner)}</div>
        </button>
      `;
    }).join("");
  }

  window.selectStage = function (n) {
    appState.activeStage = n;
    renderStepper();
    renderStageForm();
  };

  function getLot() { return $("activeLotId").value.trim() || "LOT-TURM-001"; }

  function renderStageForm() {
    const n = appState.activeStage;
    const meta = STAGES_META[n - 1];
    let bodyHtml = "";

    if (n === 1) {
      bodyHtml = `
        <div class="field-grid">
          <label class="field">Supplier Legal Name (Zone L) <input id="fSupplier" value="Kaveri Spices Pvt Ltd" /></label>
          <label class="field">Origin <input id="fOrigin" value="IN" /></label>
          <label class="field">Lot Qty (MT, from production record) <input id="fLotQty" value="18.000" /></label>
          <label class="field">Order Qty (MT) <input id="fOrderQty" value="18.000" /></label>
          <label class="field">Bags <input id="fBags" value="500" /></label>
          <label class="field">Production Date <input id="fProdDate" value="2026-12-20" /></label>
        </div>
        <div class="btn-row" style="margin-top:12px;">
          <button class="btn primary" onclick="runStage(1)">Execute Stage 01 (Register Lot)</button>
        </div>`;
    } else if (n === 2) {
      bodyHtml = `
        <div class="field-grid">
          <label class="field">Sampler ID <input id="fSampler" value="SMP-IN-014" /></label>
          <label class="field">Accreditation Ref <input id="fAccred" value="ACCR-2291" /></label>
          <label class="field">Device ID <input id="fDevice" value="DEV-KEY-8812" /></label>
          <label class="field">Increments <input id="fIncrements" value="15" /></label>
          <label class="field">Jar Mass (kg) <input id="fJarMass" value="1.000" /></label>
        </div>
        <div class="btn-row" style="margin-top:12px;">
          <button class="btn primary" onclick="runStage(2)">Execute Stage 02 (Screen &amp; Fix Plan)</button>
        </div>`;
    } else if (n === 3) {
      bodyHtml = `
        <div class="field-grid">
          <label class="field">Seal BUYER <input id="fSealBuyer" value="SL-9F3C-A71D" /></label>
          <label class="field">Seal LAB <input id="fSealLab" value="SL-9F3C-B208" /></label>
          <label class="field">Seal REFERENCE <input id="fSealRef" value="SL-9F3C-C55E" /></label>
          <label class="field">Latitude <input id="fLat" value="13.08241" /></label>
          <label class="field">Longitude <input id="fLon" value="80.27054" /></label>
        </div>
        <div class="btn-row" style="margin-top:12px;">
          <button class="btn primary" onclick="runStage(3)">Execute Stage 03 (Sign 3 Envelopes)</button>
        </div>`;
    } else if (n === 4) {
      bodyHtml = `
        <p style="font-size:13px;color:var(--muted);margin:0 0 12px;">Node 0 verifies all 3 device signatures and mints the length-prefixed root hash <code>H0</code> with a timestamp token. Any device-supplied <code>h0</code> is rejected (C-1).</p>
        <button class="btn primary" onclick="runStage(4)">Execute Stage 04 (Gate Mints H0)</button>`;
    } else if (n === 5) {
      bodyHtml = `
        <div class="field-grid">
          <label class="field">Courier Waybill Ref <input id="fWaybill" value="WB-77120" /></label>
          <label class="field">Lab Desk Seal ID <input id="fDeskSeal" value="SL-9F3C-C55E" /></label>
          <label class="field">COA Scope <select id="fScope"><option value="LOT">LOT</option><option value="SAMPLE">SAMPLE</option></select></label>
        </div>
        <div class="btn-row" style="margin-top:12px;">
          <button class="btn primary" onclick="runStage(5)">Execute Stage 05 (Hash-Chain Custody)</button>
        </div>`;
    } else if (n === 6) {
      bodyHtml = `
        <div class="field-grid">
          <label class="field">COA File (PDF/Image, optional) <input type="file" onchange="readCoaFile(this)" /></label>
          <label class="field">Authenticity Grade <select id="fGrade"><option value="A">A (Portal Match)</option><option value="B">B (Lab Sig)</option><option value="C">C (Lab Email)</option><option value="D">D (Unverified -> HOLD at LOT)</option></select></label>
          <label class="field">Chlorpyrifos (mg/kg, EU MRL 0.010) <input id="fValChlor" value="0.005" /></label>
          <label class="field">Chlorpyrifos State <select id="fStateChlor"><option value="below_loq">below_loq (LT)</option><option value="not_detected">not_detected (ND)</option><option value="present">present</option><option value="equal">equal</option></select></label>
          <label class="field">Ethylene Oxide (mg/kg, EU MRL 0.020) <input id="fValEto" value="0.000" /></label>
          <label class="field">Extractor B Unit Override <select id="fUnitB"><option value="mg/kg">mg/kg (Match)</option><option value="ug/kg">ug/kg (Conflict -> C-4)</option></select></label>
        </div>
        <div class="btn-row" style="margin-top:12px;">
          <button class="btn primary" onclick="runStage(6)">Execute Stage 06 (WORM Lock &amp; Dual Parse)</button>
        </div>`;
    } else if (n === 7) {
      bodyHtml = `
        <div class="field-grid">
          <label class="field">Clearance Date UTC <input id="fClearance" value="2027-02-14T00:00:00Z" /></label>
          <label class="field">Tolerance (Hours) <input id="fTol" value="48" /></label>
        </div>
        <div class="btn-row" style="margin-top:12px;">
          <button class="btn primary" onclick="runStage(7)">Execute Stage 07 (Resolve Signed Turmeric Pack)</button>
          <button class="btn warn" onclick="runDriftReeval()">Test Clearance Drift Re-evaluation (C-3)</button>
        </div>`;
    } else if (n === 8) {
      bodyHtml = `
        <p style="font-size:13px;color:var(--muted);margin:0 0 12px;">Exact-decimal four-state evaluation (<code>not_detected</code>, <code>below_loq</code>, <code>equal</code>, <code>present</code>). Uncertainty is recorded and never netted (C-8). Any exceeded limit yields terminal <code>BLOCKED</code>.</p>
        <button class="btn primary" onclick="runStage(8)">Execute Stage 08 (Evaluate Verdict)</button>`;
    } else if (n === 9) {
      const sepOk = Boolean(appState.architecture && appState.architecture.key_separation && appState.architecture.key_separation.separated);
      bodyHtml = `
        <div class="field-grid">
          <label class="field" style="grid-column:span 2;">Related-Party Disclosure <input id="fDisclosure" value="No related party holds an interest in this lot." /></label>
          <label class="field">Enforce 3-Key Separation (C-5) <select id="fEnforceSep"><option value="true" ${sepOk ? "selected" : ""}>Yes (Strict)</option><option value="false" ${sepOk ? "" : "selected"}>No (Demo Keyring)</option></select></label>
        </div>
        <div class="btn-row" style="margin-top:12px;">
          <button class="btn success" onclick="runStage(9)">Execute Stage 09 (Dual-Human Sign &amp; Mint Bundle)</button>
        </div>`;
    }

    $("stageFormCard").innerHTML = `
      <div class="toolbar" style="margin-bottom:10px;">
        <div>
          <div class="mono" style="font-size:11px;color:var(--sky);font-weight:700;">STAGE 0${n} • ${esc(meta.zone)}</div>
          <div style="font-size:17px;font-weight:700;color:#f8fafc;">${esc(meta.title)}</div>
          <div class="mono" style="font-size:11px;color:var(--violet);">Owner: ${esc(meta.owner)}</div>
        </div>
      </div>
      ${bodyHtml}
    `;
  }

  window.readCoaFile = function (input) {
    const file = input.files && input.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const b64 = String(reader.result).split(",")[1] || "";
      appState.uploadedCoaBase64 = b64;
      setBanner("Loaded certificate file <strong>" + esc(file.name) + "</strong> (" + file.size + " bytes) for WORM Object-Lock.", "ok");
    };
    reader.readAsDataURL(file);
  };

  async function buildStagePayload(n, opts = {}) {
    const lot = getLot();
    const now = utcNow();
    const detail = appState.lotDetail;
    const labSeal = opts.labSeal || ($("fSealRef") ? $("fSealRef").value.trim() : "SL-9F3C-C55E") || "SL-9F3C-C55E";

    if (n === 1) {
      const qty = ($("fLotQty") ? $("fLotQty").value.trim() : "18.000") || "18.000";
      return {
        lot_id: lot,
        supplier_id: "SUP-IN-014",
        supplier_name: ($("fSupplier") ? $("fSupplier").value.trim() : "Kaveri Spices Pvt Ltd"),
        origin: ($("fOrigin") ? $("fOrigin").value.trim() : "IN"),
        production_date: ($("fProdDate") ? $("fProdDate").value.trim() : "2026-12-20"),
        lot_qty_mt: qty,
        order_qty_mt: ($("fOrderQty") ? $("fOrderQty").value.trim() : qty),
        production_record: { document: "prod-" + lot, quantity_mt: qty, bags: parseInt(($("fBags") ? $("fBags").value : "500"), 10) },
        buyer_ref: "BUY-EU-09"
      };
    }
    if (n === 2) {
      const sampler = ($("fSampler") ? $("fSampler").value.trim() : "SMP-IN-014");
      const count = parseInt(($("fIncrements") ? $("fIncrements").value : "15"), 10) || 15;
      return {
        sampler_id: sampler,
        accred_ref: ($("fAccred") ? $("fAccred").value.trim() : "ACCR-2291"),
        device_id: ($("fDevice") ? $("fDevice").value.trim() : "DEV-KEY-8812"),
        device_enrolled: true,
        screen_assertion: { not_after: addSec(now, 30 * 86400), signed_by: "NODE-4" },
        plan: {
          plan_id: "plan-" + lot,
          lot_id: lot,
          author: sampler,
          basis: "three jars from one lot, spear draw",
          mode: "composite",
          jars: 3,
          jar_mass_kg: ($("fJarMass") ? $("fJarMass").value.trim() : "1.000"),
          increments: Array.from({ length: count }, (_, i) => ({ n: i + 1, bag: "BAG-" + (i + 1), position: ["front", "middle", "rear"][i % 3] }))
        }
      };
    }
    if (n === 3) {
      const sB = ($("fSealBuyer") ? $("fSealBuyer").value.trim() : "SL-9F3C-A71D");
      const sL = ($("fSealLab") ? $("fSealLab").value.trim() : "SL-9F3C-B208");
      const sR = ($("fSealRef") ? $("fSealRef").value.trim() : "SL-9F3C-C55E");
      const env = [
        { sub_sample: "BUYER", seal_id: sB, captured_at: now },
        { sub_sample: "LAB", seal_id: sL, captured_at: now },
        { sub_sample: "REFERENCE", seal_id: sR, captured_at: now }
      ];
      if (opts.deviceMintsH0) env.forEach((e) => { e.h0 = "f".repeat(64); });
      return {
        received_at: now,
        gps: { lat: ($("fLat") ? $("fLat").value.trim() : "13.08241"), lon: ($("fLon") ? $("fLon").value.trim() : "80.27054"), accuracy_m: "4" },
        envelopes: env
      };
    }
    if (n === 4) return {};
    if (n === 5) {
      const deskSeal = opts.deskSeal || ($("fDeskSeal") ? $("fDeskSeal").value.trim() : labSeal);
      const sealOnChain = (detail && detail.state.envelopes && detail.state.envelopes[2]) ? detail.state.envelopes[2].seal_id : labSeal;
      return {
        handoffs: [
          { actor: "COURIER-11", at: addSec(now, 10), seal_id: sealOnChain, ref: ($("fWaybill") ? $("fWaybill").value.trim() : "WB-77120") },
          { actor: "LAB-DESK", at: addSec(now, 30), seal_id: sealOnChain, ref: "RECEIPT-3381" }
        ],
        lab_receipt: {
          seal_id: deskSeal,
          seal_intact_photo_sha256: sha256.text("intact-seal|" + lot + "|" + deskSeal),
          received_at: addSec(now, 30),
          coa: {
            seal_id: deskSeal,
            lab_ref: "NABL-LAB-0031",
            lab_accred: "ISO17025-IN-0031",
            scope: ($("fScope") ? $("fScope").value : "LOT"),
            analytes: ["chlorpyrifos", "ethylene_oxide"],
            issued_at: addSec(now, 60)
          }
        }
      };
    }
    if (n === 6) {
      const sealOnDesk = (detail && detail.state.lab && detail.state.lab.receipt) ? detail.state.lab.receipt.seal_id : labSeal;
      const valChlor = opts.chlorValue || ($("fValChlor") ? $("fValChlor").value.trim() : "0.005");
      const stChlor = opts.chlorState || ($("fStateChlor") ? $("fStateChlor").value : "below_loq");
      const valEto = ($("fValEto") ? $("fValEto").value.trim() : "0.000");
      const unitB = opts.unitConflict ? "ug/kg" : ($("fUnitB") ? $("fUnitB").value : "mg/kg");
      const aLeft = {
        seal_id: sealOnDesk,
        chlorpyrifos: { value: valChlor, unit: "mg/kg", state: stChlor, uncertainty: "0.002" },
        ethylene_oxide: { value: valEto, unit: "mg/kg", state: Number(valEto) === 0 ? "not_detected" : "present", uncertainty: "0.000" }
      };
      const aRight = {
        seal_id: sealOnDesk,
        chlorpyrifos: { value: valChlor, unit: unitB, state: stChlor, uncertainty: "0.002" },
        ethylene_oxide: aLeft.ethylene_oxide
      };
      const out = {
        worm: { object_lock_id: "worm/" + lot + "/coa.pdf", retained_until: addSec(now, 7 * 365 * 86400), mode: "COMPLIANCE" },
        parsers: [
          { name: "docling", version: "2.1.0", analytes: aLeft },
          { name: "pdfplumber", version: "0.11.4", analytes: aRight }
        ],
        authenticity_grade: opts.grade || ($("fGrade") ? $("fGrade").value : "A")
      };
      if (appState.uploadedCoaBase64) out.coa_pdf_base64 = appState.uploadedCoaBase64;
      else out.coa_pdf_text = "%PDF-1.4 Invictus CoA " + lot + " seal " + sealOnDesk + " chlorpyrifos=" + valChlor;
      return out;
    }
    if (n === 7) {
      const clearance = ($("fClearance") ? $("fClearance").value.trim() : "2027-02-14T00:00:00Z");
      const arch = appState.architecture || await api("GET", "/v1/architecture");
      appState.architecture = arch;
      return {
        packs: [arch.pilot_pack],
        assertion: {
          value_utc: clearance,
          source_doc_sha256: sha256.text("bl-booking|" + lot + "|" + clearance),
          signed_by: "Node 2 (Trisha JM)",
          tolerance_hours: parseInt(($("fTol") ? $("fTol").value : "48"), 10) || 48
        }
      };
    }
    if (n === 8) return { evaluated_at: now };
    if (n === 9) {
      return {
        related_party_disclosure: ($("fDisclosure") ? $("fDisclosure").value.trim() : "No related party interest."),
        single_signer: Boolean(opts.singleSigner),
        enforce_key_separation: opts.enforceKeySeparation !== undefined
          ? Boolean(opts.enforceKeySeparation)
          : ($("fEnforceSep") ? $("fEnforceSep").value === "true" : false)
      };
    }
  }

  function endpointFor(n, lot) {
    const e = encodeURIComponent(lot);
    return [
      null,
      ["POST", "/v1/lots"],
      ["POST", `/v1/lots/${e}/plans`],
      ["POST", `/v1/lots/${e}/capture/envelopes`],
      ["POST", `/v1/lots/${e}/intake/mint-h0`],
      ["POST", `/v1/lots/${e}/custody/handoffs`],
      ["POST", `/v1/lots/${e}/coa`],
      ["POST", `/v1/lots/${e}/packs/resolve`],
      ["POST", `/v1/lots/${e}/verdicts`],
      ["POST", `/v1/lots/${e}/release`]
    ][n];
  }

  window.runStage = async function (n, opts = {}) {
    const lot = getLot();
    const [method, path] = endpointFor(n, lot);
    try {
      const payload = await buildStagePayload(n, opts);
      const res = await api(method, path, payload);
      appState.stageStatus[n] = (res.outcome === "BLOCKED") ? "blocked" : (res.outcome === "HOLD" ? "refused" : "ok");
      showOutput(res);
      await loadLotsList(lot);
      await refreshLotDetail();
      if (res.outcome === "BLOCKED") {
        setBanner("Stage 08 returned <strong>BLOCKED</strong> (terminal). Release is permanently closed for this sample.", "bad");
      } else if (n === 9 && res.token) {
        setBanner("Stage 09 <strong>RELEASED</strong> offline bundle! Token: <code class='mono'>" + esc(res.token) + "</code>", "ok");
      } else {
        setBanner("Stage 0" + n + " completed cleanly.", "ok");
      }
      return res;
    } catch (err) {
      appState.stageStatus[n] = "refused";
      showOutput(err.payload || { error: err.message });
      await refreshLotDetail();
      setBanner("Stage 0" + n + " <strong>FAIL-CLOSED</strong>: " + esc((err.payload && err.payload.code) || err.message), "warn");
      throw err;
    }
  };

  window.runCleanNineStages = async function () {
    newLotId();
    for (let i = 1; i <= 9; i++) {
      appState.activeStage = i;
      renderStepper();
      renderStageForm();
      await runStage(i);
    }
  };

  window.runTrap = async function (kind) {
    newLotId();
    const stopAt = kind === "device_mint_h0" ? 4 :
                   kind === "seal_mismatch" ? 5 :
                   (kind === "extractor_conflict" || kind === "grade_d") ? 6 : 9;
    try {
      for (let i = 1; i <= stopAt; i++) {
        appState.activeStage = i;
        renderStepper();
        renderStageForm();
        const opts = {};
        if (kind === "device_mint_h0" && i === 3) opts.deviceMintsH0 = true;
        if (kind === "seal_mismatch" && i === 5) opts.deskSeal = "SL-TAMPERED-999";
        if (kind === "extractor_conflict" && i === 6) opts.unitConflict = true;
        if (kind === "grade_d" && i === 6) opts.grade = "D";
        if (kind === "limit_exceeded" && i === 6) { opts.chlorValue = "0.045"; opts.chlorState = "present"; }
        if (kind === "single_signer" && i === 9) opts.singleSigner = true;
        if (kind === "key_collapse" && i === 9) opts.enforceKeySeparation = true;
        await runStage(i, opts);
      }
    } catch (_) {
      // Expected fail-closed refusal
    }
  };

  window.runDriftReeval = async function () {
    const lot = getLot();
    try {
      const arch = appState.architecture || await api("GET", "/v1/architecture");
      const newDate = "2028-05-01T00:00:00Z"; // outside 2026-2027 pack window
      const res = await api("POST", `/v1/lots/${encodeURIComponent(lot)}/reevaluate`, {
        packs: [arch.pilot_pack],
        assertion: { value_utc: newDate, source_doc_sha256: sha256.text("drift|" + lot), signed_by: "Node 2", tolerance_hours: 48 }
      });
      showOutput(res);
    } catch (err) {
      showOutput(err.payload || { error: err.message });
      setBanner("C-3 Clearance Drift triggered fail-closed: " + esc((err.payload && err.payload.code) || err.message), "warn");
    }
  };

  window.transitionLifecycle = async function (target) {
    const lot = getLot();
    try {
      const res = await api("POST", `/v1/lots/${encodeURIComponent(lot)}/lifecycle`, { target });
      showOutput(res);
      await loadLotsList(lot);
      await refreshLotDetail();
      setBanner("Lifecycle transitioned to <strong>" + esc(res.lifecycle) + "</strong>.", "ok");
    } catch (err) {
      showOutput(err.payload || { error: err.message });
      setBanner("Transition refused: " + esc((err.payload && err.payload.error) || err.message), "bad");
    }
  };

  window.downloadActiveBundle = function () {
    if (!appState.lotDetail || !appState.lotDetail.bundle) return;
    const blob = new Blob([JSON.stringify(appState.lotDetail.bundle, null, 2)], { type: "application/json" });
    const a = document.createElement("a");
    a.href = URL.createObjectURL(blob);
    a.download = `invictus-bundle-${appState.lotDetail.lot_id}-${appState.lotDetail.token}.json`;
    a.click();
  };

  window.verifyActiveToken = function () {
    if (!appState.lotDetail || !appState.lotDetail.token) return;
    $("verifyTokenInput").value = appState.lotDetail.token;
    switchView("verifier");
    verifyByToken();
  };

  // Zones & Firewall
  function renderZonesFromDetail(detail) {
    if (!detail || !detail.zones) return;
    $("zoneRBox").textContent = JSON.stringify(detail.zones.R, null, 2);
    $("zoneLBox").textContent = JSON.stringify(detail.zones.L, null, 2);
    $("zoneCBox").textContent = JSON.stringify(detail.zones.C, null, 2);
  }

  async function loadZones() {
    if (appState.lotDetail) renderZonesFromDetail(appState.lotDetail);
  }

  window.loadZoneLTest = function () {
    $("fwZone").value = "L";
    $("fwPayload").value = JSON.stringify({ supplier_name: "Kaveri Spices", price: "USD 2450", margin_pct: "12%", canary_marker: "CANARY-PRICE-77" }, null, 2);
  };

  window.loadZoneCTest = function () {
    $("fwZone").value = "C";
    $("fwPayload").value = JSON.stringify({ supplier_name: "Kaveri Spices Pvt Ltd", gstin: "29ABCDE1234F1Z5", contact: "ops@kaverispices.in", lot_qty_mt: "18.000", canary_marker: "CANARY-SUP-991" }, null, 2);
  };

  window.scanFirewall = async function () {
    try {
      const payload = JSON.parse($("fwPayload").value);
      const canaries = $("fwCanaries").value.split(",").map((s) => s.trim()).filter(Boolean);
      const res = await api("POST", "/v1/firewall/scan", { zone: $("fwZone").value, payload, canaries });
      $("fwResult").textContent = JSON.stringify(res, null, 2);
      await loadIncidents();
    } catch (err) {
      $("fwResult").textContent = "Error: " + err.message;
    }
  };

  async function loadIncidents() {
    const res = await api("GET", "/v1/firewall/incidents");
    $("incidentsBody").innerHTML = (res.incidents || []).map((inc) => `
      <tr>
        <td class="mono" style="color:var(--sky);">${esc(inc.incident_id)}</td>
        <td class="mono">Zone ${esc(inc.zone)}</td>
        <td class="mono" style="color:${inc.status === "QUARANTINED" ? "var(--rose)" : "var(--emerald)"};">${esc(inc.status)}</td>
        <td class="mono">${esc(inc.expires_utc)}</td>
        <td class="mono">${esc((inc.violations || []).map((v) => v.type).join(", "))}</td>
        <td>${inc.status === "QUARANTINED"
          ? `<button class="btn" onclick="appealIncident('${esc(inc.incident_id)}')">Appeal &amp; Clear</button>`
          : `<span class="mono" style="color:var(--muted);">${esc(inc.resolution_note || "Cleared")}</span>`}</td>
      </tr>
    `).join("") || '<tr><td colspan="6" style="color:var(--muted);">No quarantine incidents recorded.</td></tr>';
  }
  window.loadIncidents = loadIncidents;

  window.appealIncident = async function (id) {
    await api("POST", `/v1/firewall/incidents/${encodeURIComponent(id)}/appeal`, {
      note: "Root cause verified by Node 0 + Node 2; payload purged."
    });
    await loadIncidents();
  };

  // Verifier
  function renderVerifyReport(report) {
    const sum = $("verifySummary");
    sum.className = "banner " + (report.ok ? "ok" : "bad");
    sum.innerHTML = `<strong>${report.ok ? "PASS" : "FAIL"}</strong> • Verdict: <code class="mono">${esc(report.verdict)}</code> • Bundle Hash: <code class="mono">${esc((report.bundle_hash || "").slice(0, 24))}…</code><br><span style="color:var(--muted);">${esc(report.claim || "")}</span>`;
    $("verifyChecksBody").innerHTML = (report.checks || []).map((c) => `
      <tr>
        <td class="mono" style="color:${c.ok ? "var(--emerald)" : "var(--rose)"};font-weight:700;">${c.ok ? "OK" : "FAIL"}</td>
        <td class="mono">${esc(c.name)}</td>
        <td class="mono" style="color:var(--muted);">${esc(c.note)}</td>
      </tr>
    `).join("");
  }

  window.verifyByToken = async function () {
    const tok = $("verifyTokenInput").value.trim();
    if (!tok) return;
    try {
      const report = await api("GET", "/verify/" + encodeURIComponent(tok));
      renderVerifyReport(report);
    } catch (err) {
      $("verifySummary").className = "banner bad";
      $("verifySummary").textContent = "Verification failed: " + (err.payload && err.payload.error || err.message);
      $("verifyChecksBody").innerHTML = "";
    }
  };

  window.verifyUploadedFile = function (input) {
    const f = input.files && input.files[0];
    if (!f) return;
    const reader = new FileReader();
    reader.onload = async () => {
      try {
        const bundle = JSON.parse(String(reader.result));
        const report = await api("POST", "/v1/verify/bundle", { bundle });
        renderVerifyReport(report);
      } catch (err) {
        $("verifySummary").className = "banner bad";
        $("verifySummary").textContent = "Invalid bundle file: " + err.message;
      }
    };
    reader.readAsText(f);
  };

  // Ledger & Squad
  async function loadLedger() {
    const arch = appState.architecture || await api("GET", "/v1/architecture");
    appState.architecture = arch;
    $("squadBody").innerHTML = (arch.squad || []).map((m) => `
      <tr>
        <td class="mono" style="color:var(--sky);font-weight:700;">${esc(m.id)}</td>
        <td class="mono">Zone ${esc(m.zone)}</td>
        <td style="font-weight:700;color:#f8fafc;">${esc(m.owner)}</td>
        <td style="color:var(--muted);">${esc(m.role)}</td>
      </tr>
    `).join("");

    const data = await api("GET", "/v1/ledger");
    $("wormBody").innerHTML = (data.worm_objects || []).map((w) => `
      <tr>
        <td class="mono" style="color:var(--amber);">${esc(w.object_lock_id)}</td>
        <td class="mono">${esc(w.lot_id)}</td>
        <td class="mono">${esc(w.sha256.slice(0, 16))}…</td>
        <td class="mono">${esc(w.mode)}</td>
        <td class="mono">${esc(w.byte_len)}</td>
      </tr>
    `).join("") || '<tr><td colspan="5" style="color:var(--muted);">No WORM objects locked yet.</td></tr>';

    $("ledgerBody").innerHTML = (data.events || []).map((e) => `
      <tr>
        <td class="mono">${esc(e.id)}</td>
        <td class="mono">${esc(e.ts_utc)}</td>
        <td class="mono" style="color:var(--sky);">${esc(e.lot_id)}</td>
        <td class="mono">${esc(e.event_type)}</td>
        <td style="color:var(--violet);">${esc(e.actor)}</td>
      </tr>
    `).join("") || '<tr><td colspan="5" style="color:var(--muted);">No ledger events yet.</td></tr>';
  }
  window.loadLedger = loadLedger;

  // Kill Switch Modal
  window.openKillModal = function () {
    const pulled = Boolean(appState.killSwitch && appState.killSwitch.pulled);
    $("killPullForm").classList.toggle("hidden", pulled);
    $("killClearForm").classList.toggle("hidden", !pulled);
    $("killModal").classList.remove("hidden");
  };
  window.closeKillModal = function () { $("killModal").classList.add("hidden"); };

  window.pullKillSwitch = async function () {
    const res = await api("POST", "/v1/kill-switch/pull", {
      actor: $("ksActor").value.trim() || "Manohar MN",
      reason: $("ksReason").value.trim() || "Emergency halt"
    });
    appState.killSwitch = res;
    renderKillPill();
    closeKillModal();
    setBanner("GLOBAL KILL SWITCH PULLED — Stage 09 releases and settlement blocked.", "bad");
  };

  window.clearKillSwitch = async function () {
    try {
      const res = await api("POST", "/v1/kill-switch/clear", {
        holder_1: $("ksHolder1").value.trim(),
        holder_2: $("ksHolder2").value.trim(),
        root_cause: $("ksRootCause").value.trim()
      });
      appState.killSwitch = res;
      renderKillPill();
      closeKillModal();
      setBanner("Kill switch cleared by two separate holders.", "ok");
    } catch (err) {
      alert((err.payload && err.payload.note) || err.message);
    }
  };

  async function init() {
    renderStepper();
    renderStageForm();
    await refreshHealth();
    appState.architecture = await api("GET", "/v1/architecture");
    await loadLotsList();
  }
  init();
})();
