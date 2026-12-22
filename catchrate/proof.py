"""How strong is the evidence that an agent catches what the reviewers catch?

Catch rate: of the cases where the reviewers acted, the share the agent would have sent to them.
A back-test measures it on a sample. The floor is the lowest true rate that still fits what was seen."""
from math import ceil, exp, lgamma, log

MOST_NEEDED = 5000


def _at_most(k, n, p):
    """Chance of k or fewer misses in n cases when each is missed with chance p."""
    if k >= n or p <= 0:
        return 1.0
    if k < 0 or p >= 1:
        return 0.0
    ways = lgamma(n + 1)
    return min(1.0, sum(exp(ways - lgamma(i + 1) - lgamma(n - i + 1) + i * log(p) + (n - i) * log(1 - p))
                        for i in range(k + 1)))


def _miss_rate(k, n, chance):
    """The miss rate at which k or fewer misses in n cases has this chance."""
    low, high = 0.0, 1.0
    for _ in range(40):
        middle = (low + high) / 2
        low, high = (middle, high) if _at_most(k, n, middle) > chance else (low, middle)
    return (low + high) / 2


def floor(caught, total, confidence=0.95):
    """If the true rate were below this, a result this good would come up less than 5% of the time.
    This is the exact (Clopper-Pearson) one-sided bound."""
    if caught == 0:
        return 0.0
    return 1 - _miss_rate(total - caught, total, 1 - confidence)


def ceiling(caught, total, confidence=0.95):
    """The same idea from above: the highest true rate that still fits."""
    if caught == total:
        return 1.0
    return 1 - _miss_rate(total - caught - 1, total, confidence)


def verdict(caught, total, target, confidence=0.95):
    if total and floor(caught, total, confidence) >= target:
        return "proven"
    if total and ceiling(caught, total, confidence) < target:
        return "below target"
    return "not proven"


def cases_needed(caught, total, target, confidence=0.95):
    """Reviewer cases needed in all, if the agent keeps the catch rate seen so far. None if it never gets there."""
    rate = caught / total if total else 1.0
    if rate <= target:
        return None
    n = total or 1
    while n <= MOST_NEEDED:
        if floor(int(rate * n + 1e-9), n, confidence) >= target:
            return n
        n += ceil(n / 50)
    return None
