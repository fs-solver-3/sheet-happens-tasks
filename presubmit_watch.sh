#!/bin/bash
# Watch the dashboard's "Check everything" run (presubmit-checks) and dump the report when it ends.
# Usage: presubmit_watch.sh <itemId> <out.json> [intervalSec=30] [maxPolls=40]
# FINISH SIGNAL = data.run.state == "done" (all run steps done). Do NOT wait on individual requirements:
# after the run is done the API can leave a qa requirement at state "pending"/running:true forever, while the
# page shows it as "NOT RUN YET - This check could not run". Such leftovers are reported as COULD-NOT-RUN.
export PATH="/home/desktopuser/.local/node/bin:$PATH" NODE_PATH="/home/desktopuser/Work/cipher-kit/browser/node_modules"
cd /home/desktopuser/Work/sheet; IT="$1"; OUT="$2"; IV="${3:-30}"; MAX="${4:-40}"
for i in $(seq 1 "$MAX"); do
  python3 fetch_job.py >/dev/null 2>&1
  CIPHER_KIT=$PWD CIPHER_CDP_PORT=9224 timeout 60 node /home/desktopuser/Work/cipher-kit/browser/cipher_api.js GET "projects/sheet-happens/presubmit-checks?taskId=$IT" > "$OUT" 2>&1
  ST=$(python3 -c "
import json;d=json.load(open('$OUT'))['data'];r=d.get('run') or {}
print(r.get('state'), ','.join(s.get('state','?') for s in r.get('steps',[])))" 2>/dev/null)
  echo "poll $i/$MAX $(date +%H:%M:%S) run=$ST"
  case "$ST" in done*) break;; esac
  sleep "$IV"
done
python3 - "$OUT" <<'E'
import json,sys
d=json.load(open(sys.argv[1]))['data']; r=d.get('report') or {}
print('RUN', (d.get('run') or {}).get('state'), '| canSubmit', r.get('canSubmit'))
done=(d.get('run') or {}).get('state')=='done'
for q in r.get('requirements',[]):
    st=q['state']
    if done and st in('pending','running'): st='COULD-NOT-RUN'
    if st!='pass':
        det=q.get('detail','')
        if st=='COULD-NOT-RUN': det='(page: "This check could not run. Check everything again to try it once more.")'
        print(f"{st.upper():13}|{'MUST' if q.get('blocking') else 'note'}|{q['label']}|{det}")
print('PASSED', sum(q['state']=='pass' for q in r.get('requirements',[])), '/', len(r.get('requirements',[])))
E
echo PRESUBMIT_DONE
