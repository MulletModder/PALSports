#!/bin/sh
# local.sh SPORT LEN SECONDS [shots]: two copies on this PC play each other. FAST, NET_DELAY (ms), NET_LOSS (%), NET_NOLAN, HD/GD (what to play first), as in host.c. Needs meet.py on port 11883 for NET_NOLAN
cd "$(dirname "$0")/../.."; T=$(mktemp -d); printf 'broker 127.0.0.1 11883\n' > $T/net.txt; export NET_FILE=$T/net.txt FRESH=1
DIRTY=$HD timeout 170 build/host net host $1 $2 $3 $4 > $T/h 2>&1 & 
C=; for i in $(seq 100); do C=$(sed -n 's/^CODE //p' $T/h); [ -n "$C" ] && break; sleep .1; done
DIRTY=$GD timeout 170 build/host net join $C $3 $4 > $T/g 2>&1; wait
echo "== $1: $(grep -hE '^(END|MSG|TIME|START|.*rror)' $T/h | tr '\n' ' ') // $(grep -hE '^(END|MSG|TIME|.*rror)' $T/g | tr '\n' ' ')"
