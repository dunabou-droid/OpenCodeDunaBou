#!/bin/sh
# Comprova els escenaris del podcast i del vídeo (RA7 i RA8). Ús: sh eines/comprova-podcast.sh
# Necessita curl, python3 i ffprobe a l'ordinador.
cd "$(dirname "$0")/.."
WEB=${WEB_URL:-http://localhost:8081}
F=serveis/web/public/fitxers

pas() { printf '\n$ %s\n' "$1"; }
capcaleres() { tr -d '\r' | grep -iE '^HTTP|^content-type|^content-length|^content-range|^accept-ranges'; }

pas "curl -sI http://localhost:8081/podcast.xml"
curl -sI "$WEB/podcast.xml" | capcaleres

pas "curl -s http://localhost:8081/podcast.xml | grep -E '<title>|<enclosure'"
curl -s "$WEB/podcast.xml" | grep -E '<title>|<enclosure' | sed 's/^ *//'

pas "curl -s http://localhost:8081/videos.xml | grep -E '<title>|<enclosure'"
curl -s "$WEB/videos.xml" | grep -E '<title>|<enclosure' | sed 's/^ *//'

for fitxer in episodi-1.mp3 episodi-2.mp3 video.mp4; do
  pas "curl -sI http://localhost:8081/fitxers/$fitxer"
  curl -sI "$WEB/fitxers/$fitxer" | capcaleres
done

pas "curl -s -D - -o /dev/null -H 'Range: bytes=0-1023' http://localhost:8081/fitxers/video.mp4"
curl -s -D - -o /dev/null -H 'Range: bytes=0-1023' "$WEB/fitxers/video.mp4" | capcaleres

pas "ffprobe -v error -show_entries stream=codec_name,sample_rate,channels,bit_rate -of compact $F/episodi-1.mp3 $F/episodi-2.mp3"
for e in 1 2; do
  ffprobe -v error -show_entries stream=codec_name,sample_rate,channels,bit_rate -of compact "$F/episodi-$e.mp3"
done

pas "ffprobe -v error -show_entries stream=codec_name,width,height,sample_rate -of compact $F/video.mp4"
ffprobe -v error -show_entries stream=codec_name,width,height,sample_rate -of compact "$F/video.mp4"

pas "ordre dels blocs de video.mp4 (faststart: moov abans de mdat)"
python3 - "$F/video.mp4" <<'PY'
import struct, sys
blocs = []
with open(sys.argv[1], "rb") as f:
    while (capcalera := f.read(8)) and len(capcalera) == 8:
        mida, tipus = struct.unpack(">I4s", capcalera)
        blocs.append(tipus.decode())
        if mida == 1:
            mida = struct.unpack(">Q", f.read(8))[0] - 8
        f.seek(mida - 8, 1)
print(" -> ".join(blocs))
PY
