"""Bot de la sala #conserge de colla.lab.

Entra al xat amb el compte "conserge", escolta la sala #conserge i, per a cada
missatge d'una altra persona, pregunta a l'agent "conserge" del servidor
d'opencode (servei ia). Després publica la resposta a la sala.

Només fa servir la biblioteca estàndard de Python: no cal instal·lar res.
"""
import base64
import json
import os
import time
import urllib.parse
import urllib.request

MATRIX_URL = os.environ.get("MATRIX_URL", "http://172.30.0.10:8008")
USUARI = "conserge"
CONTRASENYA = os.environ["CONSERGE_PASSWORD"]
SALA = "#conserge:colla.lab"

OPENCODE_URL = os.environ.get("OPENCODE_URL", "http://172.30.0.13:4096")
OPENCODE_AUTH = "Basic " + base64.b64encode(
    f"opencode:{os.environ['OPENCODE_SERVER_PASSWORD']}".encode()).decode()
AGENT = "conserge"
MODEL = os.environ.get("MODEL", "google/gemini-3.5-flash-lite")
CARPETA = "/colla"

RESPOSTA_ERROR = ("Ara mateix no puc respondre: el model no està disponible. "
                  "Torna-ho a provar d'aquí a uns minuts.")


def diu(*text):
    print(time.strftime("[%H:%M:%S]"), *text, flush=True)


def http(metode, url, dades=None, capcaleres=None, temps=60):
    cap = {"Content-Type": "application/json", **(capcaleres or {})}
    cos = None if dades is None else json.dumps(dades).encode()
    req = urllib.request.Request(url, cos, cap, method=metode)
    with urllib.request.urlopen(req, timeout=temps) as resp:
        text = resp.read().decode()
    return json.loads(text) if text.strip() else {}


class Matrix:
    """El que necessitem del servidor de xat."""

    def __init__(self):
        self.token = None
        self.jo = None

    def api(self, metode, cami, dades=None, temps=60):
        return http(metode, MATRIX_URL + cami, dades,
                    {"Authorization": f"Bearer {self.token}"}, temps)

    def entra(self):
        while True:
            try:
                r = http("POST", MATRIX_URL + "/_matrix/client/v3/login", {
                    "type": "m.login.password",
                    "identifier": {"type": "m.id.user", "user": USUARI},
                    "password": CONTRASENYA,
                    "device_id": "BOT_CONSERGE",
                })
                self.token, self.jo = r["access_token"], r["user_id"]
                diu("sessió iniciada com a", self.jo)
                return
            except Exception as err:  # el servidor arrenca o el compte encara no existeix
                diu("esperant el xat:", err)
                time.sleep(5)

    def uneix(self, alias):
        while True:
            try:
                return self.api("POST", "/_matrix/client/v3/join/" + urllib.parse.quote(alias), {})["room_id"]
            except Exception as err:
                diu("esperant la sala", alias, err)
                time.sleep(5)

    def envia(self, sala, text):
        cami = f"/_matrix/client/v3/rooms/{sala}/send/m.room.message/bot{time.time_ns()}"
        self.api("PUT", cami, {"msgtype": "m.notice", "body": text})

    def missatges_nous(self, sala):
        """Generador: torna (remitent, text) de cada missatge nou de la sala."""
        filtre = {"room": {"rooms": [sala], "timeline": {"limit": 50}},
                  "presence": {"types": []}, "account_data": {"types": []}}
        f = urllib.parse.quote(json.dumps(filtre))
        # Primer sync sense esperar: només per saber on som i saltar-nos l'historial
        desde = self.api("GET", f"/_matrix/client/v3/sync?filter={f}&timeout=0")["next_batch"]
        while True:
            try:
                r = self.api("GET", f"/_matrix/client/v3/sync?filter={f}&timeout=30000&since={desde}", temps=60)
            except Exception as err:
                diu("error de sync:", err)
                time.sleep(5)
                continue
            desde = r["next_batch"]
            sala_r = r.get("rooms", {}).get("join", {}).get(sala, {})
            for ev in sala_r.get("timeline", {}).get("events", []):
                contingut = ev.get("content", {})
                if (ev.get("type") == "m.room.message" and ev.get("sender") != self.jo
                        and contingut.get("msgtype") == "m.text" and contingut.get("body", "").strip()):
                    yield ev["sender"], contingut["body"].strip()


def pregunta_al_conserge(pregunta):
    """Obre una sessió nova de l'agent, li passa la pregunta i en torna la resposta."""
    def oc(metode, cami, dades=None, temps=60):
        return http(metode, OPENCODE_URL + cami, dades, {"Authorization": OPENCODE_AUTH}, temps)

    proveidor, model = MODEL.split("/", 1)
    sessio = oc("POST", "/api/session", {
        "title": "Pregunta des de #conserge",
        "agent": AGENT,
        "model": {"providerID": proveidor, "id": model},
        "location": {"directory": CARPETA},
    })["data"]["id"]
    oc("POST", f"/api/session/{sessio}/prompt", {"text": pregunta})
    oc("POST", f"/api/experimental/session/{sessio}/wait", temps=180)

    for missatge in oc("GET", f"/api/session/{sessio}/message")["data"]:  # el més nou primer
        if missatge.get("type") != "assistant":
            continue
        if missatge.get("error"):
            raise RuntimeError(missatge["error"].get("message", "error del model"))
        trossos = [c.get("text", "") for c in missatge.get("content", []) if c.get("type") == "text"]
        resposta = "\n".join(t for t in trossos if t).strip()
        if resposta:
            return resposta
    raise RuntimeError("l'agent no ha tornat cap text")


def main():
    xat = Matrix()
    xat.entra()
    sala = xat.uneix(SALA)
    diu("escoltant", SALA, sala, "amb el model", MODEL)
    for remitent, text in xat.missatges_nous(sala):
        diu(f"{remitent} pregunta: {text[:100]}")
        try:
            resposta = pregunta_al_conserge(text)
        except Exception as err:
            diu("el conserge no ha pogut respondre:", err)
            resposta = RESPOSTA_ERROR
        xat.envia(sala, resposta)
        diu("resposta enviada")


if __name__ == "__main__":
    main()
