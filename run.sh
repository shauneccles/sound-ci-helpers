#!/bin/bash
# run.sh APP ROUND: starts the app as a person would, and answers its prompts.
log="/tmp/$1-$2.log"
touch "$log"
open -n "dist/$1.app" --args "$log"
for i in $(seq 1 60); do
  sleep 3
  if [ "$i" -le 4 ]; then screencapture -x "shots/$1-$2-$i.png" || true; fi
  answer=$(perl -e 'alarm 15; exec @ARGV' osascript click.applescript 2>&1)
  [ -n "$answer" ] && echo "$answer"
  grep -qE 'done|gave up|Traceback' "$log" && break
done
echo "=== $1, round $2"
sed 's/^/OUT /' "$log"
