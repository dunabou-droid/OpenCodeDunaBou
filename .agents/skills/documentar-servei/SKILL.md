---
name: documentar-servei
description: Escriu la secció del README.md d'un RA (RA6, RA7 o RA8) o d'un servei de la plataforma de la colla, amb les sortides reals de les comprovacions i consells per a l'administració. Fes-la servir quan et demanin documentar un servei, un bloc o un RA.
---

# documentar-servei

Serveix per escriure una secció del `README.md`. Cada RA té una secció pròpia.

## Què has de llegir abans

1. El change o els changes del bloc: `openspec/changes/archive/*-<change>/` i `openspec/specs/*/spec.md`.
2. Els serveis del bloc a `docker-compose.yml`.
3. Els fitxers de configuració del servei a `serveis/<servei>/`.
4. Les sortides de les comprovacions de la carpeta `proves/`.

## Normes

- Escriu en català.
- Les sortides han de ser reals, copiades com a text. Si no tens la sortida d'una comprovació, demana-la o deixa `<!-- FALTA: sortida de ... -->`. No t'inventis mai una sortida.
- Cap contrasenya, clau ni token. Si cal, escriu «la contrasenya és a `.env`».
- Cap captura de pantalla: tot en text.
- Toca només la secció que t'han demanat.

## Plantilla de la secció

````markdown
## RAn · <Títol>

> Changes: `<change-1>`, `<change-2>`

| Servei | Imatge | IP | Port |
|---|---|---|---|
| ... | ... | ... | ... |

### Com funciona
Qui envia què a qui, per quina adreça i amb quin format. Frases curtes o una llista.

### Proves
Per a cada prova: què es vol veure (una frase) i un bloc `console` amb l'ordre i la sortida real.

### Com s'hi accedeix
Passos per a qui fa servir el servei (navegador, client, reproductor, aplicació de podcasts).

### Consells per a l'administració
Entre 3 i 6 punts: seguretat, còpies de seguretat, registres (`docker compose logs <servei>`) i què fer si falla.
````
