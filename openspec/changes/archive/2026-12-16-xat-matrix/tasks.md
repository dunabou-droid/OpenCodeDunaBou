## 1. Compose

- [x] 1.1 Crear `docker-compose.yml` amb la xarxa `colla` (172.30.0.0/24), sense `name:` ni volums amb nom
- [x] 1.2 Afegir els serveis `xat`, `element` i `terminal` amb la imatge, la IP i el port de la taula
- [x] 1.3 Crear `.env` amb el secret de registre

## 2. Synapse

- [x] 2.1 `serveis/xat/homeserver.yaml`: `server_name` colla.lab, SQLite a `/data`, port 8008, registre tancat
- [x] 2.2 `serveis/xat/log.yaml` amb nivell WARNING
- [x] 2.3 `serveis/xat/entrypoint.sh`: secret, clau de signatura i arrencada
- [x] 2.4 `healthcheck` del servei `xat`

## 3. Clients

- [x] 3.1 `serveis/element/config.json` amb `colla.lab` i `http://localhost:8008`
- [x] 3.2 `serveis/terminal/entrypoint.sh` que esperi el servidor

## 4. Verificació

- [x] 4.1 `docker compose down -v && docker compose up -d` i `docker compose ps`
- [x] 4.2 Provar tots els escenaris de `specs/missatgeria/spec.md`
