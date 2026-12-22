"""python -m catchrate cases.csv --target 0.9

cases.csv needs three columns: group, acted (1 if the reviewers acted) and sent (1 if the agent would have
sent the case to them)."""
import argparse
import csv

from .backtest import backtest


def show(result, target):
    print(f"{'':<34}{'reviewers':>10}{'agent':>8}{'catch':>8}{'at least':>10}")
    print(f"{'':<34}{'acted on':>10}{'caught':>8}{'rate':>8}{'':>10}")
    for r in [*result["groups"], {"group": "ALL TOGETHER", **result["all"]}]:
        rate = f"{r['rate']:.0%}" if r["acted"] else "-"
        note = r["verdict"]
        if note == "not proven":
            note += f", needs about {r['needed'] - r['acted']} more" if r["needed"] else ", and under target so far"
        print(f"{r['group'][:32]:<34}{r['acted']:>10}{r['caught']:>8}{rate:>8}{r['floor']:>10.0%}  {note}")
    print(f"\nTarget {target:.0%}. \"At least\" is the lowest true rate that still fits the evidence.")


def main():
    parser = argparse.ArgumentParser(prog="catchrate", description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("cases")
    parser.add_argument("--target", type=float, default=0.9)
    parser.add_argument("--confidence", type=float, default=0.95)
    args = parser.parse_args()
    with open(args.cases, newline="") as f:
        cases = [{"group": r["group"], "acted": int(r["acted"]), "sent": int(r["sent"])} for r in csv.DictReader(f)]
    show(backtest(cases, args.target, args.confidence), args.target)


if __name__ == "__main__":
    main()
