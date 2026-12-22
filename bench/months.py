"""Would a back-test have led to the right decision? Real complaints, 13 companies.

For each company and starting month: build the stand-in agent on the six months before, back-test it for one, two or
three months, and decide product by product whether it is good enough. Then look at the three months after that.
All three lengths are judged on the same later months.

    python -m bench.months"""
import csv
import gzip
import json
import os
from collections import defaultdict
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

from catchrate.agent import Agent
from catchrate.backtest import backtest

DATA = Path(__file__).parent.parent / "data/complaints.csv.gz"
TARGET = 0.9
LEARN, LONGEST, FOLLOW, MIN_LATER = 6, 3, 3, 30


def load():
    companies = defaultdict(lambda: defaultdict(list))
    with gzip.open(DATA, "rt", newline="") as f:
        for r in csv.DictReader(f):
            r["paid"] = int(r["paid"])
            companies[r["company"]][r["date"][:7]].append(r)
    return companies


def cases(agent, complaints):
    return [{"group": c["product"], "acted": c["paid"], "sent": agent.sends(c)} for c in complaints]


def run_company(job):
    company, months, aim = job
    names, rows = sorted(months), []

    def between(i, j):
        return [c for m in names[i:j] for c in months[m]]

    for i in range(LEARN, len(names) - LONGEST - FOLLOW + 1):
        agent = Agent(between(i - LEARN, i), aim)
        later = {r["group"]: r for r in backtest(
            cases(agent, between(i + LONGEST, i + LONGEST + FOLLOW)), TARGET)["groups"]}
        for length in range(1, LONGEST + 1):
            for r in backtest(cases(agent, between(i, i + length)), TARGET)["groups"]:
                if r["acted"]:
                    rows.append({"company": company, "start": names[i], "months": length, "now": r,
                                 "later": later.get(r["group"])})
    return rows


RULES = {"rate at or above target": lambda r: r["rate"] >= TARGET, "proven": lambda r: r["verdict"] == "proven"}


def score(rows, length):
    """How each rule did, on the groups with enough later cases to judge."""
    rows = [r for r in rows if r["months"] == length]
    judged = [r for r in rows if r["later"] and r["later"]["acted"] >= MIN_LATER]
    good = [r for r in judged if r["later"]["rate"] >= TARGET]
    out = {"judged": len(judged), "not judged": len(rows) - len(judged), "good": len(good)}
    for name, passes in RULES.items():
        passed = [r for r in judged if passes(r["now"])]
        out[name] = {"passed": len(passed), "fell short": sum(r["later"]["rate"] < TARGET for r in passed),
                     "good ones passed": sum(passes(r["now"]) for r in good)}
    return out


def main():
    companies = load()
    results = {}
    with ProcessPoolExecutor(os.cpu_count()) as pool:
        for aim in (0.90, 0.93, 0.96):
            jobs = [(c, dict(m), aim) for c, m in companies.items()]
            rows = [r for part in pool.map(run_company, jobs) for r in part]
            scores = {n: score(rows, n) for n in range(1, LONGEST + 1)}
            results[aim] = {"scores": scores, "rows": rows}
            print(f"\nAgent tuned to catch {aim:.0%} of past paid complaints")
            for n, s in scores.items():
                print(f"  {n} month(s): {s}")
    Path("bench/results.json").write_text(json.dumps(results))


if __name__ == "__main__":
    main()
