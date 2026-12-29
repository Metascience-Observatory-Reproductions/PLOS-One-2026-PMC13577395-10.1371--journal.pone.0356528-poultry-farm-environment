"""Compare Fig 9 (bar charts of the 15 daily means) with Table 6, and draw Table 6 on it.

Reads the Fig 9 image embedded in the article PDF (sources/PMC13577395.1.pdf, page 18),
measures the top of every bar, converts it to axis units with two labelled ticks per panel
(constants below; read off the figure, never fitted to the data) and writes:

- fig9_bar_heights.csv: one row per bar: panel, day, bar height read off the figure, the
  Table 6 value, and for panels (e) and (f) the uniform draw at the matching stream position;
- figure_comparison.csv: one row per panel;
- overlays/figure_9_overlay.png: published figure (left) and the same figure with the
  Table 6 means drawn as red dashes over the bars (right).

Run with --check to draw a short mark at every labelled tick instead (calibration check).
"""

import csv
import sys
from pathlib import Path

import fitz  # PyMuPDF
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib import patheffects as pe  # noqa: E402

import fetch_sources

fetch_sources.fetch()   # downloads what this script reads into sources/, if it is not there

HERE = Path(__file__).resolve().parent
PDF = HERE / "sources" / "PMC13577395.1.pdf"
PAGE = 17  # 0-based: page 18 holds Fig 9

# Calibration: pixel row (in the 2294 x 1509 embedded image) of two labelled ticks per
# panel: the 0 tick (the x-axis line) and the highest labelled tick that has a tick mark.
# Tick marks were located as the short dark marks left of each y-axis line.
PANELS = {
    # panel: (Table 6 column or None, y-axis x pixel, right edge, top row to search,
    #         row of tick 0, row of top tick, top tick value, number of day slots, title)
    "a": ("Temperature Mean (°C)", 108, 1100, 70, 337.0, 75.6, 40.0, 15, "Temperature mean (°C)"),
    "b": ("Humidity Mean (%)", 1341, 2280, 70, 341.0, 73.1, 80.0, 15, "Humidity mean (%)"),
    "c": ("Dust Concentration Mean (mg/m3)", 195, 1100, 580, 851.8, 585.1, 18.0, 14,
          "Dust mean (mg/m3)"),
    "d": ("Ammonia Concentration Mean (PPM)", 1320, 2280, 580, 852.9, 588.4, 9.0, 15,
          "Ammonia mean (PPM)"),
    "e": (None, 153, 1100, 1095, 1359.5, 1133.0, 7.0, 15, "Methane mean (PPM)"),
    "f": (None, 1339, 2280, 1095, 1362.8, 1105.6, 70.0, 15, "Light mean (lux)"),
}
# Labelled ticks per panel, for the --check calibration marks
TICKS = {"a": range(0, 41, 5), "b": range(0, 81, 10), "c": range(0, 19, 2),
         "d": range(0, 10, 1), "e": range(0, 8, 1), "f": range(0, 71, 10)}
# Stream positions of panels (e) and (f) in the seed-42 uniform stream (not in any table)
DRAWS = {"e": 60, "f": 75}


def load_image():
    doc = fitz.open(PDF)
    xref = doc[PAGE].get_images()[0][0]
    pix = fitz.Pixmap(doc, xref)
    img = np.frombuffer(pix.samples, dtype=np.uint8).reshape(pix.height, pix.width, pix.n)
    return img[:, :, :3].copy()


def to_value(row, p):
    _, _, _, _, r0, rt, vt, _, _ = PANELS[p]
    return (r0 - row) / (r0 - rt) * vt


def to_row(value, p):
    _, _, _, _, r0, rt, vt, _, _ = PANELS[p]
    return r0 - value / vt * (r0 - rt)


