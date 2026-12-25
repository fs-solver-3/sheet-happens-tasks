#!/bin/bash
export PATH="/home/desktopuser/.local/node/bin:$PATH"
export NODE_PATH="/home/desktopuser/Work/cipher-kit/browser/node_modules"
cd /home/desktopuser/Work/sheet
ITEM=1e2aa322b746c93332cd4a1d325298c5
for i in $(seq 1 60); do
  python3 fetch_job.py >/dev/null 2>&1
  IN=$(python3 -c "import urllib.parse,json;print(urllib.parse.quote(json.dumps({'0':{'json':{'taskId':'$ITEM'}}})))")
  R=$(CIPHER_KIT=/home/desktopuser/Work/sheet CIPHER_CDP_PORT=9224 timeout 90 node /home/desktopuser/Work/cipher-kit/browser/cipher_api.js GET "studio-trpc/dataStudio.sheet-happens.host.evalStatus?batch=1&input=$IN" 2>&1)
  DONE=$(echo "$R" | python3 -c "
import sys,json
try:
 d=json.load(sys.stdin)['data'][0]['result']['data']['json']; r=d.get('run') or {}
 st=r.get('status'); band=r.get('band')
 panels=[(p['label'],p['state'],p.get('mean'),[(m['label'][-1],m.get('average'),m.get('spread'),len(m.get('tries',[]))) for m in p.get('models',[])]) for p in r.get('panels',[])]
 print('STATUS',st,'BAND',band)
 for pl in panels: print('  ',pl)
 if st in ('settled','done','stopped') or band:
     print('SETTLED')
     print('MISSEDLINES', json.dumps(r.get('missedLines')))
     print('FEEDBACK', json.dumps(r.get('feedback')))
 else: print('NOTDONE')
except Exception as e: print('ERR',str(e)[:80]); print('NOTDONE')
")
  echo \"iter$i\"; echo \"$DONE\"
  echo \"$DONE\" | grep -q SETTLED && break
  echo \"$DONE\" | grep -q NOTDONE && sleep 90
done
echo ORCH_DONE
