## Context

Tercer bloc. Hem de fer servir les imatges de la taula tal com són i no podem canviar el port on escolten.

## Goals / Non-Goals

**Goals:** directe en MP3 a `/directe`, que es pugui escoltar amb el navegador i amb un reproductor.

**Non-Goals:** llista de cançons, diverses emissores, HTTPS.

## Decisions

1. **Icecast amb variables d'entorn.** L'entrypoint de `libretime/icecast` escriu `ICECAST_SOURCE_PASSWORD`, `ICECAST_ADMIN_PASSWORD`, `ICECAST_HOSTNAME` i `ICECAST_LOCATION` a `/etc/icecast.xml`. No cal mantenir un XML sencer al repositori. El punt `/directe` apareix sol quan la font s'hi connecta.
2. **ffmpeg com a font.** `-re -stream_loop -1` llegeix el WAV a velocitat real i el repeteix sense parar; `libmp3lame` a 128 kbps i 44,1 kHz; sortida `-f mp3` cap a `icecast://source:...@172.30.0.40:8000/directe`, amb `-content_type audio/mpeg` i el nom de l'emissora (`-ice_name`).
3. **Reconnexió.** Si `radio` encara no escolta quan arrenca `emissora`, ffmpeg falla i `restart: unless-stopped` el torna a engegar.
4. **Passarel·la a nginx.** La pàgina reprodueix `/directe` del mateix servidor web (port 8081) i nginx el passa a `http://172.30.0.40:8000/directe` sense memòria intermèdia (`proxy_buffering off`). Així no hi ha problemes d'origen creuat.
5. **`ICECAST_HOSTNAME=localhost`** perquè les adreces que mostra Icecast siguin les que es fan servir des de l'ordinador.

## Risks / Trade-offs

- Els navegadors no deixen reproduir so automàticament → la pàgina té un reproductor amb botó; cal prémer-lo.
- La contrasenya de font viatja dins de l'ordre de ffmpeg → és a la xarxa interna i surt de `.env`.
