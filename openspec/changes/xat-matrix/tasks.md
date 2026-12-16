## 1. Compose

- [ ] 1.1 Crear `docker-compose.yml` amb la xarxa `colla` (172.30.0.0/24), sense `name:` ni volums amb nom
- [ ] 1.2 Afegir els serveis `xat`, `element` i `terminal` amb la imatge, la IP i el port de la taula
- [ ] 1.3 Crear `.env` amb el secret de registre

## 2. Synapse

- [ ] 2.1 `serveis/xat/homeserver.yaml`: `server_name` colla.lab, SQLite a `/data`, port 8008, registre tancat
- [ ] 2.2 `serveis/xat/log.yaml` amb nivell WARNING
- [ ] 2.3 `serveis/xat/entrypoint.sh`: secret, clau de signatura i arrencada
- [ ] 2.4 `healthcheck` del servei `xat`

## 3. Clients

- [ ] 3.1 `serveis/element/config.json` amb `colla.lab` i `http://localhost:8008`
- [ ] 3.2 `serveis/terminal/entrypoint.sh` que esperi el servidor

## 4. Verificació

- [ ] 4.1 `docker compose down -v && docker compose up -d` i `docker compose ps`
- [ ] 4.2 Provar tots els escenaris de `specs/missatgeria/spec.md`
