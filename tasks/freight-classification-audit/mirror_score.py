"""Scorer for builder/mirror_check.sh: prints '<score> failed [...]'."""
import sys, subprocess, os, re
D = os.path.dirname(os.path.abspath(__file__))
out = subprocess.run([sys.executable, os.path.join(D, "grade.py"), sys.argv[1]], capture_output=True, text=True).stdout
sc = re.search(r"SCORE ([\d.]+)", out).group(1)
fails = [l[5:60] for l in out.splitlines() if l.startswith("fail")]
print(f"{sc} failed {fails}")
