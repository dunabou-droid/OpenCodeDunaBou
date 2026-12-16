# sales-i-permisos Specification

## Purpose

Comptes de la colla, sales de `colla.lab` amb els seus permisos i missatge del client de text.

## Requirements

### Requirement: Comptes de la colla
El servidor SHALL tenir els comptes `@marta:colla.lab` (administradora), `@joan:colla.lab` i `@laia:colla.lab`, creats sense cap ordre manual quan arrenca el servei `xat`.

#### Scenario: Els tres comptes poden iniciar sessió
- **WHEN** s'envia `POST http://localhost:8008/_matrix/client/v3/login` amb l'usuari `marta`, `joan` o `laia` i la seva contrasenya
- **THEN** el servidor respon `200` i retorna un `access_token`

#### Scenario: Contrasenya incorrecta
- **WHEN** s'envia el mateix login amb l'usuari `laia` i la contrasenya `incorrecta`
- **THEN** el servidor respon `403` amb `errcode` `M_FORBIDDEN` i el missatge `Invalid username or password`

### Requirement: Sala #general oberta a tothom
La sala `#general:colla.lab` SHALL ser pública i qualsevol compte de la colla SHALL poder-hi escriure.

#### Scenario: joan escriu a #general
- **WHEN** `joan` envia un missatge a `#general`
- **THEN** el servidor respon `200` amb un `event_id` i el missatge surt a l'historial de la sala

### Requirement: Sala #avisos on només escriu marta
La sala `#avisos:colla.lab` SHALL deixar llegir tothom, però només `marta` SHALL poder-hi enviar missatges. Si un altre compte ho intenta, el servidor SHALL rebutjar-ho.

#### Scenario: marta publica un avís
- **WHEN** `marta` envia un missatge a `#avisos`
- **THEN** el servidor respon `200`

#### Scenario: joan intenta escriure a #avisos
- **WHEN** `joan` envia un missatge a `#avisos` (des d'Element o per l'API)
- **THEN** el servidor respon `403` amb `errcode` `M_FORBIDDEN` i el text `You don't have permission to post that to the room. user_level (0) < send_level (50)`

### Requirement: Sala #delegats només per invitació
La sala `#delegats:colla.lab` SHALL ser privada i només s'hi SHALL poder entrar amb una invitació.

#### Scenario: laia intenta entrar sense invitació
- **WHEN** `laia` intenta entrar a `#delegats` (`POST /_matrix/client/v3/join/%23delegats:colla.lab`)
- **THEN** el servidor respon `403` amb `errcode` `M_FORBIDDEN` i el text `You are not invited to this room.`

#### Scenario: joan, convidat, hi pot entrar
- **WHEN** `joan`, que té una invitació de `marta`, entra a `#delegats`
- **THEN** el servidor respon `200`

### Requirement: Missatge des del terminal
El servei `terminal` SHALL iniciar sessió al servidor i enviar el missatge `Bon dia des del terminal` a `#general` quan arrenca.

#### Scenario: El missatge arriba a #general
- **WHEN** s'obre `#general` a Element amb qualsevol compte, o es llegeix l'historial de la sala per l'API
- **THEN** hi apareix el missatge `Bon dia des del terminal`
