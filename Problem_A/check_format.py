
import csv
import re
import sys
from pathlib import Path

def validate(file_path):
    path = Path(file_path)

    if not path.exists():
        print(f"FAIL: File not found: {path}")
        return False

    seen_a = set()
    seen_b = set()
    count = 0

    with path.open("r", encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)

        for line, row in enumerate(reader, start=1):
            if len(row) != 2:
                print(f"FAIL: Line {line}: Expected exactly 2 columns")
                return False

            a_id, b_id = row[0].strip(), row[1].strip()

            if not re.fullmatch(r"A\d{6}", a_id):
                print(f"FAIL: Invalid A ID at line {line}: {a_id}")
                return False

            if not re.fullmatch(r"B\d{6}", b_id):
                print(f"FAIL: Invalid B ID at line {line}: {b_id}")
                return False

            if a_id in seen_a:
                print(f"FAIL: Duplicate A ID: {a_id}")
                return False

            if b_id in seen_b:
                print(f"FAIL: Duplicate B ID: {b_id}")
                return False

            seen_a.add(a_id)
            seen_b.add(b_id)
            count += 1

    print("PASS: Problem A output format is valid.")
    print(f"Total matches: {count}")
    print("Unique A IDs: PASS")
    print("Unique B IDs: PASS")
    return True

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python check_format.py output/matches.csv")
        sys.exit(1)

    sys.exit(0 if validate(sys.argv[1]) else 1)
