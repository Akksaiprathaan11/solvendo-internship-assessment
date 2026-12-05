
import csv
import json
import sys
from pathlib import Path


# --------------------------------------------------
# PATHS
# --------------------------------------------------

# Project structure:
# Problem_B/
#   data/
#   output/
#       research_tracker.csv
#   src/
#       build_answers.py

BASE_DIR = Path(__file__).resolve().parents[1]

TRACKER_PATH = BASE_DIR / "output" / "research_tracker.csv"
OUTPUT_PATH = BASE_DIR / "output" / "answers.json"


# --------------------------------------------------
# SETTINGS
# --------------------------------------------------

REQUIRED_COLUMNS = [
    "claim_id",
    "verdict",
    "confidence",
    "primary_source",
    "reasoning",
    "checked_by_human",
]

VALID_VERDICTS = {
    "supported",
    "contradicted",
    "unverifiable",
}

MIN_CONFIDENCE = 0.34
MAX_CONFIDENCE = 1.00
EXPECTED_CLAIMS = 30


# --------------------------------------------------
# READ CSV
# --------------------------------------------------

def read_tracker():

    if not TRACKER_PATH.exists():
        raise FileNotFoundError(
            f"Research tracker not found: {TRACKER_PATH}"
        )

    with open(
        TRACKER_PATH,
        "r",
        encoding="utf-8-sig",
        newline=""
    ) as file:

        sample = file.read(4096)
        file.seek(0)

        # Detect comma, semicolon or tab delimiters.
        try:
            dialect = csv.Sniffer().sniff(
                sample,
                delimiters=",;\t"
            )
        except csv.Error:
            dialect = csv.excel

        reader = csv.DictReader(file, dialect=dialect)

        if not reader.fieldnames:
            raise ValueError(
                "The research tracker CSV is empty."
            )

        # Remove spaces and any remaining BOM from headers.
        reader.fieldnames = [
            name.strip().lstrip("\ufeff")
            for name in reader.fieldnames
        ]

        missing_columns = [
            column
            for column in REQUIRED_COLUMNS
            if column not in reader.fieldnames
        ]

        if missing_columns:
            raise ValueError(
                "Missing CSV columns: "
                + ", ".join(missing_columns)
                + "\nFound columns: "
                + ", ".join(reader.fieldnames)
            )

        rows = []

        for row in reader:

            # Ignore completely empty rows.
            if not row or not any(
                str(value or "").strip()
                for value in row.values()
            ):
                continue

            cleaned_row = {
                str(key).strip().lstrip("\ufeff"):
                str(value or "").strip()
                for key, value in row.items()
                if key is not None
            }

            rows.append(cleaned_row)

    return rows


# --------------------------------------------------
# VALIDATE TRACKER
# --------------------------------------------------

def validate_tracker(rows):

    errors = []
    seen_ids = set()

    if len(rows) != EXPECTED_CLAIMS:
        errors.append(
            f"Expected {EXPECTED_CLAIMS} claims, "
            f"but found {len(rows)}."
        )

    for row_number, row in enumerate(rows, start=2):

        claim_id = row.get("claim_id", "").strip()
        verdict = row.get("verdict", "").strip().lower()
        confidence_text = row.get("confidence", "").strip()
        primary_source = row.get("primary_source", "").strip()
        reasoning = row.get("reasoning", "").strip()
        human_check = row.get("checked_by_human", "").strip().lower()

        # Claim ID
        if not claim_id:
            errors.append(
                f"Row {row_number}: claim_id is missing."
            )
        elif claim_id in seen_ids:
            errors.append(
                f"Row {row_number}: duplicate claim_id '{claim_id}'."
            )
        else:
            seen_ids.add(claim_id)

        # Verdict
        if verdict not in VALID_VERDICTS:
            errors.append(
                f"Row {row_number} ({claim_id}): "
                f"invalid verdict '{verdict}'."
            )

        # Confidence
        try:
            confidence = float(confidence_text)

            if not MIN_CONFIDENCE <= confidence <= MAX_CONFIDENCE:
                errors.append(
                    f"Row {row_number} ({claim_id}): "
                    f"confidence must be between "
                    f"{MIN_CONFIDENCE} and {MAX_CONFIDENCE}."
                )

        except (ValueError, TypeError):
            errors.append(
                f"Row {row_number} ({claim_id}): "
                f"confidence must be a valid number."
            )

        # Primary source
        if verdict in {"supported", "contradicted"}:
            if not primary_source:
                errors.append(
                    f"Row {row_number} ({claim_id}): "
                    f"primary_source is required for "
                    f"'{verdict}'."
                )

        # Reasoning
        if not reasoning:
            errors.append(
                f"Row {row_number} ({claim_id}): "
                f"reasoning is missing."
            )
    return errors


# --------------------------------------------------
# BUILD ANSWERS JSON
# --------------------------------------------------

def build_answers(rows):

    answers = []

    for row in rows:

        answer = {
            "claim_id": row["claim_id"].strip(),
            "verdict": row["verdict"].strip().lower(),
            "confidence": float(row["confidence"].strip()),
            "primary_source": row["primary_source"].strip(),
            "reasoning": row["reasoning"].strip(),
        }

        answers.append(answer)

    return answers


# --------------------------------------------------
# MAIN
# --------------------------------------------------

def main():

    print("\n====================================")
    print("       SOLVENDO - PROBLEM B")
    print("          ANSWER BUILDER")
    print("====================================\n")

    try:

        print("[1/4] Reading research tracker...")

        rows = read_tracker()

        print(f"      Found {len(rows)} claim records.")

        print("\n[2/4] Validating research tracker...")

        errors = validate_tracker(rows)

        if errors:

            print("\nVALIDATION FAILED")
            print("------------------------------")

            for error in errors:
                print("ERROR:", error)

            print("\nPlease correct the tracker and run again.")
            print(
                "\nNote: Set checked_by_human to 'yes' "
                "only after personally reviewing each claim "
                "and its sources."
            )

            sys.exit(1)

        print("      All validation checks passed.")

        print("\n[3/4] Building answers.json...")

        answers = build_answers(rows)

        OUTPUT_PATH.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with open(
            OUTPUT_PATH,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                answers,
                file,
                indent=2,
                ensure_ascii=False
            )

        print(f"      Created: {OUTPUT_PATH}")

        print("\n[4/4] Summary")
        print("------------------------------")

        verdict_counts = {
            "supported": 0,
            "contradicted": 0,
            "unverifiable": 0,
        }

        for answer in answers:
            verdict_counts[answer["verdict"]] += 1

        print(f"Total answers : {len(answers)}")
        print(f"Supported     : {verdict_counts['supported']}")
        print(f"Contradicted  : {verdict_counts['contradicted']}")
        print(f"Unverifiable  : {verdict_counts['unverifiable']}")

        print("\nSUCCESS: answers.json generated.")
        print("Next: run the Problem B format checker.")

    except Exception as error:

        print("\nERROR:", error)
        sys.exit(1)


if __name__ == "__main__":
    main()
