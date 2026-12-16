## Why

La colla vol una ràdio pròpia que soni tot el dia i que es pugui escoltar sense instal·lar res, des del navegador, o amb un reproductor de l'ordinador. Tenim la música en un WAV, però un WAV pesa massa per emetre'l: s'ha de passar a MP3.

## What Changes

- Servei `radio`: servidor Icecast (172.30.0.40, port 8000:8000) amb el punt de muntatge `/directe`.
- Servei `emissora`: ffmpeg (172.30.0.41) que llegeix `material/emissora-musica.wav` en bucle, el converteix a MP3 i l'envia a `radio`.
- Servei `web`: nginx (172.30.0.50, port 8081:80) amb una pàgina inicial que reprodueix el directe.
- La pàgina d'administració d'Icecast demana usuari i contrasenya i rebutja les incorrectes.

Fora d'aquest change: el podcast i el vídeo (`podcast-rss`).

## Capabilities

### New Capabilities
- `radio-en-directe`: qui envia l'àudio (emissora), qui el reparteix (radio) i qui l'escolta (web i reproductors), en MP3.

### Modified Capabilities
_Cap._

## Impact

- `docker-compose.yml`: serveis `radio`, `emissora` i `web`.
- `.env`: contrasenyes de la font i de l'administració d'Icecast.
- Fitxers nous: `serveis/web/nginx.conf`, `serveis/web/public/index.html`.
- Ports nous a l'ordinador: 8000 i 8081.
