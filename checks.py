"""Supporting observations for Khan et al. 2018 (RSC Adv. 8, 25423), ESI Tables 2-7 and Tables 2-3.

Reads the transcriptions (tables_2_3.csv, esi_tables_2_5.csv, esi_tables_6_7.csv) and
figure_comparison.csv (written by make_overlays.py). Observation 6 replays MATLAB's default
stream with NumPy to describe the rejection loops; the others need no generator.
"""

import csv
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOLTS = ["0 V", "0.5 V", "1.0 V", "1.5 V", "2.0 V", "2.5 V", "3.0 V", "3.5 V", "4.0 V", "4.5 V", "5.0 V"]
BASE = {"ESI Table 2": "Table 2", "ESI Table 3": "Table 2", "ESI Table 4": "Table 3", "ESI Table 5": "Table 3"}


def load(name):
    t = {}
    for r in csv.DictReader(open(HERE / name)):
        t.setdefault(r["table"], []).append(r)
    return t


main, esi, force = load("tables_2_3.csv"), load("esi_tables_2_5.csv"), load("esi_tables_6_7.csv")
M = {k: np.array([[float(r[v]) for v in VOLTS] for r in rows]) for k, rows in main.items()}
E = {k: np.array([[float(r[v]) for v in VOLTS] for r in rows]) for k, rows in esi.items()}

# 1 ------------------------------------------------------------------------------------
inc = {k: E[k] - M[BASE[k]] for k in E}
allinc = np.stack([inc[k] for k in E])
print("1. Only upward shifts.")
print(f"   {int((allinc >= 0).sum())} of {allinc.size} ESI cells are at least the same cell of the article's table "
      f"(Table 2 for ESI Tables 2-3, Table 3 for ESI Tables 4-5).")
for name, cols in [("0-0.5 V", slice(0, 2)), ("1.0-4.0 V", slice(2, 9)), ("4.5-5.0 V", slice(9, 11))]:
    a = allinc[:, :, cols]
    print(f"   increments at {name}: {a.min():.4f} to {a.max():.4f} mm")
z_main = sum(int((M[k][:, 0] == 0).sum()) for k in M)
z_esi = np.concatenate([E[k][:, 0] for k in E])
print(f"   At 0 V the article's Tables 2 and 3 print 0 in {z_main} of 20 rows; ESI Tables 2-5 print "
      f"{z_esi.min():.3f}-{z_esi.max():.3f} mm ({int((z_esi > 0).sum())} of 40 cells non-zero).")

# 2 ------------------------------------------------------------------------------------
printed = {"Table 2": (12.05, 0.291), "Table 3": (15.05, 0.206), "ESI Table 2": (12.1253, 0.286),
           "ESI Table 3": (12.131, 0.268), "ESI Table 4": (15.110, 0.218), "ESI Table 5": (15.122, 0.210)}
print("2. Printed 'Mean' and 'Standard deviation' under each table, against the 5.0 V column:")
for k, (pm, ps) in printed.items():
    col = (M.get(k) if k in M else E[k])[:, 10]
    print(f"   {k}: printed mean {pm}, SD {ps}; recomputed mean {col.mean():.4f}, "
          f"SD {col.std(ddof=1):.4f} (n-1) / {col.std(ddof=0):.4f} (n)")

# 3 ------------------------------------------------------------------------------------
print("3. 4.5 V below 4.0 V in the same row:")
for k in list(M) + list(E):
    a = M[k] if k in M else E[k]
    print(f"   {k}: {int((a[:, 9] < a[:, 8]).sum())} of 10 rows")

# 4 ------------------------------------------------------------------------------------
print("4. Printed precision of the ESI cells:")
dec = [len(r[v].split(".")[1]) for rows in esi.values() for r in rows for v in VOLTS]
cells = [(k, r["Deflection (mm)"], v, r[v]) for k, rows in esi.items() for r in rows for v in VOLTS
         if len(r[v].split(".")[1]) != 3]
print(f"   {dec.count(3)} of {len(dec)} cells have 3 decimals; the others: {cells}")
cls = {}
for r in csv.DictReader(open(HERE / "compare.csv")):
    for v in VOLTS:
        p = r[f"{v}_published"]
        nd = len(p.split(".")[1])
        v4 = Decimal(f"{np.round(float(r[f'{v}_generated']), 4):.4f}")
        q = Decimal(1).scaleb(-nd)
        t, rd = v4.quantize(q, ROUND_FLOOR) == Decimal(p), v4.quantize(q, ROUND_HALF_UP) == Decimal(p)
        key = "both" if t and rd else "truncated only" if t else "rounded only" if rd else "neither"
        cls.setdefault(r["table"], {}).setdefault(key, 0)
        cls[r["table"]][key] += 1
for k, c in cls.items():
    print(f"   {k}: printed digits vs the 4-decimal generated value (compare.csv): {c}")

