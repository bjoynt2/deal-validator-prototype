---
name: batch-deal-validator
description: >-
  Ingests, validates, and processes a CSV file of deals through the Multi-Agent Deal
  Validation Protocol. Use this skill whenever the user supplies a .csv file (such as
  test_deals.csv) or asks to batch-evaluate multiple deals from a file.
---

# Batch CSV Deal Validator Skill

Use this workflow whenever the user provides a `.csv` file of deals to evaluate against `AGENTS.md`.

## Step 1: Parse & Sanitize the Input CSV

Run [csv_processor.py](./scripts/csv_processor.py) in `prepare` mode to validate required columns, isolate malformed rows (`INPUT_ERROR`), and strip any test-expectation metadata (`expected_*`, `test_scenario`) so subagents receive **only** raw deal payloads:

```powershell
python .agents/skills/batch-deal-validator/scripts/csv_processor.py prepare <path-to-input.csv>
```

- **Valid rows (`valid_deals`):** Contains sanitized `raw_payload` and `worker_prompt` strings.
- **Invalid rows (`invalid_rows`):** Record immediately as `INPUT_ERROR` with their validation error message; do **not** dispatch invalid rows to subagents, and do **not** abort the remaining batch.

## Step 2: Ensure Worker Subagents Are Registered

Verify `@pricing-specialist`, `@risk-auditor`, and `@conflict-arbiter` are available. If they are not pre-registered in the current CLI session, read `.antigravity/agents/pricing-specialist.md`, `.antigravity/agents/risk-auditor.md`, and `.antigravity/agents/conflict-arbiter.md` and register them once using `define_subagent`.

## Step 3: Execute Parallel Multi-Agent Validation

For each valid deal in `valid_deals`:
1. Spawn `@pricing-specialist` and `@risk-auditor` **in parallel** using **only** `worker_prompt` / `raw_payload` (never pass `expected_*` or `test_scenario`).
2. Enforce the strict 5-field response block defined in `AGENTS.md` (retry malformed/timed-out subagent calls up to 2 times).
3. Apply deterministic conflict resolution and the `AGENTS.md` §5 **Self-Reflection & Policy Consistency Loop**:
   - Both `APPROVE` → finalize immediately (`arbiter_invoked: false`).
   - Conflicting verdicts or Risk `CONDITIONAL_APPROVE` (mid-band `40–85`) → escalate both structured blocks to `@conflict-arbiter` (`arbiter_invoked: true`).
   - Verify Tier, Risk Band, and Arbiter discount-cap invariants (`AGENTS.md` §5) before finalizing.

> **Tip for Large CSVs:** You can use `run_workflow` to fan out across deals concurrently while keeping Pricing and Risk isolated per deal.

## Step 4: Export `data/outputs/validation_results.csv` & Present Summary

1. Save the collected JSON array of deal results (including any `INPUT_ERROR` rows from Step 1) to a scratch JSON file:
   ```json
   [
     {
       "deal_id": "DEAL-992",
       "pricing_verdict": "APPROVE",
       "pricing_metrics": "25% Discount",
       "risk_verdict": "REJECT",
       "risk_metrics": "Risk Score: 95",
       "arbiter_invoked": true,
       "final_verdict": "CONDITIONAL_APPROVE",
       "final_metrics": "10% Discount (Wire + Manual KYC)",
       "rationale": "High regional risk offset via reduced 10% discount, 100% upfront wire, and manual KYC."
     }
   ]
   ```
2. Run `csv_processor.py export` to write `data/outputs/validation_results.csv` (and automatically verify `PASS`/`FAIL` if `expected_final_verdict` exists in the input CSV) and append the audit trail to `logs/deal-validator-log.txt`:
   ```powershell
   python .agents/skills/batch-deal-validator/scripts/csv_processor.py export --input <path-to-input.csv> --results <scratch-results.json> --output data/outputs/validation_results.csv
   ```
3. Display a concise Markdown summary table in chat and link to `data/outputs/validation_results.csv` and `logs/deal-validator-log.txt`.
