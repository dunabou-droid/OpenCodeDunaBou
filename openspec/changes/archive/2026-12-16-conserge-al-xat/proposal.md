## Why

Molta gent de la colla pregunta sempre el mateix: quines sales hi ha, com s'escolta la ràdio, on és el podcast... Tot això ja és al README i a les especificacions. Un conserge d'IA dins del xat pot respondre aquestes preguntes a qualsevol hora. Com que hi pot escriure qualsevol persona, ha de ser impossible que modifiqui res o que doni contrasenyes.

## What Changes

- Servei `ia`: servidor d'opencode (172.30.0.13, sense ports) que executa l'agent `conserge` amb un model gratuït (Gemini Flash-Lite, nivell gratuït de Google AI Studio). Protegit amb la contrasenya del servidor.
- Dins del servei `ia` només hi ha `README.md`, `openspec/` i la definició de l'agent, tot només lectura.
- Compte `@conserge:colla.lab`, creat igual que els altres, i sala pública `#conserge`.
- Servei `bot` (172.30.0.14, sense ports): entra com a `conserge`, escolta `#conserge` i respon cada missatge preguntant a l'agent del servei `ia`.
- El conserge refusa modificar o esborrar coses i refusa donar contrasenyes.

Fora d'aquest change: que el conserge respongui en altres sales o recordi converses anteriors.

## Capabilities

### New Capabilities
- `conserge`: qui parla amb qui (xat → bot → ia), què veu el conserge i què té prohibit.

### Modified Capabilities
_Cap._ (El compte i la sala nous es creen amb el mateix mecanisme de `sales-i-permisos`, sense canviar-ne els requisits.)

## Impact

- `docker-compose.yml`: serveis `ia` i `bot`; el servei `xat` rep la contrasenya del conserge.
- `.env`: `CONSERGE_PASSWORD`, `OPENCODE_SERVER_PASSWORD` i la clau de l'API de Google.
- Fitxers nous: `serveis/bot/conserge_bot.py`.
- Canvien: `serveis/xat/poblar.sh` i `serveis/xat/sales.py`.
