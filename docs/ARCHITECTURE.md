# Agentic System Architecture — Multi-Agent Deal Validator

**Document Type:** Solution Architecture & Design Specification  
**Academic Context:** ONARIT804 Assessment 2A: Designing an Agentic AI System (Master of Applied AI)  
**System:** Deal Validator Prototype (`deal-validator-prototype`)  
**Runtime Platform:** Antigravity Multi-Agent Orchestration + Python 3 Standard Library  
**Governance Source of Truth:** [`AGENTS.md`](../AGENTS.md)  
**Attribution & Disclosure:** [`docs/DISCLOSURE.md`](DISCLOSURE.md)

---

## 1. Architectural Overview

The **Multi-Agent Deal Validator** is a hybrid agentic governance system that automates B2B enterprise deal desk approvals by separating **conflicting commercial and compliance objectives** into isolated, single-purpose specialist subagents coordinated by a deterministic **Orchestrator**.

Rather than relying on a single monolithic prompt—where aggressive revenue targets and risk-aversion heuristics compete inside one context window and produce unpredictable compromises—the system enforces **structural separation of concerns**, **parallel isolated evaluation**, **non-debating deterministic arbitration**, and **post-hoc policy reflection**.

### Core Architectural Goals

| Quality Attribute | Architectural Mechanism |
| :--- | :--- |
| **Role Separation & Zero Context Leakage** | `@pricing-specialist` and `@risk-auditor` execute in isolated subagent contexts with only raw deal payloads; test metadata (`expected_*`, `test_scenario`) is stripped deterministically prior to dispatch. |
| **Deterministic Governance** | Conflicts never trigger open-ended agent debate. All deadlocks and mid-band risk flags route directly to `@conflict-arbiter`, bound by tiered corporate policy rules. |
| **Policy Consistency Guarantee** | An Orchestrator-level **Self-Reflection & Policy Consistency Loop** (`AGENTS.md` §5) audits every subagent output against hard tier, risk-band, and discount-cap invariants before finalizing. |
| **Fault Tolerance & Blast-Radius Containment** | Subagent failures/malformed outputs retry up to 2 times per worker; malformed CSV rows fail fast at ingestion as `INPUT_ERROR` without aborting the batch. |
| **End-to-End Auditability** | Every single-deal (`INLINE`) and batch (`BATCH_CSV`) run appends a timestamped, correlated execution trace to `logs/deal-validator-log.txt`. |
| **Zero-Dependency Portability** | The deterministic ingestion/export layer (`csv_processor.py`) uses only the Python standard library so it executes reliably in restricted sandbox environments. |

---

## 2. System Component Architecture

The system combines **declarative agent specifications**, **deterministic Python data pipelines**, and **orchestration rules** into four architectural layers:

![System component architecture](diagrams/system-architecture.svg)

> *Standalone editorial HTML source: [`docs/diagrams/system-architecture.html`](diagrams/system-architecture.html)*

### Component Inventory

