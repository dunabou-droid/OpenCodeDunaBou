#!/usr/bin/env python3
"""Comprova els escenaris del xat: comptes, sales i permisos (RA6).

Ús:  python3 eines/comprova-xat.py
Llegeix les contrasenyes de .env però no les escriu mai per pantalla.
Es pot canviar el servidor amb la variable XAT_URL (per defecte http://localhost:8008).
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ARREL = Path(__file__).resolve().parent.parent
ENV = {}
for linia in (ARREL / ".env").read_text().splitlines():
    if "=" in linia and not linia.lstrip().startswith("#"):
        clau, valor = linia.split("=", 1)
        ENV[clau.strip()] = valor.strip()

XAT = os.environ.get("XAT_URL", "http://localhost:8008")


def api(metode, cami, dades=None, token=None):
    capcaleres = {"Content-Type": "application/json"}
    if token:
        capcaleres["Authorization"] = "Bearer " + token
    cos = None if dades is None else json.dumps(dades).encode()
    req = urllib.request.Request(XAT + cami, cos, capcaleres, method=metode)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as err:
        return err.code, json.load(err)


def login(usuari, contrasenya):
    return api("POST", "/_matrix/client/v3/login", {
        "type": "m.login.password",
        "identifier": {"type": "m.id.user", "user": usuari},
        "password": contrasenya,
    })


def sala(alias):
    return api("GET", "/_matrix/client/v3/directory/room/" + urllib.parse.quote(alias))[1]["room_id"]


def escriu(alias, text, token):
    cami = f"/_matrix/client/v3/rooms/{sala(alias)}/send/m.room.message/prova{time.time_ns()}"
    return api("PUT", cami, {"msgtype": "m.text", "body": text}, token)


def entra(alias, token):
    return api("POST", "/_matrix/client/v3/join/" + urllib.parse.quote(alias), {}, token)


def mostra(titol, resultat):
    codi, cos = resultat
    if codi == 200:
        print(f"[{codi}] {titol}")
    else:
        print(f"[{codi}] {titol} -> {cos.get('errcode')}: {cos.get('error')}")


print("== Comptes")
tokens = {}
for usuari in ("marta", "joan", "laia", "conserge"):
    clau = usuari.upper() + "_PASSWORD"
    if clau not in ENV:
        continue
    codi, cos = login(usuari, ENV[clau])
    tokens[usuari] = cos.get("access_token")
    mostra(f"inici de sessió de {usuari} ({cos.get('user_id', '-')})", (codi, cos))
mostra("inici de sessió de laia amb una contrasenya incorrecta", login("laia", "incorrecta"))

print("\n== #general")
mostra("joan escriu a #general", escriu("#general:colla.lab", "Bona tarda, colla!", tokens["joan"]))

print("\n== #avisos")
mostra("marta escriu a #avisos", escriu("#avisos:colla.lab", "Recordeu: assaig dissabte a les 10", tokens["marta"]))
mostra("joan escriu a #avisos", escriu("#avisos:colla.lab", "Puc escriure aquí?", tokens["joan"]))

print("\n== #delegats")
mostra("laia entra a #delegats sense invitació", entra("#delegats:colla.lab", tokens["laia"]))
mostra("joan entra a #delegats amb invitació", entra("#delegats:colla.lab", tokens["joan"]))

print("\n== Últims missatges de #general (vistos per laia)")
cami = f"/_matrix/client/v3/rooms/{sala('#general:colla.lab')}/messages?dir=b&limit=10"
for ev in reversed(api("GET", cami, token=tokens["laia"])[1]["chunk"]):
    if ev["type"] == "m.room.message":
        print(f"  {ev['sender']}: {ev['content'].get('body')}")
