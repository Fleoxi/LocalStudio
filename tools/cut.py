"""Rough cut from transcripts: drop silences, then let Claude drop bad takes, then render.

  plan:   cut.py plan rushes/a.mp4.words.json [b.mp4.words.json ...] -o edl.json [--gap 0.7] [--pad 0.15]
          -> edl.json: [{file, start, end, text, words}] one entry per spoken block, in rush order.
          Edit it (delete entries = drop takes/flubs, reorder = reorder) before rendering.
  render: cut.py render edl.json -o edit.mp4
          -> edit.mp4 (size of the first rush, 30 fps) + edit.mp4.words.json retimed for captions.
"""
import argparse
import json
import subprocess
from pathlib import Path


def plan(words, media, gap=0.7, pad=0.15):
    """Group words into blocks split at pauses longer than `gap` seconds."""
    blocks, cur = [], []
    for w in words:
        if cur and w["start"] - cur[-1]["end"] > gap:
            blocks.append(cur)
            cur = []
        cur.append(w)
    if cur:
        blocks.append(cur)
    return [{"file": media, "start": round(max(0, b[0]["start"] - pad), 3), "end": round(b[-1]["end"] + pad, 3),
             "text": " ".join(w["text"] for w in b), "words": b} for b in blocks]


def retime(edl):
    """Words of every kept block, shifted onto the output timeline."""
    out, t = [], 0.0
    for seg in edl:
        for w in seg["words"]:
            out.append({"id": f"w{len(out)}", "text": w["text"],
                        "start": round(t + w["start"] - seg["start"], 3), "end": round(t + w["end"] - seg["start"], 3)})
        t += seg["end"] - seg["start"]
    return out


def render(edl, output):
    files = list(dict.fromkeys(s["file"] for s in edl))
    w, h = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height",
                           "-of", "csv=p=0:s=x", files[0]], capture_output=True, text=True, check=True
                          ).stdout.strip().split("x")[:2]
    parts, labels = [], ""
    for i, s in enumerate(edl):
        n = files.index(s["file"])
        parts.append(f"[{n}:v]trim={s['start']}:{s['end']},setpts=PTS-STARTPTS,fps=30,"
                     f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2,setsar=1[v{i}];"
                     f"[{n}:a]atrim={s['start']}:{s['end']},asetpts=PTS-STARTPTS,aresample=48000[a{i}]")
        labels += f"[v{i}][a{i}]"
    graph = ";".join(parts) + f";{labels}concat=n={len(edl)}:v=1:a=1[v][a]"
    cmd = ["ffmpeg", "-y", "-loglevel", "error"]
    for f in files:
        cmd += ["-i", f]
    cmd += ["-filter_complex", graph, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-crf", "18", "-preset", "fast",
            "-c:a", "aac", "-b:a", "192k", output]
    subprocess.run(cmd, check=True)
    Path(output + ".words.json").write_text(json.dumps(retime(edl), ensure_ascii=False, indent=1), encoding="utf-8")


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    sub = p.add_subparsers(dest="cmd", required=True)
    pp = sub.add_parser("plan")
    pp.add_argument("words", nargs="+")
    pp.add_argument("-o", "--output", required=True)
    pp.add_argument("--gap", type=float, default=0.7)
    pp.add_argument("--pad", type=float, default=0.15)
    pr = sub.add_parser("render")
    pr.add_argument("edl")
    pr.add_argument("-o", "--output", required=True)
    a = p.parse_args()
    if a.cmd == "plan":
        edl = []
        for f in a.words:
            media = f.removesuffix(".words.json")
            edl += plan(json.loads(Path(f).read_text(encoding="utf-8")), media, a.gap, a.pad)
        Path(a.output).write_text(json.dumps(edl, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"{len(edl)} blocks -> {a.output}")
    else:
        render(json.loads(Path(a.edl).read_text(encoding="utf-8")), a.output)
        print(f"-> {a.output}")
