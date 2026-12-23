"use strict";

/* ExportLead front end. No framework, no build step. Data comes from /api/data. */

const ICON_PATHS = {
  users: '<path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/>',
  target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
  mail: '<rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/>',
  chat: '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>',
  chart: '<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 5-6"/>',
  clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
  arrow: '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
  search: '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
  zap: '<path d="M13 2 4 14h7l-1 8 9-12h-7l1-8z"/>',
  refresh: '<path d="M21 12a9 9 0 0 1-15.5 6.2L3 16"/><path d="M3 21v-5h5"/><path d="M3 12a9 9 0 0 1 15.5-6.2L21 8"/><path d="M21 3v5h-5"/>',
  copy: '<rect x="9" y="9" width="13" height="13" rx="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>',
  external: '<path d="M15 3h6v6"/><path d="M10 14 21 3"/><path d="M18 13v6a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2V8a2 2 0 0 1 2-2h6"/>',
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18"/><path d="M12 3a15 15 0 0 1 0 18 15 15 0 0 1 0-18z"/>',
  check: '<path d="m20 6-11 11-5-5"/>',
  close: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
  phone: '<path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.8 19.8 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.12 4.18 2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72c.13.96.36 1.9.7 2.81a2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45c.9.34 1.85.57 2.81.7A2 2 0 0 1 22 16.92z"/>',
};

const STATUS_META = {
  "New": { cls: "new" },
  "Contacted": { cls: "contacted" },
  "Replied": { cls: "replied" },
  "Sample sent": { cls: "sample" },
  "Quotation sent": { cls: "quotation" },
  "Won": { cls: "won" },
  "Lost": { cls: "lost" },
};

const VIEW_META = {
  overview: { eyebrow: "Workspace", title: "Leads overview" },
  generate: { eyebrow: "Lead engine", title: "Generate leads" },
  scores: { eyebrow: "Product selection", title: "Product score" },
  tdb: { eyebrow: "Your data", title: "TDB data" },
  leads: { eyebrow: "Buyer database", title: "Buyer leads" },
  markets: { eyebrow: "Trade signals", title: "Market gaps" },
  playbook: { eyebrow: "Sales routine", title: "Outreach playbook" },
};

const DATA_SOURCES = [
  { label: "UN Comtrade public API - country import values and net weight", url: "https://comtradeapi.un.org/public/v1/preview/C/A/HS" },
  { label: "ImportDoor - U.S. importer summaries by HS code", url: "https://importdoor.com/products/090422" },
  { label: "Spices Board of India - Buyer Seller Meet lists", url: "https://indianspices.com/trade/bsm" },
  { label: "ImportYeti - free U.S. customs search", url: "https://www.importyeti.com" },
  { label: "EU Access2Markets - EU tariffs, rules and procedures", url: "https://trade.ec.europa.eu/access-to-markets/en/home" },
  { label: "Anuga - food and beverage trade fair, Cologne", url: "https://www.anuga.com/" },
  { label: "SIAL Paris - food trade fair", url: "https://www.sialparis.com/" },
  { label: "Biofach - organic food trade fair", url: "https://www.biofach.de/" },
  { label: "ITC Trade Map - import statistics by country", url: "https://www.trademap.org/" },
];

const EUROPE_COUNTRIES = new Set([
  "Austria", "Belgium", "Bulgaria", "Croatia", "Cyprus", "Czechia", "Denmark", "Estonia",
  "Finland", "France", "Germany", "Greece", "Hungary", "Ireland", "Italy", "Latvia",
  "Lithuania", "Luxembourg", "Malta", "Netherlands", "Poland", "Portugal", "Romania",
  "Slovakia", "Slovenia", "Spain", "Sweden", "United Kingdom", "Switzerland", "Norway",
  "Iceland", "Liechtenstein", "Türkiye", "Turkey",
]);

const state = {
  catalog: null,
  pipeline: {},
  leadMap: new Map(),
  activeView: "overview",
  leadFilters: { q: "", segment: "", priority: "", status: "" },
  leadLimit: 25,
  marketFilters: { q: "", category: "", region: "" },
  marketLimit: 25,
  scoreFilters: { q: "", category: "", sort: "score", notesOnly: false },
  scoreLimit: 25,
  activeScoreHs: null,
  tdb: {
    loaded: false,
    datasets: [],
    activeId: "",
    analysis: null,
    upload: null,
    filters: { hs: "", country: "", q: "" },
    ai: null,
    aiAnswer: "",
    aiBusy: false,
    busy: false,
    error: "",
    searchTimer: null,
  },
  activeLeadId: null,
  composer: { template: "", subject: "", body: "" },
  generate: { jobId: null, job: null, pollTimer: null, running: false, lastQuery: "" },
  toastTimer: null,
};

const SPICE_SEGMENTS = ["Dried chilli", "Black pepper", "Turmeric", "Other spices", "Spices - general"];

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => Array.from(root.querySelectorAll(selector));

function icon(name) {
  return `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON_PATHS[name] || ""}</svg>`;
}

function esc(value) {
  return String(value ?? "").replace(/[&<>"']/g, (ch) => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  }[ch]));
}

function safeUrl(value) {
  try {
    const url = new URL(String(value || ""));
    if (url.protocol === "http:" || url.protocol === "https:") return url.href;
  } catch (_) {
    // Not a valid URL.
  }
  return "";
}

function statusMeta(status) {
  return STATUS_META[status] || STATUS_META.New;
}

function statusClass(status) {
  return `status-${statusMeta(status).cls}`;
}

function entryFor(id) {
  const raw = state.pipeline[id] || {};
  return {
    status: raw.status || "New",
    notes: raw.notes || "",
    follow_up: raw.follow_up || "",
    updated_at: raw.updated_at || "",
  };
}

function todayIso() {
  const d = new Date();
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}

function isFollowUpDue(entry) {
  return Boolean(entry.follow_up) && entry.status !== "Won" && entry.status !== "Lost" && entry.follow_up <= todayIso();
}

function fmtInt(value) {
  return Number(value || 0).toLocaleString("en-US");
}

function fmtM(value) {
  // All market values from the API are in U.S. dollars.
  const millions = Number(value || 0) / 1e6;
  if (Math.abs(millions) >= 1000) return `$${(millions / 1000).toFixed(2)}B`;
  return `$${millions.toFixed(1)}M`;
}

function fmtUsdKg(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
  return `$${Number(value).toFixed(2)}`;
}

function fmtPct(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
  return `${Number(value).toFixed(1)}%`;
}

function fmtGrowth(value) {
  if (value === null || value === undefined || Number.isNaN(Number(value))) return "—";
  const n = Number(value);
  return `${n >= 0 ? "+" : ""}${n.toFixed(1)}%`;
}

function fmtRange(range, suffix) {
  if (!Array.isArray(range) || range.length < 2) return "—";
  return `${range[0]}-${range[1]}${suffix}`;
}

function scoreClass(score) {
  if (score === null || score === undefined) return "score-none";
  if (score >= 4) return "score-strong";
  if (score >= 3) return "score-good";
  if (score >= 2) return "score-first";
  return "score-weak";
}

function fmtShortDate(iso) {
  const parts = String(iso || "").split("-").map(Number);
  if (parts.length !== 3 || parts.some(Number.isNaN)) return String(iso || "");
  const d = new Date(parts[0], parts[1] - 1, parts[2]);
  return d.toLocaleDateString("en-GB", { day: "numeric", month: "short" });
}


function fmtUpdated(iso) {
  if (!iso) return "";
  const d = new Date(iso);
  if (Number.isNaN(d.getTime())) return String(iso);
  return d.toLocaleString("en-GB", { day: "numeric", month: "short", hour: "2-digit", minute: "2-digit" });
}

function qualityLabel(quality) {
  if (quality === "official") return "Official source";
  if (quality === "verify") return "Verify before use";
  return "Find contact";
}

function showToast(message, type = "success") {
  const toast = $("#toast");
  if (!toast) return;
  toast.textContent = message;
  toast.className = `toast show ${type === "error" ? "error" : "success"}`;
  window.clearTimeout(state.toastTimer);
  state.toastTimer = window.setTimeout(() => {
    toast.className = "toast";
  }, 2400);
}

/* ------------------------------------------------------------------ */
/* Boot                                                                 */
/* ------------------------------------------------------------------ */

async function init() {
  bindStaticEvents();
  bindGenerateEvents();
  bindTdbEvents();
  try {
    await loadData();
    await loadTdbIndex();
    switchView("overview");
  } catch (error) {
    showFatal(error);
  }
}

async function loadData() {
  const res = await fetch("/api/data", { cache: "no-store" });
  if (!res.ok) throw new Error(`The server returned ${res.status}.`);
  const data = await res.json();
  state.catalog = data.catalog;
  state.pipeline = data.pipeline || {};
  state.leadMap = new Map(state.catalog.leads.map((lead) => [lead.id, lead]));
  $("#nav-leads-count").textContent = state.catalog.meta.lead_count;
  $("#nav-markets-count").textContent = state.catalog.meta.market_gap_count;
  const scoreCount = $("#nav-scores-count");
  if (scoreCount) scoreCount.textContent = (state.catalog.product_scores && state.catalog.product_scores.summary.count) || 0;
  populateFilters();
}

function showFatal(error) {
  const main = $(".content");
  if (!main) return;
  main.innerHTML = `<div class="panel" style="max-width:660px;margin:46px auto;">
    <h2 style="font-family:var(--font-display);margin:0 0 8px;">Could not load the lead data</h2>
    <p style="margin:0 0 8px;color:var(--muted);font-size:13px;">${esc(error && error.message ? error.message : "Unknown error")}</p>
    <p style="margin:0;color:var(--muted);font-size:13px;">Check that the CSV files are in the <code>reports</code> folder. If they are missing, run <code>python -m agent.run buyers</code>, then start the app again.</p>
  </div>`;
}

function bindStaticEvents() {
  $$(".nav-item").forEach((btn) => btn.addEventListener("click", () => switchView(btn.dataset.view)));
  $("#menu-btn").addEventListener("click", () => toggleSidebar());
  $("#sidebar-backdrop").addEventListener("click", () => toggleSidebar(false));

  const leadSearch = $("#lead-search");
  leadSearch.addEventListener("input", (e) => {
    state.leadFilters.q = e.target.value;
    state.leadLimit = 25;
    renderLeads();
  });
  $("#filter-segment").addEventListener("change", (e) => {
    state.leadFilters.segment = e.target.value;
    state.leadLimit = 25;
    renderLeads();
  });
  $("#filter-priority").addEventListener("change", (e) => {
    state.leadFilters.priority = e.target.value;
    state.leadLimit = 25;
    renderLeads();
  });
  $("#filter-status").addEventListener("change", (e) => {
    state.leadFilters.status = e.target.value;
    state.leadLimit = 25;
    renderLeads();
  });
  $("#clear-lead-filters").addEventListener("click", resetLeadFilters);
  $("#lead-load-more").addEventListener("click", () => {
    state.leadLimit += 25;
    renderLeads();
  });

  $("#market-search").addEventListener("input", (e) => {
    state.marketFilters.q = e.target.value;
    state.marketLimit = 25;
    renderMarkets();
  });
  $("#filter-category").addEventListener("change", (e) => {
    state.marketFilters.category = e.target.value;
    state.marketLimit = 25;
    renderMarkets();
  });
  $("#filter-region").addEventListener("change", (e) => {
    state.marketFilters.region = e.target.value;
    state.marketLimit = 25;
    renderMarkets();
  });
  $("#clear-market-filters").addEventListener("click", () => {
    state.marketFilters = { q: "", category: "", region: "" };
    state.marketLimit = 25;
    renderMarkets();
  });
  $("#market-load-more").addEventListener("click", () => {
    state.marketLimit += 25;
    renderMarkets();
  });

  const scoreSearch = $("#score-search");
  if (scoreSearch) {
    scoreSearch.addEventListener("input", (e) => {
      state.scoreFilters.q = e.target.value;
      state.scoreLimit = 25;
      renderScores();
    });
    $("#filter-score-category").addEventListener("change", (e) => {
      state.scoreFilters.category = e.target.value;
      state.scoreLimit = 25;
      renderScores();
    });
    $("#filter-score-sort").addEventListener("change", (e) => {
      state.scoreFilters.sort = e.target.value;
      state.scoreLimit = 25;
      renderScores();
    });
    $("#score-notes-only").addEventListener("change", (e) => {
      state.scoreFilters.notesOnly = e.target.checked;
      state.scoreLimit = 25;
      renderScores();
    });
    $("#clear-score-filters").addEventListener("click", () => {
      state.scoreFilters = { q: "", category: "", sort: "score", notesOnly: false };
      state.scoreLimit = 25;
      syncScoreFilterInputs();
      renderScores();
    });
    $("#score-load-more").addEventListener("click", () => {
      state.scoreLimit += 25;
      renderScores();
    });
  }

  const scoreModal = $("#score-modal");
  if (scoreModal) {
    scoreModal.addEventListener("close", () => { state.activeScoreHs = null; });
    scoreModal.addEventListener("cancel", () => { state.activeScoreHs = null; });
    scoreModal.addEventListener("click", (e) => {
      if (e.target === scoreModal) closeScore();
    });
  }

  const modal = $("#lead-modal");
  const clearModalState = () => {
    document.body.classList.remove("modal-open");
    state.activeLeadId = null;
  };
  modal.addEventListener("close", clearModalState);
  modal.addEventListener("cancel", clearModalState);
  modal.addEventListener("click", (e) => {
    if (e.target === modal) closeModal();
  });
  modal.addEventListener("change", (e) => {
    if (e.target.id === "composer-template") {
      onTemplateChange(e.target.value);
    } else if (e.target.id === "composer-subject-idea") {
      onSubjectIdeaChange(e.target.value);
    }
  });
  modal.addEventListener("input", (e) => {
    if (e.target.id === "composer-subject") {
      state.composer.subject = e.target.value;
      updateMailto();
    } else if (e.target.id === "composer-body") {
      state.composer.body = e.target.value;
    }
  });

  document.addEventListener("click", (e) => {
    const mailto = e.target.closest("#composer-mailto");
    if (mailto && mailto.classList.contains("disabled")) {
      e.preventDefault();
      showToast("No public email saved for this buyer yet. Use the search links in the profile.", "error");
      return;
    }
    const target = e.target.closest("[data-action]");
    if (!target) return;
    const action = target.dataset.action;
    if (action === "go") {
      const scoreModal = $("#score-modal");
      if (scoreModal && scoreModal.open) closeScore();
      if (target.dataset.view === "leads" && target.dataset.priority) {
        state.leadFilters.priority = target.dataset.priority;
        state.leadLimit = 25;
      }
      if (target.dataset.view === "leads" && target.dataset.hs) {
        openLeadsForHs(target.dataset.hs);
        return;
      }
      switchView(target.dataset.view);
    } else if (action === "open-lead") {
      openLead(target.dataset.id);
    } else if (action === "open-score") {
      openScore(target.dataset.hs);
    } else if (action === "close-score") {
      closeScore();
    } else if (action === "score-generate") {
      const hs = target.dataset.hs || "";
      const name = target.dataset.name || "";
      closeScore();
      switchView("generate");
      const input = $("#gen-query");
      if (input) input.value = name || hs;
      startGenerate({ hs, query: name || hs });
    } else if (action === "filter-status") {
      state.leadFilters = { q: "", segment: "", priority: "", status: target.dataset.status || "" };
      state.leadLimit = 25;
      switchView("leads");
    } else if (action === "clear-lead-filters") {
      resetLeadFilters();
    } else if (action === "clear-market-filters") {
      state.marketFilters = { q: "", category: "", region: "" };
      state.marketLimit = 25;
      syncMarketFilterInputs();
      renderMarkets();
    } else if (action === "clear-score-filters") {
      state.scoreFilters = { q: "", category: "", sort: "score", notesOnly: false };
      state.scoreLimit = 25;
      syncScoreFilterInputs();
      renderScores();
    } else if (action === "gen-example") {
      const input = $("#gen-query");
      if (input) {
        input.value = target.dataset.query || "";
        input.focus();
      }
    } else if (action === "gen-open-leads" || action === "gen-open-saved") {
      openLeadsForHs(target.dataset.hs || "");
    } else if (action === "gen-alt") {
      const job = state.generate.job;
      const query = (job && job.query) || ($("#gen-query") ? $("#gen-query").value.trim() : "");
      startGenerate({ hs: target.dataset.hs || "", query });
    } else if (action === "gen-refresh-saved") {
      const query = target.dataset.query || "";
      const input = $("#gen-query");
      if (input) input.value = query;
      const refreshBox = $("#gen-refresh");
      if (refreshBox) refreshBox.checked = true;
      startGenerate({ hs: target.dataset.hs || "", query, refresh: true });
    } else if (action === "copy-value") {
      copyText(target.getAttribute("data-copy") || "", "Copied");
    } else if (action === "copy-composer") {
      copyComposer();
    } else if (action === "save-pipeline") {
      savePipeline(target.dataset.id);
    } else if (action === "close-modal") {
      closeModal();
    } else if (action === "tdb-import") {
      importTdb();
    } else if (action === "tdb-cancel-upload") {
      state.tdb.upload = null;
      const fileInput = $("#tdb-file");
      if (fileInput) fileInput.value = "";
      renderTdbUpload();
    } else if (action === "tdb-select") {
      selectTdbDataset(target.dataset.id);
    } else if (action === "tdb-delete") {
      deleteTdbDataset(target.dataset.id);
    } else if (action === "tdb-open-buyer") {
      openTdbBuyer(target.dataset.index);
    } else if (action === "tdb-close-buyer") {
      closeTdbBuyer();
    } else if (action === "tdb-clear-filters") {
      state.tdb.filters = { hs: "", country: "", q: "" };
      loadTdbAnalysis();
    } else if (action === "tdb-ai-save") {
      saveAiSettings();
    } else if (action === "tdb-ai-test") {
      testAi();
    } else if (action === "tdb-ai-analyze") {
      runAi(false);
    } else if (action === "tdb-ai-ask") {
      runAi(true);
    }
  });

  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape") {
      const modal = $("#lead-modal");
      if (modal && modal.open) {
        e.preventDefault();
        closeModal();
      }
      const scoreModal = $("#score-modal");
      if (scoreModal && scoreModal.open) {
        e.preventDefault();
        closeScore();
      }
      const tdbModal = $("#tdb-buyer-modal");
      if (tdbModal && tdbModal.open) {
        e.preventDefault();
        closeTdbBuyer();
      }
      return;
    }
    if (e.key !== "Enter" && e.key !== " ") return;
    const target = e.target.closest('[role="button"][data-action]');
    if (!target) return;
    e.preventDefault();
    target.click();
  });
}

