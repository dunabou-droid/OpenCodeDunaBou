#!/bin/sh
# Arrencada del servei xat (Synapse de colla.lab)
set -e
mkdir -p /data/media

# El secret de registre arriba de .env; Synapse el llegeix d'un fitxer
printf '%s' "$REGISTRATION_SHARED_SECRET" > /data/registre.secret

# Primera arrencada: cal la clau de signatura del servidor
[ -f /data/colla.lab.signing.key ] || \
  python -m synapse.app.homeserver --config-path /config/homeserver.yaml --generate-keys

exec python -m synapse.app.homeserver --config-path /config/homeserver.yaml
