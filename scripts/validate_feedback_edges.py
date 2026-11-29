"""Check the exploratory edge register; no causal certification."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIELDS = ["edge_id","loop_ids","from_variable","to_variable","direction_hypothesis","evidence_status","source_ids","alternative_explanation","next_test"]
STATES = {"accounting_relation", "reported_relationship", "interpretation", "mixed", "untested"}
LOOPS = {"L01", "L02", "L03", "L04", "L05"}
DIRECTIONS = {"increase", "decrease", "context_dependent"}


def validate(rows, reviewed):
    seen = set()
    links = set()
    for r in rows:
        if set(r) != set(FIELDS) or any(v is None for v in r.values()):
            raise ValueError("Invalid row")
        key = r["edge_id"]
        if not key or key in seen:
            raise ValueError("Missing or duplicate edge ID")
        seen.add(key)
        if not all(r[k].strip() for k in FIELDS if k != "source_ids"):
            raise ValueError("Missing required field")
        pair = (r["from_variable"], r["to_variable"])
        if pair in links or pair[0] == pair[1]:
            raise ValueError("Duplicate or self edge")
        links.add(pair)
        loops = r["loop_ids"].split(";")
        if not set(loops) <= LOOPS or len(loops) != len(set(loops)):
            raise ValueError("Invalid loop ID")
        if r["direction_hypothesis"] not in DIRECTIONS or r["evidence_status"] not in STATES:
            raise ValueError("Invalid direction or status")
        refs = r["source_ids"].split(";") if r["source_ids"] else []
        if len(set(refs)) != len(refs) or not set(refs) <= reviewed:
            raise ValueError("Invalid or unreviewed source")
        if (r["evidence_status"] == "untested") != (not refs):
            raise ValueError("Evidence state and sources disagree")
    if not seen:
        raise ValueError("Empty edge register")
    return {s: sum(r["evidence_status"] == s for r in rows) for s in sorted(STATES)}


def load():
    with (ROOT / "evidence/sources.csv").open(encoding="utf-8", newline="") as f:
        reviewed = {r["source_id"] for r in csv.DictReader(f) if r["status"] == "reviewed"}
    with (ROOT / "datasets/feedback_edges.csv").open(encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f, strict=True)
        if reader.fieldnames != FIELDS:
            raise ValueError("Invalid header")
        rows = list(reader)
    return rows, reviewed


if __name__ == "__main__":
    print(validate(*load()))