def measure_bars(img, p):
    """(x centre, top row, left, right, colour) of each coloured bar in panel p"""
    _, x0, x1, ytop, r0, _, _, _, _ = PANELS[p]
    a = img.astype(int)
    sat = (a.max(2) - a.min(2)) > 70
    base = int(r0) - 3
    cols = np.where(sat[base, x0 + 3:x1])[0] + x0 + 3
    groups, cur = [], []
    for x in cols:
        if cur and x - cur[-1] > 2:
            groups.append(cur)
            cur = []
        cur.append(x)
    groups.append(cur)
    bars = []
    for g in groups:
        if len(g) < 15:
            continue
        inner = g[3:-3]
        tops = [np.where(sat[ytop:base, x])[0][0] + ytop for x in inner]
        rgb = a[base - 5, g[len(g) // 2]]
        colour = "red" if rgb[0] > rgb[2] else "blue"
        bars.append((float(np.mean(g)), float(np.median(tops)) - 0.5, g[0], g[-1], colour))
    return bars


def main(check=False):
    img = load_image()
    table = list(csv.DictReader(open(HERE / "table6.csv", encoding="utf-8")))
    cmp_rows = list(csv.DictReader(open(HERE / "compare.csv", encoding="utf-8")))
    u = np.random.RandomState(42).random_sample(90)

    bar_rows, panel_rows, marks = [], [], []
    for p, (col, *_rest) in PANELS.items():
        n_slots = PANELS[p][7]
        bars = measure_bars(img, p)
        xs = [b[0] for b in bars]
        # day slots: evenly spaced between the first and the last bar
        slot = (xs[-1] - xs[0]) / (n_slots - 1)
        px_unit = PANELS[p][6] / (PANELS[p][4] - PANELS[p][5])  # axis units per pixel
        diffs = []
        for xc, top, left, right, colour in bars:
            day = int(round((xc - xs[0]) / slot)) + 1
            height = to_value(top, p)
            rec = {"panel": p, "day": day, "bar_height": f"{height:.2f}", "colour": colour,
                   "table6_value": "", "table6_reproduced": "", "draw_position": "", "draw_u": ""}
            if col is not None and day <= len(table):
                pub = float(table[day - 1][col])
                rep = cmp_rows[day - 1][f"{col}_published"] == table[day - 1][col]
                rec["table6_value"] = table[day - 1][col]
                rec["table6_reproduced"] = "yes" if rep else "no"
                diffs.append(height - pub)
                marks.append((p, left, right, pub))
            if p in DRAWS:
                pos = DRAWS[p] + day - 1
                rec["draw_position"] = pos
                rec["draw_u"] = f"{u[pos]:.6f}"
            bar_rows.append(rec)
        n_days = len(table)
        prow = {"panel": f"9{p}", "title": PANELS[p][8], "bars_plotted": len(bars),
                "table6_values": n_days if col else 0,
                "read_accuracy": f"±{px_unit:.3f}"}
        if col:
            d = np.array(diffs)
            tol = 2 * px_unit
            prow.update({"bars_within_2px": int((np.abs(d) <= tol).sum()),
                         "mean_bar_minus_table": f"{d.mean():+.2f}",
                         "min_bar_minus_table": f"{d.min():+.2f}",
                         "max_bar_minus_table": f"{d.max():+.2f}"})
        else:
            days = [r["day"] for r in bar_rows if r["panel"] == p]
            h = np.array([float(r["bar_height"]) for r in bar_rows if r["panel"] == p])
            uu = np.array([u[DRAWS[p] + d - 1] for d in days])
            prow.update({"bars_within_2px": "", "mean_bar_minus_table": "",
                         "min_bar_minus_table": "", "max_bar_minus_table": "",
                         "corr_with_draws": f"{np.corrcoef(uu, h)[0, 1]:.4f}",
                         "draws": f"{DRAWS[p]}-{DRAWS[p] + 14}"})
        panel_rows.append(prow)

    keys = ["panel", "day", "bar_height", "colour", "table6_value", "table6_reproduced",
            "draw_position", "draw_u"]
    with open(HERE / "fig9_bar_heights.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys)
        w.writeheader()
        w.writerows(bar_rows)
    keys = ["panel", "title", "bars_plotted", "table6_values", "bars_within_2px",
            "read_accuracy", "mean_bar_minus_table", "min_bar_minus_table",
            "max_bar_minus_table", "corr_with_draws", "draws"]
    with open(HERE / "figure_comparison.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=keys, restval="")
        w.writeheader()
        w.writerows(panel_rows)

    h, wd = img.shape[:2]
    fig, axes = plt.subplots(1, 2, figsize=(2 * wd / 150, h / 150 + 0.6), dpi=100)
    for ax in axes:
        ax.imshow(img)
        ax.set_axis_off()
    axes[0].set_title("Fig 9 as published", fontsize=16)
    ax = axes[1]
    if check:
        for p, ticks in TICKS.items():
            xa = PANELS[p][1]
            for t in ticks:
                ax.plot([xa - 30, xa + 30], [to_row(t, p)] * 2, color="magenta", lw=1)
        ax.set_title("calibration check: magenta marks at labelled ticks", fontsize=16)
        out = HERE / "sources" / "figure_9_calibration_check.png"
    else:
        for p, left, right, val in marks:
            ax.plot([left - 6, right + 6], [to_row(val, p)] * 2, color="red", lw=2.4,
                    path_effects=[pe.Stroke(linewidth=4.4, foreground="black"), pe.Normal()])
        n_red = len(marks)
        within = sum(int(r["bars_within_2px"]) for r in panel_rows if r["bars_within_2px"] != "")
        ax.plot([], [], color="red", lw=2.4,
                path_effects=[pe.Stroke(linewidth=4.4, foreground="black"), pe.Normal()],
                label="Table 6 mean (reproduced by seed 42 uniform draws); (e) and (f) have no table values")
        fig.legend(loc="lower right", fontsize=14, frameon=False)
        ax.set_title(f"Fig 9 (a)-(d): {within} of {n_red} bars within 2 pixels of the "
                     f"Table 6 value drawn on top (red)", fontsize=16)
        out = HERE / "overlays" / "figure_9_overlay.png"
    out.parent.mkdir(exist_ok=True)
    fig.tight_layout(rect=(0, 0.04, 1, 0.965))
    fig.savefig(out, dpi=100)
    print(f"wrote {out.relative_to(HERE)}")
    for r in panel_rows:
        print({k: v for k, v in r.items() if v != ""})


if __name__ == "__main__":
    main(check="--check" in sys.argv)
