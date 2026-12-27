"""Builds the Q2 dashboard from the csv files written by AMPL. Run make_charts.py first.
dashboard/Q2_dashboard.html  the page (also index.html on GitHub)
dashboard/saved_runs.json    saved AMPL runs, used when the notebook is not open"""
import csv, json
from pathlib import Path
BASE = Path(__file__).resolve().parent.parent
PAGE = "https://silverintegral13.github.io/paaib-amazingdeal/"
COLAB = "https://colab.research.google.com/github/silverintegral13/paaib-amazingdeal/blob/main/Q2_AmazingDeal.ipynb"
def read(n):
    with open(BASE / "csv" / n) as f: return list(csv.DictReader(f))
CASE = {"sM": 80, "s1": 75, "s2": 70}
def name(q, lever, v):             # name of a run = what differs from the case
    v = int(float(v))
    if lever == "range": return f"{q}|" + ("" if v == 100 else f"rs={v}")
    return f"{q}|" + "&".join(f"{k}={v}" for k in CASE if v != CASE[k])
base = {q: read(f"plan_{q}.csv") for q in ("3a", "3b")}
runs = {}
for r in read("sweep.csv"):
    if r["lever"] in ("range", "share"):
        runs[name(r["question"], r["lever"], r["value"])] = dict(n=int(r["ffc"]), f=[])
for r in read("sweep_plan.csv"):
    if r["ffc"] == "1": runs[name(r["question"], r["lever"], r["value"])]["f"].append(int(r["city"]))
for q, p in base.items():          # show the submitted plan at the case values
    runs[f"{q}|"]["f"] = [int(r["city"]) for r in p if r["ffc"] == "1"]
data = dict(pos=json.loads((BASE / "csv" / "map_positions.json").read_text()),
            land=json.loads((BASE / "python" / "india_boundary.json").read_text()),
            name=[r["name"] for r in base["3a"]], tier=[r["tier"] for r in base["3a"]],
            mp=[float(r["demand"]) for r in base["3a"]], runs=runs)
html = (Path(__file__).parent / "dashboard_template.html").read_text()
html = html.replace("__DATA__", json.dumps(data, separators=(",", ":"))).replace("__COLAB__", COLAB).replace("__PAGE__", PAGE)
out = BASE / "dashboard"; out.mkdir(exist_ok=True)
(out / "Q2_dashboard.html").write_text(html)
if not (out / "saved_runs.json").exists():      # keep a newer file written by the notebook
    (out / "saved_runs.json").write_text(json.dumps(runs, separators=(",", ":")))
print("written", out)
