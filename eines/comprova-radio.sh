#!/bin/sh
# Comprova els escenaris de la ràdio (RA7). Ús: sh eines/comprova-radio.sh
# Necessita curl i ffprobe a l'ordinador. La contrasenya d'administració es llegeix de .env i no es mostra.
cd "$(dirname "$0")/.."
RADIO=${RADIO_URL:-http://localhost:8000}
WEB=${WEB_URL:-http://localhost:8081}
ADMIN=$(grep '^ICECAST_ADMIN_PASSWORD=' .env | cut -d= -f2-)
TMP=$(mktemp -d)

pas() { printf '\n$ %s\n' "$1"; }

pas "docker compose ps radio emissora web"
docker compose ps radio emissora web --format 'table {{.Service}}\t{{.State}}\t{{.Ports}}'

pas "curl -s http://localhost:8000/status-json.xsl  (camps de la font)"
curl -s "$RADIO/status-json.xsl" | python3 -c '
import json, sys
font = json.load(sys.stdin)["icestats"]["source"]
font = font[0] if isinstance(font, list) else font
for camp in ("listenurl", "server_name", "server_type", "audio_info"):
    print(f"{camp}: {font.get(camp)}")'

pas "curl -s -m 3 -D - -o /dev/null http://localhost:8000/directe"
curl -s -m 3 -D - -o /dev/null "$RADIO/directe" | grep -iE '^HTTP|^content-type|^icy-name' | tr -d '\r'

pas "curl -s -o /dev/null -w '%{http_code}' -u admin:incorrecta http://localhost:8000/admin/stats"
curl -s -o /dev/null -w '%{http_code}\n' -u admin:incorrecta "$RADIO/admin/stats"

pas "curl -s -o /dev/null -w '%{http_code}' -u admin:<contrasenya de .env> http://localhost:8000/admin/stats"
curl -s -o /dev/null -w '%{http_code}\n' -u "admin:$ADMIN" "$RADIO/admin/stats"

pas "curl -s -m 4 http://localhost:8000/directe -o directe.mp3 && ffprobe ... directe.mp3"
curl -s -m 4 "$RADIO/directe" -o "$TMP/directe.mp3"
ffprobe -v error -show_entries stream=codec_name,sample_rate,bit_rate,channels -of compact "$TMP/directe.mp3"

pas "curl -s http://localhost:8081/ | grep '<audio'"
curl -s "$WEB/" | grep '<audio' | sed 's/^ *//'

pas "curl -s -m 3 -D - -o /dev/null http://localhost:8081/directe"
curl -s -m 3 -D - -o /dev/null "$WEB/directe" | grep -iE '^HTTP|^content-type' | tr -d '\r'

rm -rf "$TMP"
