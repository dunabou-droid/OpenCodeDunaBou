# radio-en-directe Specification

## Purpose

Ràdio en directe de la colla: l'emissora envia MP3 a Icecast (`/directe`) i es pot escoltar des del web o amb un reproductor.

## Requirements

### Requirement: Servidor de ràdio Icecast
El servei `radio` SHALL ser un servidor Icecast a la IP `172.30.0.40`, publicat com a `8000:8000`, que reparteix el punt de muntatge `/directe` en format MP3 (`audio/mpeg`).

#### Scenario: El punt de muntatge existeix i és MP3
- **WHEN** s'executa `curl -s http://localhost:8000/status-json.xsl`
- **THEN** la resposta té una font amb `listenurl` `http://localhost:8000/directe` i `server_type` `audio/mpeg`

#### Scenario: El directe es pot descarregar
- **WHEN** s'executa `curl -s -m 3 -D - -o /dev/null http://localhost:8000/directe`
- **THEN** les capçaleres inclouen `200 OK` i `Content-Type: audio/mpeg`

### Requirement: Administració protegida
La pàgina d'administració d'Icecast SHALL demanar usuari i contrasenya i SHALL rebutjar una contrasenya incorrecta.

#### Scenario: Contrasenya incorrecta
- **WHEN** s'executa `curl -s -o /dev/null -w "%{http_code}" -u admin:incorrecta http://localhost:8000/admin/stats`
- **THEN** la sortida és `401`

#### Scenario: Contrasenya correcta
- **WHEN** s'executa la mateixa ordre amb la contrasenya d'administració de `.env`
- **THEN** la sortida és `200`

### Requirement: Emissora a partir del WAV
El servei `emissora` SHALL llegir `emissora-musica.wav` en bucle a velocitat real, SHALL convertir-lo a MP3 de 128 kbps i 44,1 kHz i SHALL enviar-lo a `icecast://172.30.0.40:8000/directe` amb la contrasenya de font.

#### Scenario: L'àudio que surt és MP3
- **WHEN** es desen uns segons del directe (`curl -s -m 4 http://localhost:8000/directe -o directe.mp3`) i s'analitzen amb `ffprobe -v error -show_entries stream=codec_name,sample_rate,bit_rate -of compact directe.mp3`
- **THEN** la sortida és `stream|codec_name=mp3|sample_rate=44100|bit_rate=128000`

### Requirement: Pàgina web del directe
El servei `web` SHALL servir a `http://localhost:8081/` una pàgina amb un reproductor d'àudio que reprodueix el directe, i SHALL fer de passarel·la de `/directe` cap al servei `radio`.

#### Scenario: La pàgina conté el reproductor
- **WHEN** s'executa `curl -s http://localhost:8081/ | grep '<audio'`
- **THEN** surt l'etiqueta `<audio` amb `src="/directe"`

#### Scenario: El directe arriba a través del web
- **WHEN** s'executa `curl -s -m 3 -D - -o /dev/null http://localhost:8081/directe`
- **THEN** les capçaleres inclouen `200 OK` i `Content-Type: audio/mpeg`

#### Scenario: Se sent al navegador
- **WHEN** s'obre `http://localhost:8081` i es prem el botó de reproduir
- **THEN** se sent la música de l'emissora
