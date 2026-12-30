"""Count saved bibliographic hits. Does not attempt to recreate old search results."""
from pathlib import Path
from urllib.parse import urlparse,parse_qs
import csv

HERE=Path(__file__).resolve().parent


def rows(name):
    with (HERE/name).open(encoding="utf8",newline="") as f:
        return list(csv.DictReader(f))


def need(ok):
    if not ok:
        raise ValueError("Unexpected receipt or hit count")


if __name__=="__main__":
    totals={"indexed":1,"paired":207,"accept":73,"newfiles":37,"visibility":237}
    data=rows("screen.csv")
    r=rows("receipts.csv")
    for k,c in totals.items():
        urls=[row["query"] for row in r if row["source"]==k]
        need(len(urls)==1 and urlparse(urls[0]).hostname=="www.ebi.ac.uk")
        params=parse_qs(urlparse(urls[0]).query)
        need(int(params["pageSize"][0])>=c and params["query"][0])
        need(all(t[k] in ("0","1") for t in data))
        need(sum(int(t[k]) for t in data)==c)
    ids={t["record"] for t in data}
    need(all(any(t[k]=="1" for k in totals) for t in data))
    need(len(ids)==len(data)==447 and sum(i.startswith("PMC") for i in ids)==446)
    need({"PMC11981632","PMC13348927","PMC12106806","PMC13104475"}<=ids)
    print("PASS",totals,"union",len(ids))
