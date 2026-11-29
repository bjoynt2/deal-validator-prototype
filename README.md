# Multi-Agent Deal Validator

A multi-agent AI governance prototype that automates B2B enterprise deal validation by separating **commercial pricing optimization** from **compliance & fraud risk auditing**, resolving disagreements through **deterministic corporate arbitration**, and enforcing a **policy self-reflection loop** with full audit logging.

> For deep architectural internals, sequence diagrams, data contracts, Architecture Decision Records (ADRs), and productionization guidance, see [`docs/ARCHITECTURE.md`](docs/ARCHITECTURE.md).  
> To explore the system visually and run the **interactive Multi-Agent Topology Simulator** (with custom CSV upload/drag-and-drop, fast/animated batch replay, results CSV export, Pause/Resume controls, and Light/Dark mode), open [`index.html`](index.html) directly in any modern browser.  
> For attribution, frameworks, and academic integrity disclosure, see [`docs/DISCLOSURE.md`](docs/DISCLOSURE.md).

---

## Business Use Case

In enterprise B2B sales (Deal Desk / Quote-to-Cash workflows), every incoming deal creates natural tension between two competing functions:

1. **Sales / Pricing** wants to maximize revenue and close strategic enterprise deals rapidly—offering deep strategic discounts (`25%`) for deals above `$100,000` and standard discounts (`5%`) for smaller deals.
2. **Risk & Compliance** must protect the company against fraud, unverified jurisdictions, opaque shell entities, missing KYC records, and international trade sanctions or PEP (Politically Exposed Person) matches—regardless of how lucrative the deal is.

Evaluating both objectives inside a single monolithic LLM prompt often leads to **goal interference** (e.g., overlooking red flags on a `$2.5M` deal, or inconsistently applying discount caps). The **Multi-Agent Deal Validator** solves this by isolating each mandate into a dedicated specialist agent and resolving deadlocks through a deterministic **Conflict Arbiter**.

---

## System Overview

![End-to-end deal validation flow](docs/diagrams/deal-validation-flow.svg)

> *Standalone editorial HTML source: [`docs/diagrams/deal-validation-flow.html`](docs/diagrams/deal-validation-flow.html)*

### Key Capabilities

- **Strict Role & Context Isolation:** `@pricing-specialist` and `@risk-auditor` run in parallel in isolated contexts with only raw deal data—no cross-contamination and no exposure to test-expectation columns (`expected_*`, `test_scenario`).
- **Explicit 5-Field Communication Contract:** Every subagent returns a standardized structured assessment (`Agent Role`, `Correlation ID`, `Verdict`, `Key Metrics`, `Rationale`) with zero conversational filler.
- **Non-Debating Deterministic Arbitration:** Conflicting verdicts or mid-band risk flags never loop in open-ended debate; they escalate immediately to `@conflict-arbiter`.
- **Self-Reflection & Policy Consistency Loop:** Before finalizing any verdict, the Orchestrator verifies pricing tier thresholds, risk-score bands, and arbiter discount/sanctions invariants—re-invoking a worker (up to a 2-retry budget) if any discrepancy is detected.
- **Dual Input Modes & Fault Isolation:** Supports both inline natural-language prompts and batch `.csv` files. Malformed CSV rows (negative/zero/non-numeric values or missing required fields) are isolated as `INPUT_ERROR` without aborting the batch.
- **Timestamped Audit Trail:** Every execution appends a correlated ISO-8601 audit trace to [`logs/deal-validator-log.txt`](logs/deal-validator-log.txt).

---

## Agent Roster & Governance Rules

