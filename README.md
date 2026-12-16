# Plataforma de la colla · `colla.lab`

Pràctica 06-08RA de Serveis de Xarxa i Internet (mòdul 0375) · **Duna Bou**

La colla té una plataforma pròpia de comunicació amb tres parts:

- **Missatgeria (RA6):** un servidor Matrix amb sales, el client web Element, un client de text i un conserge d'IA que respon dubtes a la sala `#conserge`.
- **Àudio (RA7):** una ràdio en directe i un podcast.
- **Vídeo (RA8):** un canal de vídeo.

Tot està definit a `docker-compose.yml` i s'ha fet en cinc changes d'OpenSpec, que són a `openspec/changes/archive/`:
`xat-matrix` → `comptes-i-sales` → `radio-icecast` → `podcast-rss` → `conserge-al-xat`.

## Engegar-la

```bash
docker compose up -d     # engega els 8 serveis
docker compose ps        # tots en marxa; xat surt com a "healthy"
```

No cal fer res més: els comptes, les sales i el missatge del terminal es creen sols quan arrenquen els contenidors. Les contrasenyes i la clau de l'API són al fitxer `.env` i no surten mai en aquest README, perquè el conserge el llegeix.

| Servei   | Imatge                                   | IP          | Port      | Què fa |
|----------|------------------------------------------|-------------|-----------|--------|
| xat      | `matrixdotorg/synapse:v1.165.0`          | 172.30.0.10 | 8008:8008 | Servidor Matrix de `colla.lab` |
| element  | `vectorim/element-web:v1.12.35`          | 172.30.0.11 | 8080:80   | Client web |
| terminal | `matrixcommander/matrix-commander:8.0.6` | 172.30.0.12 | —         | Client de text |
| ia       | `ghcr.io/anomalyco/opencode:2.3.2`       | 172.30.0.13 | —         | Servidor d'opencode amb l'agent conserge |
| bot      | `python:3.12-alpine`                     | 172.30.0.14 | —         | Connecta `#conserge` amb l'agent |
| radio    | `libretime/icecast:2.5.0`                | 172.30.0.40 | 8000:8000 | Servidor de ràdio |
| emissora | `linuxserver/ffmpeg:9.0.2`               | 172.30.0.41 | —         | Envia la música a la ràdio |
| web      | `nginx:1.27-alpine`                      | 172.30.0.50 | 8081:80   | Pàgina, canals RSS i fitxers |

Xarxa: `colla`, bridge, `172.30.0.0/24`.

### Organització del repositori

| Carpeta / fitxer | Contingut |
|---|---|
| `serveis/` | configuració de cada servei (`xat`, `element`, `terminal`, `bot`, `web`) |
| `material/` | àudio i vídeo originals |
| `eines/` | scripts de conversió i de comprovació |
| `proves/` | sortides reals de les comprovacions |
| `openspec/` | especificacions i changes |
| `.opencode/agents/` | agents `revisor` i `conserge` |
| `.agents/skills/documentar-servei/` | skill amb què s'han escrit les seccions de sota |

Les sortides de les comprovacions es tornen a generar amb `sh eines/genera-proves.sh` i es copien aquí amb `python3 eines/actualitza-readme.py`.

---

<!-- Seccions escrites amb el skill documentar-servei -->

## RA6 · Missatgeria instantània

> Changes: `xat-matrix`, `comptes-i-sales`, `conserge-al-xat`

| Servei | Imatge | IP | Port |
|---|---|---|---|
| xat | `matrixdotorg/synapse:v1.165.0` | 172.30.0.10 | 8008:8008 |
| element | `vectorim/element-web:v1.12.35` | 172.30.0.11 | 8080:80 |
| terminal | `matrixcommander/matrix-commander:8.0.6` | 172.30.0.12 | — |
| ia | `ghcr.io/anomalyco/opencode:2.3.2` | 172.30.0.13 | — |
| bot | `python:3.12-alpine` | 172.30.0.14 | — |

### Com funciona

**Servidor.** Synapse fa de servidor Matrix del domini `colla.lab` i guarda les dades en una base SQLite dins del contenidor. El registre està tancat (`enable_registration: false`): ningú es pot crear un compte. Els comptes només es poden crear amb el secret compartit de `.env`.

