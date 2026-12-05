"""Instrumental background music with ACE-Step 1.5 (DiT only, no LM: fits 6 GB+ GPUs).

usage: uv run --project tools/.acestep python tools/music.py "calm lo-fi piano, warm" -d 60 -o bgm.wav
"""
import argparse
import shutil
import sys
from pathlib import Path

from acestep.handler import AceStepHandler
from acestep.inference import GenerationConfig, GenerationParams, generate_music

ACE = Path(__file__).resolve().parent / ".acestep"

p = argparse.ArgumentParser()
p.add_argument("caption", help="style, mood, instruments (English works best)")
p.add_argument("-d", "--duration", type=float, default=30)
p.add_argument("--bpm", type=int)
p.add_argument("-o", "--output", required=True)
a = p.parse_args()

dit = AceStepHandler()
dit.initialize_service(project_root=str(ACE), config_path="acestep-v15-turbo", device="cuda")
params = GenerationParams(task_type="text2music", caption=a.caption, lyrics="[Instrumental]", instrumental=True,
                          duration=a.duration, bpm=a.bpm, thinking=False,
                          use_cot_caption=False, use_cot_language=False, use_cot_metas=False)
out_dir = Path(a.output).resolve().parent
r = generate_music(dit, None, params, GenerationConfig(batch_size=1, audio_format="wav"), save_dir=str(out_dir))
if not r.success:
    sys.exit(f"music failed: {r.error}")
shutil.move(r.audios[0]["path"], a.output)
print(f"-> {a.output}")
