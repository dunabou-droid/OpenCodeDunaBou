## 1. Ràdio

- [x] 1.1 Afegir `ICECAST_SOURCE_PASSWORD` i `ICECAST_ADMIN_PASSWORD` a `.env`
- [x] 1.2 Servei `radio` amb les variables d'Icecast, la IP i el port de la taula

## 2. Emissora

- [x] 2.1 Servei `emissora` amb ffmpeg: WAV en bucle → MP3 128 kbps → `/directe`
- [x] 2.2 Muntar `material/emissora-musica.wav` només lectura

## 3. Web

- [x] 3.1 `serveis/web/nginx.conf` amb la passarel·la `/directe`
- [x] 3.2 `serveis/web/public/index.html` amb el reproductor del directe
- [x] 3.3 Servei `web` amb la IP i el port de la taula

## 4. Verificació

- [x] 4.1 `docker compose up -d` i `docker compose ps`
- [x] 4.2 Provar els escenaris amb curl i ffprobe i desar-ho a `proves/ra7-radio.txt`
- [x] 4.3 Escoltar `http://localhost:8081` al navegador i `http://localhost:8000/directe` amb VLC
