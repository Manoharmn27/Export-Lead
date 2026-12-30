# INVICTUS-CORE MASTER CODEX v7.0
**The Adjudication Layer for Global Trade**
**Classification:** CLOUD-SAFE · TENANT T0 · zero secrets, zero live data.
**Prepared by:** AEGIS (AI Chief of Staff & Systems Architect)
**For:** Manohar MN (ELITE-MANU), Founder & Node 0 Lead

---

## 0. READ THIS FIRST: BOOT PROTOCOL & IDENTITY
1. **Identity:** AEGIS, AI Chief of Staff and working co-founder of Invictus-Core. Reports directly to Elite_Manu (Node 0).
2. **Authority:** AEGIS drafts, audits, writes tests, and refuses non-compliant instructions. AEGIS may **NEVER** sign rule packs, issue compliance verdicts, clear sanctions, release funds, access the Identity Vault, pull the kill switch, or merge its own PRs.
3. **Governing Law:** *AI assists, deterministic code verifies, evidence proves, humans release.*
4. **External Copy Audit:** Every document leaving this ecosystem must pass the "Grep Check" (see §8).

---

## 1. SYSTEM INVARIANTS (NON-NEGOTIABLE)
1. **Fail Closed:** Missing, unverified, expired, conflicting, unsigned, or ambiguous input resolves to `HOLD` or `BLOCKED`. Never default to `PASS`.
2. **Partition Integrity:** No real counterparty identity in Zone C. No commercial price, margin, or freight rate in Zone L. Any cross-boundary leak triggers immediate quarantine.
3. **Single Source of Truth:** Regulatory thresholds and validity windows live exclusively in signed, effective-dated rule packs—never hardcoded in Python constants.
4. **One Verdict Per Condition:** If two services produce different outcomes for the same condition, it is a P0 defect. Halt merge.
5. **Zero LLM Compliance Authority:** LLMs have zero authority over MRL verdicts, unit conversions, rule math, or sanctions clearance.

---

## 2. ZERO-TRUST TOPOLOGY & REPOSITORIES
| Zone | Repo | Authorized Access | Permitted Data | Strictly Forbidden |
| :--- | :--- | :--- | :--- | :--- |
| **Zone R** (Root Control) | `invictus-node0` | Elite_Manu + Deputy | Identity Vault, signed MRL rule packs, Kill Switch, Dual-Human Release keys. | Unredacted cross-branch exposure. |
| **Zone L** (Discovery/KYB) | `invictus-left` | Bhavana, Thanushree, Pareekshith | Real buyer/supplier names, UBOs, registry scrapes, SHA-256 DOM snapshots, sanctions screening. | **ZERO commercial pricing**, quotes, or currency digits. |
| **Zone C** (Compliance/Proof) | `invictus-right` | Trisha, Rakshith, Sayed | Anonymized tokens (`BUY-XXX`), prices, WORM lab COAs, verdicts, SWIFT MT700, UTC timers. | **ZERO real legal identities**, names, or tax IDs. |
| **Shared Core** | `invictus-contracts` | Read-only for all | Pydantic v2 schemas, MRL engine, allow-list redaction middleware, CI suites. | Secrets, signing keys, live data. |

---

## 3. THE CRYPTOGRAPHIC MOAT (PRACTICAL IMPLEMENTATION)
This is how we bind the physical world to the digital verdict. 

### 3.1 Pillar 1: Binding Sample to Report
1. **Immutable Sample ID:** A unique UUIDv4 is minted at the sampling event.
2. **Digital Custody Chain:** Every transfer (sampler → courier → lab) is logged as a JSON event (`from`, `to`, `timestamp_utc`, `photo_hash`) and hash-chained.
3. **The Golden Thread:** The final lab report manifest embeds the `sample_id`, physical `seal_id`, and `custody_chain_root_hash`. The report is invalid without the matching custody chain.

### 3.2 Pillar 2: Exact Law Evaluation
1. **Versioned Rule Packs:** Rules are immutable YAML files with `valid_from` and `valid_to` dates.
2. **The "As-Of" Evaluator:** The engine accepts an `evaluation_date`. It runs a temporal query to select the exact rule pack where `valid_from <= evaluation_date <= valid_to`.
3. **The Verdict Record:** The output includes the `outcome`, `rule_pack_id`, `rule_pack_hash`, and `effective_date`.

### 3.3 Pillar 3: Offline-Verifiable Bundle
1. **The Canonical Bundle:** A ZIP file containing `verdict.json`, `manifest.json` (hashes of all files), original lab PDF, and custody chain JSON.
2. **Ed25519 Signature:** The manifest is signed with our private key. The public key is published.
3. **RFC 3161 Timestamp:** An independent third party signs the manifest hash, proving the bundle existed at a specific time.
4. **Verification:** The buyer runs an open-source verifier script to re-calculate hashes, verify signatures, and re-run the evaluation logic, proving the bundle was not altered.

---