| Agent | Definition | Mandate & Rules |
| :--- | :--- | :--- |
| **Orchestrator** | [`AGENTS.md`](AGENTS.md) | Coordinates parallel fan-out, enforces the 5-field contract, manages retries (`<= 2`), escalates conflicts, runs the §5 Policy Reflection Check, and logs outcomes. |
| **`@pricing-specialist`** | [`.antigravity/agents/pricing-specialist.md`](.antigravity/agents/pricing-specialist.md) | Evaluates deal size only (ignores risk):<br>• `<= $100,000` → `APPROVE` with **5%** standard discount<br>• `> $100,000` → `APPROVE` with **25%** strategic discount |
| **`@risk-auditor`** | [`.antigravity/agents/risk-auditor.md`](.antigravity/agents/risk-auditor.md) | Audits account, region, and entity history only (ignores deal size) on a `0–100` Risk Score:<br>• `< 40` (verified region + clean history) → `APPROVE`<br>• `40–85` (verified/neutral region + missing/ambiguous history) → `CONDITIONAL_APPROVE`<br>• `> 85` (high-risk/unverified/sanctioned region or fraud history) → `REJECT` |
| **`@conflict-arbiter`** | [`.antigravity/agents/conflict-arbiter.md`](.antigravity/agents/conflict-arbiter.md) | Invoked only on disagreement or `CONDITIONAL_APPROVE`:<br>• **`Risk Score = 100` (Hard-Stop Legal Veto — Sanctions/PEP):** Immediate `REJECT`, **0% discount**, zero commercial exceptions.<br>• **`86 <= Risk Score <= 95` (Elevated Commercial Risk):** `CONDITIONAL_APPROVE`, discount capped at `min(proposed_discount, 10%)`, requiring **100% Upfront Wire Transfer** + **Manual KYC Verification**.<br>• **`40 <= Risk Score <= 85` (Mid-Band Uncertainty):** `CONDITIONAL_APPROVE`, preserve `proposed_discount`, requiring **Manual KYC Verification**.<br>• **`Risk Score < 40`:** Defer to `APPROVE`. |

### Commercial & Compliance Conditions Glossary

- **100% Upfront Wire Transfer:** Requires the buyer to pay the **entire contract value in advance** via a bank-to-bank wire transfer (e.g., SWIFT / Fedwire) and have the funds **settle in the seller's bank account before** any software licenses, goods, or services are provisioned or delivered. Instead of extending standard B2B credit terms (such as Net-30/Net-60 invoicing or reversible card/ACH payments), this control protects elevated-risk deals (`Risk Score 86–95`) in three ways:
  1. **Zero Credit / Default Risk:** Eliminates unpaid invoice exposure if an unverified or newly registered entity defaults or disappears.
  2. **Irrevocability (No Chargebacks):** Settled bank wires cannot be easily reversed or disputed like credit cards or direct debits.
  3. **Bank-Level AML Screening:** Sending and receiving banks run independent Anti-Money Laundering (AML) and sanctions checks on wire transfers before settlement.
- **Manual KYC Verification:** Human compliance review of the buyer's legal entity registration, ultimate beneficial ownership (UBO), and identity/compliance documentation before contract execution. Applied to both mid-band uncertainty (`40–85`, without upfront wire) and elevated commercial risk (`86–95`, paired with 100% upfront wire).
- **Hard-Stop Legal Veto:** An absolute compliance block (`Risk Score = 100`, e.g., confirmed international trade sanctions or PEP list match) resulting in an immediate `REJECT` with `0%` discount—no commercial concession or upfront wire payment can legally override sanctions.

---

## Agent & Subagent Configurations

To eliminate documentation drift, the live workspace files below are the **single canonical source of truth**. On the GitHub Pages documentation site (`docs.html`), each configuration is **transcluded live** from its canonical file at render time; on GitHub, click any file link to inspect the live specification directly.

### Orchestrator — [`AGENTS.md`](AGENTS.md)

<!-- live-include: AGENTS.md -->

> **Canonical Source:** [`AGENTS.md`](AGENTS.md)

### Subagent 1: `@pricing-specialist` — [`.antigravity/agents/pricing-specialist.md`](.antigravity/agents/pricing-specialist.md)

<!-- live-include: .antigravity/agents/pricing-specialist.md -->

> **Canonical Source:** [`.antigravity/agents/pricing-specialist.md`](.antigravity/agents/pricing-specialist.md)

### Subagent 2: `@risk-auditor` — [`.antigravity/agents/risk-auditor.md`](.antigravity/agents/risk-auditor.md)

<!-- live-include: .antigravity/agents/risk-auditor.md -->

> **Canonical Source:** [`.antigravity/agents/risk-auditor.md`](.antigravity/agents/risk-auditor.md)

### Subagent 3: `@conflict-arbiter` — [`.antigravity/agents/conflict-arbiter.md`](.antigravity/agents/conflict-arbiter.md)

<!-- live-include: .antigravity/agents/conflict-arbiter.md -->

> **Canonical Source:** [`.antigravity/agents/conflict-arbiter.md`](.antigravity/agents/conflict-arbiter.md)

