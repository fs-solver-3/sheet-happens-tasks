#!/bin/bash
export PATH="/home/desktopuser/.local/node/bin:$PATH"
export NODE_PATH="/home/desktopuser/Work/cipher-kit/browser/node_modules"
export CIPHER_KIT=/home/desktopuser/Work/sheet
cd /home/desktopuser/Work/sheet
ITEM="$1"; LABEL="$2"
IN=$(python3 -c "import urllib.parse,json;print(urllib.parse.quote(json.dumps({'0':{'json':{'taskId':'$ITEM'}}})))")
# wait for canStart
for i in $(seq 1 80); do
  python3 fetch_job.py >/dev/null 2>&1
  CS=$(timeout 90 node /home/desktopuser/Work/cipher-kit/browser/cipher_api.js GET "studio-trpc/dataStudio.sheet-happens.host.evalStatus?batch=1&input=$IN" 2>&1 | python3 -c "import sys,json
try:
 d=json.load(sys.stdin)['data'][0]['result']['data']['json']; print(d['expert']['canStart'])
except: print('err')")
  echo "[$LABEL] wait$i canStart=$CS"
  [ "$CS" = "True" ] && break
  sleep 60
done
# start the model check
DESK_ITEM="$ITEM" node /home/desktopuser/Work/sheet/desk_build.js modelcheck 2>&1 | python3 -c "import sys,json;d=json.load(sys.stdin);print('[$LABEL] start click',d.get('click') is not None)"
sleep 5
# monitor to settle
bash /home/desktopuser/Work/sheet/mc_mon_generic.sh "$ITEM" "$LABEL"
