
from pathlib import Path
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))

from src.matcher import load_register, build_candidates, score_pair

a = load_register(str(ROOT / "data" / "register_a.csv"), "A")
b = load_register(str(ROOT / "data" / "register_b.csv"), "B")
key = pd.read_csv(ROOT / "data" / "sample_key.csv", dtype=str).fillna("")

a_index = {rid: i for i, rid in enumerate(a["record_id"])}
b_index = {rid: i for i, rid in enumerate(b["record_id"])}

truth = key.loc[key["b_record_id"].ne(""),
                ["a_record_id", "b_record_id"]].drop_duplicates()

truth = [
    (a_index[x], b_index[y])
    for x, y in truth.itertuples(index=False, name=None)
    if x in a_index and y in b_index
]

a_rows = a.to_dict("records")
b_rows = b.to_dict("records")

print(f"Known positive pairs: {len(truth)}")
print("\nCandidate-generation diagnostic")
print("=" * 65)

for k in [6, 12, 24, 48]:
    candidates = build_candidates(a, b, top_k=k)

    present = 0
    score_pass = 0
    best_match = 0
    accepted_by_rule = 0

    for i, true_j in truth:
        js = candidates.get(i, set())

        if true_j not in js:
            continue

        present += 1
        true_score, _ = score_pair(a_rows[i], b_rows[true_j])

        if true_score >= 82:
            score_pass += 1

        ranked = sorted(
            [
                (score_pair(a_rows[i], b_rows[j])[0], j)
                for j in js
            ],
            reverse=True
        )

        if ranked and ranked[0][1] == true_j:
            best_match += 1

        best = ranked[0][0] if ranked else 0
        second = ranked[1][0] if len(ranked) > 1 else 0

        if true_score == best and (
            best >= 82 and (best - second >= 4 or best >= 96)
        ):
            accepted_by_rule += 1

    print(f"\nTop-k = {k}")
    print(f"True pairs generated: {present}/{len(truth)} "
          f"({present / len(truth):.2%})")
    print(f"True-pair score >= 82: {score_pass}")
    print(f"True pair ranked first: {best_match}")
    print(f"Passes current acceptance rule: {accepted_by_rule}")

print("\nDiagnostic complete. Original output files were not modified.")
