---
name: studio-voice
description: Voix off locale et gratuite en français ou anglais - cloner la voix de l'utilisateur, créer une voix à partir d'une description, générer une narration. À utiliser pour "ma voix", "clone ma voix", "une voix off", "une narratrice".
---

# Voix

`T` = `uv run --project tools python tools`. Les voix sont stockées dans `voices/<nom>/`. Liste-les avant d'en créer une.

## Cloner la voix de l'utilisateur

1. Demande un enregistrement de **10 à 15 secondes** : voix naturelle, pièce calme, sans musique. L'appli « Enregistreur audio » de Windows ou un téléphone suffit. Fais-le déposer dans `voices/`.
2. Lance `T/tts.py --save-voice <prenom> --ref voices/<fichier> --lang fr`. Le script transcrit l'extrait tout seul.
3. Fais un essai court et fais-le écouter avant toute longue narration.

Clone uniquement la voix de l'utilisateur, ou celle d'une personne qui a donné son accord. Refuse de cloner une personnalité ou un tiers sans son accord.

## Créer une voix sans enregistrement

`T/tts.py --save-voice narratrice --design "a woman in her thirties, warm and calm voice, steady pace" --lang fr`

**Écris toujours la description en anglais.** Le script ajoute lui-même « locuteur natif, sans accent étranger » dans la langue choisie. Une description écrite en français donnait un accent anglais.
La voix est figée dans `voices/narratrice/` : elle restera identique d'une vidéo à l'autre.

## Générer une narration

`T/tts.py projects/<nom>/script.txt -o projects/<nom>/assets/voice.wav --voice <nom> --lang fr`

- Au-delà d'environ 1 minute, découpe le texte par scène ou par paragraphe : un fichier par scène. Ça stabilise la voix et permet de refaire un seul passage.
- Pour caler les sous-titres sur la voix : `T/transcribe.py projects/<nom>/assets/voice.wav --lang fr`.
- **Vérifie la prononciation en transcrivant chaque réplique** et compare au script. Les sigles et les noms de marque sont souvent mal lus (« FiveM » devenait « 5 a.m. », « Cfx.re » devenait « cfx ree »). Corrige en écrivant le mot comme il se prononce (« Five-M ») ou en reformulant, puis régénère seulement cette réplique.
- Vérifie le rendu avec `earshot` s'il est disponible (`describe`, `measure`). Tu ne peux pas écouter toi-même.
