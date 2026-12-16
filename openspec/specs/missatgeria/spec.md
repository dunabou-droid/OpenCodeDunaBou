# missatgeria Specification

## Purpose

Servidor de missatgeria Matrix propi de la colla (`colla.lab`), amb client web, client de text i registre tancat.

## Requirements

### Requirement: Servidor Matrix de colla.lab
El servei `xat` SHALL executar Synapse amb el nom de servidor `colla.lab`, a la IP `172.30.0.10` i publicat com a `8008:8008`.

#### Scenario: L'API de clients respon
- **WHEN** s'executa `curl -s http://localhost:8008/_matrix/client/versions`
- **THEN** la resposta és un JSON que conté la clau `versions`

#### Scenario: El servidor diu que és colla.lab
- **WHEN** s'executa `curl -s http://localhost:8008/_matrix/key/v2/server`
- **THEN** el camp `server_name` val `colla.lab`

### Requirement: Registre tancat
El servidor SHALL rebutjar que un usuari es creï un compte ell mateix. Només l'administració pot crear comptes.

#### Scenario: Algú intenta registrar-se per l'API
- **WHEN** s'executa `curl -s -X POST http://localhost:8008/_matrix/client/v3/register -d '{"username":"intrus","password":"x","auth":{"type":"m.login.dummy"}}'`
- **THEN** la resposta té `errcode` `M_FORBIDDEN` i el missatge `Registration has been disabled`

#### Scenario: Element no deixa crear comptes
- **WHEN** s'obre `http://localhost:8080` al navegador
- **THEN** la pantalla de benvinguda no té el botó «Crea un compte»

### Requirement: Client web Element apuntant a colla.lab
El servei `element` SHALL servir Element a la IP `172.30.0.11`, publicat com a `8080:80`, amb `colla.lab` com a servidor per defecte i `http://localhost:8008` com a URL base.

#### Scenario: Element mostra el servidor colla.lab
- **WHEN** s'obre `http://localhost:8080` i es prem «Inicia la sessió»
- **THEN** el formulari indica que s'inicia la sessió al servidor `colla.lab`

#### Scenario: La configuració d'Element es pot llegir
- **WHEN** s'executa `curl -s http://localhost:8080/config.json`
- **THEN** la resposta conté `"server_name": "colla.lab"` i `"base_url": "http://localhost:8008"`

### Requirement: Client de text
El servei `terminal` SHALL tenir el client matrix-commander a la IP `172.30.0.12`, sense cap port publicat, i SHALL parlar amb el servidor per `http://172.30.0.10:8008`.

#### Scenario: El terminal està en marxa i no publica ports
- **WHEN** s'executa `docker compose ps terminal`
- **THEN** l'estat és `running` i la columna de ports és buida

#### Scenario: El terminal arriba al servidor per la xarxa interna
- **WHEN** s'executa `docker compose exec terminal python3 -c "import urllib.request;print(urllib.request.urlopen('http://172.30.0.10:8008/health').read())"`
- **THEN** la sortida és `b'OK'`

### Requirement: Arrencada des de zero
La plataforma SHALL engegar amb `docker compose up -d` en una carpeta que només té els fitxers del repositori, sense cap ordre manual i sense volums amb nom.

#### Scenario: Engegada neta
- **WHEN** s'executa `docker compose down -v` i després `docker compose up -d`
- **THEN** en menys d'un minut `docker compose ps` mostra `xat` com a `healthy` i `element` i `terminal` com a `running`