function toggleSidebar(force) {
  const sidebar = $("#sidebar");
  const backdrop = $("#sidebar-backdrop");
  const button = $("#menu-btn");
  const show = typeof force === "boolean" ? force : !sidebar.classList.contains("open");
  sidebar.classList.toggle("open", show);
  backdrop.hidden = !show;
  button.setAttribute("aria-expanded", String(show));
}

function populateFilters() {
  const meta = state.catalog.meta;
  $("#filter-segment").innerHTML = `<option value="">All product groups</option>` +
    meta.segments.map((seg) => `<option value="${esc(seg)}">${esc(seg)}</option>`).join("");
  $("#filter-status").innerHTML = `<option value="">All statuses</option>` +
    meta.statuses.map((s) => `<option value="${esc(s)}">${esc(s)}</option>`).join("");
  $("#filter-category").innerHTML = `<option value="">All categories</option>` +
    meta.categories.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join("");
  const scoreCategories = Array.from(new Set(((state.catalog.product_scores || {}).products || []).map((p) => p.category).filter(Boolean))).sort();
  const scoreCategory = $("#filter-score-category");
  if (scoreCategory) {
    scoreCategory.innerHTML = `<option value="">All categories</option>` +
      scoreCategories.map((c) => `<option value="${esc(c)}">${esc(c)}</option>`).join("");
  }
}

function syncSelect(selector, value) {
  const el = $(selector);
  if (el && el.value !== value) el.value = value;
}

function syncLeadFilterInputs() {
  const f = state.leadFilters;
  syncSelect("#lead-search", f.q);
  syncSelect("#filter-segment", f.segment);
  syncSelect("#filter-priority", f.priority);
  syncSelect("#filter-status", f.status);
}

function syncMarketFilterInputs() {
  const f = state.marketFilters;
  syncSelect("#market-search", f.q);
  syncSelect("#filter-category", f.category);
  syncSelect("#filter-region", f.region || "");
}

function syncScoreFilterInputs() {
  const f = state.scoreFilters;
  syncSelect("#score-search", f.q);
  syncSelect("#filter-score-category", f.category);
  syncSelect("#filter-score-sort", f.sort);
  const notesOnly = $("#score-notes-only");
  if (notesOnly) notesOnly.checked = Boolean(f.notesOnly);
}

function resetLeadFilters() {
  state.leadFilters = { q: "", segment: "", priority: "", status: "" };
  state.leadLimit = 25;
  if (state.activeView !== "leads") switchView("leads");
  else {
    syncLeadFilterInputs();
    renderLeads();
  }
}

/* ------------------------------------------------------------------ */
/* View switching                                                       */
/* ------------------------------------------------------------------ */

function switchView(view) {
  if (!state.catalog || !VIEW_META[view]) return;
  state.activeView = view;
  $$(".view").forEach((section) => {
    section.hidden = section.id !== `view-${view}`;
  });
  $$(".nav-item").forEach((btn) => btn.classList.toggle("active", btn.dataset.view === view));
  const meta = VIEW_META[view];
  $("#page-eyebrow").textContent = meta.eyebrow;
  $("#page-title").textContent = meta.title;
  document.title = `${meta.title} · ExportLead`;
  toggleSidebar(false);
  if (view === "overview") renderOverview();
  else if (view === "generate") renderGenerateView();
  else if (view === "scores") {
    syncScoreFilterInputs();
    renderScores();
  } else if (view === "tdb") {
    renderTdbView();
  } else if (view === "leads") {
    syncLeadFilterInputs();
    renderLeads();
  } else if (view === "markets") {
    syncMarketFilterInputs();
    renderMarkets();
  } else if (view === "playbook") {
    renderPlaybook();
  }
  window.scrollTo({ top: 0, behavior: "auto" });
}

function renderActiveView() {
  if (state.activeView === "overview") renderOverview();
  else if (state.activeView === "leads") renderLeads();
}

/* ------------------------------------------------------------------ */
/* Overview                                                             */
/* ------------------------------------------------------------------ */

function renderOverview() {
  const { meta, leads, focus_markets: focusMarkets } = state.catalog;
  const counts = {};
  meta.statuses.forEach((s) => { counts[s] = 0; });
  leads.forEach((lead) => {
    const status = entryFor(lead.id).status;
    counts[status] = (counts[status] || 0) + 1;
  });
  const active = ["Contacted", "Replied", "Sample sent", "Quotation sent"]
    .reduce((sum, s) => sum + (counts[s] || 0), 0);
  const due = leads.filter((lead) => isFollowUpDue(entryFor(lead.id))).length;

  renderHero(meta, leads);
  renderStats(meta, active, due);
  renderPipeline(meta, counts, due);
  renderPriorityQueue(leads);
  renderFocusMarkets(focusMarkets);
  renderTopScores();
}

function renderHero(meta, leads) {
  const lead = leads.find((item) => item.priority === "A") || leads[0];
  let focusHtml = "";
  if (lead) {
    const contact = lead.emails[0] || lead.phones[0] || "Open profile for contact route";
    const pills = lead.products.slice(0, 2).map((p) => `<span>${esc(p.product)}</span>`).join("");
    focusHtml = `<div class="hero-focus">
      <div class="focus-top">
        <span class="focus-label">Suggested first call</span>
        <span class="focus-badge">Priority ${esc(lead.priority)}</span>
      </div>
      <h3>${esc(lead.company)}</h3>
      <p class="focus-type">${esc(lead.buyer_type)}</p>
      <div class="focus-product">${pills}</div>
      <div class="focus-contact">${icon("mail")}<span>${esc(contact)}</span></div>
      <button class="btn btn-light btn-sm" type="button" data-action="open-lead" data-id="${esc(lead.id)}">Open buyer profile ${icon("arrow")}</button>
    </div>`;
  }

  $("#overview-hero").innerHTML = `<section class="hero">
    <div class="hero-copy">
      <span class="hero-kicker">Export sales workspace</span>
      <h2>Turn trade records into real conversations.</h2>
      <p>Find named U.S. importers for ${esc(meta.product_count)} export products, compare Europe market data, see who supplies them now, and open a ready-to-edit offer email. No paid data plan needed.</p>
      <div class="hero-actions">
        <button class="btn btn-light" type="button" data-action="go" data-view="leads" data-priority="A">${icon("target")} See Priority A buyers</button>
        <button class="btn btn-ghost" type="button" data-action="go" data-view="leads">Browse all ${esc(meta.lead_count)} leads ${icon("arrow")}</button>
      </div>
    </div>
    ${focusHtml}
  </section>`;
}

function renderStats(meta, active, due) {
  const items = [
    { label: "Buyer leads", value: meta.lead_count, note: "U.S. importers and Malaysia spice buyers", icon: "users", accent: "#15533f", bg: "#e6f0ea" },
    { label: "Priority A", value: meta.priority_a, note: "Start here: your best-fit accounts", icon: "target", accent: "#b45a1c", bg: "#fbf0df" },
    { label: "Public contacts", value: meta.with_contact, note: "Email, phone or supplier route", icon: "mail", accent: "#2f6387", bg: "#e7f0f7" },
    { label: "Active outreach", value: active, note: due ? `${due} follow-up${due === 1 ? "" : "s"} due now` : "Contacted, replied, sample or quote", icon: "chat", accent: "#6b4c9a", bg: "#eee9f6" },
  ];
  $("#overview-stats").innerHTML = items.map((item) => `<div class="stat-card" style="--accent:${item.accent};--icon-bg:${item.bg};">
    <div class="stat-top">
      <span class="stat-label">${esc(item.label)}</span>
      <span class="stat-icon">${icon(item.icon)}</span>
    </div>
    <p class="stat-value">${fmtInt(item.value)}</p>
    <p class="stat-note">${esc(item.note)}</p>
  </div>`).join("");
}

function renderPipeline(meta, counts, due) {
  const maxCount = Math.max(1, ...meta.statuses.map((s) => counts[s] || 0));
  const stages = meta.statuses.map((status) => {
    const count = counts[status] || 0;
    const cls = statusMeta(status).cls;
    const width = Math.round((count / maxCount) * 100);
    return `<button class="stage stage--${cls}" type="button" data-action="filter-status" data-status="${esc(status)}" title="View ${esc(status)} leads">
      <span class="stage-top"><span class="stage-dot"></span><span>${esc(status)}</span></span>
      <span class="stage-count">${count}</span>
      <span class="stage-bar"><i style="width:${width}%"></i></span>
    </button>`;
  }).join("");

  $("#overview-pipeline").innerHTML = `<div class="panel-head">
    <div>
      <h3>Your pipeline</h3>
      <p>Click a stage to see those buyers. Status, notes and follow-up dates save on this computer.</p>
    </div>
    <span class="due-chip ${due ? "has-due" : ""}">${icon("clock")}${due ? `${due} follow-up${due === 1 ? "" : "s"} due` : "No follow-ups due"}</span>
  </div>
  <div class="pipeline-flow">${stages}</div>`;
}

function renderPriorityQueue(leads) {
  const queue = leads.slice(0, 6);
  const rows = queue.map((lead) => {
    const entry = entryFor(lead.id);
    const primary = lead.products[0] || {};
    return `<button class="queue-row" type="button" data-action="open-lead" data-id="${esc(lead.id)}" aria-label="Open ${esc(lead.company)}">
      <span class="priority priority-${esc(lead.priority)}">${esc(lead.priority)}</span>
      <span class="queue-main">
        <span class="queue-company"><span>${esc(lead.company)}</span></span>
        <span class="queue-sub">${esc(lead.country)} · ${esc(primary.product || "Spices")}</span>
      </span>
      <span class="queue-side">
        <span class="status-badge ${statusClass(entry.status)}">${esc(entry.status)}</span>
        <span class="queue-arrow">${icon("arrow")}</span>
      </span>
    </button>`;
  }).join("");

  $("#overview-priority").innerHTML = `<div class="panel-head">
    <div>
      <h3>Priority queue</h3>
      <p>Priority A first, then B. Open a buyer to see why they fit.</p>
    </div>
    <button class="panel-link" type="button" data-action="go" data-view="leads">View all ${icon("arrow")}</button>
  </div>
  <div class="queue-list">${rows}</div>`;
}

