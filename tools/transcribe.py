"""Transcribe audio or video into word timestamps: [{id, text, start, end}] (HyperFrames captions shape).

usage: uv run --project tools python tools/transcribe.py <media> [-o out.json] [--lang fr]   (default: <media>.words.json)
"""
import argparse
import json
import os
import subprocess
from pathlib import Path

import numpy as np

# Models live next to the tools (the drive the user chose), never in C:\Users\...\.cache.
os.environ.setdefault("HF_HOME", str(Path(__file__).resolve().parent / ".models"))
import torch
from transformers import pipeline

p = argparse.ArgumentParser()
p.add_argument("media")
p.add_argument("-o", "--output")
p.add_argument("--lang", help="fr, en, ... (auto-detected if omitted)")
a = p.parse_args()

cuda = torch.cuda.is_available()
asr = pipeline(
    "automatic-speech-recognition",
    model="openai/whisper-large-v3-turbo",
    device="cuda:0" if cuda else "cpu",
    torch_dtype=torch.float16 if cuda else torch.float32,
)
gen = {"language": a.lang, "task": "transcribe"} if a.lang else {"task": "transcribe"}
# Decode ourselves: transformers' piped ffmpeg read fails on MP4/MOV files (index at the end).
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", a.media, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"],
                     capture_output=True, check=True).stdout
audio = {"raw": np.frombuffer(pcm, np.float32), "sampling_rate": 16000}
out = asr(audio, return_timestamps="word", chunk_length_s=30, batch_size=8, generate_kwargs=gen)

words = []
for c in out["chunks"]:
    start, end = c["timestamp"]
    if start is None:
        continue
    text = c["text"].strip()
    end = end if end is not None else start + 0.3
    # Whisper glues a preceding pause onto the next word; cap word length so cut.py sees the silence.
    # shortcut: length-based guess, slightly off for very slow speech; upgrade to forced alignment if cuts clip words.
    start = max(start, end - (0.2 + 0.08 * len(text)))
    words.append({"id": f"w{len(words)}", "text": text, "start": round(start, 3), "end": round(end, 3)})

dest = Path(a.output) if a.output else Path(a.media + ".words.json")  # clip.mp4.words.json: cut.py finds the media back
dest.write_text(json.dumps(words, ensure_ascii=False, indent=1), encoding="utf-8")
print(f"{len(words)} words -> {dest}")
