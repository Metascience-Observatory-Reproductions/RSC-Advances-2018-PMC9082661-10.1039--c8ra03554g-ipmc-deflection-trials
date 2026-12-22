"""Regenerate ESI Tables 2-5 of Khan et al. 2018 (RSC Adv. 8, 25423) and compare every cell.

One stream: the Mersenne Twister seeded with 5489 (MATLAB's default stream, identical to
NumPy's legacy RandomState(5489).random_sample()), read from draw 0 in order. The same
routine is run 80 times. Each run
  1. draws three multipliers by rejection: c_low = 0.8*u until >= 0.7,
     c_mid = 4.1*u until >= 4.0, c_high = 0.2*u until >= 0.1;
  2. draws a 10 x 11 matrix U column by column (MATLAB's rand(10, 11));
  3. adds base + U .* [c_low c_low c_mid x 7 c_high c_high] and rounds to 4 decimals.
Runs 5 and 6 match ESI Tables 4 and 5 (base: the article's Table 3, SPEES/PVDF/SGO/Pt);
runs 79 and 80 match ESI Tables 2 and 3 (base: Table 2, SPEES/PVDF/Pt).

The ESI prints most cells with 3 decimals. A cell counts as reproduced when its printed
digits equal the 4-decimal value cut to the printed decimals, either truncated or rounded
(half up); both rules are counted separately. Two cells are printed with other precision
(9.0161 with 4 decimals, 14.55 with 2) and follow the same rule.

Writes compare.csv and exits non-zero unless all 440 cells are reproduced.
"""

import csv
import sys
from decimal import ROUND_FLOOR, ROUND_HALF_UP, Decimal
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
VOLTS = ["0 V", "0.5 V", "1.0 V", "1.5 V", "2.0 V", "2.5 V", "3.0 V", "3.5 V", "4.0 V", "4.5 V", "5.0 V"]
RUNS = {5: ("ESI Table 4", "Table 3"), 6: ("ESI Table 5", "Table 3"),
        79: ("ESI Table 2", "Table 2"), 80: ("ESI Table 3", "Table 2")}

u = np.random.RandomState(5489).random_sample(14000)   # MATLAB: rng('default'); rand
pos = 0


def rand():
    global pos
    pos += 1
    return u[pos - 1]


def rejection(k, lo):
    while True:
        c = k * rand()
        if c >= lo:
            return c


def cut(x, decimals, mode):
    return Decimal(x).quantize(Decimal(1).scaleb(-decimals), rounding=mode)


base = {}
for r in csv.DictReader(open(HERE / "tables_2_3.csv")):
    base.setdefault(r["table"], []).append([float(r[v]) for v in VOLTS])
pub = {}
for r in csv.DictReader(open(HERE / "esi_tables_2_5.csv")):
    pub.setdefault(r["table"], []).append([r[v] for v in VOLTS])

gen, info = {}, {}
for run in range(1, 81):
    c_low, c_mid, c_high = rejection(0.8, 0.7), rejection(4.1, 4.0), rejection(0.2, 0.1)
    first = pos
    U = np.array([rand() for _ in range(110)]).reshape(11, 10).T   # column by column
    if run in RUNS:
        esi, b = RUNS[run]
        C = np.array([c_low, c_low] + [c_mid] * 7 + [c_high, c_high])
        gen[esi] = np.array(base[b]) + U * C
        info[esi] = (run, b, first, pos - 1, c_low, c_mid, c_high)

out, n_ok, n, worst, rules = [], 0, 0, 0.0, {"both": 0, "truncated": 0, "rounded": 0}
for esi in ["ESI Table 2", "ESI Table 3", "ESI Table 4", "ESI Table 5"]:
    run, b, first, last, *cs = info[esi]
    k = 0
    for i in range(10):
        row = {"table": esi, "Deflection (mm)": f"d{i + 1}", "base_table": b}
        for j, v in enumerate(VOLTS):
            g = float(gen[esi][i, j])
            p = pub[esi][i][j]
            nd = len(p.split(".")[1])
            v4 = f"{np.round(g, 4):.4f}"                         # stored at 4 decimals
            t, r = cut(v4, nd, ROUND_FLOOR) == Decimal(p), cut(v4, nd, ROUND_HALF_UP) == Decimal(p)
            ok = (t or r) and abs(float(p) - g) < 10.0 ** -nd
            if ok:
                rules["both" if t and r else "truncated" if t else "rounded"] += 1
            k += ok
            worst = max(worst, abs(float(p) - g) / 10.0 ** -nd)
            d = float(p) - g
            row[f"{v}_published"] = p
            row[f"{v}_generated"] = repr(g)
            row[f"{v}_diff"] = "0" if d == 0 else f"{d:.2e}"
        out.append(row)
    n_ok += k
    n += 110
    print(f"{esi} (run {run}, base {b}): draws {first}-{last}, multipliers "
          f"{cs[0]:.6f} / {cs[1]:.6f} / {cs[2]:.6f}: {k} of 110 cells reproduced")

with open(HERE / "compare.csv", "w", newline="") as f:
    w = csv.DictWriter(f, list(out[0]))
    w.writeheader()
    w.writerows(out)
print(f"printed digits = 4-decimal value truncated and rounded alike: {rules['both']}; "
      f"truncated only: {rules['truncated']}; rounded only: {rules['rounded']}")
print(f"largest |published - generated|: {worst:.3f} of the cell's last printed digit (1e-03 for 3 decimals)")
print(f"{n_ok} of {n} published cells reproduced at the printed precision.")
sys.exit(0 if n_ok == n else 1)
