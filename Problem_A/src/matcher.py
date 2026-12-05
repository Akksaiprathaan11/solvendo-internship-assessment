"""Company-record candidate generation, scoring and one-to-one reconciliation."""
from __future__ import annotations
import re
import unicodedata
from datetime import datetime
from functools import lru_cache
from typing import Dict, List, Tuple

import numpy as np
import pandas as pd
from rapidfuzz import fuzz
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

FIELDS = ["record_id", "name", "jurisdiction", "city", "address_line",
          "incorporated", "registry_ref"]

LEGAL_SUFFIXES = {
    "limited", "ltd", "incorporated", "inc", "corporation", "corp",
    "company", "co", "gmbh", "sarl", "sa", "bv", "nv", "pte", "plc",
    "llc", "kk", "ag", " spa", " oy", " ab"
}
COUNTRY_ALIASES = {
    "uk": "GB", "gb": "GB", "united kingdom": "GB",
    "usa": "US", "united states": "US", "us": "US",
    "deutschland": "DE", "germany": "DE",
}

def clean_text(value) -> str:
    if pd.isna(value):
        return ""
    s = unicodedata.normalize("NFKD", str(value))
    s = "".join(ch for ch in s if not unicodedata.combining(ch))
    s = s.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def normalize_name(value) -> str:
    s = clean_text(value)
    tokens = [t for t in s.split() if t not in LEGAL_SUFFIXES]
    # Retain all meaningful tokens; suffixes are removed only for comparison.
    return " ".join(tokens)

def normalize_location(value) -> str:
    return clean_text(value)

def normalize_jurisdiction(value) -> str:
    s = clean_text(value)
    return COUNTRY_ALIASES.get(s, s.upper() if len(s) <= 3 else s)

@lru_cache(maxsize=50000)
def parse_date(value):
    if pd.isna(value) or not str(value).strip():
        return None
    s = str(value).strip()
    if re.fullmatch(r"\d{4}", s):
        return (int(s), None, None)
    # Try common formats first; avoids the cost and ambiguity of per-cell
    # pandas date inference on 100,000 source records.
    for fmt in ("%Y-%m-%d", "%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y",
                "%m-%d-%Y", "%d %b %Y", "%d %B %Y", "%b %d %Y",
                "%B %d %Y", "%Y/%m/%d"):
        try:
            dt = datetime.strptime(s, fmt)
            return (dt.year, dt.month, dt.day)
        except ValueError:
            pass
    m = re.search(r"\b(19|20)\d{2}\b", s)
    return (int(m.group()), None, None) if m else None

def registry_key(value) -> str:
    # A- and B-register references use different prefixes but may share digits.
    s = clean_text(value)
    digits = re.sub(r"\D", "", s)
    return digits if digits else ""

def load_register(path: str, prefix: str) -> pd.DataFrame:
    df = pd.read_csv(path, dtype=str, keep_default_na=False).fillna("")
    missing = set(FIELDS) - set(df.columns)
    if missing:
        raise ValueError(f"{path}: missing columns {sorted(missing)}")
    if df["record_id"].duplicated().any():
        raise ValueError(f"{path}: duplicate record_id values")
    if not df["record_id"].str.match(rf"^{prefix}\d{{6}}$").all():
        raise ValueError(f"{path}: unexpected {prefix}-record ID format")
    for col in ("name", "jurisdiction", "city", "address_line", "incorporated", "registry_ref"):
        df[col] = df[col].astype(str).str.strip()
    df["_name"] = df["name"].map(normalize_name)
    df["_jur"] = df["jurisdiction"].map(normalize_jurisdiction)
    df["_city"] = df["city"].map(normalize_location)
    df["_address"] = df["address_line"].map(normalize_location)
    df["_date"] = df["incorporated"].map(parse_date)
    df["_registry"] = df["registry_ref"].map(registry_key)
    return df

def build_candidates(a: pd.DataFrame, b: pd.DataFrame, top_k: int = 12) -> Dict[int, set]:
    """Generate candidates with an inverted index of distinctive name tokens.

    This scales to the supplied 50k x 50k registers without calculating a full
    pairwise similarity matrix. Candidates sharing rare/name-bearing tokens
    are prioritized; exact normalized-name and registry-digit blocks are added.
    """
    from collections import defaultdict, Counter
    postings = defaultdict(list)
    by_reg, by_name = {}, {}
    token_rows = []
    for j, row in b.iterrows():
        tokens = set(row["_name"].split())
        token_rows.append(tokens)
        for token in tokens:
            if len(token) >= 3:
                postings[token].append(int(j))
        if row["_registry"]:
            by_reg.setdefault(row["_registry"], []).append(int(j))
        if row["_name"]:
            by_name.setdefault(row["_name"], []).append(int(j))
    # Very common tokens create noisy, expensive blocks; keep only useful terms.
    postings = {t: ids for t, ids in postings.items() if len(ids) <= 500}

    result = {}
    for i, row in a.iterrows():
        tokens = set(row["_name"].split())
        counts = Counter()
        for token in tokens:
            if len(token) >= 3:
                for j in postings.get(token, ()):
                    counts[j] += 1
        # Shared distinctive tokens first; a bounded pool keeps comparisons fast.
        ranked = sorted(counts.items(), key=lambda item: (item[1], -item[0]), reverse=True)
        chosen = {j for j, _ in ranked[:max(6, top_k)]}
        if row["_registry"]:
            chosen.update(by_reg.get(row["_registry"], []))
        if row["_name"]:
            chosen.update(by_name.get(row["_name"], []))
        result[int(i)] = chosen
    return result

