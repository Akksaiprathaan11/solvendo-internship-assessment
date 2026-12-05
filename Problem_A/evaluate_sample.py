"""Evaluate predictions only on A IDs represented in the supplied sample key.

The key includes positive pairs and blank-B rows, but it is a sample, not a
complete label set for all 50,000 A records. Predictions outside that sampled
A population are therefore not counted as false positives.
"""
from pathlib import Path
import argparse
import pandas as pd

ROOT = Path(__file__).resolve().parent

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--predicted", default=str(ROOT/"output"/"matches.csv"))
    p.add_argument("--key", default=str(ROOT/"data"/"sample_key.csv"))
    args = p.parse_args()
    pred = pd.read_csv(args.predicted, header=None, names=["a_record_id","b_record_id"], dtype=str)
    key = pd.read_csv(args.key, dtype=str).fillna("")
    sample_a = set(key.a_record_id)
    truth = set(map(tuple, key.loc[key.b_record_id.ne(""), ["a_record_id","b_record_id"]].drop_duplicates().to_numpy()))
    guesses_all = set(map(tuple, pred[["a_record_id","b_record_id"]].drop_duplicates().to_numpy()))
    guesses = {pair for pair in guesses_all if pair[0] in sample_a}
    tp = len(truth & guesses)
    precision = tp/len(guesses) if guesses else 0
    recall = tp/len(truth) if truth else 0
    print(f"A IDs represented in sample key: {len(sample_a)}")
    print(f"Unique positive reference pairs: {len(truth)}")
    print(f"Predicted pairs for sampled A IDs: {len(guesses)}")
    print(f"Overlap / true positives: {tp}")
    print(f"Sample precision: {precision:.4f}")
    print(f"Sample recall: {recall:.4f}")
    print(f"Predicted pairs outside sampled A IDs (not scored): {len(guesses_all-guesses)}")
    print("Caution: sample_key is a partial sample, not a complete label set for all records.")

if __name__ == "__main__":
    main()
