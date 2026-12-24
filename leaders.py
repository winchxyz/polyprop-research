"""Weekly Polymarket leaderboards. Python 3.10+, standard library only."""
import argparse
import csv
from datetime import datetime
import json
from math import isfinite
from pathlib import Path
from urllib.request import urlopen

PIN = "0c66e23058b4a8682e8ac14c4cdab8b2969a4952"
BASE = "https://raw.githubusercontent.com/smallyunet/polymarket-leaderboard-x/" + PIN + "/data/snapshots/"
DATES = ["2026-06-24", "2026-07-02", "2026-07-10", "2026-07-18"]
GROUPS = ["OVERALL", "SPORTS", "CRYPTO"]


def fetch(path, folder):
    with (folder/path).open("rb") if folder else urlopen(BASE + path, timeout=60) as f:
        return json.load(f)


def read_board(obj, day, group, order):
    assert obj["snapshotDate"] == day and obj["source"] == "polymarket-data-api"
    assert obj["query"] == dict(category=group, timePeriod="WEEK", orderBy=order)
    fetched = datetime.fromisoformat(obj["fetchedAt"].replace("Z","+00:00"))
    assert fetched.date().isoformat() == day
    pages = obj["pages"][:3]
    assert [p["offset"] for p in pages] == [0,50,100]
    assert all(len(p["rows"]) == p["count"] == 50 for p in pages)
    rows = [row for p in pages for row in p["rows"]][:101]
    key = order.lower()
    assert all(int(r["rank"]) == i for i,r in enumerate(rows,1))
    assert all(isfinite(r[k]) for r in rows for k in ["pnl","vol"])
    assert all(x[key] >= y[key] for x,y in zip(rows,rows[1:]))
    assert all(rows[n-1][key] > rows[n][key] for n in [25,50,100])
    board = {r["proxyWallet"].lower(): r["pnl"] for r in rows[:100]}
    assert len(board) == 100 and all(board)
    return board


def analyze(get):
    out = []
    for group in GROUPS:
        boards = {}
        for day in DATES:
            for order in ("PNL","VOL"):
                obj = get(f"{day}/{group}_WEEK_{order}.json")
                boards[day,order] = read_board(obj,day,group,order)
        for n in (100,50):
            def top(day, order):
                return dict(list(boards[day,order].items())[:n])
            ps, vs = [], []
            for day in DATES:
                p,v = top(day,"PNL"),top(day,"VOL")
                co = p.keys() & v.keys()
                out.append(dict(category=group,cutoff=n,date_utc=day,
                    pnl_repeat=len(p.keys() & ps[-1]) if ps else "",
                    vol_repeat=len(v.keys() & vs[-1]) if vs else "",
                    pnl_25_to_100=len(set(list(boards[DATES[DATES.index(day)-1],"PNL"])[:25]) & p.keys()) if ps and n==100 else "",
                    vol_25_to_100=len(set(list(boards[DATES[DATES.index(day)-1],"VOL"])[:25]) & v.keys()) if vs and n==100 else "",
                    pnl_always=len(set.intersection(*ps,set(p))),
                    vol_always=len(set.intersection(*vs,set(v))),
                    unique_pnl=len(set.union(*ps,set(p))),
                    unique_vol=len(set.union(*vs,set(v))),
                    vol_negative=sum(x<0 for x in v.values()),
                    vol_zero=sum(x==0 for x in v.values()),
                    both=len(co),pnl_mismatch=sum(p[w]!=v[w] for w in co),
                    sign_mismatch=sum((p[w]<0)!=(v[w]<0) for w in co)))
                ps.append(set(p))
                vs.append(set(v))
    return out


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data",type=Path,help="Optional local snapshots/ directory")
    args=parser.parse_args()
    results=analyze(lambda path: fetch(path,args.data))
    with open("leaders.csv","w",encoding="utf8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(results[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(results)