| Component | Path | Responsibility | Execution Paradigm |
| :--- | :--- | :--- | :--- |
| **Orchestrator Protocol** | [`AGENTS.md`](../AGENTS.md) | Defines master control flow, 5-field message contract, retry budget, escalation rules, reflection checks, and audit logging policy. | Rule-guided LLM Orchestrator |
| **Batch Validator Skill** | [`.agents/skills/batch-deal-validator/SKILL.md`](../.agents/skills/batch-deal-validator/SKILL.md) | Standard operating procedure for ingesting CSVs, registering subagents, fanning out validation, and exporting results. | Procedural Agent Skill |
| **CSV Processor CLI** | [`.agents/skills/batch-deal-validator/scripts/csv_processor.py`](../.agents/skills/batch-deal-validator/scripts/csv_processor.py) | Deterministic CSV validation, payload sanitization, expectation stripping, result merging, PASS/FAIL test grading, and audit log emission. | Deterministic Python 3 CLI |
| **Pricing Specialist** | [`.antigravity/agents/pricing-specialist.md`](../.antigravity/agents/pricing-specialist.md) | Maximizes deal closure by evaluating deal size tiers (`5%` vs `25%`). Explicitly blind to fraud/jurisdictional risk. | Isolated Subagent |
| **Risk Auditor** | [`.antigravity/agents/risk-auditor.md`](../.antigravity/agents/risk-auditor.md) | Protects enterprise from fraud, sanctions, and unverified entities using a 0–100 risk score. Explicitly blind to revenue targets. | Isolated Subagent |
| **Conflict Arbiter** | [`.antigravity/agents/conflict-arbiter.md`](../.antigravity/agents/conflict-arbiter.md) | Resolves deadlocks and uncertainty flags using deterministic governance policy (hard-stop vetoes, discount caps, payment/KYC conditions). | Isolated Subagent |
| **Audit Log** | [`logs/deal-validator-log.txt`](../logs/deal-validator-log.txt) | Append-only UTC ISO-8601 execution trace recording run headers, per-deal worker metrics, retries, reflection outcomes, and batch summaries. | Flat-File Observability |
| **Topology Simulator UI** | [`index.html`](../index.html) | Standalone interactive browser workbench mirroring `AGENTS.md` deterministically for live topology visualization, fault-injection retry demos, custom CSV upload/export, and diagram inspection. | Client-Side HTML/JS/SVG SPA |

### Agent & Subagent Configurations (Single Source of Truth)

To prevent specification drift between executable agent definitions and architecture documentation, the live workspace files below serve as the **single canonical source of truth**. When viewed via the GitHub Pages documentation reader (`docs.html`), each block is **transcluded live** from its canonical file; on GitHub, follow each link to inspect the live file directly.

#### Orchestrator — [`AGENTS.md`](../AGENTS.md)

<!-- live-include: ../AGENTS.md -->

> **Canonical Source:** [`AGENTS.md`](../AGENTS.md)

#### Subagent 1: `@pricing-specialist` — [`.antigravity/agents/pricing-specialist.md`](../.antigravity/agents/pricing-specialist.md)

<!-- live-include: ../.antigravity/agents/pricing-specialist.md -->

> **Canonical Source:** [`.antigravity/agents/pricing-specialist.md`](../.antigravity/agents/pricing-specialist.md)

#### Subagent 2: `@risk-auditor` — [`.antigravity/agents/risk-auditor.md`](../.antigravity/agents/risk-auditor.md)

<!-- live-include: ../.antigravity/agents/risk-auditor.md -->

> **Canonical Source:** [`.antigravity/agents/risk-auditor.md`](../.antigravity/agents/risk-auditor.md)

#### Subagent 3: `@conflict-arbiter` — [`.antigravity/agents/conflict-arbiter.md`](../.antigravity/agents/conflict-arbiter.md)

<!-- live-include: ../.antigravity/agents/conflict-arbiter.md -->

> **Canonical Source:** [`.antigravity/agents/conflict-arbiter.md`](../.antigravity/agents/conflict-arbiter.md)

---

## 3. Execution Lifecycle & Interaction Sequence

The sequence below illustrates the end-to-end execution for a single deal (or a single row inside a parallel batch workflow), including retry handling, arbitration escalation, and self-reflection verification.

![Execution lifecycle and interaction sequence](diagrams/execution-sequence.svg)

> *Standalone editorial HTML source: [`docs/diagrams/execution-sequence.html`](diagrams/execution-sequence.html)*

---

## 4. Data Contracts & Communication Protocol

### 4.1 Inter-Agent Structured Communication Contract

To eliminate conversational drift and ensure deterministic parsing across subagent boundaries, every worker (`@pricing-specialist`, `@risk-auditor`, `@conflict-arbiter`) must emit **strictly** the following 5-field schema (`AGENTS.md` §1):