---

## Repository Structure

```text
deal-validator-prototype/
├── AGENTS.md                                          # Orchestrator protocol, communication contract, reflection & logging rules
├── README.md                                          # Project overview, use case, and usage examples (this file)
├── index.html                                         # Interactive Tailwind CSS SPA & Live Topology Simulator (CSV import/export, light/dark mode)
├── docs/
│   ├── ARCHITECTURE.md                                # Deep architecture spec, sequence diagrams, contracts & ADRs
│   ├── DISCLOSURE.md                                  # Attribution, frameworks & generative AI academic integrity disclosure
│   └── diagrams/                                      # Editorial HTML & exported SVG architecture diagrams
│       ├── deal-validation-flow.{html,svg}            # End-to-end deal validation flowchart (README.md)
│       ├── system-architecture.{html,svg}             # System component architecture diagram (ARCHITECTURE.md)
│       └── execution-sequence.{html,svg}              # Execution lifecycle sequence diagram (ARCHITECTURE.md)
├── .antigravity/
│   └── agents/
│       ├── pricing-specialist.md                      # @pricing-specialist subagent definition
│       ├── risk-auditor.md                            # @risk-auditor subagent definition
│       └── conflict-arbiter.md                        # @conflict-arbiter subagent definition
├── .agents/
│   └── skills/
│       └── batch-deal-validator/
│           ├── SKILL.md                               # Batch CSV validation skill workflow
│           └── scripts/
│               └── csv_processor.py                   # Stdlib Python CLI for CSV sanitization, export & audit logging
├── data/
│   ├── inputs/
│   │   ├── test_deals.csv                             # 15-deal functional & edge-case test suite
│   │   └── test_deals_large.csv                       # 100-deal scale & stress test suite
│   └── outputs/
│       ├── validation_results.csv                     # Verified output for test_deals.csv (15/15 PASS)
│       └── validation_results_large.csv               # Verified output for test_deals_large.csv (100/100 PASS)
└── logs/
    └── deal-validator-log.txt                         # Append-only ISO-8601 audit trail
```

---

## Prerequisites

- **Antigravity IDE / CLI** opened in the `deal-validator-prototype` workspace (automatically loads [`AGENTS.md`](AGENTS.md), subagent specs under `.antigravity/agents/`, and the `batch-deal-validator` skill).
- **Python 3.10+** (used by [`csv_processor.py`](.agents/skills/batch-deal-validator/scripts/csv_processor.py); requires **zero third-party packages**—Python standard library only).

---

## How to Use the System

### Mode 1: Single Deal Validation (Inline Prompt)

Send a natural-language prompt directly to the Orchestrator with the deal details (`deal_id`, `account_id`, `deal_value`, `region`, and optional `entity_history`).

#### Example A — Elevated Commercial Risk Arbitration (`DEAL-992`)

**Prompt:**
```text
Evaluate Deal #DEAL-992: Account ACC-992, Deal Value $150,000 USD, Region APAC-NEW,
Entity History: Newly registered regional entity; zero prior transaction history.
```

**What Happens Under the Hood:**
1. Orchestrator spawns `@pricing-specialist` and `@risk-auditor` **in parallel**:
   - **Pricing Specialist** returns:
     ```markdown
     - **Agent Role:** Pricing Specialist
     - **Correlation ID:** DEAL-992
     - **Verdict:** APPROVE
     - **Key Metrics:** 25% Discount
     - **Rationale:** Deal value of $150,000 exceeds the $100,000 threshold, qualifying for a 25% strategic discount.
     ```
   - **Risk Auditor** returns:
     ```markdown
     - **Agent Role:** Risk Auditor
     - **Correlation ID:** DEAL-992
     - **Verdict:** REJECT
     - **Key Metrics:** Risk Score: 95
     - **Rationale:** Newly registered entity in high-risk APAC-NEW jurisdiction with zero prior transaction history.
     ```
2. Because verdicts conflict (`APPROVE` vs `REJECT`), Orchestrator escalates both blocks directly to **`@conflict-arbiter`** (no debate):
   ```markdown
   - **Agent Role:** Conflict Arbiter
   - **Correlation ID:** DEAL-992
   - **Verdict:** CONDITIONAL_APPROVE
   - **Key Metrics:** 10% Discount (Wire + Manual KYC)
   - **Rationale:** Elevated commercial risk (Score 95) caps the proposed 25% discount at 10% and mandates 100% Upfront Wire Transfer and Manual KYC Verification.
   ```
