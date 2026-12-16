#!/bin/sh
# Converteix el material original (material/) als fitxers que publica el web
# (serveis/web/public/fitxers/) i torna a generar els canals RSS.
# Fa servir la imatge de ffmpeg de la plataforma: només cal Docker.
# Ús: sh eines/converteix.sh
set -e
cd "$(dirname "$0")/.."
SORTIDA=serveis/web/public/fitxers
mkdir -p "$SORTIDA"

ffmpeg() {
  docker run --rm -v "$PWD/material:/entrada:ro" -v "$PWD/$SORTIDA:/sortida" \
    linuxserver/ffmpeg:9.0.2 -hide_banner -loglevel error -y "$@"
}

for n in 1 2; do
  echo "episodi-$n.wav -> episodi-$n.mp3"
  ffmpeg -i /entrada/episodi-$n.wav -vn -c:a libmp3lame -b:a 96k -ar 44100 -ac 1 \
         /sortida/episodi-$n.mp3
done

echo "video-original.mov -> video.mp4"
ffmpeg -i /entrada/video-original.mov \
       -vf scale=1280:720 -c:v libx264 -profile:v high -preset slow -crf 21 -pix_fmt yuv420p \
       -c:a aac -b:a 128k -ar 44100 \
       -movflags +faststart /sortida/video.mp4

python3 eines/genera-rss.py
ls -l "$SORTIDA"
