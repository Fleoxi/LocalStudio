# LocalStudio

Ton studio vidéo avec Claude, **gratuit** et sur **ton PC**. Tu décris la vidéo que tu veux, Claude s'occupe du reste :

- **montage de tes vidéos** : coupe des silences et des ratés, format vertical (Reels, TikTok) ou horizontal (YouTube), sous-titres, musique ;
- **motion design** : titres animés, explainers, vidéos sans tournage ;
- **voix off** en français ou en anglais, **avec ta propre voix** si tu veux ;
- **musique générée** sur mesure, libre de droits.

Tout tourne en local avec des modèles open source : [HyperFrames](https://github.com/heygen-com/hyperframes) pour la vidéo, [Qwen3-TTS](https://github.com/QwenLM/Qwen3-TTS) pour la voix, [ACE-Step](https://github.com/ACE-Step/ACE-Step-1.5) pour la musique et Whisper pour la transcription. Aucun abonnement en plus de Claude.

## Ce qu'il te faut

- Windows 10 ou 11 (Mac et Linux arrivent plus tard).
- Environ 25 Go d'espace libre sur le disque où tu crées le dossier : tous les modèles y sont téléchargés.
- Claude Code : [l'application Claude](https://claude.ai/download), onglet **Code**.
- Recommandé : une carte graphique NVIDIA avec 6 Go de mémoire ou plus. Sans elle, ça marche quand même, mais la voix est lente et la musique vient de banques libres au lieu d'être générée.

## Installation : un seul message

1. Crée un dossier vide, par exemple `Documents\LocalStudio`.
2. Dans l'app Claude, onglet **Code**, ouvre une session dans ce dossier.
3. Colle ce message :

```
Installe LocalStudio dans ce dossier : si git n'est pas installé, installe-le avec winget (Git.Git). Clone https://github.com/Fleoxi/LocalStudio directement dans ce dossier (git clone https://github.com/Fleoxi/LocalStudio .), puis lance l'installation avec : powershell -ExecutionPolicy Bypass -File tools/setup.ps1 (en arrière-plan, ça prend 15 à 30 minutes). Explique-moi simplement le résultat, puis dis-moi d'ouvrir une nouvelle session dans ce dossier.
```

4. Accepte les demandes d'autorisation, puis attends la fin de l'installation.
5. Ouvre une **nouvelle session** dans le même dossier. C'est prêt.

## Créer une vidéo

Écris simplement ce que tu veux, par exemple :

- « J'ai mis 3 vidéos dans `projects/vlog/rushes`. Fais-en un Reel de 45 secondes avec sous-titres et une musique calme. »
- « Fais une vidéo animée de 20 secondes, en format vertical, qui présente mon appli de recettes. »
- « Clone ma voix et fais la voix off de ce texte. »

Tes vidéos sont dans `projects/`, tes voix dans `voices/`. Ces deux dossiers restent sur ton PC : ils ne sont jamais envoyés sur GitHub.

## Mettre à jour

Dis à Claude : « Mets LocalStudio à jour ». Il fera un `git pull`, puis relancera l'installation.

## Licences

Chaque modèle a sa propre licence : Qwen3-TTS est sous Apache 2.0, ACE-Step 1.5 sous MIT et HyperFrames sous Apache 2.0. Vérifie-les avant tout usage commercial.
