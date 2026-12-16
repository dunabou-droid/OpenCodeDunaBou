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

## RA7 · Ràdio en directe i podcast

> Changes: `radio-icecast`, `podcast-rss`

| Servei | Imatge | IP | Port |
|---|---|---|---|
| radio | `libretime/icecast:2.5.0` | 172.30.0.40 | 8000:8000 |
| emissora | `linuxserver/ffmpeg:9.0.2` | 172.30.0.41 | — |
| web | `nginx:1.27-alpine` | 172.30.0.50 | 8081:80 |

### Com funciona

**Directe.**

```text
material/emissora-musica.wav
        │
        ▼
emissora (ffmpeg) ──MP3 128 kbps──► radio (Icecast) /directe ──► reproductors (VLC, mpv...)
                                          │
                                          └──► web (nginx) /directe ──► navegador
```

- **Qui envia:** `emissora` llegeix el WAV en bucle a velocitat real (`-re -stream_loop -1`), el converteix a MP3 (128 kbps, 44,1 kHz, estèreo) i l'envia a `icecast://172.30.0.40:8000/directe` amb la contrasenya de font.
- **Qui reparteix:** Icecast publica el punt de muntatge `/directe` (`audio/mpeg`) a tots els oients. La seva pàgina d'administració demana usuari i contrasenya.
- **Qui escolta:** qualsevol reproductor a `http://localhost:8000/directe`, o el navegador a `http://localhost:8081`. nginx passa `/directe` cap a Icecast perquè la pàgina el reprodueixi des del mateix origen.

**Podcast.** Els dos episodis WAV s'han convertit a MP3 (96 kbps, mono, 44,1 kHz) amb `eines/converteix.sh`. `eines/genera-rss.py` escriu `podcast.xml` amb la mida i la durada reals de cada fitxer. nginx serveix el canal com a `application/xml` i els episodis com a `audio/mpeg`.

### Proves

Directe, administració i pàgina web (`eines/comprova-radio.sh`):

<!-- proves/ra7-radio.txt -->
```console
$ sh eines/comprova-radio.sh

$ docker compose ps radio emissora web
SERVICE    STATE     PORTS
emissora   running   
radio      running   0.0.0.0:8000->8000/tcp, [::]:8000->8000/tcp
web        running   0.0.0.0:8081->80/tcp, [::]:8081->80/tcp

$ curl -s http://localhost:8000/status-json.xsl  (camps de la font)
listenurl: http://localhost:8000/directe
server_name: Radio de la colla
server_type: audio/mpeg

$ curl -s -m 3 -D - -o /dev/null http://localhost:8000/directe
HTTP/1.1 200 OK
Content-Type: audio/mpeg
icy-name:Radio de la colla

$ curl -s -o /dev/null -w '%{http_code}' -u admin:incorrecta http://localhost:8000/admin/stats
401

$ curl -s -o /dev/null -w '%{http_code}' -u admin:<contrasenya de .env> http://localhost:8000/admin/stats
200

$ curl -s -m 4 http://localhost:8000/directe -o directe.mp3 && ffprobe ... directe.mp3
stream|codec_name=mp3|sample_rate=44100|channels=2|bit_rate=128000

$ curl -s http://localhost:8081/ | grep '<audio'
<audio controls preload="none" src="/directe"></audio>
<audio controls preload="none" src="/fitxers/episodi-1.mp3"></audio>
<audio controls preload="none" src="/fitxers/episodi-2.mp3"></audio>

$ curl -s -m 3 -D - -o /dev/null http://localhost:8081/directe
HTTP/1.1 200 OK
Content-Type: audio/mpeg
```
<!-- fi -->

Canal del podcast i episodis (extracte de `proves/ra8-podcast-video.txt`):

```console
$ curl -s http://localhost:8081/podcast.xml | grep -E '<title>|<enclosure'
<title>Podcast de la colla</title>
<title>Episodi 1</title>
<enclosure url="http://localhost:8081/fitxers/episodi-1.mp3" length="153644" type="audio/mpeg"/>
<title>Episodi 2</title>
<enclosure url="http://localhost:8081/fitxers/episodi-2.mp3" length="159599" type="audio/mpeg"/>

$ curl -sI http://localhost:8081/fitxers/episodi-1.mp3
HTTP/1.1 200 OK
Content-Type: audio/mpeg
Content-Length: 153644
Accept-Ranges: bytes
```

### Com s'hi accedeix

**Escoltar el directe amb un reproductor de l'ordinador:**

- **VLC:** menú *Mitjà → Obre un flux de xarxa…* (Ctrl+N), escriu `http://localhost:8000/directe` i prem *Reprodueix*.
- **mpv o ffplay** (terminal): `mpv http://localhost:8000/directe` o `ffplay -nodisp http://localhost:8000/directe`.
- **Navegador:** `http://localhost:8081` i prem ▶ al reproductor de la secció «Ràdio».

**Subscriure's al podcast:** l'adreça del canal és `http://localhost:8081/podcast.xml`.

- **gPodder:** *Subscripcions → Afegeix un podcast per URL* i enganxa l'adreça.
- **VLC:** a la barra lateral, *Podcasts* → botó **+** → enganxa l'adreça. Els episodis surten a la llista.
- **Apple Podcasts (Mac):** *Fitxer → Segueix un programa per URL…*

L'aplicació mostra «Podcast de la colla» amb l'Episodi 1 i l'Episodi 2. Quan se n'hi afegeixin de nous, els descarregarà sola.

### Consells per a l'administració

