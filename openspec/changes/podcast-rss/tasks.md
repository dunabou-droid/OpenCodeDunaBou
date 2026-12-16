## 1. Conversió

- [x] 1.1 `eines/converteix.sh`: WAV → MP3 (96 kbps, mono) i MOV → MP4 (H.264 + AAC, 1280×720, faststart) amb la imatge de ffmpeg
- [x] 1.2 Desar els resultats a `serveis/web/public/fitxers/`

## 2. Canals RSS

- [x] 2.1 `eines/genera-rss.py` que escrigui `podcast.xml` i `videos.xml` amb la mida i la durada reals
- [x] 2.2 Executar-lo i revisar els dos XML

## 3. Web

- [x] 3.1 `nginx.conf`: `.xml` com a `application/xml`
- [x] 3.2 Afegir el podcast i el vídeo a `index.html`

## 4. Verificació

- [x] 4.1 Provar els escenaris amb curl i ffprobe i desar-ho a `proves/ra8-podcast-video.txt`
- [x] 4.2 Subscriure's al podcast des d'una aplicació i reproduir el vídeo al navegador i a VLC
