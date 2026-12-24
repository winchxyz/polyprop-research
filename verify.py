"""Quick offline consistency checks for the supplied aggregate tables."""
import csv
from decimal import Decimal as D
from pathlib import Path

def read(name):
    with Path(__file__).with_name(name + ".csv").open(encoding="utf8") as f:
        return list(csv.DictReader(f))

def total(rows, field):
    return sum(D(r[field] or "0") for r in rows)

if not __debug__:
    raise RuntimeError("Run Python without -O")

leaders, entry, favorites = map(read, ("leaders", "entry_cost", "favorites"))
assert (len(leaders),len(entry),len(favorites)) == (24,32,16)
rows=[r for r in leaders if r["category"]=="OVERALL" and r["cutoff"]=="100"]
assert [r["pnl_always"] for r in rows]==["100","29","10","4"]
assert [r["vol_always"] for r in rows]==["100","70","53","38"]
assert [total(rows,f) for f in ("pnl_repeat","vol_repeat","vol_negative","pnl_25_to_100","vol_25_to_100")]==[92,192,170,28,59]
assert total(leaders,"sign_mismatch")==0
for i in range(0,len(entry),4):
    r=entry[i]
    for key in ("records","copies","positive_1c","positive_3c","to_loss","to_zero"):
        assert D(r[key])==total(entry[i+1:i+4],key)
for r in entry:
    assert D(r["positive_1c"])==sum(D(r[f]) for f in ("positive_3c","to_loss","to_zero"))
assert [int(entry[0][k]) for k in ("records","copies","positive_1c","positive_3c","to_loss","to_zero")]==[1842,184590,728,526,201,1]
for k in ("n","wins7","wins1","sse7","sse1","improved","worsened"):
    assert D(favorites[0][k])==total(favorites[1:4],k)==total(favorites[4::4],k)
def diff(row):
    return D(row["sse7"])-D(row["sse1"])
assert round(100*diff(favorites[1])/diff(favorites[0]),2)==D("90.29")
assert (favorites[1]["n"],favorites[1]["wins1"])==("57","50")
assert favorites[0]["anchor_dates"]=="288"
print("Verified all three tables and headline calculations.")
