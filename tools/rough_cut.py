"""Rough cut: voiceover + visuals per beat -> one MP4 (1920x1080, 30 fps).

    python tools/rough_cut.py episodes/ep001            # build all segments, then the full cut
    python tools/rough_cut.py episodes/ep001 B12 B13     # rebuild only these segments, then the full cut

Inputs in the episode folder:
  edit/vo_map.json   [{"beat": "B1", "vo": [1], "vo_s": 7.3}, ...]   (vo = paragraph numbers -> vo/epNNN_###.wav)
  edit/plan.json     {"B1": {"v": ["S37"], "text": ["lower", "Label", "sub"]}, ...}
      v: visuals shown one after another, time split evenly:
         "S12"          -> footage/proc/S12.jpg if present, else footage/raw/S12.jpg|.mp4
                           (stills get a slow push-in, video is cropped to fill)
         "r:renders/x.mp4" -> a finished 3D/Remotion clip (slowed down to at most 1.6x, then holds last frame)
         "r:renders/x.mp4@12.5" -> same clip from 12.5 s (a render shared by several beats; no slow-down)
         "ph:words"     -> placeholder card (missing footage / missing 3D shot)
      cta (optional): 1 = subscribe banner over this beat (tools/assets/subscribe_cta.webm + click.wav)
      text (optional): ["lower", label, sub] lower third | ["date", text] | ["title", text] | ["quote", text, who]
  edit/music.json    optional: [{"from": "B1", "file": "music/x.mp3", "db": -24}, ...] music bed, one cue per act,
                     looped to the next cue, 3 s crossfades, ducked under the voiceover.
Output: edit/segs/<beat>.mp4, edit/<episode>_roughcut.mp4 (audio normalised to -14 LUFS). Nothing is uploaded.

Colab notebook B (environment variables; the laptop default is unchanged):
  RESUME=1         keep existing segments (default: rebuild all, or only the beats named on the command line)
  CHUNK_DIR=path   group consecutive beats into ~60 s chunks (chunk_NN.mp4 + chunks.json); existing chunks are kept
  REVISI="01:20,03:05"  delete the chunks covering those times (and their segments) so they are rebuilt
  FINAL=path       final output instead of edit/<episode>_roughcut.mp4 (built from the chunks when CHUNK_DIR is set)
"""
import json
import os
import subprocess
import sys
from pathlib import Path

EP = Path(sys.argv[1]).resolve()
ONLY = set(sys.argv[2:])
NAME = EP.name
W, H, FPS = 1920, 1080, 30
GAP = 0.5                                   # silence after each beat's voiceover
SEGS = EP / "edit" / "segs"
TXT = EP / "edit" / "txt"
SEGS.mkdir(parents=True, exist_ok=True)
TXT.mkdir(parents=True, exist_ok=True)
if Path("C:/Windows/Fonts/segoeui.ttf").exists():
    BOLD, REG = "C\\:/Windows/Fonts/segoeuib.ttf", "C\\:/Windows/Fonts/segoeui.ttf"
else:  # Linux (Colab notebook B): Liberation Sans, same metrics family as Arial
    BOLD = "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"
    REG = "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"
TEAL, SEPIA = "0x35d6d0", "0xc9a26b"
ASSETS = Path(__file__).resolve().parent / "assets"
CTA_WEBM, CTA_CLICK = ASSETS / "subscribe_cta.webm", ASSETS / "click.wav"   # beats with "cta": 1 in plan.json ([CTA] in script.md)
CTA_AT, CTA_CLICKS = 0.6, [1.4, 2.4]   # banner start in the beat; click times inside the banner (SubscribeCTA.tsx CLICKS)

