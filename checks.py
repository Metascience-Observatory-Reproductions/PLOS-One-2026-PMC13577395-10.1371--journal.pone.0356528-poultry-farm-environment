"""Consistency checks on Tables 4-8 and Fig 9 of the paper. Numbers from other tables are
transcribed from the article below; Table 6 is read from table6.csv; Fig 9 bar heights are
read from figure_comparison.csv and fig9_bar_heights.csv (written by make_overlays.py)."""

import csv
from decimal import ROUND_DOWN, ROUND_HALF_EVEN, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
t6 = list(csv.DictReader(open(HERE / "table6.csv", encoding="utf-8")))
cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
MEAN = {"Temperature": "Temperature Mean (°C)", "Humidity": "Humidity Mean (%)",
        "Dust": "Dust Concentration Mean (mg/m3)", "Ammonia": "Ammonia Concentration Mean (PPM)"}
SD = {"Temperature": "Temperature SD", "Humidity": "Humidity SD",
      "Dust": "Dust Concentration SD", "Ammonia": "Ammonia Concentration SD"}
SEM = {"Temperature": "Temperature SEM", "Humidity": "Humidity SEM",
       "Dust": "Dust Concentration SEM", "Ammonia": "Ammonia Concentration SEM"}


def col(name):
    return np.array([float(r[name]) for r in t6])


def gen(name):
    return np.array([float(r[f"{name}_generated"]) for r in cmp_rows])


n = 0


def obs(text):
    global n
    n += 1
    print(f"\n{n}. {text}")


# 1. cut versus rounded
cut_ok = round_ok = total = 0
for r in cmp_rows:
    for k in r:
        if not k.endswith("_published"):
            continue
        c = k[: -len("_published")]
        text, g = r[k], Decimal(r[f"{c}_generated"])
        q = Decimal(1).scaleb(-len(text.split(".")[1]))
        total += 1
        cut_ok += g.quantize(q, rounding=ROUND_DOWN) == Decimal(text)
        round_ok += g.quantize(q, rounding=ROUND_HALF_EVEN) == Decimal(text)
three = [(r["Day"], k[: -len("_published")], r[k]) for r in cmp_rows for k in r
         if k.endswith("_published") and len(r[k].split(".")[1]) == 3]
obs(f"Printing: {cut_ok} of {total} cells equal the generated value cut after the printed "
    f"digits; {round_ok} of {total} equal it rounded. Cells printed with three decimals: {three}.")

# 2. Table 8 (monthly mean of 15 days) against Table 6
T8 = {"Temperature": 31.96, "Humidity": 67.65, "Dust": 7.83, "Ammonia": 4.26}
T7 = {"Temperature": 32.71, "Humidity": 67.23, "Dust": 5.33, "Ammonia": 4.89}
lines = []
for p in T8:
    lines.append(f"   {p}: Table 8 {T8[p]}; mean of the generated values {gen(MEAN[p]).mean():.4f}; "
                 f"mean of the printed Table 6 values {col(MEAN[p]).mean():.4f}; Table 7 mean {T7[p]}")
obs("Table 8 'Monthly mean of 15 days' equals the mean of the unrounded generated Table 6 "
    "columns, rounded to 2 decimals (temperature and ammonia match only the unrounded values); "
    "Table 7 reports other means for the same 15 days:\n" + "\n".join(lines))

# 3. Table 8 methane and light against the draws not printed in Table 6
u = np.random.RandomState(42).random_sample(90)
meth = 7 * u[60:75]
pairs = [(a, b) for a in range(0, 40) for b in range(10, 100)
         if round(a + b * u[75:90].mean(), 2) == 37.63]
obs(f"Draws 60-89 are not printed in any table. Table 8 methane '3.35 ppm' equals the mean of "
    f"7 x draws 60-74 ({meth.mean():.4f}); Table 8 light '37.63 lux' equals the mean of "
    f"a + b x draws 75-89 for the integer pairs (a, b) with 0 <= a < 40, 10 <= b < 100: {pairs}. "
    f"One number each; not counted as reproduced.")

