"""Draw the tables' trial means on the published Figures 12 and 13 and compare them with the curves.

Figures 12 and 13 ("Deflection performance of SPEES/PVDF/Pt [SPEES/PVDF/SGO/Pt] for hysteresis
analysis") are raster images. The full-size JPEGs from the PMC Open Access bucket are read
from sources/ (c8ra03554g-f12.jpg, 774 x 571 pixels; c8ra03554g-f13.jpg, 775 x 570 pixels).
Each plots four curves from -5 to 5 V: "Forward behavior" (red), "Trial 1", "Trial 2" and
"Compensated by PID controller" (black, dotted). In Figure 12 Trial 1 is blue and Trial 2
green; in Figure 13 Trial 1 is green and Trial 2 blue. The text says: "To plot and observe the
deflection hysteresis behavior of the fabricated IPMCs, the average value of each set of 10
experiments was taken as one trial at multiple repeats."

For the voltages of the tables (0-5 V) this script
- recomputes the mean of the 10 experiments per voltage for the article's Tables 2 and 3
  (first trial) and for ESI Tables 2-5 (every cell reproduced by replay.py);
- reads each coloured curve's height at each voltage from the image (mean row of the pixels
  of that colour within 3 pixels of the voltage's position, inside the plot area; at 5 V,
  where all curves end on one shared black square, the centre of that square);
- writes figure_comparison.csv and overlays/figure_12_overlay.png, figure_13_overlay.png.

Axis calibration comes only from the figures' own labelled grid lines (pixel centres of the
grey grid lines, measured in the JPEGs).
"""

import csv
from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.image as mpimg  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402

HERE = Path(__file__).resolve().parent
VOLTS = ["0 V", "0.5 V", "1.0 V", "1.5 V", "2.0 V", "2.5 V", "3.0 V", "3.5 V", "4.0 V", "4.5 V", "5.0 V"]
V = np.arange(11) * 0.5
TOL_MM = 0.15
CHECK_TICKS = False      # True draws calibration marks at every labelled tick

FIGS = {
    "12": dict(
        image="c8ra03554g-f12.jpg",
        title="Figure 12, SPEES/PVDF/Pt",
        # x grid lines labelled "-4" and "4"; y grid lines labelled "10" and "-10"
        x_tick=(-4.0, 4.0), x_px=(113.53, 693.41), y_tick=(10.0, -10.0), y_px=(76.05, 483.92),
        plot_top=29, y_ticks=range(-10, 11, 5),
        curves={"Forward behavior": "red", "Trial 1": "blue", "Trial 2": "green"},
        series=[("Table 2 (first trial)", "Table 2", "Forward behavior"),
                ("ESI Table 2", "ESI Table 2", "Trial 1"),
                ("ESI Table 3", "ESI Table 3", "Trial 2")]),
    "13": dict(
        image="c8ra03554g-f13.jpg",
        title="Figure 13, SPEES/PVDF/SGO/Pt",
        # x grid lines labelled "-4" and "4"; y grid lines labelled "15" and "-15"
        x_tick=(-4.0, 4.0), x_px=(119.94, 695.98), y_tick=(15.0, -15.0), y_px=(32.06, 521.98),
        plot_top=25, y_ticks=range(-15, 16, 5),
        curves={"Forward behavior": "red", "Trial 1": "green", "Trial 2": "blue"},
        series=[("Table 3 (first trial)", "Table 3", "Forward behavior"),
                ("ESI Table 4", "ESI Table 4", "Trial 1"),
                ("ESI Table 5", "ESI Table 5", "Trial 2")]),
}


def x_px(c, v):
    return c["x_px"][0] + (np.asarray(v) - c["x_tick"][0]) * (c["x_px"][1] - c["x_px"][0]) / (c["x_tick"][1] - c["x_tick"][0])


def y_px(c, mm):
    return c["y_px"][0] + (np.asarray(mm) - c["y_tick"][0]) * (c["y_px"][1] - c["y_px"][0]) / (c["y_tick"][1] - c["y_tick"][0])


def mm_of(c, py):
    return c["y_tick"][0] + (py - c["y_px"][0]) * (c["y_tick"][1] - c["y_tick"][0]) / (c["y_px"][1] - c["y_px"][0])


# --- the tables' means ----------------------------------------------------------------
rows = list(csv.DictReader(open(HERE / "tables_2_3.csv"))) + list(csv.DictReader(open(HERE / "esi_tables_2_5.csv")))
means = {}
for t in ["Table 2", "Table 3", "ESI Table 2", "ESI Table 3", "ESI Table 4", "ESI Table 5"]:
    rr = [r for r in rows if r["table"] == t]
    assert len(rr) == 10
    means[t] = np.array([np.mean([float(r[v]) for r in rr]) for v in VOLTS])
cmp_rows = list(csv.DictReader(open(HERE / "compare.csv")))
n_cells = {t: sum(1 for r in cmp_rows if r["table"] == t) * 11 for t in means if t.startswith("ESI")}

