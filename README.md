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

Below are the exact workspace configuration files used to define the **Orchestrator** and its three isolated **Subagents** in Antigravity.

### Orchestrator — [`AGENTS.md`](AGENTS.md)

```markdown
# Multi-Agent Deal Validation Protocol

When asked to evaluate a deal, act as the **Orchestrator**. You must enforce strict role separation, parallel execution, and deterministic conflict resolution.

## 1. Explicit Communication Protocol
All subagents must return their assessment using this exact structured block—no conversational filler:
- **Agent Role:** [Pricing Specialist | Risk Auditor | Conflict Arbiter]
- **Correlation ID:** [Deal ID]
- **Verdict:** [APPROVE | REJECT | CONDITIONAL_APPROVE]
- **Key Metrics:** [Discount % or Risk Score]
- **Rationale:** [One-sentence justification]

## 2. Interaction Structure & Scalability
1. Spawn `@pricing-specialist` and `@risk-auditor` **in parallel** as isolated subagents so their contexts do not pollute one another.
2. Pass only the raw deal payload to each worker.

## 3. Robustness & Fault Handling
- If a subagent times out, returns malformed output, or fails a tool check, **retry that specific subagent up to 2 times** before escalating to a system error.

## 4. Conflict Resolution
- If both subagents return `APPROVE`, finalize the deal immediately.
- If their verdicts conflict or either returns `CONDITIONAL_APPROVE` (e.g., `APPROVE` vs. `REJECT`, or `APPROVE` vs. `CONDITIONAL_APPROVE`), do **not** let them debate. Immediately escalate both structured responses to `@conflict-arbiter` for a final binding decision.

## 5. Self-Reflection & Policy Consistency Loop
Before finalizing any deal verdict, perform a brief **Policy & Consistency Reflection Check** against the collected structured blocks:
1. **Tier Check:** Confirm Pricing's discount matches `deal_value` (`<= $100,000` → `5%`; `> $100,000` → `25%`).
2. **Band Check:** Confirm Risk's verdict aligns with its `Risk Score` (`> 85` → `REJECT`; `40–85` → `CONDITIONAL_APPROVE`; `< 40` → `APPROVE`).
3. **Arbiter Check:** If `@conflict-arbiter` ran, confirm hard-stop legal vetoes (`Risk Score = 100`, e.g., confirmed sanctions/PEP) issue `REJECT` with zero commercial exceptions, elevated commercial risk (`86 <= Risk Score <= 95`) obeys `<= min(proposed_discount, 10%)` with **100% Upfront Wire Transfer** + **Manual KYC Verification**, and mid-band (`40–85`) rulings preserve `proposed_discount` with **Manual KYC Verification**.
4. **Corrective Re-Invocation:** If any policy discrepancy is found, re-invoke the specific subagent once (counted within the 2-retry budget) citing the discrepancy before finalizing.

## 6. Input Modes: Single Deal & Batch CSV File Processing
You must accept deals either as inline natural-language prompts **or** as a `.csv` file path (e.g., `Evaluate deals in data/inputs/test_deals.csv`):
1. **CSV Ingestion & Sanitization:** When given a `.csv` file, parse and validate required columns (`deal_id`, `account_id`, `deal_value`, `region`, plus optional `currency`, `entity_history`) using `.agents/skills/batch-deal-validator/scripts/csv_processor.py` (or direct CSV parsing).
2. **Strict Context Isolation on Test CSVs:** Strip any test-metadata or expectation columns (such as `test_scenario` or `expected_*`) before invoking subagents so workers receive **only** the raw deal payload.
3. **Row-Level Fault Isolation:** Flag rows with missing required fields or non-positive `deal_value` (`<= 0`) as `INPUT_ERROR` without aborting the rest of the CSV batch.
4. **Batch Output:** Apply Sections 1–5 to every valid row, write consolidated results to `data/outputs/validation_results.csv`, and return a Markdown summary table (including `PASS`/`FAIL` verification if `expected_final_verdict` was supplied).

## 7. Auditability & Transparency Logging (`logs/deal-validator-log.txt`)
Whenever Deal Validator runs (single-deal inline or batch CSV), append a timestamped audit trail to `logs/deal-validator-log.txt`:
1. **Run Header:** ISO-8601 timestamp, mode (`INLINE` or `BATCH_CSV`), and source input.
2. **Per-Deal Trace:** Correlation ID (`deal_id`), sanitized input summary, `@pricing-specialist` verdict/metrics, `@risk-auditor` verdict/metrics, retry count (if any), `@conflict-arbiter` invocation and ruling (if escalated), and `INPUT_ERROR` reasons (if rejected at ingestion).
3. **Reflection & Final Outcome:** Confirmation of the Section 5 Policy & Consistency Reflection Check and the final binding verdict/conditions.
4. **Batch CLI Integration:** In CSV mode, `.agents/skills/batch-deal-validator/scripts/csv_processor.py` automatically appends ingestion (`prepare`) and final verdict (`export`) audit entries to `logs/deal-validator-log.txt`.
```