# 4. Fig 9 (e) and (f) bar heights against draws 60-74 and 75-89
fc = list(csv.DictReader(open(HERE / "figure_comparison.csv", encoding="utf-8")))
bars = list(csv.DictReader(open(HERE / "fig9_bar_heights.csv", encoding="utf-8")))
lines = []
for p in ("e", "f"):
    rows = [b for b in bars if b["panel"] == p]
    h = np.array([float(b["bar_height"]) for b in rows])
    x = np.array([float(b["draw_u"]) for b in rows])
    slope, icpt = np.polyfit(x, h, 1)
    pc = [r for r in fc if r["panel"] == f"9{p}"][0]
    lines.append(f"   9{p} {pc['title']}: {len(rows)} bars, draws {pc['draws']}, correlation "
                 f"{pc['corr_with_draws']}, least-squares line {icpt:.2f} + {slope:.2f} x draw")
obs("Fig 9 (e) methane and (f) light bars (read off the figure) follow the unprinted draws "
    "60-74 and 75-89 in order:\n" + "\n".join(lines))

# 5. Fig 9 (a)-(d) against Table 6
lines = []
for r in fc[:4]:
    lines.append(f"   9{r['panel'][1]} {r['title']}: {r['bars_plotted']} bars for "
                 f"{r['table6_values']} Table 6 values; {r['bars_within_2px']} within 2 pixels "
                 f"(read accuracy {r['read_accuracy']} per pixel); bar - table: mean "
                 f"{r['mean_bar_minus_table']}, range {r['min_bar_minus_table']} to "
                 f"{r['max_bar_minus_table']}")
obs("Fig 9 (a)-(d) bar heights against the Table 6 means (same day order):\n" + "\n".join(lines)
    + "\n   Panel (c) has bars for Days 1-14 only; Table 6 has a Day 15 dust value (4.39).")

# 6. Table 7 counts outside the safe range against Table 6 means
LIM = {"Temperature": 39.0, "Humidity": 70.0, "Dust": 15.0}
T7N = {"Temperature": 0, "Humidity": 5, "Dust": 3}
lines = []
for p, lim in LIM.items():
    m = col(MEAN[p])
    days = [int(i) + 1 for i in np.where(m > lim)[0]]
    lines.append(f"   {p}: Table 7 {T7N[p]}; Table 6 days with mean > {lim}: {len(days)} {days}")
red = {p: [int(b["day"]) for b in bars if b["panel"] == p and b["colour"] == "red"]
       for p in "abcdef"}
obs("Table 7 'No. of Values Outside Safe Range' equals the number of Table 6 daily means above "
    "the Table 7 'Maximum Allowable Limit':\n" + "\n".join(lines)
    + "\n   Red bars in Fig 9: " + "; ".join(f"({p}) Days {d}" for p, d in red.items())
    + "; Table 7 reports 2 light values outside the safe range.")

# 7. SEM versus SD within Table 6
lines = []
for p in SD:
    s, e = col(SD[p]), col(SEM[p])
    bigger = int((e > s).sum())
    ratio = (s / e) ** 2
    lines.append(f"   {p}: SEM > SD on {bigger} of 15 days; (SD/SEM)^2 ranges "
                 f"{ratio.min():.2f} to {ratio.max():.1f}")
obs("Table 6 SEM and SD columns are drawn independently. With 48 readings a day ('These details "
    "were recorded every half hour, gathering 48 measurements daily'), SD/SEM would be "
    "sqrt(48) = 6.93 and (SD/SEM)^2 = 48:\n" + "\n".join(lines))

