#!/usr/bin/env python3
"""Copia les sortides de proves/ dins del README.md.

Al README, cada bloc de sortida va entre dos comentaris:
    <!-- proves/ra6-xat.txt -->
    ```console
    ...
    ```
    <!-- fi -->
L'script substitueix el que hi ha entre els dos comentaris pel contingut del fitxer.
Ús: python3 eines/actualitza-readme.py
"""
import re
from pathlib import Path

ARREL = Path(__file__).resolve().parent.parent
readme = (ARREL / "README.md").read_text(encoding="utf-8")


def substitueix(m):
    nom = m.group(1)
    fitxer = ARREL / nom
    if not fitxer.exists():
        print(f"no existeix {nom}: el deixo com estava")
        return m.group(0)
    text = fitxer.read_text(encoding="utf-8").rstrip()
    print(f"actualitzat: {nom}")
    return f"<!-- {nom} -->\n```console\n{text}\n```\n<!-- fi -->"


nou = re.sub(r"<!-- (proves/[\w.-]+) -->.*?<!-- fi -->", substitueix, readme, flags=re.S)
(ARREL / "README.md").write_text(nou, encoding="utf-8")