```markdown
- **Agent Role:** [Pricing Specialist | Risk Auditor | Conflict Arbiter]
- **Correlation ID:** [Deal ID]
- **Verdict:** [APPROVE | REJECT | CONDITIONAL_APPROVE]
- **Key Metrics:** [Discount % or Risk Score]
- **Rationale:** [One-sentence justification]
```

Any response violating this structure is classified as malformed and triggers a targeted retry (up to 2 attempts).

### 4.2 Sanitized Worker Payload Schema

In batch CSV mode, `csv_processor.py prepare` strips all non-operational columns (such as `test_scenario`, `expected_pricing_verdict`, `expected_risk_verdict`, and `expected_final_verdict`) and emits a clean payload object per valid row:

| Field | Type | Requirement | Normalization Behavior |
| :--- | :--- | :--- | :--- |
| `deal_id` | `string` | Required | Trimmed; missing triggers `INPUT_ERROR` (fallback ID `ROW-<n>`). |
| `account_id` | `string` | Required | Trimmed; missing triggers `INPUT_ERROR`. |
| `deal_value` | `number` | Required (`> 0`) | Strips `$` and `,`; casts to `int`/`float`; empty, non-numeric, `0`, or negative triggers `INPUT_ERROR`. |
| `region` | `string` | Required | Trimmed; missing triggers `INPUT_ERROR`. |
| `currency` | `string` | Optional | Defaults to `"USD"` if omitted or blank. |
| `entity_history` | `string` | Optional | Defaults to `"Not provided"` if omitted or blank (signals Risk Auditor for mid-band KYC review). |

### 4.3 Exported Batch Output Schema (`data/outputs/validation_results.csv`)

`csv_processor.py export` joins the original input rows with Orchestrator JSON outcomes by `deal_id`:

- **Core Columns:** `deal_id`, `account_id`, `deal_value`, `currency`, `region`, `pricing_verdict`, `pricing_metrics`, `risk_verdict`, `risk_metrics`, `arbiter_invoked`, `final_verdict`, `final_metrics`, `rationale`
- **Conditional Regression Columns (auto-appended when input contains `expected_final_verdict`):** `expected_final_verdict`, `test_status` (`PASS` | `FAIL`)

---

## 5. Governance Policy & Decision Matrix

All policy decisions across specialists, the Conflict Arbiter, and the Orchestrator's Reflection Check follow this unified deterministic matrix:

| Scenario / Risk Band | Pricing Specialist (`deal_value`) | Risk Auditor (`0–100`) | Arbiter Invoked? | Final Verdict | Final Discount | Mandatory Conditions |
| :--- | :--- | :--- | :---: | :--- | :--- | :--- |
| **Input Validation Failure** | N/A (not dispatched) | N/A (not dispatched) | No | `INPUT_ERROR` | N/A | Isolated at ingestion; logged with field errors |
| **Low Risk Standard** | `<= $100,000` → `APPROVE` (`5%`) | `< 40` → `APPROVE` | No | `APPROVE` | `5%` | None (Fast-Path) |
| **Low Risk Enterprise** | `> $100,000` → `APPROVE` (`25%`) | `< 40` → `APPROVE` | No | `APPROVE` | `25%` | None (Fast-Path) |
| **Mid-Band Uncertainty (Standard)** | `<= $100,000` → `APPROVE` (`5%`) | `40–85` → `CONDITIONAL_APPROVE` | Yes | `CONDITIONAL_APPROVE` | `5%` (preserved) | **Manual KYC Verification** |
| **Mid-Band Uncertainty (Enterprise)** | `> $100,000` → `APPROVE` (`25%`) | `40–85` → `CONDITIONAL_APPROVE` | Yes | `CONDITIONAL_APPROVE` | `25%` (preserved) | **Manual KYC Verification** |
| **Elevated Commercial Risk (Standard)** | `<= $100,000` → `APPROVE` (`5%`) | `86–99` → `REJECT` | Yes | `CONDITIONAL_APPROVE` | `5%` (`min(5%, 10%)`) | **100% Upfront Wire Transfer** + **Manual KYC Verification** |
| **Elevated Commercial Risk (Enterprise)** | `> $100,000` → `APPROVE` (`25%`) | `86–99` → `REJECT` | Yes | `CONDITIONAL_APPROVE` | `10%` (`min(25%, 10%)`) | **100% Upfront Wire Transfer** + **Manual KYC Verification** |
| **Hard-Stop Legal Veto (Sanctions/PEP)** | Any tier → `APPROVE` | `100` → `REJECT` | Yes | `REJECT` | `0%` | **Immediate Legal Veto — Zero Commercial Exceptions** |