function renderFocusMarkets(focusMarkets) {
  const cards = focusMarkets.map((market) => {
    const growth = market.growth;
    const growthClass = growth === null || growth === undefined ? "muted" : growth >= 0 ? "up" : "down";
    const growthText = growth === null || growth === undefined
      ? "—"
      : `${growth >= 0 ? "+" : ""}${Number(growth).toFixed(1)}%`;
    const shortName = String(market.product).split(",")[0];
    return `<article class="market-card">
      <span class="market-hs">HS ${esc(market.hs)} · ${esc(shortName)}</span>
      <h4>${esc(market.product)}</h4>
      <div class="market-metrics">
        <div><span>Market</span><strong>${fmtM(market.market)}</strong></div>
        <div><span>India %</span><strong>${Number(market.share).toFixed(1)}%</strong></div>
        <div><span>Growth</span><strong class="${growthClass}">${growthText}</strong></div>
      </div>
      <p class="market-meaning">${esc(market.meaning)}</p>
    </article>`;
  }).join("");

  $("#overview-markets").innerHTML = `<div class="panel-head">
    <div>
      <h3>Focus market signals</h3>
      <p>U.S. imports, 2025 values. Growth is the yearly import rate, 2023-2025. Europe data is in Product score.</p>
    </div>
  </div>
  <div class="market-mini-grid">${cards}</div>`;
}

function renderTopScores() {
  const target = $("#overview-scores");
  if (!target) return;
  const data = state.catalog.product_scores || { products: [] };
  const top = (data.products || []).slice(0, 5);
  if (!top.length) {
    target.innerHTML = "";
    return;
  }
  const rows = top.map((p) => `<button class="queue-row" type="button" data-action="open-score" data-hs="${esc(p.hs)}" aria-label="Open product score for ${esc(p.name)}">
    <span class="score-pill ${scoreClass(p.score)}">${p.score === null ? "—" : Number(p.score).toFixed(1)}</span>
    <span class="queue-main">
      <span class="queue-company"><span>${esc(p.name)}</span></span>
      <span class="queue-sub">HS ${esc(p.hs)} · ${p.us.importers_total ? `${fmtInt(p.us.importers_total)} U.S. buyers` : "No U.S. data"} · Europe ${fmtM(p.europe.market_usd)} · APM ${fmtRange(p.apm, "%")}</span>
    </span>
    <span class="queue-side">
      <span class="score-verdict ${scoreClass(p.score)}">${esc(p.verdict)}</span>
      <span class="queue-arrow">${icon("arrow")}</span>
    </span>
  </button>`).join("");

  target.innerHTML = `<div class="panel-head">
    <div>
      <h3>Top product fits</h3>
      <p>Scored on buyers, Europe market, suppliers, value per kg, repeat movement and your notes' margin.</p>
    </div>
    <button class="panel-link" type="button" data-action="go" data-view="scores">Open product score ${icon("arrow")}</button>
  </div>
  <div class="queue-list">${rows}</div>`;
}

/* ------------------------------------------------------------------ */
/* Product score                                                         */
/* ------------------------------------------------------------------ */

function scoreMatches(product) {
  const f = state.scoreFilters;
  if (f.notesOnly && !product.in_notes) return false;
  if (f.category && product.category !== f.category) return false;
  const query = f.q.trim().toLowerCase();
  if (!query) return true;
  const haystack = [
    product.name, product.hs, product.category, product.type, product.quadrant,
    product.note, product.verdict,
  ].join(" ").toLowerCase();
  return query.split(/\s+/).every((token) => haystack.includes(token));
}

function sortedScores(products) {
  const sort = state.scoreFilters.sort;
  const list = products.slice();
  if (sort === "buyers") list.sort((a, b) => (b.us.importers_total || 0) - (a.us.importers_total || 0));
  else if (sort === "europe") list.sort((a, b) => (b.europe.market_usd || 0) - (a.europe.market_usd || 0));
  else if (sort === "margin") list.sort((a, b) => ((b.apm ? (b.apm[0] + b.apm[1]) : -1) - (a.apm ? (a.apm[0] + a.apm[1]) : -1)));
  else if (sort === "value") list.sort((a, b) => (b.world.value_per_kg || 0) - (a.world.value_per_kg || 0));
  else list.sort((a, b) => ((b.score === null ? -1 : b.score) - (a.score === null ? -1 : a.score)) || ((b.us.importers_total || 0) - (a.us.importers_total || 0)));
  return list;
}

function renderScores() {
  if (!state.catalog) return;
  syncScoreFilterInputs();
  const data = state.catalog.product_scores || { products: [], summary: {} };
  const all = data.products || [];
  const filtered = sortedScores(all.filter(scoreMatches));
  const shown = filtered.slice(0, state.scoreLimit);
  const tbody = $("#score-rows");
  if (!tbody) return;
  const loadMore = $("#score-load-more");
  const strong = filtered.filter((p) => p.verdict === "Strong fit").length;
  const good = filtered.filter((p) => p.verdict === "Good fit").length;

  $("#score-count").innerHTML = `Showing <strong>${shown.length}</strong> of <strong>${filtered.length}</strong> product${filtered.length === 1 ? "" : "s"} · ${strong} strong fit · ${good} good fit`;

  if (!filtered.length) {
    tbody.innerHTML = `<tr><td colspan="11"><div class="empty">
      <div class="empty-icon">${icon("search")}</div>
      <h3>No products match these filters</h3>
      <p>Try another category or search word.</p>
      <button class="btn btn-outline btn-sm" type="button" data-action="clear-score-filters">Clear filters</button>
    </div></td></tr>`;
    if (loadMore) loadMore.hidden = true;
    return;
  }

  tbody.innerHTML = shown.map((p, index) => {
    const euShare = p.europe.india_share_pct === null || p.europe.india_share_pct === undefined ? "" : `India ${fmtPct(p.europe.india_share_pct)}`;
    const supplierRatio = p.us.importers_total ? ` (${(p.us.suppliers_total / p.us.importers_total).toFixed(2)}/buyer)` : "";
    return `<tr role="button" tabindex="0" data-action="open-score" data-hs="${esc(p.hs)}" aria-label="Open product score for ${esc(p.name)}">
      <td><span class="rank-badge">${index + 1}</span></td>
      <td class="product-cell"><strong>${esc(p.name)}</strong><span>HS ${esc(p.hs)} · ${esc(p.category)}${p.in_notes ? " · from your notes" : ""}</span></td>
      <td class="num"><span class="score-pill ${scoreClass(p.score)}">${p.score === null ? "—" : Number(p.score).toFixed(1)}</span></td>
      <td class="num">${p.us.importers_total ? fmtInt(p.us.importers_total) : `<span class="muted">—</span>`}</td>
      <td class="num">${p.us.suppliers_total ? `${fmtInt(p.us.suppliers_total)}<span class="cell-sub">${esc(supplierRatio)}</span>` : `<span class="muted">—</span>`}</td>
      <td class="num">${p.us.shipment_records ? fmtInt(p.us.shipment_records) : `<span class="muted">—</span>`}</td>
      <td class="num">${p.world.value_per_kg ? fmtUsdKg(p.world.value_per_kg) : `<span class="muted">—</span>`}</td>
      <td class="num">${p.europe.market_usd ? `${fmtM(p.europe.market_usd)}<span class="cell-sub">${esc(euShare)}</span>` : `<span class="muted">—</span>`}</td>
      <td class="num">${p.apm ? fmtRange(p.apm, "%") : `<span class="muted">—</span>`}</td>
      <td class="num">${p.aiv ? fmtRange(p.aiv, " lakh") : `<span class="muted">—</span>`}</td>
      <td><span class="row-arrow">${icon("arrow")}</span></td>
    </tr>`;
  }).join("");

  if (loadMore) {
    loadMore.hidden = filtered.length <= state.scoreLimit;
    loadMore.textContent = `Show more products (${filtered.length - shown.length} left)`;
  }
}

function openScore(hs) {
  const data = state.catalog.product_scores || { products: [] };
  const product = (data.products || []).find((p) => p.hs === hs);
  if (!product) return;
  state.activeScoreHs = hs;
  const modal = $("#score-modal");
  if (!modal) return;
  modal.innerHTML = scoreModalHtml(product);
  if (!modal.open) modal.showModal();
  document.body.classList.add("modal-open");
  const body = $(".modal-body", modal);
  if (body) body.scrollTop = 0;
}

function closeScore() {
  const modal = $("#score-modal");
  state.activeScoreHs = null;
  if (modal && modal.open) modal.close();
  if (!($("#lead-modal") && $("#lead-modal").open)) document.body.classList.remove("modal-open");
}

function scoreModalHtml(p) {
  const checkMeta = [
    ["buyers", "U.S. buyers"], ["europe", "Europe market"], ["suppliers", "Supplier competition"],
    ["load", "Value per kg"], ["movement", "Repeat movement"], ["margin", "Margin (notes)"],
  ];
  const checks = checkMeta.map(([key, label]) => {
    const c = p.checks && p.checks[key];
    if (!c) return `<div class="score-check score-none"><span>${esc(label)}</span><strong>—</strong><p>No data</p></div>`;
    return `<div class="score-check ${scoreClass(c.score)}"><span>${esc(c.label)}</span><strong>${c.score}/5</strong><p>${esc(c.detail)}</p></div>`;
  }).join("");

  const topUs = (p.us.top_importers || []).map((item) =>
    `<li><strong>${esc(item.name)}</strong><span>${fmtInt(item.shipments)} shipment links</span></li>`
  ).join("");
  const topEu = (p.europe.top_countries || []).map((c) => `<tr>
    <td>${esc(c.country)}</td>
    <td class="num">${fmtM(c.market_usd)}</td>
    <td class="num">${c.india_share_pct === null || c.india_share_pct === undefined ? "—" : fmtPct(c.india_share_pct)}</td>
    <td class="num">${fmtGrowth(c.growth_pct)}</td>
  </tr>`).join("");

  const query = encodeURIComponent(`${p.name} importer`);
  const links = [
    { label: "Europages search (opens in your browser)", url: `https://www.europages.co.uk/en/search?q=${query}` },
    { label: "EU Access2Markets - tariffs and import rules", url: "https://trade.ec.europa.eu/access-to-markets/en/home" },
    { label: "Anuga exhibitor list", url: "https://www.anuga.com/" },
    { label: "SIAL Paris exhibitor list", url: "https://www.sialparis.com/" },
    { label: "Biofach exhibitor list", url: "https://www.biofach.de/" },
    { label: "ITC Trade Map - imports by country", url: "https://www.trademap.org/" },
  ].map((l) => `<a href="${esc(safeUrl(l.url))}" target="_blank" rel="noopener noreferrer">${icon("external")} ${esc(l.label)}</a>`).join("");

  const notesBlock = p.in_notes ? `<div class="fact-grid">
    <div class="fact"><span>Average profit margin</span><strong>${fmtRange(p.apm, "%")}</strong></div>
    <div class="fact"><span>Average invoice value</span><strong>${fmtRange(p.aiv, " lakh")}</strong></div>
    <div class="fact"><span>Product type</span><strong>${esc(p.type || "—")}</strong></div>
    <div class="fact"><span>Buyer pattern</span><strong>${esc(p.quadrant || "—")}</strong></div>
  </div>${p.note ? `<p class="composer-note">${esc(p.note)}</p>` : ""}` : `<p class="composer-note">This product is not in your handwritten notes. Margin and invoice value are not scored.</p>`;

  return `<div class="modal-card">
    <div class="modal-head">
      <div class="modal-head-main">
        <div class="modal-badges">
          <span class="score-pill ${scoreClass(p.score)}">Fit ${p.score === null ? "—" : Number(p.score).toFixed(1)}/5</span>
          <span class="pill">HS ${esc(p.hs)}</span>
          <span class="pill">${esc(p.category)}</span>
          <span class="score-verdict ${scoreClass(p.score)}">${esc(p.verdict)}</span>
        </div>
        <h2 id="score-modal-title">${esc(p.name)}</h2>
        <p>${esc(p.in_notes ? "From your notes, checked against U.S. and Europe trade data." : "From public trade data. Not in your notes.")}</p>
      </div>
      <button class="modal-close" type="button" data-action="close-score" aria-label="Close product score">${icon("close")}</button>
    </div>
    <div class="modal-body">
      <section>
        <div class="section-head"><h3>Your notes</h3><span class="section-note">${p.in_notes ? "Not verified. Check with a real supplier quote." : "Not in your notes"}</span></div>
        ${notesBlock}
      </section>
      <section>
        <div class="section-head"><h3>Score checks</h3><span class="section-note">Each check is 1 to 5. Fit score is the average.</span></div>
        <div class="score-check-grid">${checks}</div>
      </section>
      <section>
        <div class="section-head"><h3>United States</h3><span class="section-note">${p.us.importers_total ? `ImportDoor public page${p.us.period ? ` · ${esc(p.us.period)}` : ""}` : "No ImportDoor public page for this HS code"}</span></div>
        <div class="fact-grid">
          <div class="fact"><span>U.S. buyers</span><strong>${p.us.importers_total ? fmtInt(p.us.importers_total) : "—"}</strong></div>
          <div class="fact"><span>Suppliers seen</span><strong>${p.us.suppliers_total ? fmtInt(p.us.suppliers_total) : "—"}</strong></div>
          <div class="fact"><span>Shipment records</span><strong>${p.us.shipment_records ? fmtInt(p.us.shipment_records) : "—"}</strong></div>
          <div class="fact"><span>U.S. value per kg</span><strong>${fmtUsdKg(p.us.value_per_kg)}</strong></div>
        </div>
        ${topUs ? `<p class="subpanel-title">Top U.S. importers seen</p><ul class="score-top-list">${topUs}</ul>` : ""}
      </section>
      <section>
        <div class="section-head"><h3>Europe</h3><span class="section-note">UN Comtrade, latest year per country</span></div>
        <div class="fact-grid">
          <div class="fact"><span>Europe imports</span><strong>${fmtM(p.europe.market_usd)}</strong></div>
          <div class="fact"><span>India share</span><strong>${fmtPct(p.europe.india_share_pct)}</strong></div>
          <div class="fact"><span>Import growth</span><strong>${fmtGrowth(p.europe.growth_pct)}</strong></div>
          <div class="fact"><span>Europe value per kg</span><strong>${fmtUsdKg(p.europe.value_per_kg)}</strong></div>
        </div>
        ${topEu ? `<div class="table-scroll score-eu-table"><table class="market-table"><thead><tr><th>Country</th><th class="num">Imports</th><th class="num">India share</th><th class="num">Growth</th></tr></thead><tbody>${topEu}</tbody></table></div>` : `<p class="composer-note">No Europe reporter data for this HS code in the cache.</p>`}
        <p class="subpanel-title">Find European buyers</p>
        <p class="composer-note">EU customs records do not name importers publicly. Use these public routes. The app does not scrape Europages; open the search in your browser.</p>
        <div class="find-links">${links}</div>
      </section>
      <section>
        <div class="section-head"><h3>World</h3><span class="section-note">${p.world.year ? `Latest year: ${esc(p.world.year)}` : "No Comtrade data"}</span></div>
        <div class="fact-grid">
          <div class="fact"><span>World imports</span><strong>${fmtM(p.world.market_usd)}</strong></div>
          <div class="fact"><span>India share</span><strong>${fmtPct(p.world.india_share_pct)}</strong></div>
          <div class="fact"><span>World value per kg</span><strong>${fmtUsdKg(p.world.value_per_kg)}</strong></div>
        </div>
      </section>
      <section>
        <div class="section-head"><h3>Next step</h3></div>
        <div class="composer-actions">
          <button class="btn btn-primary btn-sm" type="button" data-action="score-generate" data-hs="${esc(p.hs)}" data-name="${esc(p.name)}">${icon("zap")} Generate U.S. leads for this HS code</button>
          <button class="btn btn-outline btn-sm" type="button" data-action="go" data-view="leads" data-hs="${esc(p.hs)}">Open buyer leads</button>
        </div>
      </section>
      <p class="data-warning">Data note: ${esc((state.catalog.product_scores || {}).source_note || state.catalog.meta.data_note)}</p>
    </div>
  </div>`;
}

