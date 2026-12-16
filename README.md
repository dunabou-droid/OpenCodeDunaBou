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
