#!/bin/sh
# needs makerom and bannertool: M=... B=...
set -e; cd "$(dirname "$0")/.."; N="PAL Sports"; O=build/PALSports$X.cia
$B makebanner -ci cia/banner.cgfx -a cia/banner.wav -o build/banner.bnr >/dev/null; $B makesmdh -s "$N" -l "$N" -p "MulletModder" -i cia/icon48.png -o build/icon.icn >/dev/null
$M -f cia -target t -exefslogo -rsf cia/app.rsf -elf build/cia$X.elf -icon build/icon.icn -banner build/banner.bnr -ver ${VER:-16} -o $O; ls -la $O
