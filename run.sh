#!/bin/bash
# run.sh APP ROUND: starts the app as a person would, and answers its prompts.
log="/tmp/$1-$2.log"
touch "$log"
begin=$(date '+%Y-%m-%d %H:%M:%S')
open -n "dist/$1.app" --args "$log"
for i in $(seq 1 40); do
  sleep 3
  if [ "$i" -le 3 ]; then
    screencapture -x "shots/$1-$2-$i.png" || true
    python windows.py
  fi
  answer=$(perl -e 'alarm 15; exec @ARGV' osascript click.applescript 2>&1 | grep .) && echo "PROMPT answer $i: $answer"
  grep -qE 'done|gave up|Traceback' "$log" && break
done
echo "=== $1, round $2"
sed 's/^/OUT /' "$log"
log show --start "$begin" --style compact --predicate 'subsystem == "com.apple.TCC"' | grep -E 'AUTHREQ_(PROMPTING|RESULT)|Refusing|preflight=no' | grep -oE 'AUTHREQ_[A-Z]+|service=[A-Za-z]+|authValue=[0-9]+|authReason=[0-9]+|preflight=[a-z]+|Refusing.*|Sub:\{[^}]*\}' | paste -sd' ' - | sed 's/AUTHREQ/\nOUT TCC AUTHREQ/g' | grep -E 'example|preflight=no|RESULT' | sort | uniq -c | sort -rn | head -14 | sed 's/^/OUT /'
