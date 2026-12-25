#!/usr/bin/env python3
"""mirror_effort.py <file-or-folder>... - print the effort really used, read from try transcripts (user rule 2026-12-02)."""
import sys,os,re,glob,collections
def effort(path):
    c=collections.Counter()
    fs=[path] if os.path.isfile(path) else glob.glob(path+'/**/*.jsonl',recursive=True)
    for f in fs:
        if os.sep+'subagents'+os.sep in f: continue
        for l in open(f,errors='replace'):
            c.update(re.findall(r'"effort":"(low|medium|high|xhigh|max)"',l))
    return '+'.join(sorted(c)) or 'not recorded'
if __name__=='__main__':
    for p in sys.argv[1:]: print(p.rstrip('/').split('/')[-1], effort(p))
