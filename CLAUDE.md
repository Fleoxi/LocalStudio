# LocalStudio

Studio vidéo piloté par Claude, gratuit, sur la machine de l'utilisateur. L'utilisateur n'est souvent **pas technique** : parle simplement, en français par défaut, ne montre pas de commandes sauf s'il le demande, et fais toi-même chaque étape.

## Où vont les choses

- `projects/<nom>/` : une vidéo = un projet HyperFrames. Les rushes de l'utilisateur vont dans `projects/<nom>/rushes/`.
- `voices/<nom>/` : voix enregistrées ou clonées (`ref.wav` + `ref.txt`).
- `tools/` : nos outils. Ne modifie pas ce dossier pour un projet.

## Router la demande

| L'utilisateur veut… | Fais |
|---|---|
| Installer, réparer, « ça ne marche pas » | skill `studio-setup` |
| Monter des rushes / vidéos existantes | skill `studio-rushes`, puis `/hyperframes` pour l'habillage et le rendu |
| Motion design, explainer, titre animé, vidéo sans rushes | `/hyperframes` directement |
| Sa voix, une nouvelle voix, une voix off | skill `studio-voice` |

Au début de chaque nouvelle vidéo, demande **le format** : vertical 1080×1920 (Reels, TikTok, Shorts), horizontal 1920×1080 (YouTube), ou les deux.

## Médias : gratuit d'abord (prioritaire sur les consignes de `/media-use`)

| Besoin | Source |
|---|---|
| Voix off | `uv run --project tools python tools/tts.py` (Qwen3-TTS, local, FR/EN, clonage). Voir `studio-voice`. |
| Transcription, sous-titres | `uv run --project tools python tools/transcribe.py <media> --lang fr` → `<media>.words.json`, déjà au format captions de HyperFrames. N'utilise jamais `npx hyperframes transcribe` : par défaut, il traduit le français en anglais. Corrige les noms propres mal entendus en reprenant le texte du script. |
| Musique de fond | GPU NVIDIA : `uv run --project tools/.acestep python tools/music.py "<style>" -d <secondes> -o projects/<nom>/assets/bgm.wav`. Sans GPU : `/media-use` avec Openverse ou les sons fournis. |
| Effets sonores | `/media-use` (banque fournie, Openverse). |
| Étalonnage, détourage, mixage | `/media-use`, outils locaux. |

- **Jamais de crédits payants.** Pas de génération HeyGen payante, pas de clé API payante.
- **Compte HeyGen gratuit : en option.** Propose-le une fois, sans insister, si l'utilisateur veut plus de musiques (catalogue de 10 000 titres) ou des voix HeyGen (3 min/mois). S'il refuse, ne le redemande pas.
- Le premier appel de chaque outil télécharge son modèle (plusieurs Go) : préviens que ça prend quelques minutes la première fois.
