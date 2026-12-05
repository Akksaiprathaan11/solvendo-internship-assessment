"""Create a research worksheet from claims.json; does not invent verdicts."""
from pathlib import Path
import csv, json

ROOT = Path(__file__).resolve().parent.parent
claims_path = ROOT / "data" / "claims.json"
out_path = ROOT / "output" / "research_tracker.csv"

claims = json.loads(claims_path.read_text(encoding="utf-8"))
fields = ["claim_id", "claim", "as_of", "verdict", "confidence",
          "primary_source", "secondary_source", "reasoning", "checked_by_human"]
with out_path.open("w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=fields)
    w.writeheader()
    for c in claims:
        w.writerow({
            "claim_id": c["claim_id"], "claim": c["claim"], "as_of": c["as_of"],
            "verdict": "", "confidence": "", "primary_source": "",
            "secondary_source": "", "reasoning": "", "checked_by_human": "no"
        })
print(f"Created {out_path} with {len(claims)} claims.")
print("Research every claim and complete the blank fields using cited evidence.")