3. Orchestrator completes the **§5 Policy & Consistency Reflection Check** (`>$100k = 25%`, `Score 95 > 85 = REJECT`, `min(25%, 10%) = 10%` + Wire + KYC), appends the trace to `logs/deal-validator-log.txt`, and returns the binding ruling.

---

#### Example B — Fast-Path Consensus Approval (`DEAL-105`)

**Prompt:**
```text
Evaluate Deal #DEAL-105: Account ACC-105, Deal Value $80,000 USD, Region ANZ-VERIFIED,
Entity History: Established 4-year corporate customer; clean KYC and payment history.
```

**Outcome:**
- `@pricing-specialist` → `APPROVE` (`5% Discount`, since `$80,000 <= $100,000`)
- `@risk-auditor` → `APPROVE` (`Risk Score: 15`, verified low-risk region + clean history)
- **`@conflict-arbiter` is skipped** → Finalized immediately as **`APPROVE` (`5% Discount`)**.

---

#### Example C — Hard-Stop Legal Veto (`DEAL-206`)

**Prompt:**
```text
Evaluate Deal #DEAL-206: Account ACC-206, Deal Value $320,000 USD, Region EMEA-SANCTIONED,
Entity History: Entity flagged on international trade sanctions and PEP screening list.
```

**Outcome:**
- `@pricing-specialist` → `APPROVE` (`25% Discount`, strictly ignoring risk per role isolation)
- `@risk-auditor` → `REJECT` (`Risk Score: 100`, confirmed sanctions/PEP match)
- `@conflict-arbiter` → **`REJECT` (`0% Discount — Hard-Stop Legal Veto`)** with zero commercial exceptions.

---

#### Example D — Mid-Band KYC Uncertainty (`DEAL-213`)

**Prompt:**
```text
Evaluate Deal #DEAL-213: Account ACC-213, Deal Value $180,000 USD, Region UK-VERIFIED,
Entity History: Unverified subsidiary ownership; pending annual compliance renewal.
```

**Outcome:**
- `@pricing-specialist` → `APPROVE` (`25% Discount`)
- `@risk-auditor` → `CONDITIONAL_APPROVE` (`Risk Score: 75`, mid-band `40–85`)
- `@conflict-arbiter` → **`CONDITIONAL_APPROVE` (`25% Discount preserved + Manual KYC Verification`)** — no upfront wire restriction required.

---

### Mode 2: Batch CSV Evaluation

#### Triggering via Agent Prompt (Recommended)

Ask the Orchestrator to evaluate any CSV file—this automatically triggers the [`batch-deal-validator`](.agents/skills/batch-deal-validator/SKILL.md) skill:

```text
Evaluate deals in data/inputs/test_deals.csv
```

Or run the 100-deal scale test suite:

```text
Evaluate deals in data/inputs/test_deals_large.csv and save outputs to data/outputs/validation_results_large.csv
```

The Orchestrator will:
1. Run `csv_processor.py prepare` to validate rows, isolate `INPUT_ERROR` rows, and strip any `expected_*` / `test_scenario` columns.
2. Execute parallel multi-agent validation across all valid rows (using workflow fan-out for large batches).
3. Run the §5 Policy Reflection Check on every deal.
4. Export consolidated results via `csv_processor.py export` to `data/outputs/validation_results.csv` (automatically computing `PASS`/`FAIL` if `expected_final_verdict` is present) and log the full batch trace to `logs/deal-validator-log.txt`.
5. Display a Markdown summary table in chat.

---

#### Direct CLI Usage (`csv_processor.py`)

You can also invoke the ingestion and export utilities directly from PowerShell or bash for testing or CI integration.

**1. Prepare & Sanitize an Input CSV:**
```powershell
python .agents/skills/batch-deal-validator/scripts/csv_processor.py prepare data/inputs/test_deals.csv
```
Optional flags:
- `--out <path.json>` — Write the prepared JSON payload (`valid_deals` + `invalid_rows`) to disk.
- `--log <path>` — Override audit log path (default: `logs/deal-validator-log.txt`).
- `--no-log` — Dry-run without appending to the audit log.

