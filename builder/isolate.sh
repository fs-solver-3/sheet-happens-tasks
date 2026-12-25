#!/bin/bash
# isolate.sh <try_dir> <command...>: run one mirror-check try in its own private folder (user rule 2026-12-02).
# The try sees an empty /tmp and an empty home, plus its own app folder at /tmp/app. It cannot see the project,
# other sessions, other tries, old transcripts, Claude memory or edit history. It refuses to run if unisolated.
set -u
D=$(realpath "$1"); shift
H=/home/desktopuser
command -v bwrap >/dev/null || { echo "REFUSED: bwrap missing; tries must run in a private folder" >&2; exit 3; }
mkdir -p "$D/app" "$D/transcript"
# Private .claude.json without the list of other projects; removed when the try ends.
CJ=$(mktemp "${XDG_RUNTIME_DIR:-/dev/shm}/isolate.XXXXXX.json"); chmod 600 "$CJ"; trap 'rm -f "$CJ"' EXIT
python3 -I - "$H/.claude.json" "$CJ" <<'P' || exit 3
import json,sys
j=json.load(open(sys.argv[1])); j.pop("projects",None); j.pop("githubRepoPaths",None)
json.dump(j,open(sys.argv[2],"w"))
P
ARGS=(--ro-bind / / --dev /dev --proc /proc --unshare-pid --unshare-ipc --die-with-parent
 --tmpfs /tmp --tmpfs /var/tmp --tmpfs /home --dir "$H")
[ -d /run/user ] && ARGS+=(--tmpfs /run/user)
for p in .local/bin .local/lib .local/share/claude .bashrc .profile; do
  [ -e "$H/$p" ] && ARGS+=(--ro-bind "$H/$p" "$H/$p"); done
# .claude itself stays the real folder so a login refresh is saved; every folder in it is emptied.
ARGS+=(--bind "$H/.claude" "$H/.claude")
for p in "$H"/.claude/*/ "$H"/.claude/.[!.]*/; do [ -d "$p" ] || continue
  case "$(basename "$p")" in plugins|skills) ARGS+=(--ro-bind "${p%/}" "${p%/}");; *) ARGS+=(--tmpfs "${p%/}");; esac; done
for p in "$H/.claude/history.jsonl" "$H/.claude/CLAUDE.md"; do [ -f "$p" ] && ARGS+=(--ro-bind /dev/null "$p"); done
ARGS+=(--bind "$D/transcript" "$H/.claude/projects" --bind "$CJ" "$H/.claude.json" --bind "$D/app" /tmp/app --chdir /tmp/app)
for v in CLAUDE_CODE_MESSAGING_SOCKET CLAUDE_CODE_MESSAGING_TOKEN CLAUDE_CODE_CHILD_NOTES_DIR CLAUDE_CODE_SESSION_ID \
 CLAUDE_CODE_CHILD_SESSION CLAUDE_PID OLDPWD; do ARGS+=(--unsetenv "$v"); done
bwrap "${ARGS[@]}" "$@"
