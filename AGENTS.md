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
3. **Arbiter Check:** If `@conflict-arbiter` ran, confirm hard-stop legal vetoes (`Risk Score = 100`, e.g., confirmed sanctions/PEP) issue `REJECT` with zero commercial exceptions, elevated commercial risk (`86 <= Risk Score <= 99`) obeys `<= min(proposed_discount, 10%)` with **100% Upfront Wire Transfer** + **Manual KYC Verification**, and mid-band (`40–85`) rulings preserve `proposed_discount` with **Manual KYC Verification**.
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