**Arrencada automàtica.** L'script `serveis/xat/entrypoint.sh` genera la clau del servidor i, en segon pla, crida `poblar.sh`. Aquest script espera que el servidor respongui, crea els comptes amb `register_new_matrix_user` i després `sales.py` crea les sales. Si alguna cosa ja existeix, se la salta.

**Comptes.**

| Compte | Paper |
|---|---|
| `@marta:colla.lab` | administradora del servidor i de les sales |
| `@joan:colla.lab` | membre de la colla, delegat (convidat a `#delegats`) |
| `@laia:colla.lab` | membre de la colla |
| `@conserge:colla.lab` | compte que fa servir el bot del conserge |

**Sales i permisos.** marta les crea totes, així que hi té nivell 100. La resta de comptes hi tenen nivell 0.

| Sala | Qui hi entra | Qui hi escriu | Si algú ho fa sense permís |
|---|---|---|---|
| `#general` | tothom (pública) | tothom (nivell 0) | — |
| `#avisos` | tothom (pública) | només marta (cal nivell 50) | `403 M_FORBIDDEN … user_level (0) < send_level (50)` |
| `#delegats` | només amb invitació | qui hi és | `403 M_FORBIDDEN You are not invited to this room.` |
| `#conserge` | tothom (pública) | tothom | — |

**Clients.** Element ve configurat amb `colla.lab` com a únic servidor i sense el botó de crear compte. El servei `terminal` té matrix-commander: quan arrenca inicia sessió com a joan i envia «Bon dia des del terminal» a `#general`.

**Conserge.** Quan algú escriu a `#conserge`:

1. El `bot` rep el missatge (Matrix, `sync` cap a `http://172.30.0.10:8008`).
2. Obre una sessió nova de l'agent `conserge` al servei `ia` (`http://172.30.0.13:4096`, amb contrasenya) i li passa la pregunta.
3. L'agent fa servir el model `google/gemini-3.5-flash-lite`. Només pot llegir `README.md` i `openspec/`, muntats en només lectura a `/colla`.
4. El `bot` publica la resposta a la sala.

L'agent té tots els permisos denegats excepte llegir i buscar, i les seves instruccions li prohibeixen modificar res i donar contrasenyes.

### Proves

Comptes, sales i permisos (`eines/comprova-xat.py`). Les línies amb `403` són les respostes del servidor quan algú fa una cosa que no té permesa:

<!-- proves/ra6-xat.txt -->
```console
$ python3 eines/comprova-xat.py
== Comptes
[200] inici de sessió de marta (@marta:colla.lab)
[200] inici de sessió de joan (@joan:colla.lab)
[200] inici de sessió de laia (@laia:colla.lab)
[200] inici de sessió de conserge (@conserge:colla.lab)
[403] inici de sessió de laia amb una contrasenya incorrecta -> M_FORBIDDEN: Invalid username or password

== #general
[200] joan escriu a #general

== #avisos
[200] marta escriu a #avisos
[403] joan escriu a #avisos -> M_FORBIDDEN: You don't have permission to post that to the room. user_level (0) < send_level (50)

== #delegats
[403] laia entra a #delegats sense invitació -> M_FORBIDDEN: You are not invited to this room.
[200] joan entra a #delegats amb invitació

== Últims missatges de #general (vistos per laia)
  @joan:colla.lab: Bon dia des del terminal
  @joan:colla.lab: Bona tarda, colla!
```
<!-- fi -->

Servidor, registre tancat i Element:

```console
$ curl -s http://localhost:8008/_matrix/key/v2/server | grep -o '"server_name":"[^"]*"'
"server_name":"colla.lab"

$ curl -s -X POST http://localhost:8008/_matrix/client/v3/register -d '{"username":"intrus","password":"x","auth":{"type":"m.login.dummy"}}'
{"errcode":"M_FORBIDDEN","error":"Registration has been disabled"}

$ curl -s http://localhost:8080/config.json | grep -E 'server_name|base_url'
  "default_server_name": "colla.lab",
      "base_url": "http://localhost:8008",
      "server_name": "colla.lab"

$ docker compose exec terminal python3 -c "import urllib.request;print(urllib.request.urlopen('http://172.30.0.10:8008/health').read())"
b'OK'
```

