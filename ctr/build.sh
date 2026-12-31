# runs inside the devkitpro/devkitarm image with the project at /g and FFmpeg at /ff
set -e; export DEVKITPRO=/opt/devkitpro PATH=$PATH:/opt/devkitpro/devkitARM/bin:/opt/devkitpro/tools/bin; cd /g; O=build/c$X; mkdir -p $O
picasso -o $O/v.shbin ctr/v.v.pica; (cd $O; bin2s -H v_shbin.h v.shbin > v.s; arm-none-eabi-as -march=armv6k -mfloat-abi=hard v.s -o v.o)
D="-DHAVE_MEDIA"; for f in $(cat have); do D="$D -DHAVE_$f"; done
F="-march=armv6k -mtune=mpcore -mfloat-abi=hard -mtp=soft -O2 -ffast-math -fsingle-precision-constant -mword-relocations -ffunction-sections -D__3DS__ $D $EX -I$O -I/ff/include -I$DEVKITPRO/libctru/include -Wall -Wno-misleading-indentation -Wno-unused-value -Wno-unused-variable -Wno-unused-function -Wno-stringop-overflow -Wno-format-truncation"
S="$(ls src/*.c ctr/*.c)"; P=""; for f in $S; do arm-none-eabi-gcc $F -c $f -o $O/$(basename $f .c).o & P="$P $!"; done; for p in $P; do wait $p; done
arm-none-eabi-gcc -specs=3dsx.specs -march=armv6k -mtune=mpcore -mfloat-abi=hard -mtp=soft -Wl,--gc-sections $(for f in $S; do echo $O/$(basename $f .c).o; done) $O/v.o -L/ff/lib -lavformat -lavcodec -lavutil -L$DEVKITPRO/libctru/lib -lcitro3d -lctru -lm -o build/PALSports$X.elf
smdhtool --create "PAL Sports" "Six sports and a club house" "MulletModder" cia/icon48.png build/PALSports$X.smdh
3dsxtool build/PALSports$X.elf build/PALSports$X.3dsx --smdh=build/PALSports$X.smdh --romfs=romfs; arm-none-eabi-strip -o build/cia$X.elf build/PALSports$X.elf; ls -la build/PALSports$X.*