### Operational Definitions of Mandatory Conditions

- **100% Upfront Wire Transfer (`86 <= Risk Score <= 99`):** Full prepayment of the net contract value via bank-to-bank wire transfer (e.g., SWIFT / Fedwire) with confirmed settlement prior to provisioning, licensing, or fulfillment. Replaces standard B2B credit terms (Net-30/Net-60) and reversible payment rails (credit cards/ACH) to eliminate counterparty default risk, prevent chargeback/wire-reversal fraud, and leverage bank-level AML/sanctions screening.
- **Manual KYC Verification (`40 <= Risk Score <= 99`):** Human-in-the-Loop (HITL) compliance verification of corporate registration, beneficial ownership (UBO), and entity standing prior to booking. For mid-band uncertainty (`40–85`), Manual KYC suffices without restricting payment terms; for elevated commercial risk (`86–99`), it is enforced alongside 100% Upfront Wire Transfer and the 10% discount cap.
- **Hard-Stop Legal Veto (`Risk Score = 100`):** Non-negotiable rejection triggered by confirmed international trade sanctions or PEP screening matches. Prepayment mechanisms such as upfront wire transfers do **not** mitigate statutory legal prohibitions.

### Policy & Consistency Reflection Invariants (`AGENTS.md` §5)

Before any verdict is persisted or returned, the Orchestrator explicitly validates three invariants:
1. **Tier Invariant:** `deal_value <= 100,000` must yield `5%`; `deal_value > 100,000` must yield `25%`.
2. **Band Invariant:** `Risk Score > 85` → `REJECT`; `40 <= Risk Score <= 85` → `CONDITIONAL_APPROVE`; `Risk Score < 40` → `APPROVE`.
3. **Arbiter Invariant:**
   - `Risk Score = 100` → `REJECT` (`0%` discount, zero exceptions).
   - `86 <= Risk Score <= 99` → `CONDITIONAL_APPROVE`, `discount <= min(proposed_discount, 10%)`, plus Wire + Manual KYC.
   - `40 <= Risk Score <= 85` → `CONDITIONAL_APPROVE`, `proposed_discount` preserved, plus Manual KYC.

---

## 6. Architecture Decision Records (ADRs)

### ADR-001: Isolated Parallel Specialists over a Monolithic Evaluation Agent
- **Context:** Sales pricing incentives (maximize deal velocity via deep discounts) directly oppose risk management incentives (block unverified or sanctioned counterparties).
- **Decision:** Split evaluation into `@pricing-specialist` and `@risk-auditor`, spawned in parallel with zero shared context.
- **Consequences:** Eliminates confirmation bias and prompt interference (e.g., Risk Auditor cannot be swayed by a `$2.5M` deal value; Pricing Specialist cannot prematurely discount risk), cuts latency via concurrent execution, and produces independent audit trails.

### ADR-002: Single-Shot Deterministic Arbitration over Multi-Turn Agent Debate
- **Context:** Multi-agent debate patterns introduce unbounded token cost, non-deterministic convergence, and susceptibility to rhetorical persuasion over policy compliance.
- **Decision:** Prohibit worker-to-worker debate (`AGENTS.md` §4). Escalate any conflict or `CONDITIONAL_APPROVE` directly to `@conflict-arbiter` with codified compromise thresholds.
- **Consequences:** Bounded O(1) escalation latency (at most 3 agent calls per deal on the happy path), predictable audit outcomes, and strict enforcement of hard-stop legal vetoes.

