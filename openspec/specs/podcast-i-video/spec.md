# podcast-i-video Specification

## Purpose

Podcast d'àudio i canal de vídeo de la colla: fitxers convertits, canals RSS i com els serveix el web.

## Requirements

### Requirement: Canal RSS del podcast
El servei `web` SHALL publicar `http://localhost:8081/podcast.xml`, un RSS 2.0 amb dos `item`, un per episodi, i cada `item` SHALL tenir una `enclosure` amb la URL completa de l'MP3, la seva mida en bytes (`length`) i `type="audio/mpeg"`.

#### Scenario: El canal té dos episodis
- **WHEN** s'executa `curl -s http://localhost:8081/podcast.xml | grep -c '<enclosure'`
- **THEN** la sortida és `2`

#### Scenario: El canal es veu al navegador
- **WHEN** s'executa `curl -sI http://localhost:8081/podcast.xml`
- **THEN** la resposta és `200 OK` amb `Content-Type: application/xml`

#### Scenario: Subscripció des d'una aplicació de podcasts
- **WHEN** s'afegeix `http://localhost:8081/podcast.xml` a una aplicació de podcasts (gPodder, VLC > Podcasts, Apple Podcasts «Segueix un programa per URL»)
- **THEN** l'aplicació mostra «Podcast de la colla» amb els dos episodis i els pot reproduir

### Requirement: Episodis en MP3
Cada episodi SHALL ser la conversió del WAV original a MP3 (`libmp3lame`, 96 kbps, 44,1 kHz, mono) i SHALL descarregar-se des de l'adreça de la seva `enclosure` amb `Content-Type: audio/mpeg` i la mateixa mida que diu el canal.

#### Scenario: Descàrrega d'un episodi
- **WHEN** s'executa `curl -sI http://localhost:8081/fitxers/episodi-1.mp3`
- **THEN** la resposta és `200 OK`, `Content-Type: audio/mpeg` i el `Content-Length` coincideix amb el `length` de la seva `enclosure`

#### Scenario: Format de l'episodi
- **WHEN** s'executa `ffprobe -v error -show_entries stream=codec_name,sample_rate,channels,bit_rate -of compact serveis/web/public/fitxers/episodi-1.mp3`
- **THEN** la sortida és `stream|codec_name=mp3|sample_rate=44100|channels=1|bit_rate=96000`

### Requirement: Canal RSS de vídeo
El servei `web` SHALL publicar `http://localhost:8081/videos.xml`, un RSS 2.0 amb un `item` que té una `enclosure` amb la URL completa del vídeo, la seva mida i `type="video/mp4"`.

#### Scenario: El canal de vídeo té el vídeo
- **WHEN** s'executa `curl -s http://localhost:8081/videos.xml | grep '<enclosure'`
- **THEN** surt una `enclosure` amb `url="http://localhost:8081/fitxers/video.mp4"` i `type="video/mp4"`

### Requirement: Vídeo MP4 que es pot saltar
El vídeo SHALL ser la conversió del MOV original a MP4 amb vídeo H.264 a 1280×720 i àudio AAC, amb l'índex al principi del fitxer, i el servei `web` SHALL respondre peticions parcials.

#### Scenario: Format del vídeo
- **WHEN** s'executa `ffprobe -v error -show_entries stream=codec_name,width,height -of compact serveis/web/public/fitxers/video.mp4`
- **THEN** la sortida té una línia `codec_name=h264|width=1280|height=720` i una línia `codec_name=aac`

#### Scenario: Petició parcial
- **WHEN** s'executa `curl -s -D - -o /dev/null -H 'Range: bytes=0-1023' http://localhost:8081/fitxers/video.mp4`
- **THEN** la resposta és `206 Partial Content`, amb `Content-Type: video/mp4`, `Content-Length: 1024` i una capçalera `Content-Range: bytes 0-1023/<mida>`

#### Scenario: Reproducció al navegador
- **WHEN** s'obre `http://localhost:8081/#video` i s'arrossega la barra del reproductor cap al final
- **THEN** el vídeo continua des d'aquell punt sense haver de descarregar-se sencer
