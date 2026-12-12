"""Render a voiceover from episodes/epNNN/tts.txt with Chatterbox.

Usage:
    python tools/tts.py episodes/ep001/tts.txt               # render every paragraph
    python tools/tts.py episodes/ep001/tts.txt --only 3,7    # regenerate paragraphs 3 and 7
    python tools/tts.py episodes/ep001/tts.txt --only 1 --exaggeration 0.55   # livelier hook
    python tools/tts.py episodes/ep001/tts.txt --skip-existing --out vo_test  # resume; other output folder

Paragraphs are separated by a blank line and numbered from 1.
Output: episodes/epNNN/vo/epNNN_001.wav, epNNN_002.wav, ...
"""
import argparse
import sys
import time
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# Voice reference: voice/<file>; an episode picks its file in episodes/epNNN/voice.txt (notebook A passes it as
# VOICE_REF). Default voice_reference.wav (ep001-ep008); voice_reference_man.wav from batch 2.
REF = ROOT / "voice" / (os.environ.get("VOICE_REF") or "voice_reference.wav")
MAX_CHARS = 300


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tts_file", type=Path)
    p.add_argument("--only", help="comma-separated paragraph numbers, e.g. 3,7")
    p.add_argument("--exaggeration", type=float, default=0.4)
    p.add_argument("--cfg-weight", type=float, default=0.5)
    p.add_argument("--skip-existing", action="store_true", help="skip paragraphs whose .wav exists (resume)")
    p.add_argument("--out", default="vo", help="output folder inside the episode folder (default vo)")
    args = p.parse_args()

    text = args.tts_file.read_text(encoding="utf-8")
    paragraphs = [" ".join(par.split()) for par in text.split("\n\n") if par.strip()]

    # Tags such as [CHECK] or [ON SCREEN] must never reach the voiceover.
    tagged = [i for i, par in enumerate(paragraphs, 1) if "[" in par or "]" in par]
    if tagged:
        sys.exit(f"Stopped: paragraphs {tagged} still contain [ ] tags. Clean tts.txt first.")

    for i, par in enumerate(paragraphs, 1):
        if len(par) > MAX_CHARS:
            print(f"Warning: paragraph {i} has {len(par)} characters (max ~{MAX_CHARS}).")

    selected = range(1, len(paragraphs) + 1)
    if args.only:
        selected = [int(n) for n in args.only.split(",")]
        bad = [n for n in selected if not 1 <= n <= len(paragraphs)]
        if bad:
            sys.exit(f"Paragraph numbers out of range 1-{len(paragraphs)}: {bad}")

    import torch
    import torchaudio as ta
    from chatterbox.tts import ChatterboxTTS

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Loading Chatterbox on {device}...")
    model = ChatterboxTTS.from_pretrained(device=device)

    episode = args.tts_file.resolve().parent
    out_dir = episode / args.out
    out_dir.mkdir(exist_ok=True)

    todo = [n for n in selected
            if not (args.skip_existing and (out_dir / f"{episode.name}_{n:03d}.wav").exists())]
    t0 = time.time()
    for k, n in enumerate(todo, 1):
        out = out_dir / f"{episode.name}_{n:03d}.wav"
        eta = (time.time() - t0) / (k - 1) * (len(todo) - k + 1) / 60 if k > 1 else 0
        print(f"[{n}/{len(paragraphs)}] {out.name}  ({k}/{len(todo)}, about {eta:.0f} min left)", flush=True)
        wav = model.generate(
            paragraphs[n - 1],
            audio_prompt_path=str(REF),
            exaggeration=args.exaggeration,
            cfg_weight=args.cfg_weight,
        )
        ta.save(str(out), wav, model.sr)

    print(f"Done: {len(todo)} file(s) in {out_dir}, {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