# 5 ------------------------------------------------------------------------------------
print("5. Force tables (ESI Tables 6 and 7), 5 V column, against the printed summary:")
fprinted = {"ESI Table 6": (4.429, 0.445, "90.50%"), "ESI Table 7": (5.834, 0.135, "94.60%")}
for k, (pm, ps, rep) in fprinted.items():
    col = np.array([float(r["5 V"]) for r in force[k]])
    print(f"   {k}: printed mean {pm} mN, SD {ps} mN, repeatability {rep}; recomputed mean {col.mean():.4f}, "
          f"SD {col.std(ddof=1):.4f} (n-1) / {col.std(ddof=0):.4f} (n); "
          f"100*(1 - SD/mean) = {100 * (1 - ps / pm):.2f}% from the printed values")

# 6 ------------------------------------------------------------------------------------
u = np.random.RandomState(5489).random_sample(14000)   # MATLAB rng('default'); rand


def runs(start, n_runs=None, stop=13500):
    p, out, rej = start, [], {0.7: [], 4.0: [], 0.1: []}
    acc = {0.7: [], 4.0: [], 0.1: []}
    while p < stop and (n_runs is None or len(out) < n_runs):
        for k, lo in ((0.8, 0.7), (4.1, 4.0), (0.2, 0.1)):
            while k * u[p] < lo:
                rej[lo].append(k * u[p])
                p += 1
            acc[lo].append(k * u[p])
            p += 1
        out.append(p)
        p += 110
    return out, rej, acc


blocks, rej, acc = runs(0, n_runs=80)
hit = {b: i + 1 for i, b in enumerate(blocks) if b in (906, 1048, 13146, 13308)}
print("6. Multipliers by rejection.")
print(f"   Run from draw 0, the routine's blocks start at draws {blocks[:6]} and so on; the blocks of "
      f"ESI Tables 4, 5, 2 and 3 (draws 906, 1048, 13146, 13308) are runs {sorted(hit.values())}.")
print(f"   Over 80 runs the three loops reject {len(rej[0.7])}, {len(rej[4.0])} and {len(rej[0.1])} draws; "
      f"the largest rejected values ({max(rej[0.7]):.6f}, {max(rej[4.0]):.6f}, {max(rej[0.1]):.6f}) and the smallest "
      f"accepted ({min(acc[0.7]):.6f}, {min(acc[4.0]):.6f}, {min(acc[0.1]):.6f}) bracket 0.7, 4.0 and 0.1.")
sync = [s for s in range(0, 906) if 906 in runs(s, stop=1000)[0]]
print(f"   Starting the routine at any of {len(sync)} of the 906 positions 0-905 also gives a block at draw 906, "
      f"so the stream pins down the routine's runs but not what drew the draws before the first table.")
between = [b for b in blocks if 1048 < b < 13146]
print(f"   Between ESI Table 5 (run 6) and ESI Table 2 (run 79) the routine makes {len(between)} more blocks "
      f"that are in no table of the paper.")

# 7 ------------------------------------------------------------------------------------
fc = list(csv.DictReader(open(HERE / "figure_comparison.csv")))
print("7. Figures 12 and 13 (raster, read at the figures' own grid lines; tolerance ±0.15 mm):")
for fig in ("12", "13"):
    for s in dict.fromkeys(r["series"] for r in fc if r["figure"] == fig):
        rr = [r for r in fc if r["figure"] == fig and r["series"] == s and r["agrees"] != ""]
        d = [float(r["diff_mm"]) for r in rr]
        print(f"   Figure {fig}, {s} vs '{rr[0]['paired_curve']}': {sum(int(r['agrees']) for r in rr)} of {len(rr)} "
              f"readable voltages agree; table mean - curve {min(d):+.2f} to {max(d):+.2f} mm")
    esi_rows = [r for r in fc if r["figure"] == fig and r["series"].startswith("ESI") and r["agrees"] != ""]
    above = sum(float(r["diff_mm"]) > 0 for r in esi_rows if r["voltage"] in VOLTS[2:9])
    n_mid = sum(1 for r in esi_rows if r["voltage"] in VOLTS[2:9])
    print(f"   Figure {fig}: at 1.0-4.0 V the ESI means lie above their paired curve at {above} of {n_mid} readable points.")
    low = [r for r in esi_rows if r["voltage"] in VOLTS[:2]]
    print(f"   Figure {fig}: at 0 and 0.5 V they lie below it at {sum(float(r['diff_mm']) < 0 for r in low)} of {len(low)}.")

# 8 ------------------------------------------------------------------------------------
print("8. Count of repeats: each membrane has one article table and two ESI tables of 10 rows "
      f"({len(main['Table 2'])} + {len(esi['ESI Table 2'])} + {len(esi['ESI Table 3'])} rows for SPEES/PVDF/Pt), "
      "matching the text's '3 × 10 (30) times'.")