/* ------------------------------------------------------------------ */
/* Buyer leads                                                          */
/* ------------------------------------------------------------------ */

function leadMatches(lead) {
  const f = state.leadFilters;
  if (f.segment && !lead.segments.includes(f.segment)) return false;
  if (f.priority && lead.priority !== f.priority) return false;
  if (f.status && entryFor(lead.id).status !== f.status) return false;
  const query = f.q.trim().toLowerCase();
  if (!query) return true;

  const haystack = [
    lead.company, lead.country, lead.buyer_type, lead.contact, lead.angle,
    (lead.emails || []).join(" "), (lead.phones || []).join(" "),
    (lead.hs_codes || []).join(" "), (lead.segments || []).join(" "),
    ...(lead.products || []).flatMap((p) => [
      p.product, p.hs, p.angle, ...(p.incumbents || []).map((s) => s.supplier),
    ]),
  ].join(" ").toLowerCase();
  return query.split(/\s+/).every((token) => haystack.includes(token));
}

function productPills(lead) {
  const pills = lead.products.slice(0, 2).map((p) => `<span class="pill">${esc(p.product)}</span>`);
  if (lead.products.length > 2) {
    pills.push(`<span class="pill">+${lead.products.length - 2} more</span>`);
  }
  return pills.join("");
}

function followNote(entry) {
  if (entry.follow_up) {
    const due = isFollowUpDue(entry);
    return `<span class="follow-note ${due ? "due" : ""}">Follow-up ${esc(fmtShortDate(entry.follow_up))}${due ? " · due" : ""}</span>`;
  }
  return `<span class="follow-note">${entry.notes ? "Notes added" : "No follow-up set"}</span>`;
}

function leadRowHtml(lead) {
  const entry = entryFor(lead.id);
  let top;
  let sub;
  if (lead.emails.length) {
    top = `<span class="contact-email">${esc(lead.emails[0])}</span>`;
    sub = esc(lead.phones[0] || lead.contact_source);
  } else if (lead.phones.length) {
    top = `<span class="contact-email">${esc(lead.phones[0])}</span>`;
    sub = esc(lead.contact_source);
  } else {
    top = `<span class="contact-sub">No public contact yet</span>`;
    sub = "Use profile search links";
  }
  return `<div class="lead-row" role="button" tabindex="0" data-action="open-lead" data-id="${esc(lead.id)}" aria-label="Open ${esc(lead.company)}">
    <div class="lead-main">
      <div class="company-line">
        <span class="priority priority-${esc(lead.priority)}">${esc(lead.priority)}</span>
        <h3>${esc(lead.company)}</h3>
        <span class="country-tag">${esc(lead.country_code)}</span>
      </div>
      <p class="lead-type">${esc(lead.buyer_type)}</p>
      <div class="pills">${productPills(lead)}</div>
    </div>
    <div class="contact-col">
      ${top}
      <span class="contact-sub">${sub}</span>
      <span class="quality ${esc(lead.contact_quality)}">${esc(qualityLabel(lead.contact_quality))}</span>
    </div>
    <div class="status-col">
      <span class="status-badge ${statusClass(entry.status)}">${esc(entry.status)}</span>
      ${followNote(entry)}
    </div>
    <span class="row-arrow">${icon("arrow")}</span>
  </div>`;
}

function renderLeads() {
  syncLeadFilterInputs();
  const total = state.catalog.leads.length;
  const filtered = state.catalog.leads.filter(leadMatches);
  const shown = filtered.slice(0, state.leadLimit);

  $("#lead-count").innerHTML = `Showing <strong>${shown.length}</strong> of <strong>${filtered.length}</strong> matching buyer${filtered.length === 1 ? "" : "s"} · ${total} in total`;
  const list = $("#lead-list");
  const loadMore = $("#lead-load-more");

  if (!filtered.length) {
    list.innerHTML = `<div class="empty">
      <div class="empty-icon">${icon("search")}</div>
      <h3>No buyers match these filters</h3>
      <p>Try a different product group, priority or search word.</p>
      <button class="btn btn-outline btn-sm" type="button" data-action="clear-lead-filters">Clear filters</button>
    </div>`;
    loadMore.hidden = true;
    return;
  }

  list.innerHTML = shown.map(leadRowHtml).join("");
  loadMore.hidden = filtered.length <= state.leadLimit;
  loadMore.textContent = `Show more buyers (${filtered.length - shown.length} left)`;
}

/* ------------------------------------------------------------------ */
/* Market gaps                                                          */
/* ------------------------------------------------------------------ */

function marketMatches(gap) {
  const f = state.marketFilters;
  if (f.category && gap.category !== f.category) return false;
  if (f.region) {
    const inEurope = EUROPE_COUNTRIES.has(gap.country);
    if (f.region === "europe" && !inEurope) return false;
    if (f.region === "us" && gap.country !== "USA") return false;
    if (f.region === "other" && (inEurope || gap.country === "USA")) return false;
  }
  const query = f.q.trim().toLowerCase();
  if (!query) return true;
  const haystack = `${gap.product} ${gap.country} ${gap.hs} ${gap.category}`.toLowerCase();
  return query.split(/\s+/).every((token) => haystack.includes(token));
}

function renderMarkets() {
  syncMarketFilterInputs();
  const total = state.catalog.market_gaps.length;
  const filtered = state.catalog.market_gaps.filter(marketMatches);
  const shown = filtered.slice(0, state.marketLimit);
  const tbody = $("#market-rows");
  const loadMore = $("#market-load-more");

  $("#market-count").innerHTML = `Showing <strong>${shown.length}</strong> of <strong>${filtered.length}</strong> target market${filtered.length === 1 ? "" : "s"} · ${total} in total`;

  if (!filtered.length) {
    tbody.innerHTML = `<tr><td colspan="8"><div class="empty">
      <div class="empty-icon">${icon("search")}</div>
      <h3>No markets match these filters</h3>
      <p>Try another category or search word.</p>
      <button class="btn btn-outline btn-sm" type="button" data-action="clear-market-filters">Clear filters</button>
    </div></td></tr>`;
    loadMore.hidden = true;
    return;
  }

  tbody.innerHTML = shown.map((gap, index) => {
    const growthHtml = gap.growth === null || gap.growth === undefined
      ? `<span class="muted">—</span>`
      : `<span class="growth ${gap.growth >= 0 ? "up" : "down"}">${gap.growth >= 0 ? "+" : ""}${Number(gap.growth).toFixed(1)}%</span>`;
    const shareWidth = Math.max(2, Math.min(100, Number(gap.share) || 0));
    return `<tr>
      <td><span class="rank-badge">${index + 1}</span></td>
      <td class="product-cell"><strong>${esc(gap.product)}</strong><span>HS ${esc(gap.hs)} · ${esc(gap.year)}</span></td>
      <td class="country-cell">${esc(gap.country)}</td>
      <td class="num">${fmtM(gap.market)}</td>
      <td class="num">${fmtM(gap.gap)}</td>
      <td class="share-cell">
        <span class="share-number">${Number(gap.share).toFixed(1)}%</span>
        <div class="share-track"><i style="width:${shareWidth}%"></i></div>
      </td>
      <td class="num">${growthHtml}</td>
      <td class="num">${fmtM(gap.score)}</td>
    </tr>`;
  }).join("");

  loadMore.hidden = filtered.length <= state.marketLimit;
  loadMore.textContent = `Show more markets (${filtered.length - shown.length} left)`;
}

/* ------------------------------------------------------------------ */
/* Playbook                                                             */
/* ------------------------------------------------------------------ */

function renderPlaybook() {
  const catalog = state.catalog;
  $("#playbook-steps").innerHTML = catalog.playbook.map((item) => `<div class="timeline-item">
    <div class="timeline-num">${esc(item.step)}</div>
    <div>
      <span class="timeline-when">${esc(item.when)}</span>
      <h4>${esc(item.action)}</h4>
      <span class="timeline-output">Result: ${esc(item.output)}</span>
    </div>
  </div>`).join("");

  $("#playbook-checklist").innerHTML = catalog.before_you_email
    .map((item) => `<li>${esc(item)}</li>`).join("");
  $("#playbook-limits").innerHTML = catalog.limits
    .map((item) => `<li>${esc(item)}</li>`).join("");
  $("#playbook-sources").innerHTML = DATA_SOURCES.map((source) => {
    const url = safeUrl(source.url);
    if (!url) return "";
    return `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${icon("external")} ${esc(source.label)}</a>`;
  }).join("");

  const europeEl = $("#playbook-europe");
  if (europeEl) {
    europeEl.innerHTML = (catalog.europe_playbook || []).map((item) => `<div class="timeline-item">
      <div class="timeline-num">${esc(item.step)}</div>
      <div>
        <h4>${esc(item.title)}</h4>
        <span class="timeline-output">${esc(item.text)}</span>
      </div>
    </div>`).join("");
  }
  const europeLinks = $("#playbook-europe-links");
  if (europeLinks) {
    europeLinks.innerHTML = (catalog.europe_links || []).map((source) => {
      const url = safeUrl(source.url);
      if (!url) return "";
      return `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${icon("external")} ${esc(source.label)}</a>`;
    }).join("");
  }
}

/* ------------------------------------------------------------------ */
/* Generate leads                                                       */
/* ------------------------------------------------------------------ */

function bindGenerateEvents() {
  const form = $("#generate-form");
  if (!form) return;
  form.addEventListener("submit", (e) => {
    e.preventDefault();
    startGenerate();
  });
}

function setGenerateBusy(busy) {
  const button = $("#gen-submit");
  if (!button) return;
  button.disabled = Boolean(busy);
  button.classList.toggle("busy", Boolean(busy));
  button.innerHTML = busy ? `${icon("refresh")} Searching…` : `${icon("zap")} Generate leads`;
}

function openLeadsForHs(hs) {
  if (!hs) return;
  state.leadFilters = { q: hs, segment: "", priority: "", status: "" };
  state.leadLimit = 25;
  switchView("leads");
  showToast(`Showing leads for HS ${hs}`);
}

async function startGenerate(opts = {}) {
  if (state.generate.running) {
    showToast("A lead search is already running. Wait for it to finish.", "error");
    return;
  }
  const input = $("#gen-query");
  const query = String(opts.query !== undefined ? opts.query : (input ? input.value : "")).trim();
  const hs = String(opts.hs || "").trim();
  if (!query && !hs) {
    showToast("Type a product name or a 6-digit HS code.", "error");
    if (input) input.focus();
    return;
  }
  const limitSelect = $("#gen-limit");
  const limit = Number((limitSelect && limitSelect.value) || 10);
  const refreshBox = $("#gen-refresh");
  const refresh = opts.refresh !== undefined ? Boolean(opts.refresh) : Boolean(refreshBox && refreshBox.checked);

  state.generate.running = true;
  state.generate.jobId = null;
  state.generate.job = null;
  state.generate.lastQuery = query || hs;
  setGenerateBusy(true);
  renderGenerateResult(null);
  renderGenerateProgress({ status: "queued", progress: 2, stage: "Sending request", query: query || hs, hs, logs: [] });

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ query: query || hs, hs: hs || null, limit, refresh }),
    });
    let data = {};
    try { data = await res.json(); } catch (_) { /* ignore */ }
    if (!res.ok) throw new Error(data.error || `Could not start the search (HTTP ${res.status}).`);
    state.generate.jobId = data.job_id;
    state.generate.job = data.job || null;
    if (state.generate.job) renderGenerateProgress(state.generate.job);
    pollJob(data.job_id);
  } catch (error) {
    state.generate.running = false;
    setGenerateBusy(false);
    renderGenerateProgress(null);
    renderGenerateError(error.message || "Could not start the search.");
    showToast(error.message || "Could not start the search.", "error");
  }
}

function pollJob(jobId) {
  window.clearTimeout(state.generate.pollTimer);
  const tick = async () => {
    if (state.generate.jobId !== jobId) return;
    try {
      const res = await fetch(`/api/jobs/${encodeURIComponent(jobId)}`, { cache: "no-store" });
      let job = null;
      try { job = await res.json(); } catch (_) { /* ignore */ }
      if (!res.ok) throw new Error((job && job.error) || `Job status failed (HTTP ${res.status}).`);
      if (state.generate.jobId !== jobId) return;
      state.generate.job = job;
      renderGenerateProgress(job);

      if (job.status === "done") {
        state.generate.running = false;
        setGenerateBusy(false);
        await loadData();
        renderGenerateView();
        if (state.activeView !== "generate") renderActiveView();
        const stats = (job.result && job.result.stats) || {};
        showToast(`Saved ${fmtInt(stats.leads || 0)} leads for HS ${job.result ? job.result.hs : ""}`);
        return;
      }
      if (job.status === "error") {
        state.generate.running = false;
        setGenerateBusy(false);
        renderGenerateView();
        showToast(job.error || "The search failed.", "error");
        return;
      }
      state.generate.pollTimer = window.setTimeout(tick, 350);
    } catch (error) {
      state.generate.running = false;
      setGenerateBusy(false);
      renderGenerateView();
      showToast(error.message || "Lost contact with the local server.", "error");
    }
  };
  tick();
}

