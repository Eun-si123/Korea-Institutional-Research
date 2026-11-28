"""Validate structure and references; never certify factual truth."""
import csv
from datetime import date
from decimal import Decimal, InvalidOperation
import pathlib
import re
import sys
from urllib.parse import urlsplit

ROOT = pathlib.Path(__file__).resolve().parents[1]

def read_table(path, expected):
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.reader(handle, strict=True)
        header = next(reader)
        if header != expected:
            raise ValueError(f"{path}: unexpected header")
        rows = []
        ids = set()
        for n, row in enumerate(reader, 2):
            if len(row) != len(header) or not row[0] or row[0] in ids:
                raise ValueError(f"{path}:{n}: bad column count or ID")
            ids.add(row[0])
            rows.append(dict(zip(header, row)))
        return rows

def valid_date(value):
    if not re.fullmatch(r"[0-9]{4}(?:-[0-9]{2}(?:-[0-9]{2})?)?", value):
        return False
    try:
        date.fromisoformat(value + {4: "-01-01", 7: "-01", 10: ""}[len(value)])
    except ValueError:
        return False
    return True

def main():
    sources = read_table(ROOT / "evidence/sources.csv", ["source_id","title","url","type","status","notes"])
    ids = {r["source_id"] for r in sources}
    reviewed_ids = {r["source_id"] for r in sources if r["status"] == "reviewed"}
    for r in sources:
        u = urlsplit(r["url"])
        if u.scheme not in {"https","http"} or not u.hostname or u.username or u.password:
            raise ValueError(f"Invalid source URL: {r['source_id']}")
        if r["type"] not in {"P","R","S","L"} or r["status"] not in {"candidate","reviewed"}:
            raise ValueError(f"Invalid source metadata: {r['source_id']}")
    domains = read_table(ROOT / "research/coverage.csv", ["domain_id","domain","status","scope_notes"])
    for r in domains:
        if r["status"] not in {"not_started","pilot_started","review_in_progress","reviewed"}:
            raise ValueError(f"Invalid domain status: {r['domain_id']}")
    obs = read_table(ROOT / "evidence/observations.csv", ["observation_id","source_id","date","location","claim","value","unit","denominator","status","limitations"])
    for r in obs:
        if r["source_id"] not in ids or r["status"] not in {"source_reported","court_finding","secondary_reported"}:
            raise ValueError(f"Invalid observation metadata: {r['observation_id']}")
        if not all(r[k] for k in ["date","location","claim","limitations"]):
            raise ValueError(f"Incomplete observation: {r['observation_id']}")
        if r["source_id"] not in reviewed_ids:
            raise ValueError(f"Unreviewed observation source: {r['observation_id']}")
        if not valid_date(r["date"]):
            raise ValueError(f"Invalid observation date: {r['observation_id']}")
        if r["value"]:
            if not r["unit"] or not r["denominator"]:
                raise ValueError(f"Missing unit or population: {r['observation_id']}")
            try:
                value = Decimal(r["value"])
            except InvalidOperation as error:
                raise ValueError(f"Invalid numeric observation: {r['observation_id']}") from error
            if not value.is_finite():
                raise ValueError(f"Non-finite observation: {r['observation_id']}")
    cases = read_table(ROOT / "datasets/cases.csv", ["case_id","domain","institution_type","event_start","event_end","detected_at","source_ids","claim_status","legal_status","issue_type","oversight_mechanism","corrective_action","followup_status","recurrence_status","alternative_explanation","limitations"])
    domain_ids = {r["domain_id"] for r in domains}
    for r in cases:
        if r["domain"] not in domain_ids or not r["source_ids"] or not set(r["source_ids"].split(";")) <= ids:
            raise ValueError(f"Invalid case reference: {r['case_id']}")
    for p in ROOT.rglob("*.md"):
        if ".git" in p.parts:
            continue
        for link in re.findall(r"\]\(([^)]+)\)", p.read_text(encoding="utf-8")):
            if "://" not in link and not link.startswith("#") and not (p.parent / link.split("#")[0]).exists():
                raise ValueError(f"Missing local link: {p}: {link}")
    print(f"PASS: {len(sources)} sources, {len(obs)} observations, {len(cases)} case records, {len(domains)} domains; structural checks only.")

if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, csv.Error, StopIteration) as error:
        print(error, file=sys.stderr)
        sys.exit(1)
