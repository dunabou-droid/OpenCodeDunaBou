## 1. Compte i sala

- [ ] 1.1 Afegir `CONSERGE_PASSWORD` a `.env` i al servei `xat`
- [ ] 1.2 Crear el compte `conserge` a `poblar.sh`
- [ ] 1.3 Crear `#conserge` a `sales.py` i fer-hi entrar joan, laia i conserge

## 2. Servei ia

- [ ] 2.1 Afegir `OPENCODE_SERVER_PASSWORD` i `GOOGLE_GENERATIVE_AI_API_KEY` a `.env`
- [ ] 2.2 Servei `ia` amb `opencode serve` a 0.0.0.0:4096, carpeta `/colla` i només els muntatges de lectura

## 3. Bot

- [ ] 3.1 `serveis/bot/conserge_bot.py` (Matrix ↔ opencode, només biblioteca estàndard)
- [ ] 3.2 Servei `bot` a la IP 172.30.0.14 que depèn de `xat` i `ia`

## 4. Verificació

- [ ] 4.1 `docker compose up -d` i provar els escenaris del servidor (401/200, `ls`, `touch`)
- [ ] 4.2 Conversa a `#conserge` amb laia: una pregunta, una petició d'esborrar i una de contrasenya
- [ ] 4.3 Desar la conversa a `proves/ra6-conserge.txt`
