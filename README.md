# Reproducing data in "Novel ionic polymer–metal composite actuator based on sulfonated poly(1,4-phenylene ether-ether-sulfone) and polyvinylidene fluoride/sulfonated graphene oxide" with a random number generator

**Summary**

- All **440 cells** of ESI Supplementary Tables 2–5 (tip deflection in mm of the two IPMC membranes, rows d1–d10 × 0–5.0 V) are reproduced at their printed precision.
- The recipe: each cell is the **same cell of the article's Table 2 or Table 3** (the "first trial") plus a multiple of one uniform draw from MATLAB's default random stream (Mersenne Twister, seed 5489), drawn column by column, 110 per table. One routine, run repeatedly from the start of the stream, also produces each table's three multipliers by rejection loops. The sums are rounded to 4 decimals; the ESI prints them with 3, truncated in most cells and rounded in some.
- The paper presents the ESI tables as repeated measurements: "To check the repeatability of the SPEES/PVDF/Pt and SPEES/PVDF/SGO/Pt IPMC membranes, the same experiments were conducted for both IPMC membranes 3 × 10 (30) times, as given in the ESI (ESI Tables 2–5†)" (Results). It does not say that any values were simulated.
- Every ESI cell is at least its first-trial cell (440 of 440). Tables 2 and 3 print 0 in every row at 0 V; the ESI tables print 0.013–0.760 mm there.
- Figures 12 and 13, whose "Trial 1" and "Trial 2" curves the text describes as averages of each set of 10 experiments, do not follow the means of ESI Tables 2–5 (5 of 43 readable points within ±0.15 mm, 4 of them at 5 V where every curve ends on the same marker; up to 1.99 mm away); their "Forward behavior" curves follow the means of Tables 2 and 3 (21 of 22).

## Paper

