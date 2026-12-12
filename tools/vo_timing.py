"""Beat timing from the voiceover, for batch episodes whose VO is made on Colab after the edit is written.

    python -I tools/vo_timing.py episodes/epNNN [remotion/src/epNNN/durations.json]

Reads edit/vo_map.json ([{"beat": "B1", "vo": [1, 2]}, ...]; vo = paragraph numbers of tts.txt) and
vo/durations.json ({"epNNN_001.wav": 9.6, ...}, written by notebook A). Writes vo_s into vo_map.json and, if a
second path is given, the Remotion beat lengths in frames ({"b1": 303, ...}; frames = (vo_s + 0.5 s) * 30).
Without vo/durations.json the VO length is estimated at 150 words a minute (for Remotion Studio before the VO exists).
"""
import json
import sys
from pathlib import Path

GAP, FPS, WPM = 0.5, 30, 150


def main():
    ep = Path(sys.argv[1])
    name = ep.name
    rows = json.loads((ep / "edit" / "vo_map.json").read_text(encoding="utf-8"))
    paras = [" ".join(p.split()) for p in (ep / "tts.txt").read_text(encoding="utf-8").split("\n\n") if p.strip()]
    dur_file = ep / "vo" / "durations.json"
    real = json.loads(dur_file.read_text(encoding="utf-8")) if dur_file.exists() else None
    missing = []
    for r in rows:
        total = 0.0
        for k in r["vo"]:
            key = f"{name}_{k:03d}.wav"
            if real is not None and key in real:
                total += real[key]
            else:
                if real is not None:
                    missing.append(key)
                total += len(paras[k - 1].split()) / WPM * 60
        r["vo_s"] = round(total, 2)
    if missing:
        sys.exit(f"vo/durations.json has no entry for: {', '.join(missing)}")
    (ep / "edit" / "vo_map.json").write_text(json.dumps(rows, indent=1), encoding="utf-8")
    if len(sys.argv) > 2:
        frames = {r["beat"].lower(): round((r["vo_s"] + GAP) * FPS) for r in rows}
        Path(sys.argv[2]).write_text(json.dumps(frames, indent=1) + "\n", encoding="utf-8")
    src = "vo/durations.json" if real is not None else f"estimate at {WPM} wpm"
    print(f"VO timing {name}: {len(rows)} beats, {sum(r['vo_s'] + GAP for r in rows) / 60:.2f} min ({src})")


if __name__ == "__main__":
    main()
