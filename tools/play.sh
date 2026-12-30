#!/bin/bash
# start a headless session in the background: tools/play.sh <name> <rom> [--seed file]
D="${KERO_RUNS:-$(pwd -W)/work/emulator/runs}"; mkdir -p "$D"; S="$D/$1"; R="$2"; shift 2
K="$HOME/.claude/skills/melonds-ai/scripts"
exec py -3.11 -B -u "$K/claude_session.py" start "$S" "$K/play.py" "$R" "$@"
