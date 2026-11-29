#!/usr/bin/env python3
"""CSV ingestion, payload sanitization, and result exporter for Deal Validator.

Uses only the Python standard library so it runs in any sandboxed environment.
"""

from __future__ import annotations

import argparse
import csv
from datetime import datetime, timezone
import json
from pathlib import Path
import sys
from typing import Any


DEFAULT_LOG_PATH = Path("logs/deal-validator-log.txt")


def append_audit_log(log_path: Path, stage: str, lines: list[str]) -> None:
    """Append a structured, timestamped audit entry to logs/deal-validator-log.txt."""
    ts = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    entry = [f"[{ts}] === DEAL-VALIDATOR :: {stage} ===", *lines, ""]
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as f:
        f.write("\n".join(entry) + "\n")


REQUIRED_COLUMNS = ("deal_id", "account_id", "deal_value", "region")
RAW_PAYLOAD_COLUMNS = (
    "deal_id",
    "account_id",
    "deal_value",
    "currency",
    "region",
    "entity_history",
)


def parse_deal_value(raw_val: str) -> float:
    cleaned = raw_val.strip().replace("$", "").replace(",", "")
    if not cleaned:
        raise ValueError("deal_value is empty")
    value = float(cleaned)
    if value <= 0:
        raise ValueError(f"deal_value must be > 0 (got {value})")
    return value


def prepare_csv(input_path: Path) -> dict[str, Any]:
    if not input_path.exists():
        raise FileNotFoundError(f"Input CSV file not found: {input_path}")

    with input_path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("CSV file is empty or missing a header row.")

        headers = [h.strip() for h in reader.fieldnames if h]
        missing_cols = [c for c in REQUIRED_COLUMNS if c not in headers]
        if missing_cols:
            raise ValueError(
                f"CSV missing required columns: {', '.join(missing_cols)}. "
                f"Found: {', '.join(headers)}"
            )

        valid_deals: list[dict[str, Any]] = []
        invalid_rows: list[dict[str, Any]] = []
        has_expectations = "expected_final_verdict" in headers

        for idx, row in enumerate(reader, start=2):
            norm = {
                (k.strip() if k else ""): (v.strip() if isinstance(v, str) else "")
                for k, v in row.items()
            }
            errors: list[str] = []

            deal_id = norm.get("deal_id", "")
            account_id = norm.get("account_id", "")
            region = norm.get("region", "")
            raw_value = norm.get("deal_value", "")

            if not deal_id:
                errors.append("Missing deal_id")
            if not account_id:
                errors.append("Missing account_id")
            if not region:
                errors.append("Missing region")

            parsed_value: float | None = None
            try:
                parsed_value = parse_deal_value(raw_value)
            except ValueError as exc:
                errors.append(str(exc))

            if errors:
                invalid_rows.append(
                    {
                        "row_number": idx,
                        "deal_id": deal_id or f"ROW-{idx}",
                        "account_id": account_id,
                        "raw_deal_value": raw_value,
                        "region": region,
                        "verdict": "INPUT_ERROR",
                        "errors": errors,
                    }
                )
                continue

            # Strictly emit only raw deal fields so expected_* columns never pollute subagents
            val_int_or_float: int | float = (
                int(parsed_value)
                if parsed_value is not None and parsed_value.is_integer()
                else parsed_value  # type: ignore[assignment]
            )
            currency = norm.get("currency") or "USD"
            entity_history = norm.get("entity_history") or "Not provided"

            raw_payload = {
                "deal_id": deal_id,
                "account_id": account_id,
                "deal_value": val_int_or_float,
                "currency": currency,
                "region": region,
                "entity_history": entity_history,
            }
            prompt_text = (
                f"Evaluate Deal #{deal_id}: Account {account_id}, "
                f"Deal Value ${val_int_or_float:,.2f} {currency}, "
                f"Region {region}, Entity History: {entity_history}."
            )
            valid_deals.append(
                {
                    "row_number": idx,
                    "raw_payload": raw_payload,
                    "worker_prompt": prompt_text,
                }
            )

    return {
        "source_file": str(input_path),
        "total_rows": len(valid_deals) + len(invalid_rows),
        "valid_count": len(valid_deals),
        "invalid_count": len(invalid_rows),
        "has_expectations": has_expectations,
        "valid_deals": valid_deals,
        "invalid_rows": invalid_rows,
    }


