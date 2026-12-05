"""Run Problem A reconciliation and write the required headerless matches.csv."""
from pathlib import Path
import argparse
import sys
import pandas as pd

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "src"))
from matcher import load_register, reconcile

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--a", default=str(ROOT/"data"/"register_a.csv"))
    p.add_argument("--b", default=str(ROOT/"data"/"register_b.csv"))
    p.add_argument("--out", default=str(ROOT/"output"/"matches.csv"))
    p.add_argument("--diagnostics", default=str(ROOT/"output"/"match_diagnostics.csv"))
    p.add_argument("--top-k", type=int, default=6)
    p.add_argument("--threshold", type=float, default=82.0)
    p.add_argument("--margin", type=float, default=4.0)
    args = p.parse_args()

    a = load_register(args.a, "A")
    b = load_register(args.b, "B")
    matches, diagnostics = reconcile(a, b, args.top_k, args.threshold, args.margin)
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    matches.to_csv(args.out, index=False, header=False, encoding="utf-8")
    diagnostics.to_csv(args.diagnostics, index=False, encoding="utf-8")
    print(f"A records: {len(a):,}; B records: {len(b):,}")
    print(f"Accepted one-to-one matches: {len(matches):,}")
    print(f"Unmatched A records: {len(a)-len(matches):,}")
    print(f"Saved: {args.out}")
    print(f"Diagnostics: {args.diagnostics}")
    print("NOTE: run the supplied format checker; inspect precision before submission.")

if __name__ == "__main__":
    main()