out = []
for fig, c in FIGS.items():
    img = mpimg.imread(HERE / "sources" / c["image"])[:, :, :3].astype(int)
    R, G, B = img[:, :, 0], img[:, :, 1], img[:, :, 2]
    mask = {"red": (R > 150) & (G < 90) & (B < 90),
            "blue": (B > 170) & (R < 90) & (G < 90),
            "green": (G > 70) & (R < 70) & (B < 70) & (G > R + 40)}
    top, bottom = c["plot_top"] + 3, int(y_px(c, -0.7))     # the tables' range: 0 mm and up
    read = {}
    for curve, colour in c["curves"].items():
        vals = []
        for v in V:
            x = int(round(float(x_px(c, v))))
            if v == 5.0:
                # every curve ends on one shared black square at 5 V: read its centre
                ys, _ = np.nonzero(img[top:bottom, max(x - 3, 0):x + 4].max(2) < 70)
                vals.append(float(mm_of(c, (ys.min() + ys.max()) / 2 + top)))
                continue
            ys, _ = np.nonzero(mask[colour][top:bottom, max(x - 3, 0):x + 4])
            vals.append(float(mm_of(c, ys.mean() + top)) if len(ys) else float("nan"))
        read[curve] = np.array(vals)
    c["read"], c["img"] = read, img
    for label, table, curve in c["series"]:
        for k, v in enumerate(VOLTS):
            mv, cv = means[table][k], read[curve][k]
            others = [(abs(mv - read[q][k]), q) for q in c["curves"] if read[q][k] == read[q][k]]
            near = min(others) if others else (float("nan"), "")
            out.append({"figure": fig, "series": label, "voltage": v, "table_mean_mm": f"{mv:.4f}",
                        "paired_curve": curve, "curve_read_mm": "" if cv != cv else f"{cv:.2f}",
                        "diff_mm": "" if cv != cv else f"{mv - cv:+.2f}",
                        "agrees": "" if cv != cv else int(abs(mv - cv) <= TOL_MM),
                        "nearest_curve": near[1], "nearest_diff_mm": "" if near[0] != near[0] else f"{near[0]:.2f}"})

with open(HERE / "figure_comparison.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)

# --- overlays -----------------------------------------------------------------------------
(HERE / "overlays").mkdir(exist_ok=True)
for fig, c in FIGS.items():
    img = c["img"]
    h, w_ = img.shape[:2]
    sel = [o for o in out if o["figure"] == fig and o["agrees"] != ""]
    first = [o for o in sel if "first trial" in o["series"]]
    esi = [o for o in sel if o["series"].startswith("ESI")]
    gap = max(abs(float(o["diff_mm"])) for o in esi)
    fig_, axes = plt.subplots(1, 2, figsize=(2 * w_ / 50, h / 50 + 1.4), dpi=100)
    for ax in axes:
        ax.imshow(img.astype(np.uint8), interpolation="lanczos")
        ax.set_xlim(0, w_)
        ax.set_ylim(h, 0)
        ax.axis("off")
    axes[0].set_title(f"{c['title']}: as published", fontsize=15)
    ax = axes[1]
    (l1, t1, _), (l2, t2, _), (l3, t3, _) = c["series"]
    ax.plot(x_px(c, V), y_px(c, means[t1]), "o", ms=11, mfc="none", mec="#00bfff", mew=2.2,
            label=f"{l1} mean")
    ax.plot(x_px(c, V), y_px(c, means[t2]), "s", ms=11, mfc="none", mec="#d00000", mew=2.2,
            label=f"{l2} mean ({n_cells[t2]} of {n_cells[t2]} cells reproduced)")
    ax.plot(x_px(c, V), y_px(c, means[t3]), "D", ms=10, mfc="none", mec="#ff7f0e", mew=2.2,
            label=f"{l3} mean ({n_cells[t3]} of {n_cells[t3]} cells reproduced)")
    if CHECK_TICKS:
        for tv in range(-5, 6):
            ax.plot([x_px(c, tv)] * 2, [y_px(c, c["y_tick"][1]) + 8, y_px(c, c["y_tick"][1]) + 16], "c-", lw=3)
        for tv in c["y_ticks"]:
            ax.plot([x_px(c, -5.2), x_px(c, -5.05)], [y_px(c, tv)] * 2, "c-", lw=3)
    ax.legend(loc="upper left", bbox_to_anchor=(0.07, 0.93), fontsize=11, framealpha=0.95)
    ax.set_title(f"{c['title']}: first-trial means on 'Forward behavior' at "
                 f"{sum(int(o['agrees']) for o in first)} of {len(first)} voltages;\nESI means on their paired "
                 f"trial curve at {sum(int(o['agrees']) for o in esi)} of {len(esi)} (±{TOL_MM} mm; largest gap {gap:.2f} mm)",
                 fontsize=13)
    fig_.text(0.5, 0.01, "Right: means of the 10 experiments per voltage, recomputed from the tables, drawn at the "
              "figure's own axis calibration (grid lines -4/4 V and the outer labelled deflection grid lines).",
              ha="center", fontsize=11)
    fig_.tight_layout(rect=(0, 0.03, 1, 1))
    fig_.savefig(HERE / "overlays" / f"figure_{fig}_overlay.png", dpi=100)
    plt.close(fig_)
    print(f"Figure {fig}: first-trial means on 'Forward behavior' {sum(int(o['agrees']) for o in first)} of "
          f"{len(first)}; ESI means on their paired curve {sum(int(o['agrees']) for o in esi)} of {len(esi)} "
          f"(±{TOL_MM} mm), largest gap {gap:.2f} mm")
print("wrote figure_comparison.csv and overlays/figure_12_overlay.png, overlays/figure_13_overlay.png")
