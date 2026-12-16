"""Crea les sales de colla.lab i hi fa entrar la gent.

La crida poblar.sh quan els comptes ja existeixen. Si una sala ja hi és,
no la torna a crear.
"""
import json
import os
import urllib.error
import urllib.parse
import urllib.request

SERVIDOR = "http://localhost:8008"
DOMINI = "colla.lab"

# alias: (nom, tema, pública?, nivell per escriure, convidats)
SALES = {
    "general":  ("General", "Per parlar tota la colla", True, 0, []),
    "avisos":   ("Avisos", "Avisos oficials: només hi escriu la marta", True, 50, []),
    "delegats": ("Delegats", "Sala privada dels delegats (només amb invitació)", False, 0, ["joan"]),
    "conserge": ("Conserge", "Pregunta al conserge d'IA com funciona la plataforma", True, 0, []),
}

# Qui entra sol a cada sala en arrencar
MEMBRES = {
    "joan": ["general", "avisos", "conserge"],
    "laia": ["general", "avisos", "conserge"],
    "conserge": ["conserge"],
}


def peticio(metode, cami, dades=None, token=None):
    capcaleres = {"Content-Type": "application/json"}
    if token:
        capcaleres["Authorization"] = f"Bearer {token}"
    cos = None if dades is None else json.dumps(dades).encode()
    req = urllib.request.Request(SERVIDOR + cami, cos, capcaleres, method=metode)
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            return resp.status, json.load(resp)
    except urllib.error.HTTPError as err:
        return err.code, json.load(err)


def sessio(usuari):
    codi, resp = peticio("POST", "/_matrix/client/v3/login", {
        "type": "m.login.password",
        "identifier": {"type": "m.id.user", "user": usuari},
        "password": os.environ[f"{usuari.upper()}_PASSWORD"],
        "device_id": "ARRENCADA",
    })
    if codi != 200:
        raise SystemExit(f"sales: no puc entrar com a {usuari}: {resp}")
    return resp["access_token"]


def busca_sala(alias, token):
    cami = "/_matrix/client/v3/directory/room/" + urllib.parse.quote(f"#{alias}:{DOMINI}")
    codi, resp = peticio("GET", cami, token=token)
    return resp["room_id"] if codi == 200 else None


def crea_sala(token, alias, nom, tema, publica, nivell, convidats):
    sala = busca_sala(alias, token)
    if sala:
        print(f"sales: #{alias} ja existeix")
        return sala
    codi, resp = peticio("POST", "/_matrix/client/v3/createRoom", {
        "room_alias_name": alias,
        "name": nom,
        "topic": tema,
        "preset": "public_chat" if publica else "private_chat",
        "visibility": "public" if publica else "private",
        "invite": [f"@{u}:{DOMINI}" for u in convidats],
        "power_level_content_override": {
            "users_default": 0,
            "events_default": nivell,
            "state_default": 50,
            "invite": 50, "kick": 50, "ban": 50, "redact": 50,
        },
    }, token)
    if codi != 200:
        raise SystemExit(f"sales: no s'ha pogut crear #{alias}: {resp}")
    print(f"sales: #{alias} creada")
    return resp["room_id"]


def main():
    marta = sessio("marta")
    ids = {alias: crea_sala(marta, alias, *dades) for alias, dades in SALES.items()}
    for usuari, sales in MEMBRES.items():
        token = sessio(usuari)
        for alias in sales:
            peticio("POST", f"/_matrix/client/v3/join/{urllib.parse.quote(ids[alias])}", {}, token)
        print(f"sales: {usuari} és a {', '.join('#' + s for s in sales)}")
    print("sales: tot a punt")


if __name__ == "__main__":
    main()
