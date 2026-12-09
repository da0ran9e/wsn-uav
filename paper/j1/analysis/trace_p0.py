"""Read the event trace of wsn-p0's p0-run (--trace, chatlog 502) and count its events.

    python3 paper/j1/analysis/trace_p0.py TRACE.csv[.gz] [--stage ch] [--event deliver] [--node 123]

Prints, for the rows kept by the filters, the number of rows by stage and event, the time span of each stage, and the ten
nodes with the most rows. Other scripts import rows() and info():

    for r in rows(path, stage="ch", event="deliver"):
        delay = float(info(r)["delay"])

Columns: t,stage,event,node,peer,kind,id,bytes,info (p0-trace.h). Empty fields are "", info holds key=value pairs.
"""
import argparse, collections, csv, gzip, sys


def rows(path, stage=None, event=None, node=None):
    """The trace rows as dicts, filtered by stage, event (a name or a set of names) and node."""
    events = {event} if isinstance(event, str) else event
    with (gzip.open(path, "rt") if path.endswith(".gz") else open(path)) as f:
        for r in csv.DictReader(f):
            if stage and r["stage"] != stage:
                continue
            if events and r["event"] not in events:
                continue
            if node is not None and r["node"] != str(node):
                continue
            yield r


def info(r):
    """The info field as a dict."""
    return dict(kv.split("=", 1) for kv in r["info"].split() if "=" in kv)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("trace")
    ap.add_argument("--stage")
    ap.add_argument("--event")
    ap.add_argument("--node")
    A = ap.parse_args()
    count = collections.Counter()
    span = {}
    nodes = collections.Counter()
    n = 0
    for r in rows(A.trace, A.stage, A.event, A.node):
        n += 1
        count[(r["stage"], r["event"])] += 1
        t = float(r["t"])
        lo, hi = span.get(r["stage"], (t, t))
        span[r["stage"]] = (min(lo, t), max(hi, t))
        if r["node"]:
            nodes[(r["stage"], r["node"])] += 1
    print(f"{n} rows")
    for st in sorted(span):
        lo, hi = span[st]
        print(f"\n{st}: {lo:.1f} s to {hi:.1f} s")
        for (s, e), c in sorted(count.items(), key=lambda kv: (-kv[1], kv[0])):
            if s == st:
                print(f"  {e:22s} {c:9d}")
    print("\nnodes with the most rows:")
    for (s, nd), c in nodes.most_common(10):
        print(f"  {s:6s} node {nd:>6s} {c:8d}")


if __name__ == "__main__":
    sys.exit(main())
