#!/usr/bin/env bash
# Run the Desk's live "written in your own words" check on a text WITHOUT Check everything.
# Same call the Instruction tab makes (host.writingCheck). Saves nothing on the Desk.
# Usage: builder/writing_check.sh <itemId> <prompt|reference|aiUse> <file>
# state "clear" = green (your own words); "flagged" = amber "reads as AI-written"; handIn "goesOn" = not blocking.
set -e
IT=$1; SEC=$2; F=$3
export PATH=/home/desktopuser/.local/node/bin:$PATH NODE_PATH=/home/desktopuser/Work/cipher-kit/browser/node_modules CIPHER_KIT=/home/desktopuser/Work/sheet
cd /home/desktopuser/Work/sheet; python3 fetch_job.py >/dev/null 2>&1 || true
B=$(mktemp); python3 -c "import json,sys;print(json.dumps({'0':{'json':{'taskId':sys.argv[1],'section':sys.argv[2],'text':open(sys.argv[3]).read()}}}))" "$IT" "$SEC" "$F" > $B
node /home/desktopuser/Work/cipher-kit/browser/cipher_api.js POST "studio-trpc/dataStudio.sheet-happens.host.writingCheck?batch=1" @$B | python3 -c "
import json,sys;d=json.load(sys.stdin)['data'][0]['result']['data']['json'];s=d['state']
print({'clear':'GREEN  written in your own words','flagged':'AMBER  reads as AI-written'}.get(s,s.upper()),'| section',d['section'],'| hand-in',d['handIn'])"
rm -f $B
