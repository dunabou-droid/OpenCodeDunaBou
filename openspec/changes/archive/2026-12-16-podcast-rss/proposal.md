## Why

A més del directe, la colla vol publicar programes gravats perquè la gent els escolti quan vulgui, i també un vídeo. La manera estàndard de fer-ho és un canal RSS: una aplicació de podcasts s'hi subscriu i descarrega els episodis sola. Els originals són WAV i MOV, massa grans i poc compatibles: s'han de convertir.

## What Changes

- Conversió dels originals de `material/`: els dos episodis WAV passen a MP3 i el vídeo MOV passa a MP4 (H.264 + AAC, 1280×720).
- El servei `web` publica `podcast.xml` (dos episodis d'àudio) i `videos.xml` (un vídeo).
- Cada `enclosure` apunta a un fitxer que es pot descarregar, amb la mida i el tipus de contingut correctes.
- El vídeo accepta peticions parcials (`Range`) per poder saltar a qualsevol punt.
- La pàgina inicial afegeix els episodis i el vídeo.

Fora d'aquest change: pujar episodis nous des d'una web, estadístiques d'escoltes.

## Capabilities

### New Capabilities
- `podcast-i-video`: canals RSS d'àudio i de vídeo, format dels fitxers convertits i com els serveix el web.

### Modified Capabilities
_Cap._

## Impact

- Fitxers nous: `eines/converteix.sh`, `eines/genera-rss.py`, `serveis/web/public/podcast.xml`, `serveis/web/public/videos.xml`, `serveis/web/public/fitxers/`.
- Canvien: `serveis/web/nginx.conf` i `serveis/web/public/index.html`.
