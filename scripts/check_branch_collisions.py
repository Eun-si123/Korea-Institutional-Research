"""Detect conflicting evidence changes across two Git refs, without writing files."""
import argparse
import csv
import io
import json
import subprocess

TABLES = ("evidence/sources.csv", "evidence/observations.csv", "datasets/cases.csv")


def index(text):
    reader = csv.reader(io.StringIO(text), strict=True)
    header = next(reader)
    result = {}
    for row in reader:
        if len(row) != len(header) or not row[0] or row[0] in result:
            raise ValueError("Invalid or duplicate evidence row")
        result[row[0]] = tuple(row)
    return header, result


def collisions(base, left, right):
    # Distinguish concurrent conflicting edits/additions from a one-sided edit.
    return sorted(k for k in base.keys() | left.keys() | right.keys()
                  if left.get(k) != base.get(k)
                  and right.get(k) != base.get(k)
                  and left.get(k) != right.get(k))


def git(*args):
    return subprocess.check_output(["git", *args], text=True).strip()


def inspect(left, right):
    # Resolve refs to hashes before constructing git-show arguments.
    left, right = (git("rev-parse", "--verify", "--end-of-options", r + "^{commit}")
                   for r in (left, right))
    base = git("merge-base", left, right)
    result = {}
    for table in TABLES:
        snapshots = [index(git("show", f"{ref}:{table}")) for ref in (base, left, right)]
        if not snapshots[0][0] == snapshots[1][0] == snapshots[2][0]:
            raise ValueError("Schema change requires manual review: " + table)
        result[table] = collisions(*(s[1] for s in snapshots))
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("left")
    parser.add_argument("right")
    args = parser.parse_args()
    result = inspect(args.left, args.right)
    print(json.dumps(result, indent=2))
    raise SystemExit(int(any(result.values())))
