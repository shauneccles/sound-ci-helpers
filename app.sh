#!/bin/bash
# app.sh ROUND CHECKS: opens the real LedFx as a person would, plays a tone, asks LedFx what it hears, and quits it.
echo "=== LedFx, $1"
dir="$PWD/config-$1"; mkdir -p "$dir"
open -n "$APP" --args -c "$dir" -p 8899 --offline -vv
python check.py 8899 1 & first=$!
sleep 6
for i in 1 2 3; do afplay tone.wav; done & player=$!
wait $first
python check.py 8899 "$2"
screencapture -x "shots/$1.png" || true
kill $player; killall afplay
pid=$(pgrep -f 'Contents/MacOS/LedFx' | head -1)
begin=$(date +%s)
osascript -e 'with timeout of 5 seconds' -e 'quit app id "com.ledfx.ledfx"' -e 'end timeout' 2>&1 | sed 's/^/OUT quit: /'
for i in $(seq 1 10); do kill -0 "$pid" 2>/dev/null || break; sleep 1; done
if kill -0 "$pid" 2>/dev/null; then echo "OUT quit did not end it, now SIGTERM"; kill -TERM "$pid"; for i in $(seq 1 60); do kill -0 "$pid" 2>/dev/null || break; sleep 1; done; fi
kill -0 "$pid" 2>/dev/null && { echo "OUT STILL RUNNING"; kill -9 "$pid"; } || echo "OUT ended after $(( $(date +%s) - begin )) s"
find "$dir" "$HOME/.ledfx" -name '*.log' 2>/dev/null | head -1 | xargs grep -iE 'loopback|audio|sounddevice|portaudio|error|warn|shutdown|stopp' | cut -c1-230 | tail -30 | sed 's/^/OUT log: /'
