#!/bin/sh
# Executa totes les comprovacions i en desa la sortida a proves/.
# Després, python3 eines/actualitza-readme.py copia aquestes sortides al README.
# Ús (amb la plataforma engegada): sh eines/genera-proves.sh
cd "$(dirname "$0")/.."
mkdir -p proves
{ echo '$ python3 eines/comprova-xat.py'; python3 eines/comprova-xat.py; } > proves/ra6-xat.txt
{ echo '$ sh eines/comprova-conserge.sh'; sh eines/comprova-conserge.sh; } > proves/ra6-conserge-servidor.txt 2>&1
{ echo '$ sh eines/comprova-radio.sh'; sh eines/comprova-radio.sh; } > proves/ra7-radio.txt 2>&1
{ echo '$ sh eines/comprova-podcast.sh'; sh eines/comprova-podcast.sh; } > proves/ra8-podcast-video.txt 2>&1
echo "Sortides desades a proves/:"
ls -1 proves
