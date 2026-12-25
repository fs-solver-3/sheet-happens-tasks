#!/bin/bash
# upload_all.sh <task-dir> <title> <subject>  -> creates a fresh Desk task and uploads every part.
# Prints NEW_ITEM=<id>. Idempotent-ish: retries flaky opens; verifies card.json; fixes last steps row.
export PATH="/home/desktopuser/.local/node/bin:$PATH"
export NODE_PATH="/home/desktopuser/Work/cipher-kit/browser/node_modules"
export CIPHER_KIT=/home/desktopuser/Work/sheet
cd /home/desktopuser/Work/sheet
DIR="$1"; TITLE="$2"; SUBJ="$3"; DB=desk_build.js
P(){ python3 -c "import sys,json;d=json.load(sys.stdin);print(d.get('$1'))" 2>/dev/null; }

IT=$(BLANK=1 NEW_TITLE="$TITLE" SUBJECT="$SUBJ" node $DB newtask 2>&1 | P newItem)
echo "NEW_ITEM=$IT"
[ -z "$IT" -o "$IT" = "None" ] && { echo "CREATE FAILED"; exit 1; }

DESK_ITEM=$IT WB_PATH="$PWD/$DIR/workbook.xlsx" node $DB workbook >/dev/null 2>&1
# labels (twice to commit), verify card
for i in 1 2; do DESK_ITEM=$IT OPENKW=labels SPEC="$PWD/$DIR/labels_spec.json" node $DB labelsall >/dev/null 2>&1; done

doc(){ for t in 1 2 3 4; do L=$(DESK_ITEM=$IT PART="$1" OPENKW="$2" DOC_FILE="$PWD/$DIR/$3" node $DB doc 2>&1 | P afterLen); [ -n "$L" -a "$L" != "None" ] && { echo "  doc $3 len=$L"; return; }; done; echo "  doc $3 FAILED"; }
grid(){ for t in 1 2 3 4; do O=$(DESK_ITEM=$IT PART="$1" OPENKW="$2" SPEC="$PWD/$DIR/$3" node $DB gridfill 2>&1 | P open); [ "$O" != "None" ] && { echo "  grid $3 open"; return; }; done; echo "  grid $3 FAILED"; }
rubric(){ N="$1"; for t in 1 2 3 4; do C=$(DESK_ITEM=$IT OPENKW=rubric SPEC="$PWD/$DIR/rubric_spec.json" node $DB rubric 2>&1 | P critAfter); [ "$C" = "$N" ] && { echo "  rubric critAfter=$C"; return; }; done; echo "  rubric FAILED (got $C want $N)"; }

doc '3\.\s*Instruction' instruction prompt.md
doc '4\.\s*Golden' golden reference.md
grid '5\.\s*Traps' traps traps_spec.json
grid '6\.\s*Your steps' steps annotation_spec.json
# fix last steps row (last row detail often doesn't commit)
NS=$(python3 -c "import csv;print(len(list(csv.DictReader(open('$DIR/annotation.csv')))))")
LD=$(python3 -c "import csv;print(list(csv.DictReader(open('$DIR/annotation.csv')))[-1]['detail'])")
DESK_ITEM=$IT PART='6\.\s*Your steps' OPENKW=steps CELL="$NS,4" CTXT="$LD" node $DB celltest >/dev/null 2>&1
NC=$(python3 -c "import json;print(len(json.load(open('$DIR/rubric_spec.json'))))")
rubric "$NC"
doc '8\.\s*Trap test' 'trap test' trap_answer.md
echo "UPLOAD_DONE item=$IT"
