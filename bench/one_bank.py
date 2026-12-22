"""The example on the demo page: the bank with the most paid complaints, and the latest month that has three full
months after it.   python -m bench.one_bank"""
import json
from pathlib import Path

from bench.months import FOLLOW, LEARN, TARGET, cases, load
from catchrate.__main__ import show
from catchrate.agent import Agent
from catchrate.backtest import backtest


def example():
    companies = load()
    company = max(companies, key=lambda c: sum(r["paid"] for m in companies[c].values() for r in m))
    months = companies[company]
    names = sorted(months)
    i = len(names) - FOLLOW - 1
    agent = Agent([c for m in names[i - LEARN:i] for c in months[m]])
    after = [c for m in names[i + 1:] for c in months[m]]
    return {"company": company, "month": names[i], "target": TARGET,
            "now": backtest(cases(agent, months[names[i]]), TARGET), "later": backtest(cases(agent, after), TARGET)}


if __name__ == "__main__":
    e = example()
    print(e["company"], e["month"])
    show(e["now"], TARGET)
    print("\nThe three months after")
    show(e["later"], TARGET)
    Path("bench/one_bank.json").write_text(json.dumps(e, indent=1))