# Video encoder for segments: NVENC on the GPU when ffmpeg has it (about 4x faster than x264 on the GTX 1650),
# x264 otherwise. ROUGHCUT_CPU=1 forces x264, e.g. to patch an episode whose segments were all built with x264
# (the final cut joins segments with stream copy, so keep one encoder per episode).
_HAS_NVENC = "h264_nvenc" in subprocess.run(["ffmpeg", "-hide_banner", "-encoders"], capture_output=True, text=True).stdout
if _HAS_NVENC and os.environ.get("ROUGHCUT_CPU") != "1":
    VENC = ["-c:v", "h264_nvenc", "-preset", "p5", "-tune", "hq", "-rc", "vbr", "-cq", "23", "-b:v", "0",
            "-maxrate", "16M", "-bufsize", "32M", "-pix_fmt", "yuv420p"]
else:
    VENC = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20", "-pix_fmt", "yuv420p"]


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"ffmpeg failed: {' '.join(map(str, cmd))[:300]}\n{r.stderr[-1500:]}")


def probe(p):
    return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration",
                                          "-of", "csv=p=0", str(p)]).strip() or 0)


def tfile(key, s):
    p = TXT / f"{key}.txt"
    p.write_text(s, encoding="utf-8")
    return str(p).replace("\\", "/").replace(":", "\\:")


def fade_alpha(t0):
    return f"alpha='min(1,max(0,(t-{t0})/0.5))'"


def overlay_filter(beat, text, dur):
    """drawtext/drawbox chain for the beat's on-screen text (series style: white bold, lighter sub, teal rule)."""
    if not text:
        return ""
    kind, a = text[0], text[1]
    b = text[2] if len(text) > 2 else ""
    t0 = 0.6
    en = f"enable='gte(t,{t0})'"
    f = []
    if kind == "lower":
        f.append(f"drawbox=x=0:y=ih-300:w=iw:h=300:color=black@0.35:t=fill:{en}")
        f.append(f"drawtext=expansion=none:shadowcolor=black@0.7:shadowx=2:shadowy=2:fontfile='{BOLD}':textfile='{tfile(beat + '_a', a)}':fontsize=46:fontcolor=white:x=96:y=h-236:{fade_alpha(t0)}")
        f.append(f"drawbox=x=96:y=ih-170:w=120:h=3:color={TEAL}:t=fill:{en}")
        if b:
            f.append(f"drawtext=expansion=none:shadowcolor=black@0.7:shadowx=2:shadowy=2:fontfile='{REG}':textfile='{tfile(beat + '_b', b)}':fontsize=32:fontcolor=white@0.7:x=96:y=h-150:{fade_alpha(t0)}")
    elif kind == "date":
        f.append(f"drawbox=x=0:y=50:w=iw:h=150:color=black@0.45:t=fill:{en}")
        f.append(f"drawtext=expansion=none:shadowcolor=black@0.7:shadowx=2:shadowy=2:fontfile='{BOLD}':textfile='{tfile(beat + '_a', a)}':fontsize=64:fontcolor={SEPIA}:x=96:y=84:{fade_alpha(t0)}")
        f.append(f"drawbox=x=96:y=170:w=120:h=3:color={SEPIA}:t=fill:{en}")
    elif kind == "title":
        f.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.45:t=fill:{en}")
        f.append(f"drawtext=expansion=none:shadowcolor=black@0.7:shadowx=2:shadowy=2:fontfile='{BOLD}':textfile='{tfile(beat + '_a', a)}':fontsize=96:fontcolor=white:x=(w-tw)/2:y=(h-th)/2:{fade_alpha(t0)}")
    elif kind == "quote":
        f.append(f"drawbox=x=0:y=0:w=iw:h=ih:color=black@0.6:t=fill:{en}")
        f.append(f"drawtext=expansion=none:shadowcolor=black@0.7:shadowx=2:shadowy=2:fontfile='{BOLD}':textfile='{tfile(beat + '_a', a)}':fontsize=50:fontcolor=white:x=(w-tw)/2:y=h/2+20-th:line_spacing=14:{fade_alpha(t0)}")
        f.append(f"drawbox=x=(iw-120)/2:y=ih/2+60:w=120:h=3:color={SEPIA}:t=fill:{en}")
        f.append(f"drawtext=expansion=none:shadowcolor=black@0.7:shadowx=2:shadowy=2:fontfile='{REG}':textfile='{tfile(beat + '_b', b)}':fontsize=32:fontcolor=white@0.7:x=(w-tw)/2:y=h/2+90:{fade_alpha(t0)}")
    return ",".join(f)


