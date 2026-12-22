"""Compare an agent's decisions with the reviewers' decisions, group by group.

A case is a dict with `group`, `acted` (did the reviewers act on it?) and `sent` (would the agent have sent
it to them?)."""
from collections import defaultdict

from .proof import cases_needed, floor, verdict


def measure(cases, target=0.9, confidence=0.95):
    caught = sum(c["sent"] for c in cases if c["acted"])
    acted = sum(c["acted"] for c in cases)
    return {
        "cases": len(cases), "sent": sum(c["sent"] for c in cases), "acted": acted, "caught": caught,
        "rate": caught / acted if acted else None,
        "floor": floor(caught, acted, confidence) if acted else 0.0,
        "verdict": verdict(caught, acted, target, confidence),
        "needed": cases_needed(caught, acted, target, confidence),
    }


def backtest(cases, target=0.9, confidence=0.95):
    groups = defaultdict(list)
    for c in cases:
        groups[c["group"]].append(c)
    rows = [{"group": g, **measure(cs, target, confidence)} for g, cs in groups.items()]
    rows.sort(key=lambda r: -r["acted"])
    return {"all": measure(cases, target, confidence), "groups": rows}
