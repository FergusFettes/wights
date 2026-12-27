#!/usr/bin/env bash
# Waits for the box's Arran runs (161), copies them to out/arran-wolves and tells them: out/arran-wolves/table.md, maps.png, fetch.log
cd "$(dirname "$0")/.." || exit 1
st=${BOX_LOGIN:?a folder with the files host, port and known_hosts of the rented machine}
box() { ssh -p "$(cat "$st/port")" -o BatchMode=yes -o LogLevel=ERROR -o ConnectTimeout=20 -o ServerAliveInterval=30 -o UserKnownHostsFile="$st/known_hosts" "root@$(cat "$st/host")" "$@"; }
mkdir -p out/arran-wolves
for _ in $(seq 400); do
  if box 'cd /work/wights-arran && tar -cz out/arran-wolves logs' > out/arran-wolves/.part.tgz 2>/dev/null && tar -xzf out/arran-wolves/.part.tgz -C out/arran-wolves --strip-components=2 out/arran-wolves; then
    tar -xzf out/arran-wolves/.part.tgz -C out/arran-wolves logs
    uv run --with matplotlib python scripts/arran_wolves.py tell > out/arran-wolves/table.md 2> out/arran-wolves/tell.err
    echo "$(date '+%F %T') $(cat out/arran-wolves/logs/*-*-*.log | grep -c 'EXIT 0') of 18 done"
    if [ -e out/arran-wolves/logs/all-done ]; then
      echo "all done; not clean: $(grep -L 'EXIT 0' out/arran-wolves/logs/*-*-*.log | tr '\n' ' ')"
      open -g "hammerspoon://notify?title=Arran%20with%20wolves&message=all%20runs%20done%20and%20copied&sticky=true"
      exit 0
    fi
  else echo "$(date '+%F %T') box not reached"; fi
  sleep 300
done
