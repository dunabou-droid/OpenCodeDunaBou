#!/bin/sh
# Crea els comptes de la colla i després les sales (sales.py).
# Es pot executar moltes vegades: si un compte ja existeix, no passa res.
URL=http://localhost:8008

until curl -fsS "$URL/health" >/dev/null 2>&1; do sleep 2; done
echo "poblar: servidor a punt"

compte() {
  # $1 usuari, $2 contrasenya, $3 --admin o --no-admin
  if register_new_matrix_user --exists-ok -u "$1" -p "$2" "$3" \
       -k "$REGISTRATION_SHARED_SECRET" "$URL" >/dev/null; then
    echo "poblar: compte @$1:colla.lab a punt"
  else
    echo "poblar: ERROR amb el compte $1"
  fi
}

compte marta "$MARTA_PASSWORD" --admin
compte joan  "$JOAN_PASSWORD"  --no-admin
compte laia  "$LAIA_PASSWORD"  --no-admin
compte conserge "$CONSERGE_PASSWORD" --no-admin

python /config/sales.py
