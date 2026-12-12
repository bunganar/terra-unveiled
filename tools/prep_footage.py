"""Turn downloaded footage into the per-episode clips rough_cut.py reads (footage/raw/<ID>.mp4 | .jpg).

    python -I tools/prep_footage.py episodes/epNNN

Sources: library/footage/<episode>/<ID>.* as written by download_footage.py (LIBRARY_ROOT overrides the root).
- Video up to 3 min: whole clip -> footage/raw/<ID>.mp4 (1920x1080 fill, 30 fps, no audio, x264).
- Longer video (archive films): only the rows of the "Cuts" table in sources.md:
      | Clip | Source | Start | Length | Beats |
      | N02a | N02    | 21:02 | 20     | B6    |
- Stills -> footage/raw/<ID>.jpg (at least 1920 px wide).
- Music (rows M01, M02... with an .mp3 link) -> music/<ID>.mp3 in the episode (edit/music.json uses "music/M01.mp3").
Existing outputs are skipped.
Downloads are untrusted data: they are only decoded by ffmpeg here.
"""
import os
import re
import shutil
import subprocess
import tempfile
import sys
from pathlib import Path

ROOT = Path(os.environ.get("LIBRARY_ROOT") or Path(__file__).resolve().parent.parent)
VIDEO = (".mp4", ".mov", ".mpeg", ".mpg", ".webm", ".ogv", ".ogg")
STILL = (".jpg", ".jpeg", ".png", ".tif", ".tiff")
AUDIO = (".mp3",)
FIT = "scale=1920:1080:force_original_aspect_ratio=increase,crop=1920:1080,fps=30,format=yuv420p"


def secs(t):
    parts = [float(x) for x in t.split(":")]
    return sum(v * 60 ** i for i, v in enumerate(reversed(parts)))


def duration(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def ffmpeg(*args):
    r = subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *map(str, args)], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(r.stderr[-800:])


def encode(out, *args):
    """ffmpeg to the local disk, then one copy to `out`: writing frame by frame to a Drive folder (Colab) is slow."""
    tmp = Path(tempfile.gettempdir()) / f"prep_{out.name}"
    ffmpeg(*args, tmp)
    drop_black(tmp)
    shutil.copyfile(tmp, out)
    tmp.unlink()


def drop_black(clip):
    """Cut out black stretches of 0.2 s or more (fades and gaps between shots in B-roll reels), so a beat never
    shows black. The clip gets shorter; rough_cut.py loops a clip that is shorter than its beat."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(clip), "-vf", "blackdetect=d=0.2:pix_th=0.10", "-an",
                        "-f", "null", "-"], capture_output=True, text=True).stderr
    spans = [(float(a), float(b)) for a, b in re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", r)]
    dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                str(clip)], capture_output=True, text=True).stdout or 0)
    if not spans or sum(b - a for a, b in spans) > 0.5 * dur:   # a dark night shot is not a gap: keep it whole
        return
    keep = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in spans)
    fixed = clip.with_name("nb_" + clip.name)
    ffmpeg("-i", clip, "-vf", f"select='not({keep})',setpts=N/FRAME_RATE/TB", "-an", "-c:v", "libx264",
           "-preset", "veryfast", "-crf", "20", fixed)
    fixed.replace(clip)
    print(f"{clip.name}: removed black {', '.join(f'{a:.1f}-{b:.1f}s' for a, b in spans)}")


def main():
    ep = Path(sys.argv[1]).resolve()
    md = (ep / "sources.md").read_text(encoding="utf-8")
    raw = ep / "footage" / "raw"
    raw.mkdir(parents=True, exist_ok=True)
    lib = ROOT / "library" / "footage" / ep.name   # download_footage.py default category = episode (IDs repeat across episodes)
    files = {p.stem: p for p in lib.glob("*") if p.suffix.lower() in VIDEO + STILL + AUDIO}
    ids = sorted(set(re.findall(r"^\| ([A-Z]{1,2}\d{2,3}) \|", md, re.M)))
    cuts = re.findall(r"^\| ([A-Z]{1,2}\d{2,3}[a-z]) \| ([A-Z]{1,2}\d{2,3}) \| ([\d:.]+) \| ([\d.]+) \|", md, re.M)
    venc = ["-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "20"]
    done, failed = 0, []
    for fid in ids:
        src = files.get(fid)
        if not src:
            failed.append((fid, "not downloaded"))
            continue
        try:
            if src.suffix.lower() in AUDIO:
                out = ep / "music" / f"{fid}.mp3"
                if not out.exists():
                    out.parent.mkdir(exist_ok=True)
                    out.write_bytes(src.read_bytes())
                    done += 1
            elif src.suffix.lower() in STILL:
                out = raw / f"{fid}.jpg"
                if not out.exists():
                    ffmpeg("-i", src, "-vf", "scale='max(1920,iw)':-2", "-q:v", "2", out)
                    done += 1
            elif duration(src) <= 180:
                out = raw / f"{fid}.mp4"
                if not out.exists():
                    encode(out, "-i", src, "-vf", FIT, *venc)
                    done += 1
        except Exception as e:
            failed.append((fid, str(e)[:200]))
    for clip, fid, start, length in cuts:
        out, src = raw / f"{clip}.mp4", files.get(fid)
        if out.exists():
            continue
        if not src:
            failed.append((clip, f"source {fid} not downloaded"))
            continue
        try:
            encode(out, "-ss", secs(start), "-t", length, "-i", src, "-vf", FIT, *venc)
            done += 1
        except Exception as e:
            failed.append((clip, str(e)[:200]))
    print(f"{done} clip(s) written to {raw}")
    for fid, err in failed:
        print(f"FAIL {fid}: {err}")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