def visual_input(v, dur, idx, beat):
    """Returns (input args, filter producing [v{idx}] at WxH, FPS, exactly dur seconds)."""
    fit = f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1,fps={FPS}"
    end = f"trim=duration={dur:.3f},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[v{idx}]"
    if v.startswith("ph:"):
        msg = tfile(f"{beat}_ph{idx}", v[3:])
        return (["-f", "lavfi", "-i", f"color=c=0x0d1117:s={W}x{H}:r={FPS}:d={dur:.3f}"],
                f"[{idx}:v]drawtext=expansion=none:shadowcolor=black@0.7:shadowx=2:shadowy=2:fontfile='{BOLD}':textfile='{msg}':fontsize=44:fontcolor=white@0.55:"
                f"x=(w-tw)/2:y=(h-th)/2,{end}")
    if v.startswith("r:"):
        # "r:renders/x.mp4@12.5" starts 12.5 s into the clip (one render shared by several beats), no slow-down
        rel, _, off = v[2:].partition("@")
        p = EP / rel
        off = float(off or 0)
        n = probe(p) - off
        k = 1.0 if off else (min(1.6, max(1.0, dur / n)) if n else 1.0)
        hold = max(0.0, dur - n * k) + 0.1
        return ((["-ss", f"{off:.3f}"] if off else []) + ["-i", str(p)],
                f"[{idx}:v]{fit},setpts={k:.4f}*PTS,tpad=stop_mode=clone:stop_duration={hold:.3f},{end}")
    raw = EP / "footage" / "raw"
    jpg, mp4 = raw / f"{v}.jpg", raw / f"{v}.mp4"
    if (EP / "footage" / "proc" / f"{v}.jpg").exists():      # cropped/cleaned copy wins
        jpg = EP / "footage" / "proc" / f"{v}.jpg"
    if jpg.exists():
        n = int(dur * FPS) + 2
        # fit inside a blurred, darkened copy of itself (keeps portraits whole), then a slow push-in
        return (["-loop", "1", "-framerate", str(FPS), "-t", f"{dur + 0.2:.3f}", "-i", str(jpg)],
                f"[{idx}:v]scale=3840:2160:force_original_aspect_ratio=decrease,setsar=1,split[f{idx}][g{idx}];"
                f"[g{idx}]scale=480:270:force_original_aspect_ratio=increase,crop=480:270,boxblur=20,eq=brightness=-0.25,scale=3840:2160[bg{idx}];"
                f"[bg{idx}][f{idx}]overlay=(W-w)/2:(H-h)/2,"
                f"zoompan=z='1+0.06*on/{n}':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s={W}x{H}:fps={FPS},{end}")
    if mp4.exists():
        n = probe(mp4)
        start = (0.15 + 0.6 * ((sum(map(ord, beat)) % 97) / 97.0)) * max(0.0, n - dur)   # skip titles, vary by beat
        return (["-ss", f"{start:.2f}", "-stream_loop", "-1", "-i", str(mp4)], f"[{idx}:v]{fit},{end}")
    return visual_input(f"ph:[{v} not downloaded]", dur, idx, beat)


