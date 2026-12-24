#!/bin/bash
# run.sh APP ROUND: starts the app as a person would, and answers its prompts.
log="/tmp/$1-$2.log"
touch "$log"
begin=$(date '+%Y-%m-%d %H:%M:%S')
open -n "dist/$1.app" --args "$log"
for i in $(seq 1 60); do
  sleep 3
  if [ "$i" -le 3 ]; then
    screencapture -x "shots/$1-$2-$i.png" || true
    python windows.py
  fi
  answer=$(perl -e 'alarm 15; exec @ARGV' osascript click.applescript 2>&1; echo "exit $?")
  { [ "$i" -le 3 ] || [ "$answer" != "exit 0" ]; } && echo "PROMPT answer $i: $answer"
  grep -qE 'done|gave up|Traceback' "$log" && break
done
echo "=== $1, round $2"
sed 's/^/OUT /' "$log"
log show --start "$begin" --style compact --predicate 'subsystem == "com.apple.TCC" AND (eventMessage CONTAINS "AUTHREQ" OR eventMessage CONTAINS "Refusing" OR eventMessage CONTAINS "Prompt" OR eventMessage CONTAINS "purpose")' \
  | grep -iE 'audiocapture|microphone|example|prompt|refus' | cut -c1-420 | sed 's/^/OUT TCC /' | head -30
