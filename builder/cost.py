#!/usr/bin/env python3
"""cost.py - token and wall-clock cost of any run, read from Claude transcripts.

Nothing else in the harness measures what a round of work costs, so "lowest token
usage and time" could not be checked. This reads the usage records that are already
in every transcript; it changes no sim and costs nothing to run.

Usage:
    cost.py <path>...              # a transcript .jsonl, or any folder holding them
    cost.py --session              # this project's own Claude sessions, newest first
    cost.py <mirror out_dir>       # a mirror run: per-try and total
    cost.py <path> --json          # machine-readable

A mirror out_dir holds tN/transcript/*.jsonl, so pointing at it gives the cost of
the whole check and of each try.
"""
import datetime as dt, glob, json, os, sys

PROJ_SESSIONS = os.path.expanduser(
    "~/.claude/projects/-home-desktopuser-Work-sheet")


def files_under(path):
    if os.path.isfile(path):
        return [path]
    return sorted(glob.glob(os.path.join(path, "**", "*.jsonl"), recursive=True))


def read(path, skip_subagents=True):
    """Sum usage over one transcript file."""
    tot = dict(input=0, output=0, cache_read=0, cache_create=0, turns=0)
    first = last = None
    for line in open(path, errors="replace"):
        try:
            d = json.loads(line)
        except Exception:
            continue
        ts = d.get("timestamp")
        if ts:
            first = first or ts
            last = ts
        u = (d.get("message") or {}).get("usage") or d.get("usage")
        if not isinstance(u, dict):
            continue
        tot["input"] += u.get("input_tokens") or 0
        tot["output"] += u.get("output_tokens") or 0
        tot["cache_read"] += u.get("cache_read_input_tokens") or 0
        tot["cache_create"] += u.get("cache_creation_input_tokens") or 0
        tot["turns"] += 1
    tot["first"], tot["last"] = first, last
    return tot


def merge(a, b):
    out = {k: (a.get(k, 0) + b.get(k, 0)) for k in
           ("input", "output", "cache_read", "cache_create", "turns")}
    fs = [x for x in (a.get("first"), b.get("first")) if x]
    ls = [x for x in (a.get("last"), b.get("last")) if x]
    out["first"] = min(fs) if fs else None
    out["last"] = max(ls) if ls else None
    return out


def seconds(t):
    if not (t.get("first") and t.get("last")):
        return None
    try:
        f = dt.datetime.fromisoformat(t["first"].replace("Z", "+00:00"))
        l = dt.datetime.fromisoformat(t["last"].replace("Z", "+00:00"))
        return max(0.0, (l - f).total_seconds())
    except Exception:
        return None


def hms(s):
    if s is None:
        return "?"
    s = int(s)
    return "%dh%02dm" % (s // 3600, s % 3600 // 60) if s >= 3600 else "%dm%02ds" % (s // 60, s % 60)


def collect(path):
    """Return (label -> totals) for one path: per-try if it looks like a mirror run."""
    tries = sorted(glob.glob(os.path.join(path, "t*", "transcript")))
    if tries:
        out = {}
        for t in tries:
            tot = {}
            for f in files_under(t):
                if skipping(f):
                    continue
                tot = merge(tot, read(f))
            out[os.path.basename(os.path.dirname(t))] = tot
        return out
    tot = {}
    for f in files_under(path):
        if skipping(f):
            continue
        tot = merge(tot, read(f))
    return {os.path.basename(path.rstrip("/")) or path: tot}


def skipping(f):
    return os.sep + "subagents" + os.sep in f


def fmt(n):
    return "%.1fM" % (n / 1e6) if n >= 1e6 else ("%.0fk" % (n / 1e3) if n >= 1000 else str(n))


def main(argv):
    as_json = "--json" in argv
    argv = [a for a in argv if a != "--json"]
    if "--session" in argv:
        argv = [f for f in sorted(glob.glob(os.path.join(PROJ_SESSIONS, "*.jsonl")),
                                  key=os.path.getmtime, reverse=True)[:8]]
        if not argv:
            sys.exit("no session transcripts under " + PROJ_SESSIONS)
    if not argv:
        sys.exit(__doc__)

    rows, grand = [], {}
    for p in argv:
        if not os.path.exists(p):
            sys.stderr.write("skip (missing): %s\n" % p)
            continue
        for label, tot in collect(p).items():
            if not tot.get("turns"):
                continue
            rows.append((label, tot))
            grand = merge(grand, tot)

    if as_json:
        print(json.dumps({"rows": [{"label": l, **t, "seconds": seconds(t)} for l, t in rows],
                          "total": {**grand, "seconds": seconds(grand)}}, indent=1))
        return 0

    if not rows:
        print("no usage records found")
        return 1
    print("%-26s %8s %8s %10s %10s %7s %8s"
          % ("run", "in", "out", "cache rd", "cache cr", "turns", "span"))
    for label, t in rows:
        print("%-26s %8s %8s %10s %10s %7d %8s" % (
            label[:26], fmt(t["input"]), fmt(t["output"]), fmt(t["cache_read"]),
            fmt(t["cache_create"]), t["turns"], hms(seconds(t))))
    if len(rows) > 1:
        print("%-26s %8s %8s %10s %10s %7d %8s" % (
            "TOTAL", fmt(grand["input"]), fmt(grand["output"]), fmt(grand["cache_read"]),
            fmt(grand["cache_create"]), grand["turns"], hms(seconds(grand))))
    print("\nOutput tokens are the costly half; cache reads are cheap. "
          "Span is first to last record:\nfor a resumed session that is elapsed "
          "calendar time, not time spent working. Compare runs by\noutput tokens "
          "and turns; use span only for a single uninterrupted run such as a mirror try.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
