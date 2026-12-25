#!/usr/bin/env python3
"""kb.py - search the project's own experience instead of re-reading all of it.

The corpus is now ~50 files and a few hundred KB: LESSONS.md, METHOD.md, the
memory notes, the official guides, the calibration log. MEMORY.md indexes their
titles, not their findings, so a session either reads far too much or misses the
one paragraph that mattered. This chunks every source by heading and returns only
the chunks that match, with the file and heading to cite.

Usage:
    kb.py search <words...>         # ranked passages, newest-shaped sources first
    kb.py search <words...> -n 12   # more hits (default 6)
    kb.py search <words...> --full  # whole chunks, not trimmed
    kb.py rules                     # every hard rule, assembled from the canonical files
    kb.py sources                   # what the corpus is, and how big
"""
import glob, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEM = os.path.expanduser("~/.claude/projects/-home-desktopuser-Work-sheet/memory")

# weight: how much a hit in this source counts. Canonical sources outrank notes.
SOURCES = [
    (os.path.join(ROOT, "CLAUDE.md"), 3.0),
    (os.path.join(ROOT, "LESSONS.md"), 3.0),
    (os.path.join(ROOT, "METHOD.md"), 3.0),
    (os.path.join(ROOT, "builder", "README.md"), 2.5),
    (os.path.join(ROOT, "FRONTIER_REPORT.md"), 2.0),
]
GLOBS = [(os.path.join(MEM, "*.md"), 2.0),
         (os.path.join(ROOT, "guide", "*.md"), 1.5)]


def corpus():
    out = []
    for p, w in SOURCES:
        if os.path.exists(p):
            out.append((p, w))
    for g, w in GLOBS:
        for p in sorted(glob.glob(g)):
            out.append((p, w))
    return out


def chunks(path):
    """Split a markdown file into (heading, text) on any heading level."""
    try:
        txt = open(path, errors="replace").read()
    except Exception:
        return []
    parts, head, buf = [], "(top)", []
    for line in txt.splitlines():
        if re.match(r"^#{1,4} ", line):
            if buf:
                parts.append((head, "\n".join(buf).strip()))
            head, buf = line.lstrip("#").strip(), []
        else:
            buf.append(line)
    if buf:
        parts.append((head, "\n".join(buf).strip()))
    return [(h, b) for h, b in parts if b]


def search(terms, n=6, full=False):
    # Split on whitespace too: a quoted phrase arrives as one argv element and
    # used to be matched as a single literal string, so `search "a b c"` found
    # nothing while `search a b c` worked. Same query, different result.
    terms = [w for t in terms for w in t.lower().split()]
    terms = list(dict.fromkeys(terms))
    hits = []
    for path, weight in corpus():
        name = os.path.relpath(path, ROOT) if path.startswith(ROOT) else \
            "memory/" + os.path.basename(path)
        for head, body in chunks(path):
            hay = (head + "\n" + body).lower()
            score = 0.0
            for t in terms:
                c = hay.count(t)
                if not c:
                    continue
                score += weight * (1 + 0.3 * min(c - 1, 6))
                if t in head.lower():
                    score += weight * 1.5
            if score:
                # more of the words present beats one word repeated
                score *= 1 + 0.25 * (sum(1 for t in terms if t in hay) - 1)
                # Length normalisation. Without it a 20 KB progress note wins on
                # any common word just by being long: "failure rule" ranked a task
                # log above the Failure-Mode rules it was asking for. Mild power
                # law, so a long chunk can still win when it is genuinely denser.
                score /= (max(len(hay), 400) / 1500.0) ** 0.4
                # Whole-word matches beat matches inside a longer word.
                for t in terms:
                    if re.search(r"\b%s\b" % re.escape(t), hay):
                        score *= 1.15
                hits.append((score, name, head, body))
    hits.sort(key=lambda x: -x[0])
    if not hits:
        print("nothing found for: %s" % " ".join(terms))
        return 1
    for score, name, head, body in hits[:n]:
        print("\n\033[1m%s  ·  %s\033[0m  (%.1f)" % (name, head, score))
        text = body if full else trim(body, terms)
        print(text)
    extra = len(hits) - n
    if extra > 0:
        print("\n(%d more; -n %d to see them)" % (extra, min(n + 8, len(hits))))
    return 0


def trim(body, terms, span=2, cap=14):
    """Keep the lines that match, plus a little context."""
    lines = body.splitlines()
    keep = set()
    for i, l in enumerate(lines):
        if any(t in l.lower() for t in terms):
            keep.update(range(max(0, i - span), min(len(lines), i + span + 1)))
    if not keep:
        return "\n".join(lines[:cap])
    out, last = [], -2
    for i in sorted(keep)[:cap * 2]:
        if i != last + 1 and out:
            out.append("  …")
        out.append(lines[i])
        last = i
    return "\n".join(out[:cap * 2])


def rules():
    """Every hard rule, pulled from the canonical files rather than restated."""
    print("Hard rules, assembled from source. Each line is quoted from the file named.\n")
    for path in (os.path.join(ROOT, "LESSONS.md"),
                 os.path.join(MEM, "pre-task-guide.md"),
                 os.path.join(ROOT, "builder", "README.md")):
        if not os.path.exists(path):
            continue
        name = os.path.relpath(path, ROOT) if path.startswith(ROOT) else \
            "memory/" + os.path.basename(path)
        got = []
        for line in open(path, errors="replace"):
            s = line.strip()
            if re.match(r"^- \*\*", s) or re.match(r"^\d+\. ", s) or \
               re.search(r"\b(REQUIRED|STANDING|DEFAULT|LOCAL TEST RULE|never|must)\b", s):
                if len(s) > 12 and not s.startswith("|"):
                    got.append(s)
        if got:
            print("\033[1m-- %s\033[0m" % name)
            for g in got:
                print("  " + (g[:300] + " …" if len(g) > 300 else g))
            print()
    return 0


def sources():
    total = 0
    print("%-52s %8s  %s" % ("source", "bytes", "chunks"))
    for path, _w in corpus():
        n = os.path.getsize(path)
        total += n
        name = os.path.relpath(path, ROOT) if path.startswith(ROOT) else \
            "memory/" + os.path.basename(path)
        print("%-52s %8d  %d" % (name[:52], n, len(chunks(path))))
    print("\n%d files, %.0f KB. Reading it all costs roughly %dk tokens;"
          % (len(corpus()), total / 1024, total / 4 / 1000))
    print("a search returns a few hundred.")
    return 0


def main(argv):
    if not argv:
        sys.exit(__doc__)
    cmd, rest = argv[0], argv[1:]
    if cmd == "sources":
        return sources()
    if cmd == "rules":
        return rules()
    if cmd == "search":
        n, full = 6, "--full" in rest
        rest = [r for r in rest if r != "--full"]
        if "-n" in rest:
            i = rest.index("-n")
            n = int(rest[i + 1])
            rest = rest[:i] + rest[i + 2:]
        if not rest:
            sys.exit("search needs words")
        return search(rest, n, full)
    sys.exit(__doc__)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
