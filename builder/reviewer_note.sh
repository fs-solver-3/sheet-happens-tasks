#!/usr/bin/env bash
# Save a "Add a note for the reviewer" note on a Checks-tab card WITHOUT clicking through the page,
# or list every card's note state. Same call the card's "Keep the note" button makes
# (host.checkOverride {taskId, check, reason}). Starts no check.
# POSTING: user 2026-12-07 wants notes added by page clicks, not this script — use "list" only.
# warn_workbook_verify is server-Refused: skip it (user 2026-12-07: ignore that rejection).
# NEVER run while Check everything / workbook verify / a model check is running.
# Usage:
#   builder/reviewer_note.sh <itemId> list
#   builder/reviewer_note.sh <itemId> <check> <file>     e.g. check = warn_rubric_set (no "advisory:" prefix)
# list states: waived = note saved ("Acknowledged for this version"); warn = no note held.
# The expert Checks tab never shows saved notes (the button stays); the reviewer sees them.
set -e
IT=$1; CK=$2; F=$3
export PATH=/home/desktopuser/.local/node/bin:$PATH NODE_PATH=/home/desktopuser/Work/cipher-kit/browser/node_modules CIPHER_KIT=/home/desktopuser/Work/sheet
cd /home/desktopuser/Work/sheet; python3 fetch_job.py >/dev/null 2>&1 || true
API=/home/desktopuser/Work/cipher-kit/browser/cipher_api.js
list() {
  node $API GET "projects/sheet-happens/presubmit-checks?taskId=$IT" | python3 -c "
import json,sys;d=json.load(sys.stdin)['data']
st=(d.get('run') or {}).get('state');print('Check everything run:',st)
for c in d['report']['requirements']:
  if c['state']!='pass': print(f\"{c['state']:8} {c['key'].split(':')[-1]:38} {c['label'][:60]}\")"
}
if [ "$CK" = list ]; then list; exit 0; fi
[ -f "$F" ] || { echo "note file missing: $F"; exit 1; }
B=$(mktemp); python3 -c "import json,sys;print(json.dumps({'0':{'json':{'taskId':sys.argv[1],'check':sys.argv[2],'reason':open(sys.argv[3]).read().strip()}}}))" "$IT" "$CK" "$F" > $B
node $API POST "studio-trpc/dataStudio.sheet-happens.host.checkOverride?batch=1" @$B | python3 -c "
import json,sys;r=json.load(sys.stdin);print('saved' if r.get('ok') and r.get('status')==200 else 'FAILED', json.dumps(r.get('data'))[:300])"
rm -f $B
list
