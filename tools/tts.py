"""Voice-over with Qwen3-TTS (FR, EN and 8 more languages).

  Cloned or saved voice:  tts.py "Texte" -o out.wav --voice julien
  Voice from description: tts.py "Texte" -o out.wav --design "deep, calm male voice"  (describe in English)
  Save a voice:           tts.py --save-voice julien --ref take.wav [--ref-text "..."]
                          tts.py --save-voice narratrice --design "..."   (designs a sample, keeps it)

Text may be a .txt path. A voice lives in voices/<name>/ref.wav + ref.txt.
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

# Models live next to the tools (the drive the user chose), never in C:\Users\...\.cache.
os.environ.setdefault("HF_HOME", str(Path(__file__).resolve().parent / ".models"))
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

ROOT = Path(__file__).resolve().parent.parent
VOICES = ROOT / "voices"
LANGS = {"fr": "French", "en": "English"}
SAMPLE = {"French": "Bonjour, je suis ravie de vous présenter ce projet. Prenons quelques minutes pour en découvrir l'essentiel.",
          "English": "Hello, I'm glad to walk you through this project. Let's take a few minutes to look at what matters."}

p = argparse.ArgumentParser()
p.add_argument("text", nargs="?")
p.add_argument("-o", "--output")
p.add_argument("--voice")
p.add_argument("--design")
p.add_argument("--lang", default="fr", help="fr or en (any Qwen3-TTS language name also works)")
p.add_argument("--save-voice")
p.add_argument("--ref")
p.add_argument("--ref-text")
a = p.parse_args()
lang = LANGS.get(a.lang, a.lang)

cuda = torch.cuda.is_available()
# shortcut: CPU runs the same 1.7B models in fp32, slow but works; add a lighter engine if non-GPU users complain.
opts = dict(device_map="cuda:0" if cuda else "cpu", dtype=torch.bfloat16 if cuda else torch.float32)


def load(kind):
    return Qwen3TTSModel.from_pretrained(f"Qwen/Qwen3-TTS-12Hz-1.7B-{kind}", **opts)


def design(text, out):
    # Without an explicit native-accent clause the designed voice drifts to an English accent in French.
    instruct = f"{a.design}. Native {lang} speaker with a natural {lang} accent, no foreign accent."
    wavs, sr = load("VoiceDesign").generate_voice_design(text=text, language=lang, instruct=instruct)
    sf.write(out, wavs[0], sr)


if a.save_voice:
    d = VOICES / a.save_voice
    d.mkdir(parents=True, exist_ok=True)
    if a.design:
        design(SAMPLE.get(lang, SAMPLE["English"]), d / "ref.wav")
        (d / "ref.txt").write_text(SAMPLE.get(lang, SAMPLE["English"]), encoding="utf-8")
    elif a.ref:
        # 24 kHz mono, first 15 s: what the cloner wants, whatever the recorder produced.
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", a.ref, "-t", "15", "-ac", "1", "-ar", "24000",
                        str(d / "ref.wav")], check=True)
        if a.ref_text:
            (d / "ref.txt").write_text(a.ref_text, encoding="utf-8")
        else:
            subprocess.run([sys.executable, str(Path(__file__).parent / "transcribe.py"), str(d / "ref.wav"),
                            "-o", str(d / "ref.words.json"), "--lang", a.lang], check=True)
            words = json.loads((d / "ref.words.json").read_text(encoding="utf-8"))
            (d / "ref.txt").write_text(" ".join(w["text"] for w in words), encoding="utf-8")
    else:
        sys.exit("--save-voice needs --ref <recording> or --design <description>")
    print(f"voice saved -> {d}")
    sys.exit(0)

if not a.text or not a.output:
    sys.exit("usage: tts.py <text|file.txt> -o out.wav (--voice NAME | --design DESC)")
text = Path(a.text).read_text(encoding="utf-8") if a.text.endswith(".txt") and Path(a.text).exists() else a.text

if a.voice:
    d = VOICES / a.voice
    if not (d / "ref.wav").exists():
        sys.exit(f"unknown voice '{a.voice}': available = {[v.name for v in VOICES.iterdir() if v.is_dir()]}")
    wavs, sr = load("Base").generate_voice_clone(text=text, language=lang, ref_audio=str(d / "ref.wav"),
                                                 ref_text=(d / "ref.txt").read_text(encoding="utf-8"))
    sf.write(a.output, wavs[0], sr)
elif a.design:
    design(text, a.output)
else:
    sys.exit("choose --voice NAME or --design DESC")
print(f"-> {a.output}")