function renderGenerateView() {
  setGenerateBusy(state.generate.running);
  renderGenerateSaved();
  const job = state.generate.job;
  if (!job) {
    renderGenerateProgress(null);
    renderGenerateResult(null);
    return;
  }
  renderGenerateProgress(job);
  if (job.status === "done" && job.result) {
    renderGenerateResult(job.result);
  } else if (job.status === "error") {
    renderGenerateResult(null);
    renderGenerateError(job.error || "The search failed.");
  } else {
    renderGenerateResult(null);
  }
}

function renderGenerateProgress(job) {
  const wrap = $("#gen-progress");
  if (!wrap) return;
  if (!job) {
    wrap.innerHTML = "";
    return;
  }
  const logs = (job.logs || []).map((line) =>
    `<li><span>${esc(line.time)}</span>${esc(line.text)}</li>`
  ).join("");
  if (job.status === "done") {
    const duration = job.result && job.result.duration_seconds;
    const durText = Number.isFinite(Number(duration)) ? ` in ${Number(duration).toFixed(1)}s` : "";
    wrap.innerHTML = `<details class="panel gen-log-details">
      <summary>Search log · done${esc(durText)} · ${(job.logs || []).length} step${(job.logs || []).length === 1 ? "" : "s"}</summary>
      <ul class="gen-log">${logs}</ul>
    </details>`;
    return;
  }
  const running = job.status === "queued" || job.status === "running";
  const title = running ? (job.stage || "Working…") : "Search failed";
  const isError = job.status === "error";
  const subtitle = [job.query ? `"${job.query}"` : "", job.hs ? `HS ${job.hs}` : ""].filter(Boolean).join(" · ");
  wrap.innerHTML = `<section class="panel gen-progress-panel${isError ? " has-error" : ""}">
    <div class="gen-progress-head">
      <div>
        <p class="gen-stage">${esc(title)}</p>
        ${subtitle ? `<p class="gen-progress-sub">${esc(subtitle)}</p>` : ""}
      </div>
      <span class="gen-progress-pct">${Math.round(Number(job.progress || 0))}%</span>
    </div>
    <div class="gen-bar"><i style="width:${Math.max(2, Math.min(100, Number(job.progress) || 0))}%"></i></div>
    ${logs ? `<div class="gen-log-wrap"><p class="gen-log-title">Live log</p><ul class="gen-log" id="gen-log">${logs}</ul></div>` : ""}
  </section>`;
  const log = $("#gen-log");
  if (log) log.scrollTop = log.scrollHeight;
}

function shortenText(text, max) {
  const value = String(text || "");
  return value.length > max ? `${value.slice(0, max - 1).trimEnd()}…` : value;
}

function renderGenerateResult(result) {
  const target = $("#gen-result");
  if (!target) return;
  if (!result) {
    target.innerHTML = "";
    return;
  }
  const stats = result.stats || {};
  const preview = result.preview || [];
  const rows = preview.map((lead) => {
    let contactLine;
    if (lead.emails && lead.emails.length) contactLine = esc(lead.emails.join(" · "));
    else if (lead.phones && lead.phones.length) contactLine = esc(lead.phones.join(" · "));
    else if (lead.website) contactLine = "Website found · no public email or phone";
    else contactLine = "No public contact found";
    const metaLine = lead.risk
      ? `<span class="gen-risk">Verify: name may be logistics</span>`
      : `${fmtInt(lead.shipments)} shipment links seen`;
    return `<div class="gen-lead-row">
      <span class="priority priority-${esc(lead.priority)}">${esc(lead.priority)}</span>
      <div class="gen-lead-main">
        <strong>${esc(lead.company)}</strong>
        <span>${contactLine}</span>
      </div>
      <div class="gen-lead-meta">${metaLine}</div>
    </div>`;
  }).join("");
  const alternatives = (result.alternatives || []).map((option) =>
    `<button class="gen-alt" type="button" data-action="gen-alt" data-hs="${esc(option.hs)}" title="${esc(option.desc)}">
      <strong>HS ${esc(option.hs)}</strong>
      <span>${esc(shortenText(option.desc, 86))}</span>
    </button>`
  ).join("");
  const statsHtml = [
    ["Leads saved", fmtInt(stats.leads || 0)],
    ["With email", fmtInt(stats.with_email || 0)],
    ["With phone", fmtInt(stats.with_phone || 0)],
    ["Priority A", fmtInt(stats.priority_a || 0)],
  ].map(([label, value]) => `<div><span>${label}</span><strong>${value}</strong></div>`).join("");
  const metaBits = [];
  if (stats.importers_total) metaBits.push(`${fmtInt(stats.importers_total)} U.S. importers in this HS code`);
  if (stats.shipment_records) metaBits.push(`${fmtInt(stats.shipment_records)} shipment records`);
  if (result.origins && result.origins.length) metaBits.push(`Main origins: ${result.origins.slice(0, 3).join(", ")}`);
  if (result.ports && result.ports.length) metaBits.push(`Top ports: ${result.ports.slice(0, 2).join("; ")}`);
  if (stats.websites_found) metaBits.push(`${fmtInt(stats.websites_found)} company website${stats.websites_found === 1 ? "" : "s"} found`);

  target.innerHTML = `<section class="panel gen-result-panel">
    <div class="gen-result-head">
      <div>
        <p class="eyebrow">Live list saved · HS ${esc(result.hs)}</p>
        <h3>${esc(result.product)}</h3>
        <p class="gen-result-desc">${esc(result.hs_desc || "")}</p>
      </div>
      <button class="btn btn-primary btn-sm" type="button" data-action="gen-open-leads" data-hs="${esc(result.hs)}">${icon("users")} Open these ${fmtInt(stats.leads || 0)} leads</button>
    </div>
    <div class="gen-stats">${statsHtml}</div>
    ${result.trend ? `<p class="gen-trend">${esc(result.trend)}</p>` : ""}
    ${metaBits.length ? `<p class="gen-meta">${esc(metaBits.join(" · "))}</p>` : ""}
    <div class="gen-preview">${rows}</div>
    <p class="gen-help">Priority A = public contact and at least 25 shipment links seen. Priority B = contact or 100+ links. Contacts come from company websites: check them before you send an offer. Live lists merge into Buyer leads and CSV export.</p>
    ${alternatives ? `<div class="gen-alts">
      <p class="gen-log-title">Other HS codes for a related product</p>
      <div class="gen-alt-list">${alternatives}</div>
    </div>` : ""}
  </section>`;
}

function renderGenerateError(message) {
  const target = $("#gen-result");
  if (!target) return;
  target.innerHTML = `<section class="panel gen-error-panel">
    <h3>Could not generate leads</h3>
    <p>${esc(message || "The search failed.")}</p>
    <p class="gen-help">Try a simpler product name (for example "ceramic tiles"), another 6-digit HS code, or check the internet connection.</p>
  </section>`;
}

function renderGenerateSaved() {
  const target = $("#gen-saved");
  if (!target) return;
  const lists = (state.catalog && state.catalog.generated_lists) || [];
  if (!lists.length) {
    target.innerHTML = `<div class="gen-saved-empty">
      <p>No live lists yet.</p>
      <p>Run a product search to save your first live list.</p>
    </div>`;
    return;
  }
  target.innerHTML = lists.map((item) => {
    const stats = item.stats || {};
    const leadCount = stats.leads !== undefined ? stats.leads : (item.lead_count || 0);
    const withEmail = stats.with_email || 0;
    const dateText = item.updated_at ? fmtShortDate(String(item.updated_at).slice(0, 10)) : "";
    const subBits = [`HS ${item.hs}`, `${fmtInt(leadCount)} leads`, `${fmtInt(withEmail)} email${withEmail === 1 ? "" : "s"}`];
    if (dateText) subBits.push(dateText);
    const query = item.query || item.product || item.hs;
    return `<div class="gen-saved-item">
      <div class="gen-saved-main">
        <strong>${esc(item.product || `HS ${item.hs}`)}</strong>
        <span>${esc(subBits.join(" · "))}</span>
      </div>
      <div class="gen-saved-actions">
        <button class="btn-text" type="button" data-action="gen-open-saved" data-hs="${esc(item.hs)}">Open</button>
        <button class="btn-text" type="button" data-action="gen-refresh-saved" data-hs="${esc(item.hs)}" data-query="${esc(query)}">Refresh</button>
      </div>
    </div>`;
  }).join("");
}

/* ------------------------------------------------------------------ */
/* TDB data upload and analysis                                         */
/* ------------------------------------------------------------------ */

const TDB_FIELDS = [
  ["buyer", "Buyer / importer", true],
  ["supplier", "Supplier / exporter", false],
  ["hs_code", "HS / HSN code", false],
  ["product", "Product description", false],
  ["date", "Shipment date", false],
  ["value", "Value (USD)", false],
  ["quantity", "Quantity / weight", false],
  ["buyer_country", "Buyer country", false],
  ["supplier_country", "Supplier country", false],
  ["port", "Port", false],
  ["email", "Email", false],
  ["phone", "Phone", false],
  ["website", "Website", false],
  ["address", "Address", false],
];

async function loadTdbIndex() {
  try {
    const res = await fetch("/api/tdb", { cache: "no-store" });
    if (!res.ok) return;
    const data = await res.json();
    state.tdb.datasets = data.datasets || [];
    state.tdb.ai = data.ai || null;
    state.tdb.loaded = true;
    const nav = $("#nav-tdb-count");
    if (nav) nav.textContent = state.tdb.datasets.length;
  } catch (_) {
    /* The rest of the app still works when TDB storage is not ready. */
  }
}

function bindTdbEvents() {
  const pick = $("#tdb-pick");
  const fileInput = $("#tdb-file");
  const drop = $("#tdb-drop");
  if (pick && fileInput) {
    pick.addEventListener("click", () => fileInput.click());
    fileInput.addEventListener("change", () => {
      if (fileInput.files && fileInput.files[0]) handleTdbFile(fileInput.files[0]);
    });
  }
  if (drop) {
    ["dragenter", "dragover"].forEach((evt) => drop.addEventListener(evt, (e) => {
      e.preventDefault();
      drop.classList.add("dragging");
    }));
    ["dragleave", "drop"].forEach((evt) => drop.addEventListener(evt, (e) => {
      e.preventDefault();
      drop.classList.remove("dragging");
    }));
    drop.addEventListener("drop", (e) => {
      const file = e.dataTransfer && e.dataTransfer.files && e.dataTransfer.files[0];
      if (file) handleTdbFile(file);
    });
  }
  document.addEventListener("change", (e) => {
    const t = e.target;
    if (!t) return;
    if (t.id === "tdb-sheet") previewTdbSheet(t.value);
    else if (t.id === "tdb-hs-filter") {
      state.tdb.filters.hs = t.value;
      loadTdbAnalysis();
    } else if (t.id === "tdb-country-filter") {
      state.tdb.filters.country = t.value;
      loadTdbAnalysis();
    } else if (t.id === "ai-preset") {
      applyAiPreset(t.value);
    }
  });
  document.addEventListener("input", (e) => {
    if (e.target && e.target.id === "tdb-search") {
      state.tdb.filters.q = e.target.value;
      window.clearTimeout(state.tdb.searchTimer);
      state.tdb.searchTimer = window.setTimeout(() => loadTdbAnalysis({ keepSearchFocus: true }), 400);
    }
  });
  document.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && e.target && e.target.classList && e.target.classList.contains("tdb-buyer-row")) {
      e.preventDefault();
      openTdbBuyer(e.target.dataset.index);
    }
  });
  const modal = $("#tdb-buyer-modal");
  if (modal) {
    modal.addEventListener("click", (e) => {
      if (e.target === modal) closeTdbBuyer();
    });
  }
}

function renderTdbView() {
  renderTdbUpload();
  renderTdbDatasets();
  renderTdbAi();
  if (state.tdb.activeId) {
    if (state.tdb.analysis) renderTdbAnalysis();
    else loadTdbAnalysis();
  } else {
    const el = $("#tdb-analysis");
    if (el) el.innerHTML = "";
  }
  if (!state.tdb.loaded) {
    loadTdbIndex().then(() => {
      if (state.activeView === "tdb") {
        renderTdbDatasets();
        renderTdbAi();
      }
    });
  }
}

function renderTdbUpload() {
  const nameEl = $("#tdb-file-name");
  const statusEl = $("#tdb-upload-status");
  const mapEl = $("#tdb-mapping");
  if (!nameEl || !statusEl || !mapEl) return;
  const up = state.tdb.upload;
  nameEl.textContent = up ? up.filename : "No file chosen";
  if (!up) {
    statusEl.innerHTML = "";
    mapEl.innerHTML = "";
    return;
  }
  const headers = up.headers || [];
  const map = up.suggested_mapping || {};
  const sheets = up.sheets || [];
  const sheetHtml = sheets.length > 1
    ? `<label class="field"><span>Sheet</span><select id="tdb-sheet">${sheets.map((s) => `<option value="${esc(s)}" ${s === up.sheet ? "selected" : ""}>${esc(s)}</option>`).join("")}</select></label>`
    : "";
  const fieldsHtml = TDB_FIELDS.map(([key, label, required]) => `
    <label class="field">
      <span>${esc(label)}${required ? " *" : ""}</span>
      <select data-tdb-map="${esc(key)}">
        <option value="">— Not in file —</option>
        ${headers.map((h) => `<option value="${esc(h)}" ${map[key] === h ? "selected" : ""}>${esc(h)}</option>`).join("")}
      </select>
    </label>`).join("");
  const sample = (up.sample_rows || []).slice(0, 5);
  const preview = sample.length
    ? `<div class="table-wrap tdb-preview"><table class="data-table"><thead><tr>${headers.slice(0, 8).map((h) => `<th>${esc(h)}</th>`).join("")}</tr></thead><tbody>${sample.map((row) => `<tr>${row.slice(0, 8).map((c) => `<td>${esc(c)}</td>`).join("")}</tr>`).join("")}</tbody></table></div><p class="gen-help">Showing the first 8 columns and 5 rows.</p>`
    : "";
  const defaultName = String(up.filename || "").replace(/\.[^.]+$/, "");
  statusEl.innerHTML = `<p class="tdb-ok">File read: ${esc(up.filename)} · ${Number(up.total_rows || 0).toLocaleString("en-GB")} rows · header row ${Number(up.header_row || 1)}. Map the columns, then import.</p>`;
  mapEl.innerHTML = `
    <div class="tdb-map-grid">
      <label class="field"><span>Dataset name</span><input id="tdb-dataset-name" type="text" value="${esc(defaultName)}" maxlength="80"></label>
      ${sheetHtml}
      ${fieldsHtml}
    </div>
    <p class="gen-help">Buyer / importer is required. Other fields are optional. The app uses only the columns you map.</p>
    ${preview}
    <div class="composer-actions">
      <button class="btn btn-primary btn-sm" type="button" data-action="tdb-import" id="tdb-import-btn">Import dataset</button>
      <button class="btn-text" type="button" data-action="tdb-cancel-upload">Cancel</button>
    </div>`;
}