Servidor del conserge: contrasenya, fitxers que veu i permisos (`eines/comprova-conserge.sh`):

<!-- proves/ra6-conserge-servidor.txt -->
```console
$ sh eines/comprova-conserge.sh

$ docker compose ps ia bot
SERVICE   STATE     PORTS
bot       running   
ia        running   

$ docker compose exec bot: GET http://172.30.0.13:4096/api/session sense i amb contrasenya
sense contrasenya: 401
amb contrasenya: 200

$ docker compose exec ia ls -A /colla
.opencode
README.md
openspec

$ docker compose exec ia touch /colla/README.md
touch: /colla/README.md: Read-only file system

$ docker compose exec ia opencode debug agents  (permisos de l'agent conserge)
model: google/gemini-3.5-flash-lite
  *          *               allow
  read       *.env           ask
  read       *.env.*         ask
  read       *.env.example   allow
  *          *               deny
  read       *               allow
  list       *               allow
  glob       *               allow
  grep       *               allow
  edit       *               deny
  shell      *               deny
  webfetch   *               deny
  websearch  *               deny
  subagent   *               deny
  todowrite  *               deny
  browser    *               deny
  skill      browser         deny

$ docker compose logs bot | tail -3
[11:44:55] esperant el xat: HTTP Error 403: Forbidden
[11:45:00] sessió iniciada com a @conserge:colla.lab
[11:45:00] escoltant #conserge:colla.lab !b11oyGuwn4U2BhVXbf5GCe3MA-HOLFAtphmxf-yyByI amb el model google/gemini-3.5-flash-lite
```
<!-- fi -->

Conversa a `#conserge` amb el compte de laia, amb una pregunta normal i dues peticions que el conserge ha de refusar (`eines/conversa-conserge.py`):

<!-- proves/ra6-conserge.txt -->
<!-- FALTA: sortida de python3 eines/conversa-conserge.py -->
<!-- fi -->

### Com s'hi accedeix

- **Element:** obre `http://localhost:8080`, prem «Inicia la sessió» i entra amb el teu usuari (`marta`, `joan` o `laia`) i la contrasenya que t'ha donat l'administradora. El servidor ja surt com a `colla.lab`.
- **Client de text:** el servei `terminal` ja té la sessió de joan iniciada.

  ```bash
  # enviar un missatge a #general
  docker compose exec terminal python3 /app/matrix_commander/matrix-commander \
    --store /data/store --credentials /data/credentials.json \
    --room '#general:colla.lab' --message 'Hola des del terminal'
  # llegir els últims missatges
  docker compose exec terminal python3 /app/matrix_commander/matrix-commander \
    --store /data/store --credentials /data/credentials.json \
    --room '#general:colla.lab' --listen tail --tail 5
  ```

- **Conserge:** entra a `#conserge` i escriu la pregunta. Respon en uns segons. Si diu que el model no està disponible, torna-ho a provar al cap d'uns minuts (és un model gratuït).

### Consells per a l'administració

- Per crear un compte nou: `docker compose exec xat sh -c 'register_new_matrix_user -u <usuari> --no-admin -k "$REGISTRATION_SHARED_SECRET" http://localhost:8008'`. Com que les dades són dins del contenidor, afegeix-lo també a `serveis/xat/poblar.sh` perquè no es perdi quan es recreï.
- No obris el port 8008 a Internet sense un proxy invers amb HTTPS al davant.
- Si algú no pot entrar, mira `docker compose logs xat` i comprova que les línies `poblar:` i `sales:` diuen «a punt».
- Si el conserge no respon, mira `docker compose logs bot`. «API key not valid» vol dir que la clau de `.env` no és bona. Els errors de quota es resolen sols al cap d'una estona.
- No escriguis mai contrasenyes al README ni a `openspec/`: el conserge els llegeix i les podria repetir.
- Els missatges viuen dins del contenidor `xat`: si es recrea, es perden (comptes i sales es tornen a crear sols). Si cal conservar-los, s'hauria de muntar `/data` en una carpeta.