- Les contrasenyes de font i d'administració d'Icecast són a `.env`. Canvia-les si el servidor surt de la xarxa del laboratori.
- Si el directe calla, mira `docker compose logs emissora`. Si ffmpeg no es pot connectar a la ràdio, el contenidor es reinicia sol fins que ho aconsegueix.
- Per veure quanta gent escolta: `http://localhost:8000/admin/stats` (usuari `admin`, contrasenya a `.env`).
- Per afegir un episodi: deixa el WAV a `material/`, afegeix-lo a `eines/converteix.sh` i a `eines/genera-rss.py` i executa `sh eines/converteix.sh`. Així el `length` de l'RSS sempre coincidirà amb el fitxer.
- Si una aplicació de podcasts no veu els episodis, comprova que l'`enclosure` té una URL completa (amb `http://`) i que respon `200`.

## RA8 · Vídeo

> Change: `podcast-rss`

| Servei | Imatge | IP | Port |
|---|---|---|---|
| web | `nginx:1.27-alpine` | 172.30.0.50 | 8081:80 |

### Com funciona

- **Conversió.** `material/video-original.mov` (H.264 1920×1080 amb àudio PCM) s'ha convertit a `serveis/web/public/fitxers/video.mp4`: vídeo H.264 (perfil high, CRF 21) a 1280×720, àudio AAC i `-movflags +faststart`. Aquesta última opció posa l'índex (`moov`) al principi del fitxer, i així el reproductor pot començar i saltar sense haver-lo de descarregar sencer.
- **Canal.** `videos.xml` és un RSS amb una `enclosure` que apunta al vídeo (`video/mp4`, amb la seva mida).
- **Servei.** nginx serveix el fitxer com a `video/mp4` i respon les peticions parcials (`Range`) amb `206 Partial Content`, que és el que demana el navegador quan arrossegues la barra del vídeo.

### Proves

Canals, capçaleres, petició parcial i format dels fitxers (`eines/comprova-podcast.sh`):

<!-- proves/ra8-podcast-video.txt -->
```console
$ sh eines/comprova-podcast.sh

$ curl -sI http://localhost:8081/podcast.xml
HTTP/1.1 200 OK
Content-Type: application/xml
Content-Length: 1259
Accept-Ranges: bytes

$ curl -s http://localhost:8081/podcast.xml | grep -E '<title>|<enclosure'
<title>Podcast de la colla</title>
<title>Episodi 1</title>
<enclosure url="http://localhost:8081/fitxers/episodi-1.mp3" length="153644" type="audio/mpeg"/>
<title>Episodi 2</title>
<enclosure url="http://localhost:8081/fitxers/episodi-2.mp3" length="159599" type="audio/mpeg"/>

$ curl -s http://localhost:8081/videos.xml | grep -E '<title>|<enclosure'
<title>Vídeos de la colla</title>
<title>Vídeo de presentació</title>
<enclosure url="http://localhost:8081/fitxers/video.mp4" length="3295253" type="video/mp4"/>

$ curl -sI http://localhost:8081/fitxers/episodi-1.mp3
HTTP/1.1 200 OK
Content-Type: audio/mpeg
Content-Length: 153644
Accept-Ranges: bytes

$ curl -sI http://localhost:8081/fitxers/episodi-2.mp3
HTTP/1.1 200 OK
Content-Type: audio/mpeg
Content-Length: 159599
Accept-Ranges: bytes

$ curl -sI http://localhost:8081/fitxers/video.mp4
HTTP/1.1 200 OK
Content-Type: video/mp4
Content-Length: 3295253
Accept-Ranges: bytes

$ curl -s -D - -o /dev/null -H 'Range: bytes=0-1023' http://localhost:8081/fitxers/video.mp4
HTTP/1.1 206 Partial Content
Content-Type: video/mp4
Content-Length: 1024
Content-Range: bytes 0-1023/3295253

$ ffprobe -v error -show_entries stream=codec_name,sample_rate,channels,bit_rate -of compact serveis/web/public/fitxers/episodi-1.mp3 serveis/web/public/fitxers/episodi-2.mp3
stream|codec_name=mp3|sample_rate=44100|channels=1|bit_rate=96000
stream|codec_name=mp3|sample_rate=44100|channels=1|bit_rate=96000

$ ffprobe -v error -show_entries stream=codec_name,width,height,sample_rate -of compact serveis/web/public/fitxers/video.mp4
stream|codec_name=h264|width=1280|height=720
stream|codec_name=aac|sample_rate=44100

$ ordre dels blocs de video.mp4 (faststart: moov abans de mdat)
ftyp -> moov -> free -> mdat
```
<!-- fi -->

### Com s'hi accedeix

- **Navegador:** obre `http://localhost:8081/#video` i prem ▶. Pots arrossegar la barra a qualsevol punt. També pots obrir directament `http://localhost:8081/fitxers/video.mp4`.
- **VLC:** *Mitjà → Obre un flux de xarxa…* → `http://localhost:8081/fitxers/video.mp4`.
- **mpv:** `mpv http://localhost:8081/fitxers/video.mp4`.
- **Canal de vídeo:** `http://localhost:8081/videos.xml` a una aplicació de podcasts que accepti vídeo (VLC, gPodder).

### Consells per a l'administració

- Converteix sempre a MP4 amb H.264 + AAC i `+faststart`: és el format que reprodueixen tots els navegadors i el que es pot saltar sense esperar.
- Si el vídeo no avança quan arrossegues la barra, comprova que `curl -H 'Range: bytes=0-1023'` torna `206`.
- Després de tornar a convertir el vídeo, executa `python3 eines/genera-rss.py` (ja ho fa `converteix.sh`) perquè el `length` de `videos.xml` sigui correcte.
- Els errors de nginx (404, 403) surten a `docker compose logs web`.
- Si s'han de publicar vídeos grans, és millor servir-los des d'una carpeta fora del repositori.
