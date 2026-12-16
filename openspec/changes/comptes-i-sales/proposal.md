## Why

El servidor `colla.lab` ja funciona però no hi ha ningú: no hi ha comptes ni sales. La colla necessita tres persones amb compte i unes sales amb normes diferents: una per parlar tots, una d'avisos on només escriu l'administradora i una de privada per als delegats. A més, el client de text ha de servir per enviar missatges a la sala general.

## What Changes

- Comptes `marta` (administradora), `joan` i `laia`, creats sols quan arrenca el servei `xat`, amb les contrasenyes de `.env`.
- Sala `#general`: hi entra i hi escriu tothom.
- Sala `#avisos`: tothom la llegeix, però només hi pot escriure `marta`.
- Sala `#delegats`: privada, només s'hi entra amb invitació.
- El servei `terminal` inicia sessió i envia «Bon dia des del terminal» a `#general`.

Fora d'aquest change: el compte i la sala del conserge (`conserge-al-xat`).

## Capabilities

### New Capabilities
- `sales-i-permisos`: comptes de la colla, sales i qui pot fer què a cada sala, i el missatge que envia el terminal.

### Modified Capabilities
_Cap._

## Impact

- Fitxers nous: `serveis/xat/poblar.sh`, `serveis/xat/sales.py`, `serveis/terminal/` (script nou).
- Canvien: `serveis/xat/entrypoint.sh`, `serveis/xat/homeserver.yaml` (límits de peticions), `docker-compose.yml` i `.env` (contrasenyes).
