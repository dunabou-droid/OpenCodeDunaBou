## Context

Continua `xat-matrix`. Les dades de Synapse són dins del contenidor, així que cada vegada que Dockrates (o nosaltres) el crea de zero, els comptes i les sales s'han de tornar a crear sols.

## Goals / Non-Goals

**Goals:** comptes, sales amb permisos i missatge del terminal, tot automàtic i repetible.

**Non-Goals:** el conserge (bloc 5), xifratge de les sales, federació.

## Decisions

1. **`poblar.sh` en segon pla des de l'entrypoint.** Espera que `/health` respongui i crea els comptes amb `register_new_matrix_user`, que ja ve amb la imatge de Synapse i fa servir el secret compartit. L'opció `--exists-ok` fa que es pugui executar tantes vegades com calgui.
2. **`sales.py` per a les sales.** Python ja hi és a la imatge i només cal la biblioteca estàndard. Inicia sessió com a `marta` i crea les sales amb `createRoom` només si l'àlies encara no existeix.
3. **Permisos amb `power_levels`.** Tothom té nivell 0 i `marta`, com a creadora, té 100:
   - `#general`: `events_default: 0`.
   - `#avisos`: `events_default: 50`. Ningú amb nivell 0 hi pot escriure; el servidor respon `M_FORBIDDEN`.
   - `#delegats`: preset `private_chat` (`join_rule: invite`), amb una invitació per a `joan`.
4. **joan i laia entren sols a `#general` i `#avisos`** perquè les vegin quan obren Element.
5. **El terminal envia el missatge com a `joan`.** matrix-commander inicia sessió una vegada, desa les credencials a `/data` del contenidor i deixa una marca perquè el missatge només s'enviï una vegada per contenidor.
6. **Límits de peticions més amples** a `homeserver.yaml` (`rc_login`, `rc_message`, `rc_joins`): en arrencar es fan molts inicis de sessió seguits des de la mateixa adreça.

## Risks / Trade-offs

- Si el terminal arrenca abans que existeixi `#general` → l'script espera fins que l'àlies existeix.
- Les contrasenyes passen per variables d'entorn → són a `.env`, que només hi és al repositori privat.