async function handleTdbFile(file) {
  const statusEl = $("#tdb-upload-status");
  const nameEl = $("#tdb-file-name");
  const mapEl = $("#tdb-mapping");
  if (!/\.(csv|tsv|txt|xlsx|xlsm)$/i.test(file.name || "")) {
    if (statusEl) statusEl.innerHTML = `<p class="tdb-error">Use a CSV, TSV or Excel (.xlsx) file.</p>`;
    return;
  }
  if (file.size > 35 * 1024 * 1024) {
    if (statusEl) statusEl.innerHTML = `<p class="tdb-error">File is too large. The limit is 35 MB.</p>`;
    return;
  }
  if (nameEl) nameEl.textContent = file.name;
  if (statusEl) statusEl.innerHTML = `<p class="tdb-note">Reading ${esc(file.name)}…</p>`;
  if (mapEl) mapEl.innerHTML = "";
  state.tdb.upload = null;
  try {
    const base64 = await readFileBase64(file);
    const res = await fetch("/api/tdb/upload", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ filename: file.name, content_base64: base64 }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Upload failed (${res.status}).`);
    state.tdb.upload = data;
    renderTdbUpload();
  } catch (error) {
    if (statusEl) statusEl.innerHTML = `<p class="tdb-error">${esc(error.message || "Upload failed.")}</p>`;
    if (nameEl) nameEl.textContent = "No file chosen";
  }
}

function readFileBase64(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = String(reader.result || "");
      const idx = result.indexOf(",");
      resolve(idx >= 0 ? result.slice(idx + 1) : result);
    };
    reader.onerror = () => reject(new Error("Could not read the file."));
    reader.readAsDataURL(file);
  });
}

async function previewTdbSheet(sheet) {
  const up = state.tdb.upload;
  if (!up) return;
  const statusEl = $("#tdb-upload-status");
  if (statusEl) statusEl.innerHTML = `<p class="tdb-note">Reading sheet ${esc(sheet)}…</p>`;
  try {
    const res = await fetch("/api/tdb/preview", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ upload_id: up.upload_id, sheet }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Could not read the sheet (${res.status}).`);
    state.tdb.upload = { ...up, ...data };
    renderTdbUpload();
  } catch (error) {
    if (statusEl) statusEl.innerHTML = `<p class="tdb-error">${esc(error.message || "Could not read the sheet.")}</p>`;
  }
}

async function importTdb() {
  const up = state.tdb.upload;
  if (!up || state.tdb.busy) return;
  const mapping = {};
  $$("[data-tdb-map]").forEach((sel) => { if (sel.value) mapping[sel.dataset.tdbMap] = sel.value; });
  if (!mapping.buyer) {
    showToast("Map the Buyer / importer column first.", "error");
    return;
  }
  const nameInput = $("#tdb-dataset-name");
  const sheetSel = $("#tdb-sheet");
  const btn = $("#tdb-import-btn");
  const statusEl = $("#tdb-upload-status");
  state.tdb.busy = true;
  if (btn) { btn.disabled = true; btn.textContent = "Importing…"; }
  try {
    const res = await fetch("/api/tdb/import", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        upload_id: up.upload_id,
        sheet: sheetSel ? sheetSel.value : up.sheet,
        dataset_name: nameInput ? nameInput.value.trim() : "",
        mapping,
      }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Import failed (${res.status}).`);
    state.tdb.upload = null;
    state.tdb.busy = false;
    const fileInput = $("#tdb-file");
    if (fileInput) fileInput.value = "";
    await loadTdbIndex();
    renderTdbUpload();
    renderTdbDatasets();
    showToast(`Imported ${Number(data.dataset.row_count || 0).toLocaleString("en-GB")} rows`);
    selectTdbDataset(data.dataset.id);
  } catch (error) {
    state.tdb.busy = false;
    if (btn) { btn.disabled = false; btn.textContent = "Import dataset"; }
    if (statusEl) statusEl.innerHTML = `<p class="tdb-error">${esc(error.message || "Import failed.")}</p>`;
  }
}

function renderTdbDatasets() {
  const target = $("#tdb-dataset-list");
  if (!target) return;
  const list = state.tdb.datasets || [];
  if (!list.length) {
    target.innerHTML = `<p class="tdb-note">No datasets yet. Upload a TDB export above to start.</p>`;
    return;
  }
  target.innerHTML = list.map((d) => `
    <div class="tdb-dataset-item ${d.id === state.tdb.activeId ? "active" : ""}">
      <div class="tdb-dataset-main">
        <strong>${esc(d.name)}</strong>
        <span>${Number(d.row_count || 0).toLocaleString("en-GB")} rows · ${Number(d.buyers_count || 0).toLocaleString("en-GB")} buyers · ${fmtMoney(d.total_value)} · ${esc(d.date_min || "—")} to ${esc(d.date_max || "—")}</span>
        <span class="tdb-dataset-file">${esc(d.filename || "")} · uploaded ${esc(fmtUpdated(d.uploaded_at))}</span>
      </div>
      <div class="tdb-dataset-actions">
        <button class="btn btn-outline btn-sm" type="button" data-action="tdb-select" data-id="${esc(d.id)}">${d.id === state.tdb.activeId ? "Selected" : "Analyse"}</button>
        <button class="btn-text" type="button" data-action="tdb-delete" data-id="${esc(d.id)}">Remove</button>
      </div>
    </div>`).join("");
}

function selectTdbDataset(id) {
  if (!id) return;
  state.tdb.activeId = id;
  state.tdb.analysis = null;
  state.tdb.filters = { hs: "", country: "", q: "" };
  state.tdb.aiAnswer = "";
  renderTdbDatasets();
  renderTdbAi();
  loadTdbAnalysis();
}

async function deleteTdbDataset(id) {
  const ds = state.tdb.datasets.find((d) => d.id === id);
  if (!window.confirm(`Remove dataset "${ds ? ds.name : id}" and its rows from this computer?`)) return;
  try {
    const res = await fetch(`/api/tdb/${encodeURIComponent(id)}`, { method: "DELETE" });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Could not remove the dataset (${res.status}).`);
    if (state.tdb.activeId === id) {
      state.tdb.activeId = "";
      state.tdb.analysis = null;
      state.tdb.filters = { hs: "", country: "", q: "" };
      state.tdb.aiAnswer = "";
      renderTdbAnalysis();
      renderTdbAi();
    }
    await loadTdbIndex();
    renderTdbDatasets();
    showToast("Dataset removed");
  } catch (error) {
    showToast(error.message || "Could not remove the dataset.", "error");
  }
}

function tdbQueryString() {
  const f = state.tdb.filters;
  const params = new URLSearchParams();
  if (f.hs) params.set("hs", f.hs);
  if (f.country) params.set("country", f.country);
  if (f.q) params.set("q", f.q);
  return params.toString();
}

async function loadTdbAnalysis(options = {}) {
  const id = state.tdb.activeId;
  if (!id) return;
  const qs = tdbQueryString();
  const target = $("#tdb-analysis");
  if (target && !state.tdb.analysis) {
    target.innerHTML = `<section class="panel"><p class="tdb-note">Loading analysis…</p></section>`;
  }
  try {
    const res = await fetch(`/api/tdb/${encodeURIComponent(id)}/analysis${qs ? "?" + qs : ""}`, { cache: "no-store" });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Could not load the analysis (${res.status}).`);
    if (state.tdb.activeId !== id) return;
    state.tdb.analysis = data;
    renderTdbAnalysis(options);
  } catch (error) {
    if (target) target.innerHTML = `<section class="panel"><p class="tdb-error">${esc(error.message || "Could not load the analysis.")}</p></section>`;
  }
}

function fmtMoney(value) {
  const n = Number(value || 0);
  if (Math.abs(n) >= 1e9) return `$${(n / 1e9).toFixed(2)}B`;
  if (Math.abs(n) >= 1e6) return `$${(n / 1e6).toFixed(2)}M`;
  if (Math.abs(n) >= 1e3) return `$${(n / 1e3).toFixed(1)}K`;
  return `$${n.toFixed(0)}`;
}

function tdbScoreClass(score) {
  const n = Number(score || 0);
  if (n >= 70) return "high";
  if (n >= 45) return "mid";
  return "low";
}

function tdbWebsiteHref(value) {
  const text = String(value || "").trim();
  if (!text) return "";
  return /^https?:\/\//i.test(text) ? text : `https://${text}`;
}

function tdbChart(points, key, formatter, label) {
  if (!points.length) return `<p class="tdb-note">No usable shipment dates for this view.</p>`;
  const max = Math.max(...points.map((p) => Number(p[key] || 0)), 1);
  return `<div class="tdb-chart-wrap"><div class="tdb-chart-title">${esc(label)}</div><div class="tdb-chart">${points.map((p, idx) => {
    const val = Number(p[key] || 0);
    const h = Math.max(2, Math.round((val / max) * 100));
    const showLabel = idx % 3 === 0 || idx === points.length - 1;
    return `<div class="tdb-bar" title="${esc(p.period)}: ${esc(formatter(val))}"><i style="height:${h}%"></i><span>${showLabel ? esc(String(p.period).slice(2)) : ""}</span></div>`;
  }).join("")}</div></div>`;
}

function tdbTopList(items, nameKey, emptyText) {
  if (!items || !items.length) return `<p class="tdb-note">${esc(emptyText)}</p>`;
  return `<ol class="tdb-top-list">${items.slice(0, 8).map((item) => `<li><div><strong>${esc(item[nameKey] || item.hs6 || "—")}</strong><span>${Number(item.shipments || 0).toLocaleString("en-GB")} shipments${item.buyers !== undefined ? ` · ${Number(item.buyers || 0)} buyers` : ""}</span></div><span class="tdb-top-value">${fmtMoney(item.value_usd)}</span></li>`).join("")}</ol>`;
}

function renderTdbAnalysis(options = {}) {
  const target = $("#tdb-analysis");
  if (!target) return;
  const a = state.tdb.analysis;
  if (!state.tdb.activeId) {
    target.innerHTML = "";
    return;
  }
  if (!a) {
    target.innerHTML = `<section class="panel"><p class="tdb-note">Loading analysis…</p></section>`;
    return;
  }
  const s = a.summary || {};
  const f = state.tdb.filters;
  const qs = tdbQueryString();
  const hsOptions = (a.hs_options || []).map((o) => `<option value="${esc(o.hs6)}" ${f.hs === o.hs6 ? "selected" : ""}>HS ${esc(o.hs6)}${o.product ? " · " + esc(o.product) : ""} (${Number(o.shipments || 0).toLocaleString("en-GB")})</option>`).join("");
  const countryOptions = (a.country_options || []).map((c) => `<option value="${esc(c)}" ${f.country === c ? "selected" : ""}>${esc(c)}</option>`).join("");
  const monthly = (a.monthly || []).slice(-24);
  const buyers = a.top_buyers || [];
  const growth = s.growth_pct;
  const growthText = growth === null || growth === undefined ? "—" : `${growth >= 0 ? "+" : ""}${Number(growth).toFixed(1)}%`;
  const buyerRows = buyers.map((b, i) => {
    const contact = [b.email, b.phone, b.website].filter(Boolean).map((v) => esc(v)).join("<br>") || `<span class="tdb-muted">—</span>`;
    const products = (b.products || []).map((p) => p.product || p.hs6).filter(Boolean).slice(0, 2).join(", ");
    return `<tr class="tdb-buyer-row" data-action="tdb-open-buyer" data-index="${i}" tabindex="0">
      <td>${i + 1}</td>
      <td><strong>${esc(b.buyer)}</strong><span class="tdb-sub">${esc(b.country || "—")}</span><div class="tdb-reasons">${(b.reasons || []).slice(0, 3).map((r) => `<span class="tdb-chip">${esc(r)}</span>`).join("")}</div></td>
      <td><span class="tdb-score ${tdbScoreClass(b.score)}">${Number(b.score || 0)}</span></td>
      <td>${Number(b.shipments || 0).toLocaleString("en-GB")}</td>
      <td>${fmtMoney(b.value_usd)}</td>
      <td>${esc(b.last_date || "—")}</td>
      <td>${Number(b.suppliers_count || 0)}</td>
      <td>${esc(products || "—")}</td>
      <td>${contact}</td>
    </tr>`;
  }).join("");
  target.innerHTML = `
    <section class="panel tdb-analysis-head">
      <div class="panel-head">
        <div>
          <h3>${esc(a.dataset.name)}</h3>
          <p>${Number(s.rows || 0).toLocaleString("en-GB")} shipments · ${esc(s.date_min || "—")} to ${esc(s.date_max || "—")} · from ${esc(a.dataset.filename || "upload")}</p>
        </div>
        <a class="btn btn-outline btn-sm" href="/api/tdb/${esc(a.dataset.id)}/buyers.csv${qs ? "?" + qs : ""}" download>Export buyers CSV</a>
      </div>
      <div class="tdb-stats">
        <div class="tdb-stat"><span>Shipments</span><strong>${Number(s.rows || 0).toLocaleString("en-GB")}</strong></div>
        <div class="tdb-stat"><span>Potential buyers</span><strong>${Number(s.buyers || 0).toLocaleString("en-GB")}</strong></div>
        <div class="tdb-stat"><span>Suppliers</span><strong>${Number(s.suppliers || 0).toLocaleString("en-GB")}</strong></div>
        <div class="tdb-stat"><span>Total value</span><strong>${fmtMoney(s.value_usd)}</strong></div>
        <div class="tdb-stat"><span>Last 12 months</span><strong>${fmtMoney(s.recent_value_usd)}</strong><em>${growthText} vs prior year</em></div>
      </div>
      <div class="tdb-filters">
        <label class="field"><span>HS code</span><select id="tdb-hs-filter"><option value="">All HS codes</option>${hsOptions}</select></label>
        <label class="field"><span>Buyer country</span><select id="tdb-country-filter"><option value="">All countries</option>${countryOptions}</select></label>
        <label class="field tdb-search-field"><span>Search</span><input id="tdb-search" type="search" value="${esc(f.q)}" placeholder="Buyer, supplier, product…"></label>
        <button class="btn-text tdb-clear" type="button" data-action="tdb-clear-filters">Clear filters</button>
      </div>
    </section>
    <section class="panel">
      <div class="panel-head"><div><h3>Import trends</h3><p>Monthly shipments and value. Last 24 months in this view.</p></div></div>
      <div class="tdb-charts">
        ${tdbChart(monthly, "shipments", (v) => `${v.toLocaleString("en-GB")} shipments`, "Shipments per month")}
        ${tdbChart(monthly, "value_usd", (v) => fmtMoney(v), "Value per month")}
      </div>
    </section>
    <section class="panel">
      <div class="panel-head">
        <div><h3>Potential buyers <span class="count-pill">${buyers.length}</span></h3><p>Ranked by a clear score: shipments, recency, supplier count, value and recent growth. Click a row for details.</p></div>
      </div>
      ${buyers.length ? `<div class="table-wrap"><table class="data-table tdb-buyer-table"><thead><tr><th>#</th><th>Buyer</th><th>Score</th><th>Shipments</th><th>Value</th><th>Last shipment</th><th>Suppliers</th><th>Products</th><th>Contact in file</th></tr></thead><tbody>${buyerRows}</tbody></table></div>` : `<p class="tdb-note">No buyers match these filters.</p>`}
      <p class="gen-help">${esc((a.notes || [])[0] || "")}</p>
    </section>
    <div class="tdb-grid-3">
      <section class="panel"><div class="panel-head"><div><h3>Top products</h3></div></div>${tdbTopList(a.top_products, "product", "No product data.")}</section>
      <section class="panel"><div class="panel-head"><div><h3>Top buyer countries</h3></div></div>${tdbTopList(a.top_countries, "country", "No country data.")}</section>
      <section class="panel"><div class="panel-head"><div><h3>Top suppliers</h3></div></div>${tdbTopList(a.top_suppliers, "supplier", "No supplier data.")}</section>
    </div>
    <section class="panel gen-note-panel"><p class="gen-note"><strong>Check before outreach.</strong> ${esc((a.notes || []).slice(1).join(" "))}</p></section>`;
  if (options.keepSearchFocus) {
    const input = $("#tdb-search");
    if (input) {
      input.focus();
      const value = input.value;
      input.value = "";
      input.value = value;
    }
  }
}

function renderTdbAi() {
  const target = $("#tdb-ai");
  if (!target) return;
  const ai = state.tdb.ai;
  if (!ai) {
    target.innerHTML = `<p class="tdb-note">Loading AI settings…</p>`;
    return;
  }
  const presets = ai.presets || [];
  const currentPreset = presets.find((p) => p.base_url === ai.base_url);
  const status = ai.configured
    ? `AI ready: ${ai.model}${ai.key_set ? ` · key …${ai.key_hint}` : " · local model"}`
    : "AI is not set up yet. Add a key below, or use a local Ollama model.";
  target.innerHTML = `
    <p class="tdb-ai-status ${ai.configured ? "ready" : ""}">${esc(status)}</p>
    <details class="tdb-ai-settings" ${ai.configured ? "" : "open"}>
      <summary>AI settings</summary>
      <label class="field"><span>Provider preset</span><select id="ai-preset">${presets.map((p) => `<option value="${esc(p.id)}" ${currentPreset && currentPreset.id === p.id ? "selected" : ""}>${esc(p.label)}</option>`).join("")}</select></label>
      <label class="field"><span>Base URL</span><input id="ai-base-url" type="text" value="${esc(ai.base_url || "")}" placeholder="https://api.openai.com/v1"></label>
      <label class="field"><span>Model</span><input id="ai-model" type="text" value="${esc(ai.model || "")}" placeholder="gpt-4o-mini"></label>
      <label class="field"><span>API key ${ai.key_set ? "(saved — leave empty to keep)" : ""}</span><input id="ai-key" type="password" autocomplete="off" placeholder="${ai.key_set ? "Saved key …" + esc(ai.key_hint) : "sk-..."}"></label>
      <div class="composer-actions">
        <button class="btn btn-outline btn-sm" type="button" data-action="tdb-ai-save">Save AI settings</button>
        <button class="btn-text" type="button" data-action="tdb-ai-test">Test connection</button>
      </div>
      <p class="gen-help" id="ai-settings-note">${esc((currentPreset && currentPreset.note) || "Use any OpenAI-compatible chat API.")}</p>
    </details>
    <label class="field"><span>Question (optional)</span><textarea id="ai-question" rows="3" placeholder="e.g. Which buyers should I contact first and why?"></textarea></label>
    <div class="composer-actions">
      <button class="btn btn-primary btn-sm" type="button" data-action="tdb-ai-analyze" ${state.tdb.aiBusy ? "disabled" : ""}>Analyze this data</button>
      <button class="btn btn-outline btn-sm" type="button" data-action="tdb-ai-ask" ${state.tdb.aiBusy ? "disabled" : ""}>Ask AI</button>
    </div>
    <div id="ai-answer" class="ai-answer">${esc(state.tdb.aiAnswer || "")}</div>
    <p class="gen-help">Only the selected dataset summary (top buyers, totals, trends) goes to your AI provider when you click a button. The API key stays on this computer.</p>`;
}

function applyAiPreset(id) {
  const presets = (state.tdb.ai && state.tdb.ai.presets) || [];
  const preset = presets.find((p) => p.id === id);
  if (!preset) return;
  const url = $("#ai-base-url");
  const model = $("#ai-model");
  const note = $("#ai-settings-note");
  if (url && preset.base_url) url.value = preset.base_url;
  if (model && preset.model) model.value = preset.model;
  if (note) note.textContent = preset.note || "";
}

async function saveAiSettings() {
  const baseUrl = ($("#ai-base-url") || {}).value || "";
  const model = ($("#ai-model") || {}).value || "";
  const key = ($("#ai-key") || {}).value || "";
  const note = $("#ai-settings-note");
  try {
    const res = await fetch("/api/ai/settings", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ base_url: baseUrl.trim(), model: model.trim(), api_key: key.trim() }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Could not save AI settings (${res.status}).`);
    state.tdb.ai = data.ai;
    renderTdbAi();
    showToast("AI settings saved");
  } catch (error) {
    if (note) {
      note.textContent = error.message || "Could not save AI settings.";
      note.classList.add("tdb-error-text");
    }
    showToast(error.message || "Could not save AI settings.", "error");
  }
}

