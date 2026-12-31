# rc.sh LINE OUTDIR W H FPS
IFS='|' read a f <<<"$1"; set -- $a -- "$2" $3 $4 $5; n=$1; d=$2; shift 2; args=(); while [ "$1" != -- ]; do args+=("$1"); shift; done; shift; O=$1; cd ~/ps; mkfifo $O/$n.raw 2>/dev/null
ffmpeg -v error -y -f rawvideo -pix_fmt rgb0 -s ${2}x$3 -r $4 -i $O/$n.raw -vf scale=${OW:-1920}:${OH:-1080}:flags=lanczos -c:v libx264 -preset veryfast -crf 13 -pix_fmt yuv444p $O/$n.mp4 & 
[ -n "$f" ] && export FILM="$f"; PW=$2 PH=$3 PFPS=$4 FRESH=1 build/hostp promo "${args[@]}" $d $O/$n.raw >/dev/null 2>$O/$n.err; wait; rm $O/$n.raw
