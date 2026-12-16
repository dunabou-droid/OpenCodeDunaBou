## Why

Ara mateix la colla es parla per aplicacions d'altres empreses i no té cap control sobre els comptes ni sobre els missatges. Volem un servidor de missatgeria propi, amb el domini `colla.lab`, i que sigui la base dels blocs següents (comptes i sales, conserge d'IA).

## What Changes

- Servei `xat`: servidor Matrix Synapse per a `colla.lab` (172.30.0.10, port 8008:8008).
- Servei `element`: client web Element (172.30.0.11, port 8080:80) que ja porta configurat el servidor `colla.lab`.
- Servei `terminal`: client de text matrix-commander (172.30.0.12, sense ports).
- Ningú no es pot registrar sol: el registre obert queda tancat.
- `docker-compose.yml` amb la xarxa `colla` (172.30.0.0/24), sense línia `name:` i sense volums amb nom.

Queda fora d'aquest change: crear comptes i sales (`comptes-i-sales`), la federació amb altres servidors i el TLS.

## Capabilities

### New Capabilities
- `missatgeria`: servidor Matrix de `colla.lab` amb el client web, el client de text i el registre tancat.

### Modified Capabilities
_Cap._

## Impact

- Fitxers nous: `docker-compose.yml`, `.env`, `serveis/xat/`, `serveis/element/`, `serveis/terminal/`.
- Ports ocupats a l'ordinador: 8008 i 8080.
