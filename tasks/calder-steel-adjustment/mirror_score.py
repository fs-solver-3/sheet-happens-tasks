#!/usr/bin/env python3
"""Calder mirror-check scorer: same line checks as grade.py, output "<score> failed [lines]"."""
import sys, os, io, re, contextlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); os.chdir(HERE)
buf = io.StringIO()
sys.argv = ["grade.py", os.path.abspath(sys.argv[1]) if not os.path.isabs(sys.argv[1]) else sys.argv[1]]
with contextlib.redirect_stdout(buf):
    exec(compile(open(os.path.join(HERE, "grade.py")).read(), "grade.py", "exec"))
lines = [l for l in buf.getvalue().splitlines() if l.startswith(("PASS", "fail"))]
fail = [i + 1 for i, l in enumerate(lines) if l.startswith("fail")]
print(f"{(len(lines) - len(fail)) / len(lines):.4f}", "failed", fail)
