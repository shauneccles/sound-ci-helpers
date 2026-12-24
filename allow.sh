#!/bin/bash
# allow.sh SERVICE VALUE: what a click would store for both apps: 2 for Allow, 0 for Don't Allow.
# Root only restarts the sound service here, which may still wait for an unanswered prompt.
db="$HOME/Library/Application Support/com.apple.TCC/TCC.db"
for client in com.example.withtext com.example.direct; do
  sqlite3 "$db" "insert or replace into access (service, client, client_type, auth_value, auth_reason, auth_version, indirect_object_identifier, flags) values ('$1', '$client', 0, $2, 2, 1, 'UNUSED', 0)" && echo "OUT stored $1 = $2 for $client"
done
killall tccd
sudo killall coreaudiod
sleep 5