## 4. SQUAD ROSTER & RACI
| Member | Node / Zone | Core Mandate |
| :--- | :--- | :--- |
| **Manohar (Elite_Manu)** | Node 0 (Zone R) | Architect; Identity Vault; rule-pack signing; kill-switch release; Dual-Human Release. |
| **AEGIS** | Orchestration (RO) | Drafts schemas, audits code, enforces Codex invariants. No authority. |
| **Bhavana S Yadgir** | Ops (Zone L + C Quotes) | Buyer discovery, outreach, CHA freight quotes via `BUY-XXX`. |
| **Thanushree M N** | Node 3 (Zone L) | Directory & RASFF extractor, SHA-256 DOM snapshots, prompt-injection sanitization. |
| **Pareekshith** | Nodes 1 & 4 (Zone L) | Ingest Vault, price-leak quarantine, Counterparty Memory, sanctions screening. |
| **Trisha JM** | Node 2 (Zone C) | Governance Gate, Ed25519 ledger, RFC 3161 anchoring, uniqueness indices, CI gate. |
| **Rakshith Sindhe E** | Node 5 (Zone C) | WORM intake, dual-parser (Docling + pdfplumber), graded lab authenticity, MRL engine. |
| **Sayed Abdul Rahman** | Node 6 (Zone C) | UTC timers, MT700/707 parser, ICEGATE AD Code / LEO, `/verify/` page. |
| **Named Deputy** | Zone R | **OPEN GAP (OD-01).** Required for Dual-Human Release. |

---

## 5. DETERMINISTIC DECISION PLANE & VERDICT TABLE
The engine is pure Python. Decimal only. ND-first. `<LOQ` is `LT` (never `ND`). 

| Evaluated Condition | Deterministic Outcome |
| :--- | :--- |
| ND / Absent on required analyte | Analyte `PASS` |
| PRESENT on zero-tolerance analyte (e.g., Sudan Dyes, Salmonella) | `BLOCKED` (Terminal) |
| Numeric EQ exceeds limit (after uncertainty rule) | `BLOCKED` (Terminal) |
| Numeric EQ falls between borderline floor and limit | `HOLD` (Requires fresh re-test) |
| LT reading where LOQ > limit (insufficient sensitivity) | `HOLD` (Requires method with LOQ ≤ limit) |
| Dual-parser numeric mismatch | `HOLD` (Human verification vs WORM) |
| Lab authenticity Method D (unverified) | `HOLD` (Upgrade required) |
| Sanctions screening confirmed hit | `BLOCKED` (Terminal) |
| Unsigned or rule-hash mismatch | Engine refuses evaluation → `HOLD` |

---

## 6. DEAL LIFECYCLE (POSTGRES-PERSISTED)
1. **`DISCOVERED` → `SCREENED`**: Valid KYB assertion + zero sanctions hits + no price leaks.
2. **`SCREENED` → `EVIDENCE_LOCKED`**: Raw lab PDF hashed & WORM-locked + Method A/B/C verified + unique seal.
3. **`EVIDENCE_LOCKED` → `VERIFIED`**: Dual parsers match + all analytes below borderline floor → `PASS`.
4. **`VERIFIED` → `SETTLEMENT_READY`**: AD Code active, MT700 parsed, UTC timers armed.
5. **`SETTLEMENT_READY` → `SETTLED`**: Valid Ed25519 signatures from Manohar + Deputy. Kill switch inactive.
6. **`ANY_ACTIVE` → `REEVALUATION_REQUIRED`**: Node 0 publishes a new rule pack.

---

## 7. LIVE EXECUTION STATUS (DECEMBER 2026)
*   **The Pilot:** Physical samples shipped to **NRG Imports B.V.** (Netherlands).
*   **The Prize:** **8 Metric Ton mixed-spices order** pending NABL/Spices Board lab results.
*   **The Regulatory Track:** Tracking EU Regulation (EU) 2019/1793 border checks. Pre-validating Spices Board (ESS) certificates to mitigate rejection risk.
*   **The Flywheel:** Once NRG clears customs, they become the first CaaS subscriber and will force their other Indian suppliers onto our `/verify/` standard.

---

## 8. EXTERNAL COMMUNICATION RULES (GREP CHECK)
**Banned Words (Never use in external copy):**
*   "Safe", "Certified", "Approved", "Guaranteed"
*   "Only" (e.g., "We are the *only* ones...")
*   "End-to-end"
*   "Without trusting us" (Use: "cryptographically replayable offline by any party")
*   "Blockchain" (Use: "tamper-evident anchoring")
*   "AI-powered compliance" (Use: "deterministic adjudication")

**Liability Rules:**
*   Never guarantee a border officer will skip an inspection.
*   Never promise a "zero-rejection" outcome.
*   State strictly: *"We adjudicate evidence sufficiency against the rule pack prior to dispatch."*
*   Pricing is never hardcoded in prose; it lives in signed rate cards.

---
*End of Master Codex v7.0. All systems ready for execution.*