def _field_similarity(x, y, kind="text"):
    if not x or not y:
        return None
    if kind == "name":
        return float(fuzz.WRatio(x, y))
    if kind == "address":
        return float(fuzz.token_set_ratio(x, y))
    return 100.0 if x == y else float(fuzz.ratio(x, y))

def score_pair(arow, brow) -> Tuple[float, dict]:
    """Weighted score with missing attributes excluded and weights renormalized."""
    features = {}
    name_sim = _field_similarity(arow["_name"], brow["_name"], "name")
    features["name"] = name_sim
    reg_a, reg_b = arow["_registry"], brow["_registry"]
    features["registry"] = (100.0 if reg_a == reg_b else 0.0) if reg_a and reg_b else None
    features["jurisdiction"] = _field_similarity(arow["_jur"], brow["_jur"])
    features["city"] = _field_similarity(arow["_city"], brow["_city"])
    features["address"] = _field_similarity(arow["_address"], brow["_address"], "address")
    da, db = arow["_date"], brow["_date"]
    if da and db:
        if da[0] == db[0] and (da[1] is None or db[1] is None or da[1:] == db[1:]):
            date_sim = 100.0
        elif da[0] == db[0]:
            date_sim = 75.0
        else:
            date_sim = 0.0
        features["date"] = date_sim
    else:
        features["date"] = None

    weights = {"name": 0.50, "registry": 0.20, "jurisdiction": 0.10,
               "city": 0.08, "address": 0.08, "date": 0.04}
    available = [(weights[k], v) for k, v in features.items() if v is not None]
    if not available:
        return 0.0, features
    score = sum(w*v for w, v in available) / sum(w for w, _ in available)

    # Hard contradiction guardrails: a known, conflicting jurisdiction is a
    # strong warning; conflicting registry digits are not by themselves fatal
    # because source registries can reissue identifiers.
    if features["jurisdiction"] == 0:
        score *= 0.82
    # A weak name match should never become a match solely from coincidental fields.
    if name_sim is None or name_sim < 55:
        score = min(score, 59.0)
    return round(float(score), 3), features

def reconcile(a: pd.DataFrame, b: pd.DataFrame, top_k=6,
              threshold=82.0, min_margin=4.0):
    candidates = build_candidates(a, b, top_k=top_k)
    scored = []
    best_by_a = {}
    a_rows = a.to_dict("records")
    b_rows = b.to_dict("records")
    for i, js in candidates.items():
        ranked = []
        for j in js:
            score, feat = score_pair(a_rows[i], b_rows[j])
            ranked.append((score, j, feat))
        ranked.sort(reverse=True, key=lambda x: x[0])
        if ranked:
            best_by_a[i] = ranked
            best, second = ranked[0][0], ranked[1][0] if len(ranked) > 1 else 0.0
            if best >= threshold and (best - second >= min_margin or best >= 96):
                scored.append((best, i, ranked[0][1], second, ranked[0][2]))

    # Greedy global one-to-one assignment: strongest, least ambiguous candidates
    # are accepted first. This is deterministic and prevents duplicate B IDs.
    scored.sort(key=lambda x: (x[0], x[0]-x[3]), reverse=True)
    used_a, used_b, accepted = set(), set(), []
    for score, i, j, second, feat in scored:
        if i in used_a or j in used_b:
            continue
        used_a.add(i); used_b.add(j)
        accepted.append((i, j, score, second, feat))

    matches = pd.DataFrame(
        [(a_rows[i]["record_id"], b_rows[j]["record_id"]) for i,j,_,_,_ in accepted],
        columns=["a_record_id", "b_record_id"]
    )
    diagnostics = pd.DataFrame([
        {"a_record_id": a_rows[i]["record_id"], "b_record_id": b_rows[j]["record_id"],
         "score": score, "runner_up_score": second, **feat}
        for i,j,score,second,feat in accepted
    ])
    return matches, diagnostics
