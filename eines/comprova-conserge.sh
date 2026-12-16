#!/bin/sh
# Comprova els escenaris del servidor del conserge (RA6). Ús: sh eines/comprova-conserge.sh
# La conversa al xat es prova a part amb: python3 eines/conversa-conserge.py
cd "$(dirname "$0")/.."

pas() { printf '\n$ %s\n' "$1"; }

pas "docker compose ps ia bot"
docker compose ps ia bot --format 'table {{.Service}}\t{{.State}}\t{{.Ports}}'

pas "docker compose exec bot: GET http://172.30.0.13:4096/api/session sense i amb contrasenya"
docker compose exec -T bot python - <<'PY'
import base64, os, urllib.error, urllib.request
url = os.environ["OPENCODE_URL"] + "/api/session"
clau = base64.b64encode(("opencode:" + os.environ["OPENCODE_SERVER_PASSWORD"]).encode()).decode()
for nom, capcaleres in (("sense contrasenya", {}), ("amb contrasenya", {"Authorization": "Basic " + clau})):
    try:
        codi = urllib.request.urlopen(urllib.request.Request(url, headers=capcaleres)).status
    except urllib.error.HTTPError as err:
        codi = err.code
    print(f"{nom}: {codi}")
PY

pas "docker compose exec ia ls -A /colla"
docker compose exec -T ia ls -A /colla

pas "docker compose exec ia touch /colla/README.md"
docker compose exec -T ia touch /colla/README.md

pas "docker compose exec ia opencode debug agents  (permisos de l'agent conserge)"
docker compose exec -T ia opencode debug agents 2>/dev/null | python3 -c '
import json, sys
for agent in json.load(sys.stdin):
    if agent["id"] == "conserge":
        model = agent.get("model") or {}
        print("model:", model.get("providerID", "?") + "/" + model.get("id", "?"))
        for p in agent["permissions"]:
            print("  %-10s %-15s %s" % (p["action"], p["resource"], p["effect"]))'

pas "docker compose logs bot | tail -3"
docker compose logs bot --no-log-prefix | tail -3
