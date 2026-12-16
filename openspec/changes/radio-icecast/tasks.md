## 1. Ràdio

- [ ] 1.1 Afegir `ICECAST_SOURCE_PASSWORD` i `ICECAST_ADMIN_PASSWORD` a `.env`
- [ ] 1.2 Servei `radio` amb les variables d'Icecast, la IP i el port de la taula

## 2. Emissora

- [ ] 2.1 Servei `emissora` amb ffmpeg: WAV en bucle → MP3 128 kbps → `/directe`
- [ ] 2.2 Muntar `material/emissora-musica.wav` només lectura

## 3. Web

- [ ] 3.1 `serveis/web/nginx.conf` amb la passarel·la `/directe`
- [ ] 3.2 `serveis/web/public/index.html` amb el reproductor del directe
- [ ] 3.3 Servei `web` amb la IP i el port de la taula

## 4. Verificació

- [ ] 4.1 `docker compose up -d` i `docker compose ps`
- [ ] 4.2 Provar els escenaris amb curl i ffprobe i desar-ho a `proves/ra7-radio.txt`
- [ ] 4.3 Escoltar `http://localhost:8081` al navegador i `http://localhost:8000/directe` amb VLC
