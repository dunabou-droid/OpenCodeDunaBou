## 1. Comptes

- [x] 1.1 Afegir `MARTA_PASSWORD`, `JOAN_PASSWORD` i `LAIA_PASSWORD` a `.env` i al servei `xat`
- [x] 1.2 Escriure `serveis/xat/poblar.sh` amb `register_new_matrix_user --exists-ok`
- [x] 1.3 Cridar `poblar.sh` en segon pla des de `entrypoint.sh`

## 2. Sales

- [x] 2.1 Escriure `serveis/xat/sales.py`: `#general`, `#avisos` (envia 50) i `#delegats` (invitació per a joan)
- [x] 2.2 Fer entrar joan i laia a `#general` i `#avisos`
- [x] 2.3 Ampliar els límits de peticions a `homeserver.yaml`

## 3. Terminal

- [x] 3.1 `serveis/terminal/entrypoint.sh`: esperar `#general`, iniciar sessió com a joan i enviar «Bon dia des del terminal»

## 4. Verificació

- [x] 4.1 `docker compose down -v && docker compose up -d`
- [x] 4.2 Script `eines/comprova-xat.py` que provi els escenaris de `specs/sales-i-permisos/spec.md`
- [x] 4.3 Desar-ne la sortida a `proves/ra6-xat.txt`
