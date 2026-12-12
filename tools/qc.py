"""Automatic QC of a finished episode video -> qc/<beat>.jpg stills + qc/report.md.

    python -I tools/qc.py episodes/epNNN path/to/final.mp4

Checks: black frames (blackdetect), static stretches longer than 8 s (freezedetect), audio clipping (peak above
-0.5 dBFS) and integrated loudness, plus the visual split (video / still / 2D) from edit/plan.json against
niche/NICHE.md (video >= 50%, stills <= 15%, never two stills in a row). One still per beat, from the middle of the beat.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

GAP = 0.5   # same as rough_cut.py


def ff(*args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *map(str, args)], capture_output=True, text=True).stderr


def main():
    ep, video = Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve()
    qc = ep / "qc"
    qc.mkdir(exist_ok=True)
    vo_map = json.loads((ep / "edit" / "vo_map.json").read_text(encoding="utf-8"))
    plan = json.loads((ep / "edit" / "plan.json").read_text(encoding="utf-8"))
    lines, problems = [f"# QC {ep.name}: {video.name}", ""], []

    # one still per beat
    t, kinds = 0.0, {"video": 0.0, "still": 0.0, "2d": 0.0}
    prev_still = False
    raw = ep / "footage" / "raw"
    for row in vo_map:
        b, d = row["beat"], row["vo_s"] + GAP
        ff("-y", "-loglevel", "error", "-ss", f"{t + d / 2:.2f}", "-i", video, "-frames:v", "1", "-q:v", "4",
           "-vf", "scale=960:-2", qc / f"{b}.jpg")
        vs = plan.get(b, {}).get("v") or []
        for v in vs:
            k = "2d" if v.startswith("r:") or v.startswith("ph:") else ("still" if (raw / f"{v}.jpg").exists() else "video")
            kinds[k] += d / len(vs)
        is_still = bool(vs) and all((raw / f"{v}.jpg").exists() for v in vs)
        if is_still and prev_still:
            problems.append(f"two stills in a row at {b}")
        prev_still = is_still
        t += d

    black = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", ff("-i", video, "-vf", "blackdetect=d=0.4:pix_th=0.08:pic_th=0.995",
                                                                      "-an", "-f", "null", "-"))
    freeze = re.findall(r"freeze_duration: ([\d.]+)", ff("-i", video, "-vf", "freezedetect=n=0.003:d=8", "-an", "-f", "null", "-"))
    loud = ff("-i", video, "-af", "ebur128=peak=true", "-vn", "-f", "null", "-")
    lufs = (re.findall(r"I:\s+(-?[\d.]+) LUFS", loud) or ["?"])[-1]
    peak = (re.findall(r"Peak:\s+(-?[\d.]+) dBFS", loud) or ["?"])[-1]

    total = sum(kinds.values()) or 1
    split = {k: v / total for k, v in kinds.items()}
    if split["video"] < 0.5:
        problems.append(f"video share {split['video']:.0%} < 50%")
    if split["still"] > 0.15:
        problems.append(f"still share {split['still']:.0%} > 15%")
    for s, e in black:
        problems.append(f"black frames {float(s):.1f}-{float(e):.1f} s")
    for d in freeze:
        problems.append(f"static picture {float(d):.1f} s (> 8 s)")
    if peak != "?" and float(peak) > -0.5:
        problems.append(f"audio peak {peak} dBFS (clipping risk)")

    lines += [f"- loudness: {lufs} LUFS (target -14), true peak {peak} dBFS",
              f"- visual split: video {split['video']:.0%}, stills {split['still']:.0%}, 2D {split['2d']:.0%}",
              f"- stills per beat: {len(vo_map)} in qc/", "", "## Problems", ""]
    lines += [f"- {p}" for p in problems] or ["- none"]
    (qc / "report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
