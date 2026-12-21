"""Regenerate the 12 mean, SEM and SD columns of Table 6 with NumPy and compare every cell.

One program: np.random.seed(42), then np.random.uniform(low, high, 15) for each column in
the order of the stream (means, then SEMs, then SDs; 30 draws between each group are not
printed in Table 6). A published cell is reproduced when it equals the generated value cut
(truncated) after the digits the table prints. Writes compare.csv; exits 1 on any mismatch.
"""

import csv
import sys
from decimal import ROUND_DOWN, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent

# (Table 6 column, low, high), in the order the draws are made
MEANS = [
    ("Temperature Mean (°C)", 28, 36),                # draws 0-14
    ("Humidity Mean (%)", 60, 80),                    # draws 15-29
    ("Dust Concentration Mean (mg/m3)", 0, 17),       # draws 30-44
    ("Ammonia Concentration Mean (PPM)", 0, 8),       # draws 45-59
]
SEMS = [
    ("Temperature SEM", 0.1, 1.0),                    # draws 90-104
    ("Humidity SEM", 0.5, 2.0),                       # draws 105-119
    ("Dust Concentration SEM", 0.1, 1.0),             # draws 120-134
    ("Ammonia Concentration SEM", 0.1, 0.5),          # draws 135-149
]
SDS = [
    ("Temperature SD", 0.5, 2.0),                     # draws 180-194
    ("Humidity SD", 1.0, 3.0),                        # draws 195-209
    ("Dust Concentration SD", 0.5, 2.0),              # draws 210-224
    ("Ammonia Concentration SD", 0.1, 0.7),           # draws 225-239
]

np.random.seed(42)
gen = {}
for name, lo, hi in MEANS:
    gen[name] = np.random.uniform(lo, hi, 15)
np.random.random_sample(30)          # draws 60-89: not printed in Table 6
for name, lo, hi in SEMS:
    gen[name] = np.random.uniform(lo, hi, 15)
np.random.random_sample(30)          # draws 150-179: not printed in Table 6
for name, lo, hi in SDS:
    gen[name] = np.random.uniform(lo, hi, 15)

rows = list(csv.DictReader(open(HERE / "table6.csv", encoding="utf-8")))
cols = [c for c, _, _ in MEANS + SEMS + SDS]
# Table order for compare.csv
order = [c for c in rows[0].keys() if c in cols]


def cut(value, text):
    """value truncated to the number of decimals printed in text"""
    places = len(text.split(".")[1]) if "." in text else 0
    q = Decimal(1).scaleb(-places)
    return Decimal(repr(float(value))).quantize(q, rounding=ROUND_DOWN)


out, n_ok, n_all, per_col, worst = [], 0, 0, {}, 0.0
for i, r in enumerate(rows):
    rec = {"Day": r["Day"]}
    for c in order:
        text = r[c]
        g = float(gen[c][i])
        ok = cut(g, text) == Decimal(text)
        d = float(text) - g
        rec[f"{c}_published"] = text
        rec[f"{c}_generated"] = repr(g)
        rec[f"{c}_diff"] = "0" if d == 0 else f"{d:.2e}"
        n_all += 1
        n_ok += ok
        per_col.setdefault(c, [0, 0])
        per_col[c][0] += ok
        per_col[c][1] += 1
        worst = max(worst, abs(d))
        if not ok:
            print(f"MISMATCH {r['Day']} {c}: published {text}, generated {g!r}")
    out.append(rec)

with open(HERE / "compare.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0].keys()))
    w.writeheader()
    w.writerows(out)

print("NumPy legacy RandomState, np.random.seed(42); np.random.uniform(low, high, 15) per column")
for c in order:
    print(f"  {c}: {per_col[c][0]} of {per_col[c][1]}")
print(f"largest |published - generated|: {worst:.4f} (printed values are cut, not rounded)")
print(f"{n_ok} of {n_all} Table 6 mean, SEM and SD cells reproduced.")
sys.exit(0 if n_ok == n_all else 1)