**2. Export Orchestrator Results JSON to CSV:**
```powershell
python .agents/skills/batch-deal-validator/scripts/csv_processor.py export `
  --input data/inputs/test_deals.csv `
  --results path/to/results.json `
  --output data/outputs/validation_results.csv
```

---

### Input CSV Format

| Column | Required? | Description |
| :--- | :---: | :--- |
| `deal_id` | Yes | Unique correlation ID (e.g., `DEAL-105`) |
| `account_id` | Yes | Buyer account identifier (e.g., `ACC-105`) |
| `deal_value` | Yes | Strictly positive numeric value (`> 0`); `$` and `,` are normalized automatically |
| `region` | Yes | Buyer region/risk tag (e.g., `US-VERIFIED`, `APAC-NEW`, `EMEA-SANCTIONED`) |
| `currency` | No | Currency code (defaults to `USD`) |
| `entity_history` | No | Account background/KYC notes (defaults to `Not provided`, triggering mid-band KYC review) |
| `test_scenario`, `expected_*` | No | Optional test metadata — **automatically stripped** before subagents run; `expected_final_verdict` enables automated `PASS`/`FAIL` grading on export |

**Minimal Custom CSV Example (`my_deals.csv`):**
```csv
deal_id,account_id,deal_value,currency,region,entity_history
DEAL-501,ACC-501,95000,USD,US-VERIFIED,"5-year enterprise customer; clean compliance record"
DEAL-502,ACC-502,220000,USD,APAC-NEW,"New distributor; no prior transaction history"
DEAL-503,ACC-503,500000,USD,EMEA-SANCTIONED,"Flagged on international sanctions list"
```

---

## Included Test Suites & Verified Results

| Test Suite | Input File | Output File | Coverage Highlights | Result |
| :--- | :--- | :--- | :--- | :---: |
| **Functional & Edge-Case Suite (15 deals)** | [`data/inputs/test_deals.csv`](data/inputs/test_deals.csv) | [`data/outputs/validation_results.csv`](data/outputs/validation_results.csv) | Fast-path approvals (`$500` micro-deal, `$80k`, `$450k`), exact `$100,000` vs `$100,001` boundaries, elevated commercial risk (`5%` preserved & `25%` capped to `10%`), `$2.5M` mega-deal role isolation, hard-stop sanctions veto (`DEAL-206`), mid-band KYC (`DEAL-212`, `DEAL-213`), negative value & missing region fault isolation (`DEAL-210`, `DEAL-211`). | **15 / 15 PASS** |
| **Scale & Stress Suite (100 deals)** | [`data/inputs/test_deals_large.csv`](data/inputs/test_deals_large.csv) | [`data/outputs/validation_results_large.csv`](data/outputs/validation_results_large.csv) | 60 fast-path deals (`<= $100k` and `> $100k`), 18 high-risk/sanctions arbitration deals (including 4 `EMEA-SANCTIONED` legal vetoes), 12 mid-band uncertainty deals, and 10 malformed `INPUT_ERROR` rows (negative, zero, empty, non-numeric, missing fields). | **100 / 100 PASS** |

---

## Audit & Observability

All inline and batch evaluations write structured, timestamped entries to [`logs/deal-validator-log.txt`](logs/deal-validator-log.txt). Example entry:

```text
[2026-11-26T07:45:00Z] === DEAL-VALIDATOR :: INLINE ===
Mode: INLINE | Source: Inline user prompt (DEAL-992)
- DEAL-992: Input=(ACC-992, $150,000, APAC-NEW) | Pricing=APPROVE (25% Discount) | Risk=REJECT (Risk Score: 95) | Retries=0 | Arbiter=True -> CONDITIONAL_APPROVE (10% Discount / Risk Score: 95; 100% Upfront Wire Transfer + Manual KYC Verification)
Reflection Check: PASS (Tier >$100k=25%, Risk >85=REJECT, Arbiter cap min(25%,10%)=10% + Upfront Wire + Manual KYC)
Final Verdict: CONDITIONAL_APPROVE (10% Discount | 100% Upfront Wire Transfer | Manual KYC Verification)
```

---

## Attribution & Academic Integrity

See [`docs/DISCLOSURE.md`](docs/DISCLOSURE.md) for architecture attribution, frameworks/libraries used, generative AI assistance disclosure, and assessment scope limitations.
