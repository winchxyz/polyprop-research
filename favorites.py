"""Paired forecast errors on archived Polymarket contracts. Python 3.10+."""
import argparse
from collections import defaultdict
import csv
from decimal import Decimal as D
from io import TextIOWrapper
from pathlib import Path
from urllib.request import urlopen

PIN="c284d8cf74e7868ce314a5f424e076fed3cb0d2c"
BASE="https://raw.githubusercontent.com/SLaffey24/prediction-market-calibration/"
URL=BASE+PIN+"/data/sample/markets.csv"


def read(folder):
    data=defaultdict(dict)
    with (folder/"markets.csv").open("rb") if folder else urlopen(URL,timeout=60) as f:
        for r in csv.DictReader(TextIOWrapper(f,encoding="utf-8-sig")):
            market,days=r["market_id"],int(r["days_to_resolution"])
            price,y=D(r["price"]),int(r["outcome"])
            assert 0<=price<=1 and y in (0,1) and r["platform"]=="polymarket"
            assert days not in data[market]
            data[market][days]=(price,y,r["close_time"][:10])
    assert len(data)==897 and sum(map(len,data.values()))==3330
    return data


def analyze(data):
    pairs=[]
    for quotes in data.values():
        if not {7,1}<=quotes.keys():
            continue
        a,y,day=quotes[7]
        b,b_y,b_day=quotes[1]
        assert y==b_y and day==b_day
        cross=(a-D("0.5"))*(b-D("0.5"))
        label="flip" if cross<0 else "stable" if cross>0 else "tie"
        pairs.append((day,label,(a-y)**2,(b-y)**2))
    out=[]
    for year in ["all"]+sorted({day[:4] for day,*_ in pairs}):
        selected=[r for r in pairs if year=="all" or r[0].startswith(year)]
        for kind in ["all","flip","stable","tie"]:
            rows=[r for r in selected if kind=="all" or r[1]==kind]
            out.append(dict(year=year,group=kind,n=len(rows),
                start=min((r[0] for r in rows),default=""),end=max((r[0] for r in rows),default=""),
                wins7=sum(r[2]<D(".25") for r in rows),wins1=sum(r[3]<D(".25") for r in rows),
                sse7=sum(r[2] for r in rows),sse1=sum(r[3] for r in rows),
                improved=sum(r[3]<r[2] for r in rows),worsened=sum(r[3]>r[2] for r in rows)))
    dates=sorted({r[0] for r in pairs})
    def share_without(day):
        kept=[(r[1],r[2]-r[3]) for r in pairs if r[0]!=day]
        return 100*sum(delta for label,delta in kept if label=="flip") / sum(delta for _,delta in kept)
    shares=[share_without(day) for day in dates]
    out[0].update(anchor_dates=len(dates),omit_date_min_pct=round(min(shares),4),
                  omit_date_max_pct=round(max(shares),4))
    return out


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--data",type=Path,help="Local directory with markets.csv")
    result=analyze(read(p.parse_args().data))
    with open("favorites.csv","w",encoding="utf8",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(result[0]),lineterminator="\n")
        w.writeheader()
        w.writerows(result)
