## Context

Quart bloc. Dockrates només engega el que hi ha al ZIP i no executa cap ordre a mà.

## Goals / Non-Goals

**Goals:** fitxers convertits, dos canals RSS vàlids i un vídeo que es pugui saltar.

**Non-Goals:** convertir en directe, diverses qualitats de vídeo.

## Decisions

1. **Es converteix abans i els fitxers resultants van al repositori** (`serveis/web/public/fitxers/`). Convertir en arrencar faria l'engegada lenta i necessitaria un servei més. L'script `eines/converteix.sh` fa servir la imatge `linuxserver/ffmpeg:9.0.2` de la taula, així no cal tenir ffmpeg instal·lat.
2. **Formats.**
   - Episodis: són veu en mono a 22 kHz, així que MP3 mono a 96 kbps i 44,1 kHz és suficient i compatible amb tot.
   - Vídeo: `libx264` (perfil high, CRF 21, `yuv420p`), escalat a 1280×720, àudio AAC 128 kbps i `-movflags +faststart` (l'índex `moov` al principi; sense això el navegador no pot saltar fins que no té tot el fitxer).
3. **Els RSS es generen amb `eines/genera-rss.py`**, que llegeix la mida real de cada fitxer i la durada amb `ffprobe`. Així el `length` de cada `enclosure` sempre coincideix amb el fitxer.
4. **nginx.** Les extensions `.mp3` i `.mp4` ja tenen `audio/mpeg` i `video/mp4` a `mime.types`; els fitxers estàtics ja responen `Range` amb `206`. Els `.xml` se serveixen com a `application/xml` perquè el navegador els mostri en lloc de descarregar-los.
5. **URL absolutes** (`http://localhost:8081/fitxers/...`) a les `enclosure`, perquè les aplicacions de podcasts no accepten adreces relatives.

## Risks / Trade-offs

- Si es torna a convertir algun fitxer, canvia la mida → cal tornar a executar `genera-rss.py` (l'script de conversió ja ho fa al final).
- Els fitxers convertits fan créixer el repositori uns megues → acceptable per a una pràctica.
