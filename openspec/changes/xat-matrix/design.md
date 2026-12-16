## Context

Primer bloc. Condicions de la pràctica: imatges públiques amb la versió fixada, sense `docker build`, sense `name:` al compose i sense volums amb nom. Dockrates engega el compose des de zero amb només el ZIP.

## Goals / Non-Goals

**Goals:** Synapse funcionant per a `colla.lab`, Element connectat i el client de text a punt.

**Non-Goals:** comptes i sales, federació, certificats.

## Decisions

1. **Configuració a `serveis/xat/`, muntada només lectura a `/config`.** Les dades (base de dades i clau de signatura) van a `/data`, dins del contenidor. No faig servir el mode `generate` de la imatge perquè demana una ordre a mà.
2. **Entrypoint propi (`serveis/xat/entrypoint.sh`).** Escriu el secret de registre, genera la clau si no hi és i arrenca Synapse. Així el contenidor es pot crear des de zero sempre igual.
3. **SQLite.** Per a una colla n'hi ha prou i no cal un servei de PostgreSQL que no surt a la taula.
4. **Registre tancat.** `enable_registration: false`. Els comptes es crearan amb el secret compartit (`registration_shared_secret_path`), que ve de `.env`.
5. **Element.** `serveis/element/config.json` muntat a `/app/config.json`. La `base_url` és `http://localhost:8008` perquè és el navegador de l'ordinador qui hi parla, no un contenidor.
6. **Terminal.** L'entrypoint de matrix-commander es canvia per un script que espera el servidor i deixa el contenidor engegat.

## Risks / Trade-offs

- Synapse triga uns segons a arrencar → `healthcheck` a `/health` i `depends_on` amb `service_healthy`.
- En recrear el contenidor es perden les dades → acceptat; el bloc 2 tornarà a crear comptes i sales en arrencar.
