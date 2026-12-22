"""Build the demo page from the benchmark output.   python -m demo.build page.html"""
import json
import sys
from pathlib import Path

from catchrate.proof import ceiling

ROOT = Path(__file__).parent.parent
NAMES = {"Checking or savings account": "Checking and savings", "Credit card": "Credit cards",
         "Money transfer, virtual currency, or money service": "Money transfers and crypto"}


def main(out):
    bank = json.loads((ROOT / "bench/one_bank.json").read_text())
    later = {r["group"]: r for r in bank["later"]["groups"]}
    rows = [{"name": NAMES[r["group"]], "caught": r["caught"], "acted": r["acted"], "rate": r["rate"],
             "floor": r["floor"], "top": ceiling(r["caught"], r["acted"]), "verdict": r["verdict"],
             "later": later[r["group"]]["rate"]} for r in bank["now"]["groups"] if r["group"] in NAMES]
    scores = json.loads((ROOT / "bench/results.json").read_text())["0.93"]["scores"]
    pick = lambda s, rule: [s[rule][k] for k in ("passed", "fell short", "good ones passed")]
    table = [[title, pick(scores[n], "rate at or above target"), pick(scores[n], "proven")]
             for title, n in (("After one month of testing", "1"), ("After three months", "3"))]
    page = (ROOT / "demo/page.html").read_text()
    page = page.replace("/*ROWS*/[]", json.dumps(rows)).replace("/*SCORES*/[]", json.dumps(table))
    Path(out).write_text(page)


if __name__ == "__main__":
    main(sys.argv[1])