def build(beat, vo, vo_s, spec):
    dur = vo_s + GAP
    vs = spec.get("v") or [f"ph:{beat}"]
    part = dur / len(vs)
    args, chains = [], []
    for i, v in enumerate(vs):
        a, ch = visual_input(v, part + (0.05 if i < len(vs) - 1 else 0), i, beat)
        args += a
        chains.append(ch)
    cat = "".join(f"[v{i}]" for i in range(len(vs)))
    ov = overlay_filter(beat, spec.get("text"), dur)
    cta = bool(spec.get("cta")) and CTA_WEBM.exists()
    chains.append(f"{cat}concat=n={len(vs)}:v=1:a=0" + (f",{ov}" if ov else "")
                  + ("" if "@" in vs[0] else ",fade=t=in:st=0:d=0.25")   # no fade inside a continuing render
                  + f",trim=duration={dur:.3f}" + ("[vbase]" if cta else "[vout]"))
    a0 = len(vs)
    for k in vo:
        args += ["-i", str(EP / "vo" / f"{NAME}_{k:03d}.wav")]
    acat = "".join(f"[{a0 + j}:a]" for j in range(len(vo)))
    chains.append(f"{acat}concat=n={len(vo)}:v=0:a=1,aresample=48000,aformat=channel_layouts=stereo,"
                  f"apad=whole_dur={dur:.3f}" + ("[vo]" if cta else "[aout]"))
    if cta:   # subscribe banner (tools/assets, from remotion/src/templates/SubscribeCTA.tsx) + mouse clicks
        c = a0 + len(vo)
        args += ["-c:v", "libvpx", "-i", str(CTA_WEBM), "-i", str(CTA_CLICK)]
        chains.append(f"[{c}:v]format=yuva420p,setpts=PTS-STARTPTS+{CTA_AT}/TB[cta];"
                      f"[vbase][cta]overlay=x=60:y=H-h-70:eof_action=pass,format=yuv420p[vout]")
        ks = "".join(f"[k{i}]" for i in range(len(CTA_CLICKS)))
        chains.append(f"[{c + 1}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.5,asplit={len(CTA_CLICKS)}{ks};"
                      + ";".join(f"[k{i}]adelay={int((CTA_AT + t) * 1000)}:all=1[kd{i}]" for i, t in enumerate(CTA_CLICKS))
                      + f";[vo]{''.join(f'[kd{i}]' for i in range(len(CTA_CLICKS)))}amix=inputs={1 + len(CTA_CLICKS)}:normalize=0:duration=first[aout]")
        if dur < CTA_AT + 5:
            print(f"WARN {beat}: beat {dur:.1f}s is shorter than the subscribe banner ({CTA_AT + 5:.1f}s)", flush=True)
    out = SEGS / f"{beat}.mp4"
    run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", ";".join(chains),
         "-map", "[vout]", "-map", "[aout]", "-t", f"{dur:.3f}", "-r", str(FPS),
         *VENC,
         "-c:a", "aac", "-b:a", "192k", str(out)])
    return out


def chunk_plan(vo_map):
    """Consecutive beats grouped into chunks of about 60 s (beat length = vo_s + GAP, as built)."""
    chunks, cur, t, t0 = [], [], 0.0, 0.0
    for row in vo_map:
        cur.append(row["beat"])
        t += row["vo_s"] + GAP
        if t - t0 >= 60:
            chunks.append({"beats": cur, "start": round(t0, 2), "end": round(t, 2)})
            cur, t0 = [], t
    if cur:
        chunks.append({"beats": cur, "start": round(t0, 2), "end": round(t, 2)})
    return chunks


def secs(mmss):
    m, _, s = mmss.strip().partition(":")
    return int(m) * 60 + float(s) if s else float(m)