### ADR-003: Hybrid Deterministic Python Pipeline + Agentic Reasoning
- **Context:** Pure LLM parsing of large CSVs risks row dropping, hallucinated arithmetic on negative/empty fields, and leakage of ground-truth `expected_*` test columns into worker prompts.
- **Decision:** Delegate CSV schema validation, numeric parsing, test-column stripping, CSV export, and PASS/FAIL regression grading to a deterministic, stdlib-only Python script (`csv_processor.py`).
- **Consequences:** Guarantees strict context isolation during benchmark runs, enforces row-level fault isolation (`INPUT_ERROR`), and provides reproducible test verification.

### ADR-004: Post-Hoc Self-Reflection & Bounded Retry Loop
- **Context:** Even well-prompted LLMs can occasionally misapply boundary conditions (e.g., `$100,000` vs `$100,001`, or mistakenly capping a `5%` discount to `10%`, or softening a `Risk Score = 100` sanctions veto).
- **Decision:** Insert an Orchestrator-level Policy & Consistency Reflection Check (`AGENTS.md` §5) with a strict 2-retry budget per subagent.
- **Consequences:** Catches policy drift before verdicts become binding while preventing infinite retry loops.

### ADR-005: Horizontal Scaling via Workflow Fan-Out for Large Batches
- **Context:** Sequential evaluation of 100+ deal CSVs bottlenecks total turnaround time.
- **Decision:** Support workflow-level fan-out (`run_workflow` referenced in `batch-deal-validator/SKILL.md`) to process deals concurrently while preserving strict Pricing/Risk isolation per deal.
- **Consequences:** Validated on a 100-deal stress suite (`test_deals_large.csv` → `validation_results_large.csv`, `100 PASS / 0 FAIL` in ~2 minutes).

---

## 7. Failure Modes, Security & Edge-Case Analysis

| Risk / Edge Case | Current Mitigation | Architectural Note / Hardening Opportunity |
| :--- | :--- | :--- |
| **Malformed Input Data** (negative, zero, non-numeric, missing fields) | Caught in `csv_processor.py prepare`; isolated as `INPUT_ERROR` without halting batch. | Extend inline mode with equivalent deterministic pre-validation before spawning workers. |
| **Test Expectation Leakage** | `prepare` strips `test_scenario` and `expected_*` columns before constructing `raw_payload` and `worker_prompt`. | Maintained via explicit allowlist (`RAW_PAYLOAD_COLUMNS`). |
| **Boundary Value Off-by-One (`$100,000` vs `$100,001`)** | Explicitly specified in `pricing-specialist.md` and audited by Reflection Check §5.1; covered by `DEAL-202`/`203`/`204`/`205`. | Consider moving deterministic tier math to a tool call for zero-error numeric comparison. |
| **Risk Score Boundary Exhaustiveness (`0–100`)** | Closed the former `96–99` gap via exhaustive partitioning: `0–39` (`APPROVE`), `40–85` (Mid-Band KYC), `86–99` (Elevated Commercial Risk), `100` (Hard-Stop Legal Veto). | Zero dead zones across the `0–100` score space in `conflict-arbiter.md`, `AGENTS.md` §5.3, and `index.html`. |
| **Prompt Injection via `entity_history`** | Workers receive minimal context and adhere to strict 5-field output contracts + Orchestrator reflection. | In production, treat `entity_history` as untrusted data (XML/JSON delimiting + input sanitization + structured tool-based JSON outputs). |
| **Audit Log Concurrency & Growth** | Append-only UTF-8 writes to `logs/deal-validator-log.txt` with UTC ISO-8601 timestamps. | In production, replace flat-file logging with structured JSONL + log rotation + OpenTelemetry trace IDs (`deal_id` as correlation key). |

---

## 8. Productionization Blueprint & Path to Autonomy

