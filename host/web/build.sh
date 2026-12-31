# makes build/pal-maker.html : docker (emscripten) for the PAL code, Python for the page
set -e; cd "$(dirname "$0")/../.."
docker run --rm -v "$PWD":/src -w /src -u $(id -u) -e EM_CACHE=/tmp/em emscripten/emsdk emcc -O2 -w host/web/web.c src/core.c src/pal.c src/cast.c -lm -sINITIAL_MEMORY=67108864 -sSINGLE_FILE -sENVIRONMENT=web -sMODULARIZE -sEXPORT_NAME=PalCore -sEXPORTED_RUNTIME_METHODS=HEAPU8,HEAP8,UTF8ToString,stringToUTF8 -sGL_ENABLE_GET_PROC_ADDRESS=0 -o build/palcore.js
python3 host/web/pack.py
