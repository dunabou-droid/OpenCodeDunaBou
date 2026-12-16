# AGENTS.md — plataforma de la colla

Llegeix aquest fitxer sencer abans de tocar res del repositori.

El projecte és la plataforma de comunicació de la colla, domini `colla.lab`:
xat Matrix amb un conserge d'IA, ràdio en directe i podcast d'àudio i vídeo.
S'engega tota amb `docker compose up -d` des de l'arrel.

## 1. Idioma

Escriu en català: README, especificacions, comentaris del codi i missatges de commit.
Només es queden en anglès els títols fixos d'OpenSpec (`## Why`, `### Requirement:`, `#### Scenario:`...) i les paraules `SHALL`, `MUST`, `WHEN`, `THEN`.

## 2. Imatges

Fes servir només aquestes imatges i exactament aquestes versions. No hi ha `docker build`, ni clau `build:`, ni etiquetes `latest`.

| Servei   | Imatge                                   | IP          | Ports (ordinador:contenidor) |
|----------|------------------------------------------|-------------|------------------------------|
| xat      | `matrixdotorg/synapse:v1.165.0`          | 172.30.0.10 | 8008:8008 |
| element  | `vectorim/element-web:v1.12.35`          | 172.30.0.11 | 8080:80   |
| terminal | `matrixcommander/matrix-commander:8.0.6` | 172.30.0.12 | cap       |
| ia       | `ghcr.io/anomalyco/opencode:2.3.2`       | 172.30.0.13 | cap       |
| bot      | `python:3.12-alpine`                     | 172.30.0.14 | cap       |
| radio    | `libretime/icecast:2.5.0`                | 172.30.0.40 | 8000:8000 |
| emissora | `linuxserver/ffmpeg:9.0.2`               | 172.30.0.41 | cap       |
| web      | `nginx:1.27-alpine`                      | 172.30.0.50 | 8081:80   |

## 3. Xarxa i docker-compose.yml

- Una sola xarxa, `colla`, de tipus bridge, amb la subxarxa `172.30.0.0/24`. Cada servei té la IP fixa de la taula.
- El fitxer es diu `docker-compose.yml` i no té la línia `name:` (Dockrates la rebutja).
- Publica només els ports de la taula i no canviïs el port on escolta cada imatge.
- No facis servir volums amb nom. Dockrates engega el compose des de zero amb només els fitxers del ZIP: la configuració es munta des de carpetes del repositori i els comptes, les sales i les dades es creen sols en arrencar.
- Entre contenidors, fes servir la IP interna (`http://172.30.0.10:8008`), mai `localhost`.

## 4. Secrets

- Les contrasenyes i la clau de l'API viuen a `.env` i arriben als contenidors com a variables d'entorn.
- No escriguis cap contrasenya a `README.md` ni a `openspec/`. El conserge llegeix aquests fitxers i qualsevol persona del xat li pot preguntar coses.

## 5. On és cada cosa

```
docker-compose.yml     tots els serveis
.env                   contrasenyes i clau de l'API (no van enlloc més)
serveis/xat/           Synapse: configuració, arrencada, comptes i sales
serveis/element/       config.json del client web
serveis/terminal/      script del client de text
serveis/bot/           bot de la sala #conserge (Python sense dependències)
serveis/web/           nginx: configuració i carpeta pública (pàgina, RSS, mitjans)
material/              àudio i vídeo originals (no es toquen)
eines/                 scripts de conversió i de comprovació
proves/                sortides reals de les comprovacions
openspec/              especificacions i changes
.opencode/agents/      agents revisor i conserge
.agents/skills/        skills d'OpenSpec i documentar-servei
```

## 6. Com es treballa

1. Cada bloc és un change d'OpenSpec amb aquest nom: `xat-matrix`, `comptes-i-sales`, `radio-icecast`, `podcast-rss`, `conserge-al-xat`.
2. Primer es fa la proposta i els escenaris. Després s'aplica el change.
3. Abans de cada petició a l'agent hi ha d'haver un commit, per poder tornar enrere.
4. Quan acabis, digues quins fitxers has tocat. La persona els llegeix i ho prova (`docker compose up -d`, `docker compose ps`, `docker compose logs <servei>`).
5. Quan el bloc funciona, s'arxiva amb `openspec archive <change> --yes` i es fa commit.
6. No diguis que una cosa funciona si no s'ha provat.
