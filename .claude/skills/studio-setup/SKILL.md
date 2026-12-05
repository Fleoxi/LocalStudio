---
name: studio-setup
description: Installe, vérifie ou répare LocalStudio (outils vidéo, voix, musique, transcription, HyperFrames) sur Windows. À utiliser au premier lancement, quand l'utilisateur dit "installe", "ça ne marche pas", ou qu'un outil de tools/ échoue.
---

# Installer ou réparer LocalStudio

1. Diagnostic : `powershell -ExecutionPolicy Bypass -File tools/setup.ps1 -Check`
2. S'il manque quelque chose : préviens que l'installation télécharge environ 15 Go et peut prendre 15 à 30 minutes, puis lance `powershell -ExecutionPolicy Bypass -File tools/setup.ps1` **en arrière-plan**. Le script peut être relancé sans risque.
3. Relis le diagnostic final et explique-le simplement :
   - **Pas de GPU NVIDIA** : tout fonctionne, mais la voix est lente et la musique vient de banques libres au lieu d'être générée.
   - `winget` absent ou bloqué : demande à l'utilisateur d'installer « App Installer » depuis le Microsoft Store, puis relance.
4. Si les skills HyperFrames viennent d'être installés, dis à l'utilisateur d'**ouvrir une nouvelle session** dans ce dossier pour qu'ils soient chargés.
5. Propose un premier essai : « Dis-moi : fais une vidéo de 10 secondes qui présente LocalStudio. »

## Réparer un outil

- Erreur Python dans `tools/` : `uv sync --project tools` (ou `--project tools/.acestep` pour la musique), puis réessaie.
- `CUDA out of memory` : ferme les autres applis gourmandes (jeux, navigateur chargé), puis réessaie. Pour la musique, réduis la durée et boucle la piste.
- Mac et Linux ne sont pas encore pris en charge par `setup.ps1` : dis-le honnêtement.
