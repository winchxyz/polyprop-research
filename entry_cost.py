"""Reanalysis of OrcaLayer Research, CC BY 4.0. Python 3.10+."""
import argparse
import csv
from decimal import Decimal
from io import TextIOWrapper
from pathlib import Path
from urllib.request import urlopen

PIN = "b1e26cbb94d78056dd0b57f845087d04cf236554"
BASE = "https://raw.githubusercontent.com/orcalayer/polymarket-copy-trading-whales-backtest/"
FILE = "wallets_walkforward.csv"
SPORTS = ("mlb","nfl","cfb")


def read(folder):
    with (folder/FILE).open("rb") if folder else urlopen(BASE+PIN+"/data/"+FILE,timeout=60) as f:
        rows=list(csv.DictReader(TextIOWrapper(f,encoding="utf-8-sig")))
    assert len(rows)==19443
    keys={(r["sport"],r["wallet_id"],r["test_month"]) for r in rows}
    assert len(keys)==len(rows) and {r["sport"] for r in rows}==set(SPORTS)
    return sorted(rows,key=lambda r:r["test_month"])


def analyze(rows):
    out=[]
    for threshold in (20,10,50,100):
        eligible=[r for r in rows if r["test_month"]<"2026-10" and int(r["test_n"])>=threshold]
        first={}
        for r in eligible:
            first.setdefault((r["sport"],r["wallet_id"]),r)
        for mode,group in [("first",list(first.values())),("all",eligible)]:
            for sport in ("all",*SPORTS):
                subset=[r for r in group if sport=="all" or r["sport"]==sport]
                pairs=[(Decimal(r["test_usd_per_10_at_1c"]),Decimal(r["test_usd_per_10_at_3c"])) for r in subset]
                assert all(x>=y for x,y in pairs)
                out.append(dict(min_copies=threshold,months=mode,sport=sport,
                    start=min(r["test_month"] for r in subset),end=max(r["test_month"] for r in subset),
                    records=len(pairs),copies=sum(int(r["test_n"]) for r in subset),
                    positive_1c=sum(x>0 for x,y in pairs),positive_3c=sum(y>0 for x,y in pairs),
                    to_loss=sum(x>0 and y<0 for x,y in pairs),
                    to_zero=sum(x>0 and y==0 for x,y in pairs)))
    return out


if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,help="Local folder containing "+FILE)
    result=analyze(read(p.parse_args().data))
    with open("entry_cost.csv","w",encoding="utf8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(result[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(result)
