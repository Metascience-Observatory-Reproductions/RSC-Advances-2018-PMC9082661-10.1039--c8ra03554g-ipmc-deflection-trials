"""Transcribe the deflection tables of Khan et al. 2018 (RSC Adv. 8, 25423) into CSV.

Reads (not committed; see README "How to reproduce", step 1, for where to get them):
- sources/RA-008-C8RA03554G-s001.pdf  (the ESI: Supplementary Tables 2-5, deflection;
                                       Supplementary Tables 6-7, force)
- sources/10.1039--c8ra03554g.xml     (the article's JATS XML: Tables 2 and 3)

Writes, with the cells exactly as printed:
- esi_tables_2_5.csv     Supplementary Tables 2-5, rows d1-d10, 0-5.0 V (440 cells)
- tables_2_3.csv         the article's Tables 2 and 3 ("first trial"), same layout
- esi_tables_6_7.csv     Supplementary Tables 6-7 (force), rows F1-F10, 0-5 V
"""

import csv
import re
import xml.etree.ElementTree as ET
from pathlib import Path

import fitz  # PyMuPDF

HERE = Path(__file__).resolve().parent
VOLTS = ["0 V", "0.5 V", "1.0 V", "1.5 V", "2.0 V", "2.5 V", "3.0 V", "3.5 V", "4.0 V", "4.5 V", "5.0 V"]
FVOLTS = ["0 V", "1 V", "1.5 V", "2.0 V", "2.5 V", "3.0 V", "3.5 V", "4.0 V", "4.5 V", "5 V"]

# --- ESI tables (PDF text, one token per line) ----------------------------------------
doc = fitz.open(HERE / "sources" / "RA-008-C8RA03554G-s001.pdf")
tokens = []
for page in doc:
    tokens += [t.strip() for t in page.get_text().split("\n") if t.strip()]
text = " ".join(tokens)
captions = {int(m.group(1)): re.sub(r"\s+", " ", m.group(0)).strip()
            for m in re.finditer(r"Supplementary Table (\d)\. [^.]*\.", text)}

tables, label, rows = {}, None, []
for t in tokens:
    m = re.match(r"Supplementary Table (\d)\.", t)
    if m:
        label = int(m.group(1))
    if re.fullmatch(r"[dF]\d+", t):
        rows.append([t])
    elif rows and len(rows[-1]) < (12 if rows[-1][0][0] == "d" else 11) and re.fullmatch(r"[\d.]+", t):
        rows[-1].append(t)
        if rows[-1][0] in ("d10", "F10") and len(rows[-1]) == (12 if rows[-1][0][0] == "d" else 11):
            tables[label] = rows
            rows = []
assert sorted(tables) == [2, 3, 4, 5, 6, 7], sorted(tables)

with open(HERE / "esi_tables_2_5.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["table", "caption", "Deflection (mm)"] + VOLTS)
    for k in (2, 3, 4, 5):
        for r in tables[k]:
            assert len(r) == 12
            w.writerow([f"ESI Table {k}", captions[k]] + r)

with open(HERE / "esi_tables_6_7.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["table", "caption", "Force (mN)"] + FVOLTS)
    for k in (6, 7):
        for r in tables[k]:
            assert len(r) == 11
            w.writerow([f"ESI Table {k}", captions[k]] + r)

# --- Tables 2 and 3 of the article (JATS XML) -----------------------------------------
root = ET.parse(HERE / "sources" / "10.1039--c8ra03554g.xml").getroot()
with open(HERE / "tables_2_3.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["table", "caption", "Deflection (mm)"] + VOLTS)
    for tw in root.iter("table-wrap"):
        label = "".join(tw.find("label").itertext()).strip() if tw.find("label") is not None else ""
        cap = re.sub(r"\s+", " ", "".join(tw.find("caption").itertext())).strip()
        if not cap.startswith("Deflection data"):
            continue
        name = {"SPEES/PVDF/Pt": "Table 2", "SPEES/PVDF/SGO/Pt": "Table 3"}[cap.split(" of ")[1].split(" IPMC")[0]]
        for tr in tw.iter("tr"):
            cells = ["".join(c.itertext()).strip() for c in tr if c.tag in ("td", "th")]
            if cells and re.fullmatch(r"d\d+", cells[0]):
                assert len(cells) == 12
                w.writerow([name, cap] + cells)
print("wrote esi_tables_2_5.csv, esi_tables_6_7.csv and tables_2_3.csv")