def export_results(input_path: Path, results_path: Path, output_path: Path) -> dict[str, Any]:
    with input_path.open("r", encoding="utf-8-sig", newline="") as f:
        input_rows = list(csv.DictReader(f))

    with results_path.open("r", encoding="utf-8-sig") as f:
        results_data = json.load(f)

    by_deal_id: dict[str, dict[str, Any]] = {
        str(item["deal_id"]): item for item in results_data
    }

    out_fields = [
        "deal_id",
        "account_id",
        "deal_value",
        "currency",
        "region",
        "pricing_verdict",
        "pricing_metrics",
        "risk_verdict",
        "risk_metrics",
        "arbiter_invoked",
        "final_verdict",
        "final_metrics",
        "rationale",
    ]
    has_expected = any("expected_final_verdict" in r for r in input_rows)
    if has_expected:
        out_fields.extend(["expected_final_verdict", "test_status"])

    passed = 0
    failed = 0
    written_rows: list[dict[str, Any]] = []

    for row in input_rows:
        deal_id = (row.get("deal_id") or "").strip()
        res = by_deal_id.get(deal_id, {})
        final_verdict = res.get("final_verdict", "MISSING")

        out_row: dict[str, Any] = {
            "deal_id": deal_id,
            "account_id": (row.get("account_id") or "").strip(),
            "deal_value": (row.get("deal_value") or "").strip(),
            "currency": (row.get("currency") or "USD").strip() or "USD",
            "region": (row.get("region") or "").strip(),
            "pricing_verdict": res.get("pricing_verdict", "N/A"),
            "pricing_metrics": res.get("pricing_metrics", "N/A"),
            "risk_verdict": res.get("risk_verdict", "N/A"),
            "risk_metrics": res.get("risk_metrics", "N/A"),
            "arbiter_invoked": res.get("arbiter_invoked", False),
            "final_verdict": final_verdict,
            "final_metrics": res.get("final_metrics", "N/A"),
            "rationale": res.get("rationale", ""),
        }

        if has_expected:
            expected = (row.get("expected_final_verdict") or "").strip()
            match = expected == final_verdict
            if match:
                passed += 1
            else:
                failed += 1
            out_row["expected_final_verdict"] = expected
            out_row["test_status"] = "PASS" if match else "FAIL"

        written_rows.append(out_row)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=out_fields)
        writer.writeheader()
        writer.writerows(written_rows)

    summary: dict[str, Any] = {
        "output_csv": str(output_path),
        "rows_written": len(written_rows),
    }
    if has_expected:
        summary["passed"] = passed
        summary["failed"] = failed
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Prepare deal CSV inputs and export batch Deal Validator results."
    )
    sub = parser.add_subparsers(dest="command", required=True)

    prep = sub.add_parser("prepare", help="Validate CSV and emit sanitized raw deal payloads.")
    prep.add_argument("input_csv", type=Path, help="Path to input deals CSV file.")
    prep.add_argument("--out", type=Path, help="Optional JSON file path to save prepared payloads.")
    prep.add_argument(
        "--log",
        default=DEFAULT_LOG_PATH,
        type=Path,
        help="Audit log file path (default: logs/deal-validator-log.txt).",
    )
    prep.add_argument("--no-log", action="store_true", help="Disable writing to the audit log.")

    exp = sub.add_parser("export", help="Merge Orchestrator JSON verdicts into an output CSV.")
    exp.add_argument("--input", required=True, type=Path, help="Original input CSV file.")
    exp.add_argument("--results", required=True, type=Path, help="JSON array of deal assessments.")
    exp.add_argument(
        "--output",
        default=Path("data/outputs/validation_results.csv"),
        type=Path,
        help="Destination CSV path (default: data/outputs/validation_results.csv).",
    )
    exp.add_argument(
        "--log",
        default=DEFAULT_LOG_PATH,
        type=Path,
        help="Audit log file path (default: logs/deal-validator-log.txt).",
    )
    exp.add_argument("--no-log", action="store_true", help="Disable writing to the audit log.")

    args = parser.parse_args()
    try:
        if args.command == "prepare":
            payload = prepare_csv(args.input_csv)
            if not args.no_log:
                log_lines = [
                    f"Mode: BATCH_CSV | Stage: INGEST_AND_SANITIZE | Source: {payload['source_file']}",
                    f"Total Rows: {payload['total_rows']} | Valid: {payload['valid_count']} | Invalid (INPUT_ERROR): {payload['invalid_count']} | Expectations Stripped: {payload['has_expectations']}",
                ]
                for inv in payload["invalid_rows"]:
                    log_lines.append(
                        f"  - {inv['deal_id']} (Row {inv['row_number']}): INPUT_ERROR -> {'; '.join(inv['errors'])}"
                    )
                append_audit_log(args.log, "CSV_PREPARE", log_lines)
            text = json.dumps(payload, indent=2)
            if args.out:
                args.out.parent.mkdir(parents=True, exist_ok=True)
                args.out.write_text(text, encoding="utf-8")
            print(text)
        elif args.command == "export":
            summary = export_results(args.input, args.results, args.output)
            if not args.no_log:
                with args.results.open("r", encoding="utf-8-sig") as f:
                    results_data = json.load(f)
                log_lines = [
                    f"Mode: BATCH_CSV | Stage: EXPORT_AND_AUDIT | Output: {summary['output_csv']} | Rows: {summary['rows_written']}"
                ]
                if "passed" in summary:
                    log_lines.append(f"Verification Summary: {summary['passed']} PASS / {summary['failed']} FAIL")
                for item in results_data:
                    log_lines.append(
                        f"  - {item.get('deal_id')}: Pricing={item.get('pricing_verdict')} ({item.get('pricing_metrics')}) | "
                        f"Risk={item.get('risk_verdict')} ({item.get('risk_metrics')}) | "
                        f"Arbiter={item.get('arbiter_invoked')} | Final={item.get('final_verdict')} ({item.get('final_metrics')}) | "
                        f"Rationale: {item.get('rationale')}"
                    )
                append_audit_log(args.log, "BATCH_COMPLETE", log_lines)
            print(json.dumps(summary, indent=2))
    except Exception as exc:  # noqa: BLE001
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
