"""Recalculate published insurance-based fatality rates and category totals."""
import csv
import json
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
METRICS = ("농업인안전보험 가입자", "사망재해자", "사망만인율")
CATEGORIES = ["기계의 전도/전복","떨어짐","끼임/감김","열사병","차대차 교통사고","부딪힘","감염병","넘어짐","깔림","가축/야생동물","익사","화재/폭발","기타","미상"]


def analyze(rows):
    annual = {}
    categories = {}
    for row in rows:
        claim = row["claim"]
        if row["source_id"] == "S-PR1-001":
            year = int(row["date"])
            prefix = f"{year}년 "
            metric = claim[len(prefix):] if claim.startswith(prefix) else ""
            if metric not in METRICS:
                raise ValueError("Unexpected annual metric")
            group = annual.setdefault(year, {})
            if metric in group:
                raise ValueError("Duplicate annual metric")
            expected_unit = "‱" if metric == METRICS[2] else "명"
            if row["unit"] != expected_unit:
                raise ValueError("Unexpected annual unit")
            group[metric] = Decimal(row["value"])
        elif row["source_id"] == "S-PR1-005":
            prefix = "2024년 농작업 사망재해 유형: "
            name = claim[len(prefix):] if claim.startswith(prefix) else ""
            if name not in CATEGORIES or name in categories or row["date"] != "2024" or row["unit"] != "명":
                raise ValueError("Invalid category")
            categories[name] = Decimal(row["value"])
    if set(annual) != set(range(2015, 2025)) or set(categories) != set(CATEGORIES):
        raise ValueError("Incomplete series or category set")
    for year, group in annual.items():
        if set(group) != set(METRICS):
            raise ValueError("Incomplete year")
        insured, deaths, rate = (group[m] for m in METRICS)
        if not all(v.is_finite() for v in (insured, deaths, rate)):
            raise ValueError("Nonfinite value")
        if insured <= 0 or deaths < 0 or deaths > insured or any(v != v.to_integral_value() for v in (insured, deaths)):
            raise ValueError("Invalid counts")
        calculated = (deaths * 10000 / insured).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
        if calculated != rate:
            raise ValueError(f"Published rate mismatch: {year}: {calculated} != {rate}")
    if any(not n.is_finite() or n < 0 or n != n.to_integral_value() for n in categories.values()):
        raise ValueError("Invalid category count")
    if sum(categories.values()) != annual[2024][METRICS[1]]:
        raise ValueError("Category total mismatch")
    return {"years_checked": len(annual), "annual_values_checked": 3 * len(annual),
            "categories_checked": len(categories), "fatalities_2024": int(sum(categories.values())),
            "lowest_reported_rate_year": min(annual, key=lambda y: annual[y][METRICS[2]]),
            "causal_effect": "unverified"}


def load():
    with (ROOT / "evidence/observations.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f, strict=True))


if __name__ == "__main__":
    print(json.dumps(analyze(load()), ensure_ascii=False, indent=2))
