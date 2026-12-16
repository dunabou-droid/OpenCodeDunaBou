#!/bin/sh
# Servei terminal: client de text matrix-commander.
# Inicia sessió com a joan, envia el missatge a #general una sola vegada
# i es queda en marxa per poder fer-lo servir amb "docker compose exec".
SALA="#general:colla.lab"
MC="python3 /app/matrix_commander/matrix-commander --store /data/store --credentials /data/credentials.json"

# Esperem que el servei xat hagi creat #general
until python3 - "$HOMESERVER" "$SALA" <<'PY'
import sys, urllib.parse, urllib.request
urllib.request.urlopen(sys.argv[1] + "/_matrix/client/v3/directory/room/"
                       + urllib.parse.quote(sys.argv[2]), timeout=3)
PY
do
  echo "terminal: encara no existeix $SALA"
  sleep 3
done

if [ ! -f /data/credentials.json ]; then
  rm -rf /data/store
  $MC --login password --homeserver "$HOMESERVER" --user-login "@joan:colla.lab" \
      --password "$JOAN_PASSWORD" --device terminal --room-default "$SALA" || exit 1
fi

if [ ! -f /data/missatge-enviat ]; then
  $MC --room "$SALA" --message "$MISSATGE" && touch /data/missatge-enviat
  echo "terminal: missatge enviat a $SALA"
fi

exec sleep infinity
