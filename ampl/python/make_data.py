"""Turns the case Excel into AmazingDeal.dat for AMPL. Uses only the standard library.
Usage: python make_data.py "path to 5-6-Data-AmazingDeal-Case Data.xlsx" """
import re, sys, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path
N = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
z = zipfile.ZipFile(sys.argv[1])
shared = ["".join(t.text or "" for t in s.iter(N + "t")) for s in ET.fromstring(z.read("xl/sharedStrings.xml")).findall(N + "si")]
def rows(sheet):
    for r in ET.fromstring(z.read(f"xl/worksheets/{sheet}.xml")).iter(N + "row"):
        yield {re.match("[A-Z]+", c.get("r"))[0]: shared[int(c.find(N + "v").text)] if c.get("t") == "s" else c.find(N + "v").text
               for c in r.findall(N + "c") if c.find(N + "v") is not None}
cities = [r for r in list(rows("sheet1"))[1:] if "B" in r]
dist = list(rows("sheet2"))
n = len(cities)
cols = [k for k, v in dist[0].items() if re.fullmatch(r"\d+(\.0)?", v)][:n]
assert [int(float(dist[0][k])) for k in cols] == [int(float(r["A"])) for r in cities] == list(range(1, n + 1))
with open(Path(__file__).resolve().parent.parent / "AmazingDeal.dat", "w") as f:
    f.write(f"""# AmazingDeal case data, written by python/make_data.py from the case Excel
param NC := {n};          # number of cities
param R_NDD := 400;       # next day range in km (8 hours at 50 km per hour)
param R_SDD := 100;       # same day range in km (as given in the case)

# tiers that need same day coverage, and the share of cities to be covered
set TIERS := "Metros" "Tier 1" "Tier 2";
param SHARE :=
"Metros"  0.80
"Tier 1"  0.75
"Tier 2"  0.70;

# city name, tier and demand potential
param:  NAME  TIER  MP :=
""")
    for r in cities:
        f.write(f'{int(float(r["A"]))} "{r["B"].strip()}" "{r["C"].strip()}" {float(r["D"]):.4f}\n')
    f.write(";\n\n# distance between cities in km\nparam D: " + " ".join(str(i + 1) for i in range(n)) + " :=\n")
    for i, r in enumerate(dist[1:n + 1]):
        f.write(f"{i + 1} " + " ".join(f"{float(r[k]):.4f}".rstrip("0").rstrip(".") for k in cols) + "\n")
    f.write(";\n")
