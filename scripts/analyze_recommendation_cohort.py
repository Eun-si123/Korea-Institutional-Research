"""Validate the fixed public-post cohort; summarize evidence, not policy success."""
import csv
import json
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["decision_id","post_id","posted_at","decided_at","subject","target","recommendation_source","followup_sources","rule_evidence","execution_evidence","outcome_evidence","limitations"]
EXPECTED = {"2024-483": "77815", "2024-499": "78713", "2024-482": "78939"}
STATES = {
    "rule_evidence": {"national_rule_confirmed", "national_and_local_rule_confirmed", "official_announcement", "unknown"},
    "execution_evidence": {"related_inspection_only", "referral_announced", "unknown"},
    "outcome_evidence": {"unknown"},
}


def summarize(rows, reviewed):
    if len(rows) != len(EXPECTED) or {r["decision_id"]: r["post_id"] for r in rows} != EXPECTED:
        raise ValueError("Missing, duplicate or unexpected cohort entry")
    counts = {field: {} for field in STATES}
    for row in rows:
        if set(row) != set(FIELDS) or not all(row[k] for k in FIELDS):
            raise ValueError("Incomplete row")
        posted = date.fromisoformat(row["posted_at"])
        decided = date.fromisoformat(row["decided_at"])
        if not date(2024, 9, 1) <= posted <= date(2024, 9, 30) or decided > posted:
            raise ValueError("Date outside cohort or inconsistent")
        for field in ("recommendation_source", "followup_sources"):
            refs = row[field].split(";")
            if len(set(refs)) != len(refs) or not set(refs) <= reviewed:
                raise ValueError("Unreviewed or invalid source")
        for field, allowed in STATES.items():
            state = row[field]
            if state not in allowed:
                raise ValueError("Unsupported evidence status")
            counts[field][state] = counts[field].get(state, 0) + 1
    return {"public_posts": len(rows), "evidence_counts": counts,
            "implementation_rate": "not_estimated", "policy_effect": "unverified"}


def load():
    with (ROOT / "evidence/sources.csv").open(encoding="utf-8", newline="") as f:
        reviewed = {r["source_id"] for r in csv.DictReader(f) if r["status"] == "reviewed"}
    with (ROOT / "datasets/recommendations_2024_09.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError("Invalid header")
        return list(reader), reviewed


if __name__ == "__main__":
    print(json.dumps(summarize(*load()), ensure_ascii=False, indent=2))
