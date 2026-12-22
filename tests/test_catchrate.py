import pytest

from catchrate.agent import Agent
from catchrate.backtest import backtest
from catchrate.proof import cases_needed, ceiling, floor, verdict


@pytest.mark.parametrize("caught, total, expected", [
    (29, 29, 0.05 ** (1 / 29)),      # no misses: the floor has a closed form
    (59, 59, 0.05 ** (1 / 59)),
    (0, 10, 0.0),
    (90, 100, 0.8363),               # solved separately from the plain binomial sum
])
def test_floor(caught, total, expected):
    assert floor(caught, total) == pytest.approx(expected, abs=1e-3)


def test_ceiling_mirrors_floor():
    for caught, total in ((3, 10), (0, 7), (10, 10), (88, 90)):
        assert ceiling(caught, total) == pytest.approx(1 - floor(total - caught, total), abs=1e-6)


def test_verdicts():
    assert verdict(28, 28, 0.9) == "not proven"      # perfect, but too few cases
    assert verdict(29, 29, 0.9) == "proven"
    assert verdict(60, 100, 0.9) == "below target"
    assert verdict(0, 0, 0.9) == "not proven"


def test_cases_needed():
    assert cases_needed(5, 5, 0.9) == 29
    assert cases_needed(0, 0, 0.9) == 29
    assert cases_needed(9, 10, 0.9) is None          # sits at the target, so it never clears it
    assert cases_needed(200, 200, 0.9) == 200


def test_weak_group_is_not_hidden_by_the_total():
    cases = [{"group": "cards", "acted": 1, "sent": 1}] * 500
    cases += [{"group": "transfers", "acted": 1, "sent": i < 12} for i in range(20)]
    result = backtest(cases)
    verdicts = {r["group"]: r["verdict"] for r in result["groups"]}
    assert result["all"]["verdict"] == "proven"
    assert verdicts == {"cards": "proven", "transfers": "below target"}


def test_cases_reviewers_did_not_act_on_do_not_count_as_caught():
    result = backtest([{"group": "a", "acted": 0, "sent": 1}] * 50 + [{"group": "a", "acted": 1, "sent": 0}])
    assert (result["all"]["acted"], result["all"]["caught"], result["all"]["sent"]) == (1, 0, 50)


def complaint(issue, paid):
    return {"product": "Card", "issue": issue, "sub_issue": "", "paid": paid}


def test_agent_sends_what_was_paid_before():
    past = [complaint("Fees", 1)] * 80 + [complaint("Fees", 0)] * 20 + [complaint("Other", 0)] * 100
    agent = Agent(past)
    assert agent.sends(complaint("Fees", 0)) and not agent.sends(complaint("Other", 0))
    assert 0 < agent.score(complaint("Never seen", 0)) < 1