async function testAi() {
  const note = $("#ai-settings-note");
  if (note) {
    note.textContent = "Testing the AI connection…";
    note.classList.remove("tdb-error-text");
  }
  try {
    const res = await fetch("/api/ai/test", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: "{}",
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `Connection failed (${res.status}).`);
    if (note) note.textContent = `Connection OK. Model replied: ${data.answer || "OK"}`;
    showToast("AI connection OK");
  } catch (error) {
    if (note) {
      note.textContent = error.message || "Connection failed.";
      note.classList.add("tdb-error-text");
    }
    showToast(error.message || "Connection failed.", "error");
  }
}

async function runAi(withQuestion) {
  if (state.tdb.aiBusy) return;
  if (!state.tdb.activeId) {
    showToast("Select a dataset first.", "error");
    return;
  }
  const qEl = $("#ai-question");
  const question = withQuestion && qEl ? qEl.value.trim() : "";
  if (withQuestion && !question) {
    showToast("Type a question first.", "error");
    return;
  }
  const answerEl = $("#ai-answer");
  state.tdb.aiBusy = true;
  $$('[data-action="tdb-ai-analyze"], [data-action="tdb-ai-ask"]').forEach((b) => { b.disabled = true; });
  if (answerEl) {
    answerEl.textContent = "Thinking…";
    answerEl.classList.remove("error");
  }
  try {
    const res = await fetch("/api/ai/analyze", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        dataset_id: state.tdb.activeId,
        hs: state.tdb.filters.hs,
        country: state.tdb.filters.country,
        q: state.tdb.filters.q,
        question,
      }),
    });
    const data = await res.json().catch(() => ({}));
    if (!res.ok) throw new Error(data.error || `AI request failed (${res.status}).`);
    state.tdb.aiAnswer = data.answer || "";
    if (answerEl) answerEl.textContent = state.tdb.aiAnswer;
  } catch (error) {
    state.tdb.aiAnswer = "";
    if (answerEl) {
      answerEl.textContent = error.message || "AI request failed.";
      answerEl.classList.add("error");
    }
  } finally {
    state.tdb.aiBusy = false;
    $$('[data-action="tdb-ai-analyze"], [data-action="tdb-ai-ask"]').forEach((b) => { b.disabled = false; });
  }
}

function openTdbBuyer(index) {
  const buyers = (state.tdb.analysis && state.tdb.analysis.top_buyers) || [];
  const b = buyers[Number(index)];
  if (!b) return;
  const modal = $("#tdb-buyer-modal");
  if (!modal) return;
  modal.innerHTML = tdbBuyerModalHtml(b);
  if (!modal.open) modal.showModal();
  document.body.classList.add("modal-open");
}

function closeTdbBuyer() {
  const modal = $("#tdb-buyer-modal");
  if (modal && modal.open) modal.close();
  document.body.classList.remove("modal-open");
}

function tdbBuyerModalHtml(b) {
  const contact = [];
  if (b.email) contact.push(`<div><span>Email</span><a href="mailto:${esc(b.email)}">${esc(b.email)}</a></div>`);
  if (b.phone) contact.push(`<div><span>Phone</span><a href="tel:${esc(b.phone)}">${esc(b.phone)}</a></div>`);
  if (b.website) contact.push(`<div><span>Website</span><a href="${esc(tdbWebsiteHref(b.website))}" target="_blank" rel="noopener">${esc(b.website)}</a></div>`);
  if (b.address) contact.push(`<div><span>Address</span><p>${esc(b.address)}</p></div>`);
  const suppliers = (b.top_suppliers || []).map((s) => `<li><span>${esc(s.supplier)}</span><em>${Number(s.shipments || 0)} shipments · ${fmtMoney(s.value_usd)}</em></li>`).join("");
  const products = (b.products || []).map((p) => `<li><span>${esc(p.product || p.hs6 || "—")}</span><em>${p.hs6 ? "HS " + esc(p.hs6) + " · " : ""}${Number(p.shipments || 0)} shipments · ${fmtMoney(p.value_usd)}</em></li>`).join("");
  return `<div class="modal-card">
    <div class="modal-head">
      <div class="modal-head-main">
        <p class="eyebrow">Potential buyer</p>
        <h3 id="tdb-buyer-title">${esc(b.buyer)}</h3>
        <p class="modal-sub">${esc(b.country || "Country not in file")} · score <span class="tdb-score ${tdbScoreClass(b.score)}">${Number(b.score || 0)}</span></p>
      </div>
      <button class="modal-close" type="button" data-action="tdb-close-buyer" aria-label="Close">✕</button>
    </div>
    <div class="modal-body">
      <div class="tdb-modal-stats">
        <div><span>Shipments</span><strong>${Number(b.shipments || 0).toLocaleString("en-GB")}</strong></div>
        <div><span>Total value</span><strong>${fmtMoney(b.value_usd)}</strong></div>
        <div><span>Last 12 months</span><strong>${fmtMoney(b.recent_value)}</strong></div>
        <div><span>First shipment</span><strong>${esc(b.first_date || "—")}</strong></div>
        <div><span>Last shipment</span><strong>${esc(b.last_date || "—")}</strong></div>
        <div><span>Suppliers</span><strong>${Number(b.suppliers_count || 0)}</strong></div>
      </div>
      <div class="tdb-reasons">${(b.reasons || []).map((r) => `<span class="tdb-chip">${esc(r)}</span>`).join("")}</div>
      <h4>Contact in file</h4>
      ${contact.length ? `<div class="tdb-contact">${contact.join("")}</div>` : `<p class="gen-help">No email, phone, website or address in this file. Find the buyer's website and contact page, then verify.</p>`}
      <h4>Top suppliers in this file</h4>
      ${suppliers ? `<ul class="tdb-modal-list">${suppliers}</ul>` : `<p class="gen-help">No supplier names in this file.</p>`}
      <h4>Products bought</h4>
      ${products ? `<ul class="tdb-modal-list">${products}</ul>` : `<p class="gen-help">No product details in this file.</p>`}
      <p class="gen-help">Data comes from your uploaded TDB file. Check that the company is a real buyer for your product before you contact it.</p>
    </div>
  </div>`;
}

/* ------------------------------------------------------------------ */
/* Lead profile modal                                                   */
/* ------------------------------------------------------------------ */

function activeLead() {
  return state.leadMap.get(state.activeLeadId);
}

function personalise(text, lead, templateKey, forSubject = false) {
  const primary = lead.products[0] || {};
  const product = String(primary.product || "spices").toLowerCase();
  let descriptor = product;
  if (primary.hs === "090411") descriptor = "whole";
  else if (["090412", "090422"].includes(primary.hs)) descriptor = "crushed or ground";
  else if (primary.hs === "090421") descriptor = "whole dried";
  const isGeneral = !primary.hs || product === "spices and spice products";
  const productBody = isGeneral ? "spices" : product;
  const productSubject = productBody.charAt(0).toUpperCase() + productBody.slice(1);
  let chilliPhrase = productBody;
  if (primary.hs === "090421") chilliPhrase = "whole dried chillies";
  if (primary.hs === "090422") chilliPhrase = "crushed or ground chillies";

  return String(text || "")
    .replaceAll("[Buyer name]", lead.company)
    .replaceAll("[Buyer]", lead.company)
    .replaceAll("[whole dried chillies / crushed chilli]", chilliPhrase)
    .replaceAll("[whole / crushed]", descriptor)
    .replaceAll("[Product]", forSubject ? productSubject : productBody);
}

function defaultTemplate(lead) {
  const primary = lead.products[0] || {};
  if (["090421", "090422"].includes(primary.hs)) return "chilli";
  if (["090411", "090412"].includes(primary.hs)) return "pepper";
  if (!primary.hs) return "general";
  if ((lead.segments || []).some((seg) => SPICE_SEGMENTS.includes(seg))) return "general";
  return "product";
}

function buildComposer(lead, key) {
  const templates = state.catalog.templates;
  const template = templates[key] || templates.general;
  const subjectRaw = (template.subjects || []).find(Boolean) || "";
  return {
    template: template.key,
    subject: personalise(subjectRaw, lead, template.key, true),
    body: personalise(template.body, lead, template.key, false),
  };
}

function statusOptions(current) {
  return state.catalog.meta.statuses.map((status) =>
    `<option value="${esc(status)}" ${status === current ? "selected" : ""}>${esc(status)}</option>`
  ).join("");
}

function contactPanelHtml(lead) {
  const emailLines = (lead.emails || []).map((email) => `<div class="contact-line">
    <a href="mailto:${encodeURI(email)}">${esc(email)}</a>
    <button class="copy-btn" type="button" data-action="copy-value" data-copy="${esc(email)}">Copy</button>
  </div>`).join("");
  const phoneLines = (lead.phones || []).map((phone) => `<div class="contact-line">
    <span class="phone-text">${esc(phone)}</span>
    <button class="copy-btn" type="button" data-action="copy-value" data-copy="${esc(phone)}">Copy</button>
  </div>`).join("");
  const hasAny = Boolean(emailLines || phoneLines);
  const body = hasAny
    ? `<div class="contact-list">${emailLines}${phoneLines}</div><p class="contact-raw">${esc(lead.contact)}</p>`
    : `<p class="composer-note">No public email or phone is saved for this buyer yet. Use the search links below to find a buying contact.</p>`;

  const website = safeUrl(lead.website);
  const google = `https://www.google.com/search?q=${encodeURIComponent(`"${lead.company}" purchasing OR procurement OR imports email`)}`;
  const linkedin = `https://www.linkedin.com/search/results/companies/?keywords=${encodeURIComponent(lead.company)}`;
  const importyeti = `https://www.google.com/search?q=${encodeURIComponent(`site:importyeti.com "${lead.company}"`)}`;
  const findLinks = [
    website ? `<a class="find-link" href="${esc(website)}" target="_blank" rel="noopener noreferrer">${icon("globe")} Website</a>` : "",
    `<a class="find-link" href="${esc(google)}" target="_blank" rel="noopener noreferrer">${icon("search")} Find buying contact</a>`,
    `<a class="find-link" href="${esc(linkedin)}" target="_blank" rel="noopener noreferrer">${icon("external")} LinkedIn company</a>`,
    `<a class="find-link" href="${esc(importyeti)}" target="_blank" rel="noopener noreferrer">${icon("external")} ImportYeti links</a>`,
  ].join("");

  return `<div class="subpanel">
    <p class="subpanel-title">Contact route</p>
    <span class="quality ${esc(lead.contact_quality)}">${esc(qualityLabel(lead.contact_quality))}</span>
    <div style="height:8px"></div>
    ${body}
    <div class="find-links">${findLinks}</div>
    <div class="fact-grid">
      <div class="fact"><span>Country</span><strong>${esc(lead.country)}</strong></div>
      <div class="fact"><span>Shipment links seen</span><strong>${lead.shipments ? fmtInt(lead.shipments) : "Not listed"}</strong></div>
      <div class="fact"><span>Contact source</span><strong>${esc(lead.contact_source)}</strong></div>
      <div class="fact"><span>Source</span><strong>${esc(lead.source)}</strong></div>
    </div>
  </div>`;
}

