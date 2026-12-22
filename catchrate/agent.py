"""A stand-in for the agent being tested. It is a lookup table, not AI: it learns how often each kind of complaint
was paid, and sends the kinds above a cut-off to a person. The back-test works the same for any agent."""
from collections import defaultdict

PULL = 5        # a rare kind of complaint is pulled towards the rate of its issue, by this many cases


class Agent:
    def __init__(self, past, aim=0.93):
        """`aim` is the share of past paid complaints the cut-off should catch."""
        self.rates = {}
        overall = sum(c["paid"] for c in past) / len(past)
        for parts in (("product",), ("product", "issue"), ("product", "issue", "sub_issue")):
            paid, seen = defaultdict(int), defaultdict(int)
            for c in past:
                key = tuple(c[p] for p in parts)
                paid[key] += c["paid"]
                seen[key] += 1
            for key in seen:
                parent = self.rates.get(key[:-1], overall)
                self.rates[key] = (paid[key] + PULL * parent) / (seen[key] + PULL)
        self.overall = overall
        scores = sorted((self.score(c) for c in past if c["paid"]), reverse=True)
        self.cutoff = scores[int(aim * (len(scores) - 1))]

    def score(self, c):
        key = (c["product"], c["issue"], c["sub_issue"])
        while key:
            if key in self.rates:
                return self.rates[key]
            key = key[:-1]
        return self.overall

    def sends(self, c):
        return self.score(c) >= self.cutoff