Ajahar Khan, Ravi Kant Jain, Bhaskar Ghosh, Inamuddin, Abdullah M. Asiri. "Novel ionic polymer–metal composite actuator based on sulfonated poly(1,4-phenylene ether-ether-sulfone) and polyvinylidene fluoride/sulfonated graphene oxide." *RSC Advances* 8(45), 25423–25435 (2018). [doi:10.1039/c8ra03554g](https://doi.org/10.1039/c8ra03554g) · [Europe PMC](https://europepmc.org/article/PMC/PMC9082661)

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.

## How to reproduce

1. **Find the published values.** Open the paper's Electronic Supplementary Information, `RA-008-C8RA03554G-s001.pdf` (linked from the article page [doi:10.1039/c8ra03554g](https://doi.org/10.1039/c8ra03554g), or from the PMC Open Access copy: [direct link](https://pmc-oa-opendata.s3.amazonaws.com/PMC9082661.1/RA-008-C8RA03554G-s001.pdf)). Supplementary Tables 2–5 (pages 2–4) each have rows d1–d10 and columns 0 V to 5.0 V: all 110 cells of each. The recipe also uses the article's own Tables 2 and 3 (Results, bending section). `esi_tables_2_5.csv` in this repository is a transcription of the four ESI tables and `tables_2_3.csv` of Tables 2 and 3, so you can check them against the originals.
2. **Get the code.**
   ```
   git clone https://github.com/Metascience-Observatory-Reproductions/RSC-Advances-2018-PMC9082661-10.1039--c8ra03554g-ipmc-deflection-trials.git
   cd RSC-Advances-2018-PMC9082661-10.1039--c8ra03554g-ipmc-deflection-trials
   ```
3. **Install.** Python 3, then
   ```
   pip install -r requirements.txt
   ```
   The replay uses NumPy's legacy `RandomState`, whose stream has not changed between NumPy versions; `RandomState(5489).random_sample()` gives the same numbers as `rand` in a fresh MATLAB session. `replay.m` runs in MATLAB or GNU Octave.
4. **Run the replay.**
   ```
   python replay.py
   ```
   It prints:
   ```
   ESI Table 2 (run 79, base Table 2): draws 13146-13255, multipliers 0.753999 / 4.058686 / 0.170258: 110 of 110 cells reproduced
   ESI Table 3 (run 80, base Table 2): draws 13308-13417, multipliers 0.778417 / 4.036441 / 0.169401: 110 of 110 cells reproduced
   ESI Table 4 (run 5, base Table 3): draws 906-1015, multipliers 0.754407 / 4.050532 / 0.136819: 110 of 110 cells reproduced
   ESI Table 5 (run 6, base Table 3): draws 1048-1157, multipliers 0.765907 / 4.043027 / 0.107133: 110 of 110 cells reproduced
   printed digits = 4-decimal value truncated and rounded alike: 232; truncated only: 191; rounded only: 17
   largest |published - generated|: 0.949 of the cell's last printed digit (1e-03 for 3 decimals)
   440 of 440 published cells reproduced at the printed precision.
   ```
   Success is the last line `440 of 440 ...` and exit status 0. It writes `compare.csv` with the published value, the generated value and their difference for every cell.
5. **Check it by hand, without this repository's code.** Paste into a plain Python session:
   ```python
   import numpy as np
   u = np.random.RandomState(5489).random_sample(1158)           # = MATLAB rng('default'); rand
   c_low, c_mid, c_high = 0.8 * u[799], 4.1 * u[900], 0.2 * u[905]   # ESI Table 4 multipliers
   print(round(0.00 + c_low * u[906], 4))     # ESI Table 4, d1, 0 V
   print(round(0.20 + c_low * u[916], 4))     # ESI Table 4, d1, 0.5 V
   print(round(1.10 + c_mid * u[926], 4))     # ESI Table 4, d1, 1.0 V
   print(round(14.00 + c_high * u[996], 4))   # ESI Table 4, d1, 4.5 V
   print(round(14.90 + c_high * u[1006], 4))  # ESI Table 4, d1, 5.0 V
   ```
   It prints `0.3036`, `0.7172`, `3.3615`, `14.1301`, `14.953`. The constants 0.00, 0.20, 1.10, 14.00 and 14.90 are the Table 3 cells of row d1. The ESI prints the first three digits after the decimal point:

   | printed | published cell |
   |---|---|
   | 0.3036 | ESI Table 4, d1, 0 V: `0.303` |
   | 0.7172 | ESI Table 4, d1, 0.5 V: `0.717` |
   | 3.3615 | ESI Table 4, d1, 1.0 V: `3.361` |
   | 14.1301 | ESI Table 4, d1, 4.5 V: `14.130` |
   | 14.953 | ESI Table 4, d1, 5.0 V: `14.953` |
6. **The other language.**
   ```
   octave --no-gui replay.m
   ```
   Its last line is `440 of 440 published cells reproduced in MATLAB/Octave.`

## Tables

- **Table 2**, "Deflection data of SPEES/PVDF/Pt IPMC membrane at different applied voltages", and **Table 3**, "Deflection data of SPEES/PVDF/SGO/Pt IPMC membrane at different applied voltages" (Results): rows d1–d10, deflection in mm at 0–5.0 V, one or two decimals, 0 in every row at 0 V.
- **ESI Supplementary Tables 2–5**: the same captions (Tables 2 and 3: SPEES/PVDF/Pt; Tables 4 and 5: SPEES/PVDF/SGO/Pt) and layout, three decimals, with a printed "Mean" and "Standard deviation" under each.
- What the paper says the values are (Results): "To check the repeatability of the SPEES/PVDF/Pt and SPEES/PVDF/SGO/Pt IPMC membranes, the same experiments were conducted for both IPMC membranes 3 × 10 (30) times, as given in the ESI (ESI Tables 2–5†). The deflection values for the first trial for the SPEES/PVDF/Pt and SPEES/PVDF/SGO/Pt IPMC membranes (size = 30 mm length × 10 mm width × 0.12 mm thickness) are provided in Tables 2 and 3, respectively." For the hysteresis plots, "the average value of each set of 10 experiments was taken as one trial at multiple repeats."
- How the deflections were measured (Methods): "The successive steps of the bending response at 0–5 V DC were analyzed with a laser displacement sensor (Model: OADM 20S4460/S14F; Baumer Electric, Germany)."
- The article has no data availability statement. Its text has no mention of simulation, random numbers or a seed.

## Finding

All 440 cells of ESI Tables 2–5 are reproduced by this MATLAB program (it also runs in GNU Octave, where `rng('default')` starts a different stream; `replay.m` loads MATLAB's state instead):

```matlab
rng('default')                       % MATLAB's start-up stream: Mersenne Twister, seed 5489

% Table 2 of the paper (SPEES/PVDF/Pt, first trial): rows d1-d10; columns 0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0, 3.5, 4.0, 4.5, 5.0 V
T2 = [0 0.20 0.90 1.90 2.50 3.20 4.80 6.50 8.50 10.20 12.20
      0 0.20 0.80 1.80 2.60 3.60 4.20 6.40 8.90 10.50 11.90
      0 0.10 0.70 1.90 2.90 3.40 4.50 6.20 8.40 10.80 11.80
      0 0.30 0.60 2.20 3.80 3.80 4.30 6.70 8.30 10.80 12.40
      0 0.20 0.80 1.90 3.40 3.40 4.90 6.20 8.40 11.50 12.50
      0 0.40 0.80 2.10 3.70 3.70 4.30 6.80 8.80 10.20 12.00
      0 0.10 0.90 2.30 3.60 3.60 4.70 6.00 8.30 10.50 12.30
      0 0.20 0.60 1.90 3.80 3.80 4.10 6.30 8.00 10.20 11.80
      0 0.30 0.90 1.80 3.70 3.70 4.30 6.20 8.10 10.10 12.00
      0 0.20 0.70 1.80 3.90 3.90 4.10 6.40 8.20 10.60 11.60];

% Table 3 of the paper (SPEES/PVDF/SGO/Pt, first trial)
T3 = [0 0.20 1.10 2.50 3.40 5.20 8.80 10.20 11.00 14.00 14.90
      0 0.20 1.00 2.60 3.60 5.40 8.70 10.10 11.50 13.20 14.80
      0 0.10 0.90 2.40 3.10 4.90 9.10 10.50 11.50 14.50 15.30
      0 0.30 0.80 2.30 3.40 5.60 9.20 10.80 12.40 14.50 15.00
      0 0.50 1.20 1.90 3.60 5.70 9.30 10.00 11.80 14.80 15.10
      0 0.10 1.10 1.80 3.60 5.80 9.40 10.40 10.90 14.90 14.90
      0 0.20 0.80 2.00 3.90 5.80 9.70 10.30 12.10 14.50 14.80
      0 0.40 0.80 2.10 3.40 5.60 8.70 10.40 12.40 15.20 15.40
      0 0.20 0.90 1.90 3.60 4.90 8.60 10.80 12.30 15.00 15.10
      0 0.60 0.90 2.00 3.30 5.10 8.50 10.70 11.70 15.00 15.20];

for run = 1:80
  % three multipliers, each drawn until it reaches its lower limit
  c_low = 0;  while c_low < 0.7,  c_low = 0.8 * rand;  end   % for 0 and 0.5 V
  c_mid = 0;  while c_mid < 4.0,  c_mid = 4.1 * rand;  end   % for 1.0 to 4.0 V
  c_high = 0; while c_high < 0.1, c_high = 0.2 * rand; end   % for 4.5 and 5.0 V
  C = [c_low c_low c_mid c_mid c_mid c_mid c_mid c_mid c_mid c_high c_high];

  % 110 draws, filled column by column (0 V column first)
  U = rand(10, 11);

  % first trial plus the scaled draws, rounded to 4 decimals
  if run == 5,  esiTable4 = round((T3 + U .* C) * 1e4) / 1e4; end   % SPEES/PVDF/SGO/Pt
  if run == 6,  esiTable5 = round((T3 + U .* C) * 1e4) / 1e4; end   % SPEES/PVDF/SGO/Pt
  if run == 79, esiTable2 = round((T2 + U .* C) * 1e4) / 1e4; end   % SPEES/PVDF/Pt
  if run == 80, esiTable3 = round((T2 + U .* C) * 1e4) / 1e4; end   % SPEES/PVDF/Pt
end
```

- **Base values.** Every ESI cell starts from the first-trial cell in the same row and column (Table 2 for the SPEES/PVDF/Pt tables, ESI Tables 2 and 3; Table 3 for the SPEES/PVDF/SGO/Pt tables, ESI Tables 4 and 5), and a non-negative amount is added. Each "trial" is the first trial shifted upwards, cell by cell, by a uniform amount between 0 and a multiplier.
- **Ranges.** Each table has three multipliers: one for 0 and 0.5 V (0.754–0.778 mm), one for 1.0–4.0 V (4.036–4.059 mm) and one for 4.5 and 5.0 V (0.107–0.170 mm). Each is 0.8, 4.1 or 0.2 times a uniform draw, redrawn until it reaches 0.7, 4.0 or 0.1.
- **Stream positions.** `rand(10, 11)` fills the matrix column by column, so the 0 V column takes the first 10 draws of each block, the 0.5 V column the next 10, and so on. The blocks are draws 906–1015 (ESI Table 4), 1048–1157 (ESI Table 5), 13146–13255 (ESI Table 2) and 13308–13417 (ESI Table 3) of one stream, counting the first draw as 0. Each table's multipliers come from the draws just before its block.
- **Runs not in the paper.** Runs 1–4 and 7–78 stand for the draws before and between the tables; see "Technical notes".
- **Printed digits.** The program keeps 4 decimals. The ESI prints 438 of the 440 cells with 3 decimals: in 191 cells the printed value is the 4-decimal value truncated (`0.3036` printed `0.303`), in 17 it is rounded (`11.6228` printed `11.623`), and in 232 both give the same digits. One cell is printed with all 4 decimals (ESI Table 3, d5, 3.5 V: `9.0161`), and one with 2 (ESI Table 5, d7, 4.5 V: `14.55`, from `14.5520`). `replay.py` counts a cell as reproduced when its printed digits equal the 4-decimal value truncated or rounded to the printed decimals.
- The paper does not say that any of these values were simulated.

To run the program and compare it with the paper, see "How to reproduce" above.

## Published vs generated values

Rows d1, d2 and d10 of each ESI table at 0, 1.0, 4.0 and 5.0 V. "Generated" is the program's output at 4 decimals; `compare.csv` has all 440 cells with the unrounded value and the difference.

<table>
  <thead>
    <tr><th rowspan="2">Table</th><th rowspan="2">Deflection (mm)</th><th colspan="2">0 V</th><th colspan="2">1.0 V</th><th colspan="2">4.0 V</th><th colspan="2">5.0 V</th></tr>
    <tr><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th><th>published</th><th>generated</th></tr>
  </thead>
  <tbody>
    <tr><td>ESI Table 2</td><td>d1</td><td align="right">0.593</td><td align="right">0.5935</td><td align="right">3.605</td><td align="right">3.6054</td><td align="right">12.294</td><td align="right">12.2944</td><td align="right">12.293</td><td align="right">12.2934</td></tr>
    <tr><td>ESI Table 2</td><td>d2</td><td align="right">0.395</td><td align="right">0.3953</td><td align="right">2.829</td><td align="right">2.8297</td><td align="right">11.483</td><td align="right">11.4830</td><td align="right">11.967</td><td align="right">11.9675</td></tr>
    <tr><td>ESI Table 2</td><td>d10</td><td align="right">0.419</td><td align="right">0.4197</td><td align="right">2.033</td><td align="right">2.0332</td><td align="right">8.821</td><td align="right">8.8211</td><td align="right">11.623</td><td align="right">11.6228</td></tr>
    <tr><td>ESI Table 3</td><td>d1</td><td align="right">0.760</td><td align="right">0.7603</td><td align="right">3.975</td><td align="right">3.9759</td><td align="right">10.765</td><td align="right">10.7651</td><td align="right">12.208</td><td align="right">12.2082</td></tr>
    <tr><td>ESI Table 3</td><td>d2</td><td align="right">0.268</td><td align="right">0.2684</td><td align="right">4.571</td><td align="right">4.5713</td><td align="right">12.731</td><td align="right">12.7319</td><td align="right">12.041</td><td align="right">12.0409</td></tr>
    <tr><td>ESI Table 3</td><td>d10</td><td align="right">0.611</td><td align="right">0.6114</td><td align="right">3.798</td><td align="right">3.7986</td><td align="right">8.867</td><td align="right">8.8671</td><td align="right">11.655</td><td align="right">11.6555</td></tr>
    <tr><td>ESI Table 4</td><td>d1</td><td align="right">0.303</td><td align="right">0.3036</td><td align="right">3.361</td><td align="right">3.3615</td><td align="right">13.601</td><td align="right">13.6007</td><td align="right">14.953</td><td align="right">14.9530</td></tr>
    <tr><td>ESI Table 4</td><td>d2</td><td align="right">0.741</td><td align="right">0.7415</td><td align="right">4.007</td><td align="right">4.0077</td><td align="right">13.197</td><td align="right">13.1974</td><td align="right">14.819</td><td align="right">14.8195</td></tr>
    <tr><td>ESI Table 4</td><td>d10</td><td align="right">0.264</td><td align="right">0.2646</td><td align="right">4.776</td><td align="right">4.7761</td><td align="right">14.274</td><td align="right">14.2748</td><td align="right">15.278</td><td align="right">15.2781</td></tr>
    <tr><td>ESI Table 5</td><td>d1</td><td align="right">0.066</td><td align="right">0.0667</td><td align="right">2.760</td><td align="right">2.7602</td><td align="right">13.253</td><td align="right">13.2532</td><td align="right">14.999</td><td align="right">14.9994</td></tr>
    <tr><td>ESI Table 5</td><td>d2</td><td align="right">0.614</td><td align="right">0.6143</td><td align="right">4.979</td><td align="right">4.9798</td><td align="right">14.623</td><td align="right">14.6232</td><td align="right">14.898</td><td align="right">14.8983</td></tr>
    <tr><td>ESI Table 5</td><td>d10</td><td align="right">0.678</td><td align="right">0.6781</td><td align="right">2.094</td><td align="right">2.0947</td><td align="right">12.110</td><td align="right">12.1105</td><td align="right">15.289</td><td align="right">15.2893</td></tr>
  </tbody>
</table>

## Figures 12 and 13 compared with the ESI tables

Figures 12 and 13 plot, for each membrane, "Forward behavior", "Trial 1", "Trial 2" and "Compensated by PID controller" from −5 to 5 V. The tables cover 0 to 5 V. For each table, the mean of its 10 rows at each voltage was compared with the height of the paired curve, read from the full-size published image (`make_overlays.py`; calibration from the figures' own labelled grid lines, 1 pixel = 0.05 mm in Figure 12 and 0.06 mm in Figure 13; at 5 V all curves end on one shared black marker, whose centre is read for every curve). Following the text, the first-trial tables are paired with "Forward behavior", and the two ESI tables of each membrane with "Trial 1" and "Trial 2" in table order.

| figure | series (table means, 0–5 V) | paired curve | readable voltages | within ±0.15 mm | table mean − curve (mm) |
|---|---|---|---|---|---|
| 12 | Table 2 (first trial) | Forward behavior | 11 | 11 | +0.04 to +0.14 |
| 12 | ESI Table 2 | Trial 1 | 11 | 1 | −0.62 to +1.99 |
| 12 | ESI Table 3 | Trial 2 | 11 | 1 | −1.37 to +1.53 |
| 13 | Table 3 (first trial) | Forward behavior | 11 | 10 | +0.02 to +0.15 |
| 13 | ESI Table 4 | Trial 1 | 10 | 2 | −0.18 to +1.95 |
| 13 | ESI Table 5 | Trial 2 | 11 | 1 | −0.58 to +1.65 |

- **Forward behavior:** the curves follow the means of Table 2 (Figure 12) and Table 3 (Figure 13) at 21 of 22 readable voltages within ±0.15 mm. The reading lies 0.02–0.15 mm below every mean, also at 0 V where the mean is exactly 0, so part of this offset comes from reading the arrow-shaped markers.
- **Trial 1 and Trial 2:** the curves do not follow the means of ESI Tables 2–5. At 1.0–4.0 V the ESI means lie above the paired curve at 28 of 28 readable points; at 0 and 0.5 V they lie below it at 8 of 8. The agreeing points are ESI Table 4 at 0 V (0.14 mm) and all four ESI tables at 5 V (0.08–0.11 mm), where every curve of the figure, "Forward behavior" included, ends on the same marker. Every value is in `figure_comparison.csv`.

## Figure overlays

Left: the published figure. Right: the same figure with the means recomputed from the tables (open circles: Tables 2 and 3, first trial; red squares and orange diamonds: ESI Tables 2–5, whose cells are all reproduced by `replay.py`).

![Fig. 12: published, and with the ESI table means drawn on top](overlays/figure_12_overlay.png)

Fig. 12 of Khan et al. 2018 (CC BY-NC 3.0), with the ESI table means drawn on top.

![Fig. 13: published, and with the ESI table means drawn on top](overlays/figure_13_overlay.png)

Fig. 13 of Khan et al. 2018 (CC BY-NC 3.0), with the ESI table means drawn on top.

## Supporting observations

`python checks.py` prints these, with the numbers:

1. **Only upward shifts.** 440 of 440 ESI cells are at least the first-trial cell of the same row and voltage. The increments are 0.013–0.760 mm at 0–0.5 V, 0.007–4.052 mm at 1.0–4.0 V and 0.003–0.168 mm at 4.5–5.0 V. At 0 V, Tables 2 and 3 print 0 in all 20 rows; ESI Tables 2–5 print 0.013–0.760 mm (40 of 40 non-zero).
2. **Printed summaries.** The "Mean" and "Standard deviation" under each table describe the 5.0 V column (SD with n − 1): Table 2 12.05 / 0.291 (recomputed 12.0500 / 0.2915), Table 3 15.05 / 0.206 (15.0500 / 0.2068), ESI Table 2 12.1253 / 0.286 (12.1249 / 0.2858), ESI Table 4 15.110 / 0.218 (15.1100 / 0.2186), ESI Table 5 15.122 / 0.210 (15.1224 / 0.2109). ESI Table 3 prints 12.131 / 0.268; its 5.0 V column gives 12.1162 / 0.2779.
3. **Narrow bands at 4.5–5.0 V.** With an increment of at most 0.170 mm there, the 4.5 V deflection is smaller than the 4.0 V deflection of the same row in 6, 9, 3 and 2 of 10 rows of ESI Tables 2–5; in Tables 2 and 3 this happens in 0 of 20 rows.
4. **Printed precision.** 438 of 440 ESI cells have 3 decimals; the two others are `9.0161` and `14.55` (see "Finding"). Truncated-only and rounded-only cells occur in all four tables (`checks.py` gives the counts per table).
5. **Force tables.** ESI Tables 6 and 7 (force, F1–F10) print "Mean 4.429 mN" / "Standard deviation 0.445 mN" and 5.834 / 0.135; the 5 V columns give 4.4288 / 0.4453 and 5.8329 / 0.1350 (n − 1). The printed "Repeatability" (90.50%, 94.60%) is not 100 × (1 − SD/mean) (89.95%, 97.69%); its formula is not given.
6. **Multipliers by rejection.** Run from draw 0, the routine's blocks of ESI Tables 4, 5, 2 and 3 are runs 5, 6, 79 and 80. Over 80 runs the three loops reject 606, 3,678 and 94 draws; the largest rejected values (0.699627, 3.996800, 0.097983) and the smallest accepted ones (0.703423, 4.000399, 0.102704) bracket the limits 0.7, 4.0 and 0.1. Starting the routine at 895 of the 906 positions 0–905 also gives a block at draw 906, so the stream does not pin down what drew the first draws. Between ESI Table 5 and ESI Table 2 the routine makes 72 blocks that are in no table of the paper.
7. **Figures 12 and 13.** See the section above.
8. **Count of repeats.** "3 × 10 (30) times" matches Table 2 or 3 plus two ESI tables of 10 rows each per membrane.

## Not explained

- **Tables 2 and 3 themselves** (first trial) are not reproduced by any generator. The screen of the article's tables (20 columns) found no match; columns of 10 values with one or two decimals carry little evidence either way. They are the base of the recipe, not its output.
- **Printed digits.** Why 191 cells are truncated and 17 rounded from the 4-decimal value is not known; the two rules are spread over all four tables.
- **The draws before ESI Table 4's multipliers and the 72 runs between ESI Tables 5 and 2** are not in any table of this paper. The program writes them as runs of the same routine because that fits exactly, but other code that used the same number of draws would give the same tables (observation 6).
- **ESI Table 3's printed mean and SD** (12.131, 0.268) do not equal those of its 5.0 V column (12.1162, 0.2779); the other five tables' summaries do.
- **Figures 12 and 13's trial curves** do not follow the means of ESI Tables 2–5; which numbers they plot is not known. The negative half of both figures (−5 to 0 V) has no table in the paper.
- **Force tables (ESI Tables 6 and 7)** are not reproduced by any generator: a CPU `rngdetect` screen of their 18 non-zero columns (`screen/`, 6 files of 3 columns, default matching) found no match, and they have no first-trial table in the paper to subtract.

## Open checks

- No thesis, preprint or conference version of this work was searched for.
- Figure 14 (normal distribution of the force data) and Figure 15 (force vs deflection) were not compared with the tables.
- The force tables were screened without the deep pass.

## Technical notes

- MATLAB's `rand` in a fresh session (`rng('default')`) is the Mersenne Twister MT19937 seeded with 5489, giving 53-bit doubles; NumPy's `RandomState(5489).random_sample()` returns the same doubles. Draw numbers in this README are 0-based.
- Each table uses 110 consecutive draws (the matrix `U`) preceded by its three rejection loops. ESI Table 4's multipliers are draws 799, 900 and 905; ESI Table 5's 1017, 1045 and 1047; ESI Table 2's 13117, 13143 and 13145; ESI Table 3's 13261, 13306 and 13307. The draws in between are rejected by the loops.
- The screen flagged only the four 0 V columns (40 values); the other 400 cells were found by subtracting the first-trial tables.

## Status

- Found with `rngdetect` version 0.6.1 (PMC Open Access supplementary-spreadsheet screen, 2026-12-22).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## Related reproductions

- [Scientific-Reports-2018-PMC6028589-10.1038--s41598-018-28399-6-ipmc-tip-displacement](https://github.com/Metascience-Observatory-Reproductions/Scientific-Reports-2018-PMC6028589-10.1038--s41598-018-28399-6-ipmc-tip-displacement): Khan A, Jain RK, Banerjee P, Ghosh B, Inamuddin, Asiri AM. "Development, Characterization and Electromechanical Actuation Behavior of Ionic Polymer Metal Composite Actuator based on Sulfonated Poly(1,4-phenylene ether-ether-sulfone)/Carbon Nanotubes." *Scientific Reports* 8, 9909 (2018). Shared authors: Ajahar Khan, Ravi Kant Jain, Bhaskar Ghosh, Inamuddin, Abdullah M. Asiri (CSIR-CMERI Durgapur and King Abdulaziz University in both papers). Its supplementary "trial" tables of tip displacement follow the same recipe from the same MATLAB default stream.
- [Scientific-Reports-2019-PMC6614476-10.1038--s41598-019-46305-6-actuator-tip-displacement](https://github.com/Metascience-Observatory-Reproductions/Scientific-Reports-2019-PMC6614476-10.1038--s41598-019-46305-6-actuator-tip-displacement): Inamuddin, Kashmery HA. "Polyvinylidene fluoride/sulfonated graphene oxide blend membrane coated with polypyrrole/platinum electrode for ionic polymer metal composite actuator applications." *Scientific Reports* 9, 9877 (2019). Shared author: Inamuddin (King Abdulaziz University). Its Tables S1–S4 follow the same routine, with the same three rejection loops, from the same stream.

## About this reproduction

> This repository documents one paper. A short script reproduces values that the paper
> presents as data or results exactly from a standard random-number generator with a
> well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the
> authors probably used that language), so you do not need to trust any detection tool: run
> them and compare the output with the published values.
>
> The match was replayed independently and reviewed against the paper's text. The scripts and
> this write-up were prepared with AI assistance (Claude Opus 5.5); `replay.py` fails unless every
> cell it reports as reproduced equals the published value, and any published cell that does
> not reproduce is listed under "Not explained".
>
> **Reading it.** A reproduced column shows that the published numbers equal a generator's
> output. It does not show how they got there. There can be innocent explanations, such as a
> placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed
> anonymisation. The sections above state what the paper says about the values and what is
> still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | RA-008-C8RA03554G-s001.pdf [page 2], colum | `np.random.seed(5489)`, then `0 + 0.753 * np.random.random_sample(13156)` | `rng('default')`, then `0 + 0.753 * rand(13156, 1)` | 13146–13155 | 10 of 10 |
| F2B1 | RA-008-C8RA03554G-s001.pdf [page 3], colum | `np.random.seed(5489)`, then `-0.0005 + 0.7784 * np.random.random_sample(13318)` | `rng('default')`, then `-0.0005 + 0.7784 * rand(13318, 1)` | 13308–13317 | 10 of 10 |
| F2B2 | RA-008-C8RA03554G-s001.pdf [page 3], colum | `np.random.seed(5489)`, then `-0.001 + 0.755 * np.random.random_sample(916)` | `rng('default')`, then `-0.001 + 0.755 * rand(916, 1)` | 906–915 | 10 of 10 |
| F3B1 | RA-008-C8RA03554G-s001.pdf [page 4], colum | `np.random.seed(5489)`, then `0 + 0.766 * np.random.random_sample(1058)` | `rng('default')`, then `0 + 0.766 * rand(1058, 1)` | 1048–1057 | 10 of 10 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `esi_tables_2_5.csv` | ESI Tables 2–5 as printed (440 cells) |
| `tables_2_3.csv` | the article's Tables 2 and 3 as printed (first trial, the base of the recipe) |
| `esi_tables_6_7.csv` | ESI Tables 6–7 (force) as printed |
| `transcribe_tables.py` | writes the three CSVs from the ESI PDF and the article XML in `sources/` |
| `replay.py` | regenerates ESI Tables 2–5 with NumPy and compares every cell; writes `compare.csv` |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave (Octave loads MATLAB's start-up state) |
| `compare.csv` | published, generated (unrounded) and difference for all 440 cells |
| `checks.py` | supporting observations 1–8 |
| `make_overlays.py` | reads Figures 12 and 13, writes `figure_comparison.csv` and the overlays |
| `figure_comparison.csv` | table means and curve heights per figure, series and voltage |
| `overlays/figure_12_overlay.png`, `overlays/figure_13_overlay.png` | the figures as published, and with the table means drawn on top |
| `screen/` | `rngdetect` screen of ESI Tables 6 and 7 (no match) and its input |
| `requirements.txt` | Python packages |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui replay.m
python make_overlays.py   # needs sources/c8ra03554g-f12.jpg and -f13.jpg (PMC Open Access figure files)
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Acknowledgements). "This work was supported by the Science and Engineering Research Board (SERB), Department of Science & Technology, Government of India, under the research scheme National Post-Doctoral Fellowship awarded to Dr Ajahar Khan, Project Number: PDF/2016/002680."