function pipelinePanelHtml(lead, entry) {
  return `<div class="subpanel">
    <p class="subpanel-title">Track this lead</p>
    <div class="pipeline-form">
      <div class="two-col">
        <label class="field"><span>Status</span>
          <select id="pipeline-status">${statusOptions(entry.status)}</select>
        </label>
        <label class="field"><span>Follow-up date</span>
          <input id="pipeline-followup" type="date" value="${esc(entry.follow_up)}">
        </label>
      </div>
      <label class="field"><span>Notes</span>
        <textarea id="pipeline-notes" maxlength="5000" placeholder="Price sent, sample status, next step...">${esc(entry.notes)}</textarea>
      </label>
      <div class="form-foot">
        <span class="saved-note" id="pipeline-updated">${entry.updated_at ? `Last saved ${esc(fmtUpdated(entry.updated_at))}` : "No updates saved yet."}</span>
        <button class="btn btn-primary btn-sm" type="button" data-action="save-pipeline" data-id="${esc(lead.id)}">${icon("check")} Save update</button>
      </div>
    </div>
  </div>`;
}

function productsHtml(lead) {
  return lead.products.map((product) => {
    const bits = [];
    if (product.hs) bits.push(`HS ${product.hs}`);
    if (product.total_importers) bits.push(`${fmtInt(product.total_importers)} U.S. importers in this HS code`);
    if (product.shipments) bits.push(`${fmtInt(product.shipments)} shipment links seen`);
    if (!product.hs) bits.push("Spices Board buyer list");
    const incumbents = product.incumbents || [];
    const incumbentHtml = incumbents.length
      ? `<div class="incumbent-row"><span>Suppliers seen:</span>${incumbents.slice(0, 5).map((item) =>
          `<span class="incumbent">${esc(item.supplier)}${item.shipments ? ` (${fmtInt(item.shipments)})` : ""}</span>`
        ).join("")}${incumbents.length > 5 ? `<span class="incumbent">+${incumbents.length - 5} more</span>` : ""}</div>`
      : "";
    return `<div class="product-entry">
      <div class="product-entry-head">
        <span class="pill hs">${product.hs ? `HS ${esc(product.hs)}` : "GENERAL"}</span>
        <h4>${esc(product.product)}</h4>
        <span class="priority priority-${esc(product.tier)}" title="Priority ${esc(product.tier)}">${esc(product.tier)}</span>
      </div>
      ${bits.length ? `<p class="product-meta">${esc(bits.join(" · "))}</p>` : ""}
      <p class="product-angle">${esc(product.angle)}</p>
      ${incumbentHtml}
    </div>`;
  }).join("");
}

function composerHtml(lead) {
  const templates = Object.values(state.catalog.templates);
  const options = templates.map((template) =>
    `<option value="${esc(template.key)}" ${template.key === state.composer.template ? "selected" : ""}>${esc(template.label)}</option>`
  ).join("");
  const noEmail = !(lead.emails || []).length;
  return `<div class="composer">
    <div class="section-head">
      <h3>Offer email</h3>
      <span class="section-note">Editable draft. The app does not send it.</span>
    </div>
    ${noEmail ? `<p class="composer-note">This buyer has no public email in our data yet. Copy the draft, or use the search links above to find a buying contact.</p>` : ""}
    <div class="two-col">
      <label class="field"><span>Offer template</span>
        <select id="composer-template">${options}</select>
      </label>
      <label class="field"><span>Subject idea</span>
        <select id="composer-subject-idea"><option value="">Write your own</option></select>
      </label>
    </div>
    <label class="field"><span>Subject</span>
      <input id="composer-subject" type="text" value="${esc(state.composer.subject)}">
    </label>
    <label class="field"><span>Email body</span>
      <textarea id="composer-body" spellcheck="true">${esc(state.composer.body)}</textarea>
    </label>
    <div class="composer-actions">
      <a class="btn btn-amber btn-sm ${noEmail ? "disabled" : ""}" id="composer-mailto" href="#" ${noEmail ? 'aria-disabled="true"' : ""}>${icon("mail")} Open in mail app</a>
      <button class="btn btn-outline btn-sm" type="button" data-action="copy-composer">${icon("copy")} Copy email</button>
    </div>
    <p class="composer-help">Replace the remaining [brackets] with your real specs, price, MOQ and company details before you send. Copy the text or open it in your own mail app.</p>
  </div>`;
}

function modalHtml(lead) {
  const entry = entryFor(lead.id);
  const sources = (lead.sources || []).map((source) => {
    const url = safeUrl(source.url);
    if (!url) return "";
    return `<a href="${esc(url)}" target="_blank" rel="noopener noreferrer">${icon("external")} ${esc(source.label)}</a>`;
  }).join("");

  return `<div class="modal-card">
    <div class="modal-head">
      <div class="modal-head-main">
        <div class="modal-badges">
          <span class="priority priority-${esc(lead.priority)}">Priority ${esc(lead.priority)}</span>
          <span class="pill">${esc(lead.country)}</span>
          <span class="status-badge ${statusClass(entry.status)}" id="modal-status-badge">${esc(entry.status)}</span>
        </div>
        <h2 id="modal-title">${esc(lead.company)}</h2>
        <p>${esc(lead.buyer_type)}</p>
      </div>
      <button class="modal-close" type="button" data-action="close-modal" aria-label="Close buyer profile">${icon("close")}</button>
    </div>
    <div class="modal-body">
      <div class="modal-summary">
        ${contactPanelHtml(lead)}
        ${pipelinePanelHtml(lead, entry)}
      </div>
      <section>
        <div class="section-head">
          <h3>Why this buyer</h3>
          <span class="section-note">Products, suppliers seen and the pitch angle.</span>
        </div>
        ${productsHtml(lead)}
      </section>
      ${composerHtml(lead)}
      <section>
        <div class="section-head"><h3>Sources</h3></div>
        <div class="sources-list-modal">${sources}</div>
      </section>
      <p class="data-warning">Data note: ${esc(state.catalog.meta.data_note)} A lead is a company that looks like a buyer in public data, not a confirmed buyer. Verify the contact, product fit and supplier link before you write.</p>
    </div>
  </div>`;
}

function openLead(id) {
  const lead = state.leadMap.get(id);
  if (!lead) return;
  state.activeLeadId = id;
  state.composer = buildComposer(lead, defaultTemplate(lead));
  const modal = $("#lead-modal");
  modal.innerHTML = modalHtml(lead);
  if (!modal.open) modal.showModal();
  document.body.classList.add("modal-open");
  fillComposerInputs();
  const body = $(".modal-body", modal);
  if (body) body.scrollTop = 0;
}

function closeModal() {
  const modal = $("#lead-modal");
  // Clear state at once; some browsers fire the dialog close event late.
  document.body.classList.remove("modal-open");
  state.activeLeadId = null;
  if (modal.open) modal.close();
}

function updateMailto() {
  const lead = activeLead();
  const link = $("#composer-mailto");
  if (!lead || !link) return;
  const email = (lead.emails || [])[0];
  if (email) {
    link.href = `mailto:${encodeURI(email)}?subject=${encodeURIComponent(state.composer.subject || "")}&body=${encodeURIComponent(state.composer.body || "")}`;
    link.classList.remove("disabled");
    link.removeAttribute("aria-disabled");
  } else {
    link.href = "#";
    link.classList.add("disabled");
    link.setAttribute("aria-disabled", "true");
  }
}

function fillComposerInputs() {
  const lead = activeLead();
  if (!lead) return;
  const subject = $("#composer-subject");
  const body = $("#composer-body");
  if (subject) subject.value = state.composer.subject;
  if (body) body.value = state.composer.body;

  const template = state.catalog.templates[state.composer.template];
  const idea = $("#composer-subject-idea");
  if (idea && template) {
    idea.innerHTML = `<option value="">Write your own</option>` +
      (template.subjects || []).map((raw, index) =>
        `<option value="${index}">${esc(personalise(raw, lead, template.key, true))}</option>`
      ).join("");
    idea.value = "";
  }
  updateMailto();
}

function onTemplateChange(key) {
  const lead = activeLead();
  if (!lead || !state.catalog.templates[key]) return;
  state.composer = buildComposer(lead, key);
  fillComposerInputs();
}

function onSubjectIdeaChange(value) {
  if (value === "") return;
  const lead = activeLead();
  if (!lead) return;
  const template = state.catalog.templates[state.composer.template];
  const raw = template && (template.subjects || [])[Number(value)];
  if (raw === undefined) return;
  state.composer.subject = personalise(raw, lead, state.composer.template, true);
  const subject = $("#composer-subject");
  if (subject) subject.value = state.composer.subject;
  updateMailto();
}

async function copyText(text, okMessage) {
  let copied = false;
  if (navigator.clipboard && window.isSecureContext) {
    try {
      await navigator.clipboard.writeText(text);
      copied = true;
    } catch (_) {
      copied = false;
    }
  }
  if (!copied) {
    try {
      const area = document.createElement("textarea");
      area.value = text;
      area.setAttribute("readonly", "");
      area.style.position = "fixed";
      area.style.top = "-1000px";
      area.style.opacity = "0";
      document.body.appendChild(area);
      area.focus();
      area.select();
      copied = document.execCommand("copy");
      area.remove();
    } catch (_) {
      copied = false;
    }
  }
  if (copied) {
    showToast(okMessage || "Copied");
    return true;
  }
  showToast("Copy failed. Select the text and copy it manually.", "error");
  return false;
}

async function copyComposer() {
  const text = `Subject: ${state.composer.subject}\n\n${state.composer.body}`;
  const copied = await copyText(text, "Email copied");
  if (!copied) {
    // If the browser blocks the clipboard, select the draft so Ctrl+C works.
    const body = $("#composer-body");
    if (body) {
      body.focus();
      body.select();
      showToast("Clipboard blocked. Draft selected: press Ctrl+C to copy.", "error");
    }
  }
}

async function savePipeline(leadId) {
  const statusEl = $("#pipeline-status");
  const followEl = $("#pipeline-followup");
  const notesEl = $("#pipeline-notes");
  if (!statusEl) return;
  const payload = {
    status: statusEl.value,
    follow_up: followEl ? followEl.value : "",
    notes: notesEl ? notesEl.value : "",
  };
  const button = document.querySelector('[data-action="save-pipeline"]');
  const buttonHtml = `${icon("check")} Save update`;
  if (button) {
    button.disabled = true;
    button.textContent = "Saving…";
  }
  try {
    const res = await fetch(`/api/pipeline/${encodeURIComponent(leadId)}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    let data = {};
    try { data = await res.json(); } catch (_) { /* ignore */ }
    if (!res.ok) throw new Error(data.error || "Could not save the update.");
    state.pipeline[leadId] = data.entry || { ...payload, updated_at: "" };
    const entry = entryFor(leadId);
    const badge = $("#modal-status-badge");
    if (badge) {
      badge.className = `status-badge ${statusClass(entry.status)}`;
      badge.textContent = entry.status;
    }
    const updated = $("#pipeline-updated");
    if (updated) updated.textContent = entry.updated_at ? `Last saved ${fmtUpdated(entry.updated_at)}` : "Saved";
    if (button) {
      button.disabled = false;
      button.innerHTML = buttonHtml;
    }
    renderActiveView();
    showToast("Pipeline updated");
  } catch (error) {
    if (button) {
      button.disabled = false;
      button.innerHTML = buttonHtml;
    }
    showToast(error.message || "Could not save the update.", "error");
  }
}

document.addEventListener("DOMContentLoaded", init);
