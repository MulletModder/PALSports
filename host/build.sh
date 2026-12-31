#!/bin/sh
# PC test build
cd "$(dirname "$0")/.."; gcc -O2 -g -Wall -Wno-misleading-indentation -Wno-unused-result -Wno-format-truncation -Wno-parentheses -Wno-stringop-truncation ${SAN:+-fsanitize=$SAN} $H host/host.c src/*.c $L -lm -lpthread -o build/host${OUT}