To transition this prototype from a **human-triggered proof-of-concept** (invoked via IDE/CLI prompts or CSV uploads) into a **continuously operating, autonomous enterprise Quote-to-Cash (Q2C) agent**, the following architectural upgrades are required:

### 8.1 Core Enterprise Hardening
1. **Live External Tool Integrations (MCP Servers):**
   - Connect `@pricing-specialist` to CRM / CPQ systems (Salesforce, HubSpot) for real-time account tier, ARR, and historical margin lookup.
   - Connect `@risk-auditor` to live OFAC/EU/UN sanctions APIs, PEP registries, and KYB/KYC providers (e.g., Dow Jones, Moody's Orbis, Persona) rather than relying solely on free-text `entity_history`.
2. **Schema-Enforced Structured Outputs:** Replace markdown regex/text parsing of the 5-field block with JSON Schema–constrained outputs (Pydantic validation inside the Orchestrator) to guarantee zero parsing ambiguity.
3. **Tiered Model Routing & Cost Controls:** Run lightweight fast models for routine `@pricing-specialist` tiering and reserve high-reasoning models for `@risk-auditor` narrative analysis and `@conflict-arbiter` governance rulings, with per-deal token budgets.
4. **Immutable Observability & Security:** Replace flat-file logging (`logs/deal-validator-log.txt`) with structured OpenTelemetry traces (`deal_id` as distributed trace key) persisted to tamper-evident/WORM audit storage, backed by least-privilege RBAC and secret management.

### 8.2 Enabling True Autonomous Operation
Moving from *advisory human-in-the-loop execution* to *bounded autonomous execution* (management by exception) requires five additional control-plane layers:

5. **Event-Driven Autonomous Triggers (No Manual Prompting):**
   - Replace manual chat/CSV triggers with real-time event listeners—such as CRM Opportunity stage-change webhooks (`Stage = "Quote Requested"`), message queues (Kafka / AWS SQS / Pub/Sub), or scheduled ERP syncs—so deals enter the validation pipeline automatically the moment a rep submits a quote.
6. **Durable Workflow Execution & Idempotency:**
   - Host the Orchestrator inside a durable execution engine (e.g., **Temporal**, **LangGraph with persistent checkpointing**, or **AWS Step Functions**) keyed by `deal_id`. This ensures crash recovery, prevents duplicate quote issuance on webhook retries, and allows workflows to **pause cleanly** while waiting for asynchronous bank-wire settlement or human KYC completion, then automatically resume.
7. **Closed-Loop Autonomous Actuation (Authorized Write-Back):**
   - Grant the Orchestrator scoped, policy-gated write tools to execute binding outcomes end-to-end:
     - **`APPROVE` (Fast-Path):** Automatically approve the CPQ quote with the authorized discount (`5%` or `25%`), advance the CRM stage, trigger contract generation (e.g., DocuSign), and notify the Account Executive.
     - **`CONDITIONAL_APPROVE` (Async Hold & Resume):** Automatically open a compliance KYC case (Jira / ServiceNow / Slack), issue a pro-forma **100% Upfront Wire** invoice, place an automated provisioning hold, and auto-release fulfillment once both the KYC-cleared and wire-settled webhooks fire.
     - **`REJECT` (Hard-Stop Legal Veto):** Immediately lock the CRM opportunity, block quote/contract generation, and dispatch an automated compliance alert to Legal.
8. **Deterministic Autonomy Guardrails, Financial Ceilings & Kill Switches:**
   - Enforce hard non-LLM policy gates (e.g., **Open Policy Agent / OPA**) outside the model layer before any autonomous write-back executes:
     - **Autonomy Thresholds:** Permit full straight-through approval only up to a configured financial ceiling (e.g., `<= $250,000`); escalate mega-deals above the ceiling to VP Deal Desk regardless of Risk Score.
     - **Circuit Breakers & Anomaly Detection:** Automatically halt autonomous actuation and fall back to **advisory / shadow mode** if average discount %, `REJECT` rate, retry count, or latency deviates beyond baseline thresholds.
     - **Instant Kill Switch:** Provide a global and per-region feature flag allowing Compliance or RevOps to pause autonomous approvals immediately without redeploying.
9. **Continuous Closed-Loop Evaluation & Policy Governance:**
   - Feed downstream production ground truth (actual invoice defaults, wire reversals, KYC rejection outcomes, and human override rates) back into an evaluation dataset to detect model or policy drift.
   - Gate every prompt, model, or rule update with **automated CI regression** (`test_deals.csv` 15-case unit suite + `test_deals_large.csv` 100-case scale suite requiring `100% PASS`) followed by **shadow-mode canary validation** against live traffic before promoting to full autonomy.

---

## 9. Research-to-Architecture Traceability Matrix

Every core architectural decision and governance control in the **Multi-Agent Deal Validator** is grounded in peer-reviewed research, regulatory frameworks, and enterprise multi-agent engineering literature (full APA 7 citations in [`docs/DISCLOSURE.md`](DISCLOSURE.md#references)):

| Architectural Mechanism / ADR | Grounding Literature & Standards | How the Research Informed the Design |
| :--- | :--- | :--- |
| **Isolated Parallel Specialists & SOP-Driven Roles** (ADR-001, §2) | Wooldridge (2009); Hong et al. (2024, *MetaGPT*); Guo et al. (2024); Anthropic (2024); Htet (2026); Team Dataiku (2026) | Separates conflicting mandates (`@pricing-specialist` vs. `@risk-auditor`) into specialized SOP-bound roles executed via parallel fan-out rather than a single monolithic prompt. |
| **Single-Shot Deterministic Arbitration over Debate** (ADR-002, §5) | Sharma et al. (2023); Li et al. (2024); Kim et al. (2025) | Eliminates open-ended multi-agent debate to prevent LLM sycophancy (Sharma et al., 2023), minimize communication overhead via sparse hub-and-spoke topology (Li et al., 2024), and curb error propagation through centralized verification (Kim et al., 2025). |
| **Structured 5-Field Contract & Sanitized Context Layer** (ADR-001, ADR-003, §4) | Hohpe & Woolf (2003); Devane (2026); Xu et al. (2025) | Applies Scatter-Gather, Correlation Identifier (`deal_id`), and Dead-Letter fault isolation (`INPUT_ERROR`) (Hohpe & Woolf, 2003), maintains a governed context layer to avoid "scale hell" (Devane, 2026), and enforces schema-bounded tool/CLI boundaries (Xu et al., 2025). |
| **Self-Reflection, Bounded Retries & Silent-Failure Defense** (ADR-004, §7) | Shinn et al. (2023, *Reflexion*); Bryan et al. (2025); Bhavsar (2026); Miles K. (2026); Papanaboina (2026) | Incorporates post-hoc invariant auditing (§5 Reflection Check) with a hard 2-retry ceiling and correlated audit logging (`logs/deal-validator-log.txt`) to surface silent failures, prevent cascading errors, and map agentic threat surfaces. |
| **Human-in-the-Loop KYC, Autonomy Ceilings & Appropriate Reliance** (§5, §8.2) | Amershi et al. (2019); Endsley (2017); Lee & See (2004); Parasuraman & Manzey (2010); EU AI Act Art. 14 (2024); Fink (2026) | Designs explicit human oversight checkpoints (Manual KYC for `40–95` risk), financial autonomy ceilings, and kill switches to counter automation complacency/bias (Endsley, 2017; Parasuraman & Manzey, 2010), calibrate reliance (Lee & See, 2004; Amershi et al., 2019), and align with EU AI Act Article 14 human oversight mandates (Fink, 2026). |
| **Editorial Architecture Blueprints & Visual Traceability** (§2, §3) | Lavery (2026, *diagram-design*) | Generates self-contained, high-clarity editorial HTML/SVG system and sequence blueprints (`docs/diagrams/`) to make multi-agent control flow inspectable by non-engineering compliance stakeholders. |
