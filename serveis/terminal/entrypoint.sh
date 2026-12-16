#!/bin/sh
# Servei terminal: client de text matrix-commander.
# Espera que el servidor respongui i es queda en marxa per fer-lo servir amb docker compose exec.
until python3 -c "import urllib.request,sys; urllib.request.urlopen(sys.argv[1] + '/health', timeout=3)" "$HOMESERVER" 2>/dev/null
do
  echo "terminal: el servidor $HOMESERVER encara no respon"
  sleep 3
done
echo "terminal: servidor a punt"
exec sleep infinity
