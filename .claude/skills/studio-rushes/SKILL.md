---
name: studio-rushes
description: Monte une vidéo à partir de rushes existants (vidéos filmées, face caméra, interviews, vlogs) - transcription, coupe des silences et des ratés, recadrage vertical ou horizontal, sous-titres, musique. À utiliser quand l'utilisateur fournit des vidéos à monter.
---

# Monter des rushes

Commandes depuis la racine du dossier. `T` = `uv run --project tools python tools`.

## 1. Projet

- Nom court sans espaces, ex. `projects/vlog-paris/`. Copie les rushes dans `projects/<nom>/rushes/` : ne déplace et ne modifie jamais les originaux.
- Demande le format (vertical, horizontal ou les deux) et la langue.

## 2. Transcrire

Pour chaque rush : `T/transcribe.py projects/<nom>/rushes/<fichier> --lang fr` → `<fichier>.words.json`.

## 3. Dérusher

1. Lance `T/cut.py plan projects/<nom>/rushes/*.words.json -o projects/<nom>/edl.json` : un bloc par passage parlé, silences retirés.
2. Lis le champ `text` de chaque bloc dans `edl.json`, puis **supprime** :
   - les prises ratées (une phrase recommencée : garde la dernière version complète) ;
   - les « euh », les faux départs et les hors-sujet évidents.

   Réordonne si l'histoire le demande. Ne modifie pas `start`, `end` ni `words`.
3. Résume ton montage en quelques lignes (« j'ai gardé 9 passages sur 14, retiré 2 prises ratées… ») et **demande validation** avant le rendu.
4. Lance `T/cut.py render projects/<nom>/edl.json -o projects/<nom>/assets/edit.mp4`. Tu obtiens `edit.mp4` et `edit.mp4.words.json`, retimé pour les sous-titres.

## 4. Habiller et rendre avec `/hyperframes`

- Crée le projet HyperFrames dans `projects/<nom>/` en suivant `/hyperframes` (init, `check`, rendu).
- Place `assets/edit.mp4` en `<video>` plein cadre avec `data-has-audio="true"`, en `object-fit: cover`. Le vertical à partir d'un rush horizontal donne alors un recadrage centré. Si le sujet sort du cadre, ajuste `object-position`.
- Les sous-titres viennent de `assets/edit.mp4.words.json`. Ils sont presque indispensables en vertical.
- La musique est ajoutée seulement si l'utilisateur la veut (voir le tableau Médias de `CLAUDE.md`). Baisse son volume sous la voix avec `/hyperframes-audio`.
- Pour les deux formats, fais un rendu par format.
- Le rendu final va dans `projects/<nom>/` : donne à l'utilisateur le chemin du fichier.

Hors périmètre pour l'instant : suivi automatique du visage au recadrage, choix des plans par analyse de l'image.
