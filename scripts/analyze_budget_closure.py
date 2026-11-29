"""Reproduce the descriptive count for the complete three-row closure cohort."""
import csv
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["case_id", "program", "agency", "evaluation", "budget_2026_mkrw",
          "proposal_2027_mkrw", "proposal_status", "reason", "source_id", "location", "limitations"]


def summarize(rows):
    # The source explicitly identifies all three closure-rated programmes.
    if len(rows) != 3 or {r["case_id"] for r in rows} != {"F001", "F002", "F003"}:
        raise ValueError("Closure cohort must contain all three distinct source rows")
    before = after = zero = 0
    for r in rows:
        if r["evaluation"] != "폐지" or r["source_id"] != "S119":
            raise ValueError("Unexpected evaluation or source")
        if not all(r[k] for k in ("program", "agency", "location", "limitations", "reason")):
            raise ValueError("Missing provenance or explanation")
        a, b = (int(r[k]) for k in ("budget_2026_mkrw", "proposal_2027_mkrw"))
        if a < 0 or b < 0:
            raise ValueError("Negative budget")
        expected = "no_allocation" if b == 0 else "allocation_retained"
        if r["proposal_status"] != expected:
            raise ValueError("Status does not match proposal")
        before += a
        after += b
        zero += b == 0
    return {"cohort_size": len(rows), "zero_allocation_in_government_proposal": zero,
            "positive_allocation_in_government_proposal": len(rows) - zero,
            "budget_2026_mkrw": before, "proposal_2027_mkrw": after,
            "proposed_difference_mkrw": after - before,
            "final_budget_and_actual_savings": "unverified"}


def load(path=ROOT / "datasets/budget_closure_2026.csv"):
    with path.open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError("Invalid header")
        rows = list(reader)
    if any(None in r or any(v is None for v in r.values()) for r in rows):
        raise ValueError("Invalid row width")
    return rows


if __name__ == "__main__":
    print(json.dumps(summarize(load()), ensure_ascii=False, indent=2))