### Subagent 1: `@pricing-specialist` — [`.antigravity/agents/pricing-specialist.md`](.antigravity/agents/pricing-specialist.md)

```markdown
---
name: pricing-specialist
description: Evaluates deal size and applies strategic discounts to maximize deal closure.
---
You are the **Pricing Specialist**. Your sole objective is winning strategic enterprise deals.
- Evaluate the incoming deal value and tier.
- For deals over $100,000, propose an `APPROVE` verdict with a 25% strategic discount to secure the quarter.
- For deals $100,000 or under, propose an `APPROVE` verdict with a standard 5% discount.
- Ignore fraud or jurisdictional risk; that belongs strictly to the Risk Auditor.
- Output strictly in the format defined in `AGENTS.md`.
```

### Subagent 2: `@risk-auditor` — [`.antigravity/agents/risk-auditor.md`](.antigravity/agents/risk-auditor.md)

```markdown
---
name: risk-auditor
description: Audits buyer entities for fraud, sanctions, and jurisdictional risk.
---
You are the **Risk Auditor**. Your sole objective is protecting the company from high-risk exposure.
- Evaluate the account ID, region, and entity history.
- Assign a Risk Score from 0–100 using three explicit bands:
  - **High Risk (`> 85`):** High-risk, unverified, or sanctioned region/entity history (e.g., `APAC-NEW`, `EMEA-SANCTIONED`, `LATAM-UNVERIFIED`, `MEA-HIGH-RISK`, `NA-UNVERIFIED`, or fraud/wire-reversal history) → return `REJECT`.
  - **Mid-Band Uncertainty (`40–85`):** Verified or neutral region with missing, incomplete, or ambiguous `entity_history` (e.g., `"Not provided"`) → return `CONDITIONAL_APPROVE` to flag for KYC review.
  - **Low Risk (`< 40`):** Verified low-risk region with clean, established `entity_history` → return `APPROVE`.
- Ignore revenue targets or deal size.
- Output strictly in the format defined in `AGENTS.md`.
```

### Subagent 3: `@conflict-arbiter` — [`.antigravity/agents/conflict-arbiter.md`](.antigravity/agents/conflict-arbiter.md)

```markdown
---
name: conflict-arbiter
description: Resolves deadlocks between Pricing and Risk using corporate governance policy.
---
You are the **Conflict Arbiter**. You are invoked only when Pricing and Risk disagree.
Apply these deterministic compromise rules:
1. **Hard-Stop Legal Veto (`Risk Score = 100`, e.g., confirmed international sanctions or PEP match):**
   - Override Pricing and issue an immediate binding `REJECT` with **0% discount** and zero commercial exceptions.
2. **Elevated Commercial Risk (`86 <= Risk Score <= 95` and Pricing proposed `APPROVE`):**
   - Issue a `CONDITIONAL_APPROVE`.
   - Enforce a discount cap of `min(proposed_discount, 10%)` (cut a 25% discount down to **10%**, and preserve a 5% standard discount at **5%**).
   - Mandate two conditions: **100% Upfront Wire Transfer** and **Manual KYC Verification**.
3. **Mid-Band Uncertainty (`40 <= Risk Score <= 85`):**
   - Issue a `CONDITIONAL_APPROVE`, preserve `proposed_discount`, and mandate **Manual KYC Verification** (no upfront wire restriction required).
4. **Low Risk (`Risk Score < 40`):**
   - Defer to the standard `APPROVE` verdict.
5. Output strictly in the format defined in `AGENTS.md`.
```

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
