# catchrate: is the agent proven, or just lucky?

Before an AI agent takes over a review job, someone runs it on old cases and compares it with what the reviewers did.
"It caught 95%" sounds like a yes. It depends on how many cases there were, and on whether one weak area is hiding
behind the rest.

catchrate takes the reviewers' decisions and the agent's decisions, splits them by group, and gives each group one of
three answers:

- **proven**: even on a pessimistic reading, the catch rate is at or above the target
- **not proven**: it could be fine, and it says roughly how many more cases would settle it
- **below target**: even on a generous reading, it misses too much

## Quick start

No dependencies beyond Python 3.10.

```bash
python -m catchrate cases.csv --target 0.9
```

`cases.csv` needs three columns: `group`, `acted` (1 if the reviewers acted) and `sent` (1 if the agent would have sent the
case to them). To see it on real data, run `python -m bench.one_bank`:

```
                                   reviewers   agent   catch  at least
                                    acted on  caught    rate
Checking or savings account              329     318     97%       95%  proven
Credit card                              170     162     95%       92%  proven
Money transfer, virtual currency          26      23     88%       73%  not proven, and under target so far
Mortgage                                   3       0      0%        0%  below target
...
ALL TOGETHER                             529     503     95%       93%  proven
```

In the three months that followed, the agent caught 77% of the money transfer cases.

## How it works

**Catch rate** is the share of cases the reviewers acted on that the agent would also have sent to them. The **floor**
("at least") is the lowest true rate that still fits the evidence. If the truth were any lower, a result this good would
come up less than 5% of the time. It is the exact Clopper-Pearson bound, in `proof.py`, and it needs about 40 lines.

One number worth knowing: to prove a 90% catch rate with no misses at all, you need 29 cases.

## Data

`data/complaints.csv.gz` comes from the US consumer finance regulator's public
[Consumer Complaint Database](https://www.consumerfinance.gov/data-research/consumer-complaints/): 232,283 closed
complaints from May 2025 to September 2026 about 13 companies. `data/extract.py` shows how it was cut.

"The reviewers acted" means the company closed the complaint with monetary relief. That is the company's own decision.
It is not proof that the company was at fault, and it can include goodwill payments.

The regulator stopped publishing complaint text in August 2026, so the agent only sees the product, issue and
sub-issue. It is a lookup table, not AI (`agent.py`), and none of the companies uses it.

## Does the answer hold up later?

`python -m bench.months` builds the agent on six months, back-tests it, decides product by product, and then checks the
three months that follow. The target is 90%. It covers 12 companies and 136 decisions that had at least 30 paid cases later
to judge them by. In 106 of them the agent did hold 90%.

| | Approved | Later fell below 90% | Good ones approved |
|---|---|---|---|
| **One month** of back-testing | | | |
| Approve if the rate is 90% or more | 113 | 12 | 101 of 106 |
| Approve only if proven | 46 | 1 | 45 of 106 |
| **Three months** of back-testing | | | |
| Approve if the rate is 90% or more | 109 | 7 | 102 of 106 |
| Approve only if proven | 77 | 1 | 76 of 106 |

So asking for proof avoids nearly all the bad approvals, and the price is waiting: after one month it holds back more than
half of the groups that were fine. Three months brings that down to 28%.

After one month, the proven group that fell short had caught 78 of 81, and 89% later. That can be bad luck, since the
floor allows about one wrong answer in 20, or the cases can change over time. Either way, the check has to keep running
after go-live.

These are for an agent tuned to catch 93% of past cases. Tuned to 90% and 96%, one month gives 1 of 21 and 3 of 58
proven groups falling short, against 17 of 93 and 12 of 122 on the rate alone.

## Limits

- The agent is a stand-in and a cautious one. In the benchmark it sends about three quarters of complaints to a person, so it would save
  little work. The point is the test, not the agent.
- The 136 decisions overlap: the same company and product appear in several months. Read the table as a pattern, not as 136
  separate experiments.
- Later results are measured too, so some that "fell short" missed 90% by a point.
- It treats cases as independent. Many complaints about one incident would make the proof look stronger than it is.
- It measures what the reviewers caught. If they miss something, so does this.
- Testing many groups at once gives each its own 5% chance of a wrong "proven".

## Licence

Code: MIT. The complaint data is published by the US government.