def main():
    vo_map = json.loads((EP / "edit" / "vo_map.json").read_text(encoding="utf-8"))
    plan = json.loads((EP / "edit" / "plan.json").read_text(encoding="utf-8"))
    resume = os.environ.get("RESUME") == "1"
    chunk_dir = Path(os.environ["CHUNK_DIR"]) if os.environ.get("CHUNK_DIR") else None
    chunks = chunk_plan(vo_map) if chunk_dir else []
    if chunk_dir:
        chunk_dir.mkdir(parents=True, exist_ok=True)
        (chunk_dir / "chunks.json").write_text(json.dumps(chunks, indent=1), encoding="utf-8")
        for t in filter(None, os.environ.get("REVISI", "").split(",")):
            for i, c in enumerate(chunks):
                if c["start"] <= secs(t.split()[0]) < c["end"]:
                    (chunk_dir / f"chunk_{i:02d}.mp4").unlink(missing_ok=True)
                    for b in c["beats"]:
                        (SEGS / f"{b}.mp4").unlink(missing_ok=True)
                    print(f"REVISI {t}: chunk {i:02d} ({', '.join(c['beats'])}) will be rebuilt")
    done = {b for i, c in enumerate(chunks) if (chunk_dir / f"chunk_{i:02d}.mp4").exists() for b in c["beats"]}
    segs = []
    for row in vo_map:
        b = row["beat"]
        out = SEGS / f"{b}.mp4"
        if b not in done and (b in ONLY or not out.exists() or not (ONLY or resume)):
            build(b, row["vo"], row["vo_s"], plan.get(b, {}))
            print("SEG", b, f"{row['vo_s'] + GAP:.1f}s", flush=True)
        segs.append(out)
    if chunk_dir:
        parts = []
        for i, c in enumerate(chunks):
            out = chunk_dir / f"chunk_{i:02d}.mp4"
            if not out.exists():
                cl = EP / "edit" / f"chunk_{i:02d}.txt"
                cl.write_text("".join(f"file '{(SEGS / f'{b}.mp4').as_posix()}'\n" for b in c["beats"]), encoding="utf-8")
                run(["ffmpeg", "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(cl), "-c", "copy", str(out)])
                print("CHUNK", i, f"{c['start']:.0f}-{c['end']:.0f}s", flush=True)
            parts.append(out)
        segs_for_final = parts
    else:
        segs_for_final = segs
    lst = EP / "edit" / "segs.txt"
    lst.write_text("".join(f"file '{p.as_posix()}'\n" for p in segs_for_final), encoding="utf-8")
    final = Path(os.environ["FINAL"]) if os.environ.get("FINAL") else EP / "edit" / f"{NAME}_roughcut.mp4"
    final.parent.mkdir(parents=True, exist_ok=True)
    args, af = ["-f", "concat", "-safe", "0", "-i", str(lst)], "[0:a]loudnorm=I=-14:TP=-1.5:LRA=11[aout]"
    music = EP / "edit" / "music.json"
    if music.exists():
        # music.json: [{"from": "B1", "file": "music/x.mp3", "db": -22}, ...]; each cue plays (looped) until the
        # next cue, 3 s fades, and is ducked under the voiceover (sidechain on the VO track).
        cues = json.loads(music.read_text(encoding="utf-8"))
        starts, t = {}, 0.0
        for row in vo_map:   # beat start times from the built lengths (segments may be deleted after chunking)
            starts[row["beat"]] = t
            seg = SEGS / f"{row['beat']}.mp4"
            t += probe(seg) if seg.exists() else row["vo_s"] + GAP
        total, ch = t, []
        for i, c in enumerate(cues):
            t0 = starts[c["from"]]
            t1 = starts[cues[i + 1]["from"]] + 3.0 if i + 1 < len(cues) else total
            d = t1 - t0
            args += ["-stream_loop", "-1", "-i", str(EP / c["file"])]
            ch.append(f"[{i + 1}:a]atrim=duration={d:.3f},asetpts=PTS-STARTPTS,aresample=48000,"
                      f"aformat=channel_layouts=stereo,volume={c.get('db', -22)}dB,"
                      f"afade=t=in:d=3,afade=t=out:st={d - 3:.3f}:d=3,adelay={int(t0 * 1000)}:all=1[m{i}]")
        mix = "".join(f"[m{i}]" for i in range(len(cues)))
        af = (";".join(ch) + f";{mix}amix=inputs={len(cues)}:normalize=0[bed];"
              "[0:a]asplit=2[vo][key];[bed][key]sidechaincompress=threshold=0.03:ratio=6:attack=80:release=600[duck];"
              "[vo][duck]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[aout]")
    run(["ffmpeg", "-y", "-loglevel", "error", *args, "-filter_complex", af, "-map", "0:v", "-map", "[aout]",
         "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final)])
    print("ROUGHCUT", final, f"{probe(final) / 60:.2f} min")


if __name__ == "__main__":
    main()