# 8. Table 6 unsafe counts against Table 7
uc = {p: np.array([int(r[f"Unsafe Count {k}"]) for r in t6])
      for p, k in [("Temperature", "Temperature"), ("Humidity", "Humidity"),
                   ("Dust", "Dust Concentration")]}
obs("Table 6 'Unsafe Count' columns (not reproduced by any generator tried): "
    + "; ".join(f"{p} total {v.sum()}, non-zero on {(v > 0).sum()} of 15 days" for p, v in uc.items())
    + ". Table 7 reports 0% of temperature values outside the safe range.")

# 9. Table 5 recomputed from Table 4 (sensor validation; not matched by the screen)
T4 = {"UT333s Temperature": [30, 32, 27, 25, 30, 34, 29, 30, 34, 29, 35, 29, 35, 30, 32],
      "UT333s Humidity": [67, 70, 72, 74, 65, 69, 63, 71, 70, 65, 68, 69, 65, 61, 60],
      "UNI-T UT383 (lux)": [73, 12, 60, 30, 82, 48, 13, 98, 23, 18, 62, 60, 27, 48, 69],
      "BH1750 (lux)": [74, 12, 60, 31, 82, 48, 12, 98, 23, 18, 62, 61, 27, 47, 69]}
T5 = {"UT333s Temperature": (30.73, 2.91, 25, 35), "UT333s Humidity": (67.26, 4.04, 60, 74),
      "UNI-T UT383 (lux)": (48.06, 25.69, 12, 93), "BH1750 (lux)": (48.46, 26.44, 12, 98)}
lines = []
for k, v in T4.items():
    v = np.array(v, float)
    lines.append(f"   {k}: Table 5 mean/SD/min/max {T5[k]}; from Table 4 "
                 f"{v.mean():.3f}/{v.std(ddof=1):.3f}/{v.min():.0f}/{v.max():.0f}")
obs("Table 5 recomputed from the Table 4 columns (a selection):\n" + "\n".join(lines))

# 10. Unsafe Count columns against the seed-42 stream
best = {"randint": (0,), "floor-uniform": (0,), "poisson": (0,), "binomial(48,p)": (0,)}
targets = [("Temperature", uc["Temperature"]), ("Humidity", uc["Humidity"])]


def keep(kind, k, *info):
    if k > best[kind][0]:
        best[kind] = (k,) + info


for w in range(0, 1400):
    base = np.random.RandomState(42)
    if w:
        base.randint(0, 2, size=w)          # one 32-bit word per call
    state = base.get_state()
    for high in range(1, 41):
        base.set_state(state)
        r = base.randint(0, high, size=15)
        for p, y in targets:
            keep("randint", int((r == y).sum()), p, f"word offset {w}", f"high {high}")
uu = np.random.RandomState(42).random_sample(800)
for o in range(785):
    for lo in range(0, 5):
        for hi in range(lo + 1, 41):
            r = np.floor(lo + (hi - lo) * uu[o:o + 15])
            for p, y in targets:
                keep("floor-uniform", int((r == y).sum()), p, f"draw offset {o}", f"[{lo},{hi})")
for o in range(0, 450):
    base = np.random.RandomState(42)
    if o:
        base.random_sample(o)
    state = base.get_state()
    for lam in np.arange(0.5, 15.01, 0.5):
        base.set_state(state)
        r = base.poisson(lam, 15)
        for p, y in targets:
            keep("poisson", int((r == y).sum()), p, f"draw offset {o}", f"lambda {lam}")
    for pr in np.arange(0.05, 0.6, 0.05):
        base.set_state(state)
        r = base.binomial(48, pr, 15)
        for p, y in targets:
            keep("binomial(48,p)", int((r == y).sum()), p, f"draw offset {o}", f"p {pr:.2f}")
obs("Unsafe Count columns (temperature, humidity) against the seed-42 stream; best match of "
    "15 values per kind:\n" + "\n".join(f"   {k}: {v[0]} of 15 {v[1:]}" for k, v in best.items()))
