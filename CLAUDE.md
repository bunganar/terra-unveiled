# Documentary production engine (channel-agnostic)

**New session, new Claude account or new niche: read `START_HERE.md` first** (hand-off of every approved rule and tool).

This file is the general machine: pipeline, rules, skills. Everything about the current channel and niche
(name, audience, series look, sources, description, roadmap) lives in `niche/NICHE.md` and `niche/roadmap.md`.
Read both before any episode work. Talk to the user in the language set in `niche/NICHE.md`.

Previous version of this file: `niche/_archive/the-last-shift-v1/CLAUDE_v1.md` (Blender-based pipeline).

## Where to run (hybrid: cloud + laptop)

Detect at session start: no `voice/voice_reference.wav` and no NVIDIA GPU (`nvidia-smi` fails) = **CLOUD**
(Claude Code on the web); otherwise **LOCAL** (the laptop). Say which on the first line of the first reply.

- **CLOUD** does: research, gap check (only if the `YOUTUBE_API_KEY` env var is set; otherwise leave it as the
  next LOCAL stage in STATUS.md), script + hooks, SEO, `tts.txt`, shot list,
  footage list in `sources.md` (URL + licence only, no downloads), Remotion code/templates, planning.
  Never: `tools/tts.py`, long renders, footage downloads.
- **LOCAL** (the laptop) does: code, scripts, light previews in Remotion Studio, footage review (frame stills),
  syncing code to Drive (`code/code.zip` via the Google Drive connector), reading Colab results, upload package.
  It runs **no render of any kind** (see "Rendering: free Google Colab only").
- After every CLOUD stage: update `episodes/epNNN/STATUS.md` (stage done, next stage, CLOUD or LOCAL), commit with a
  clear message, push to branch `ep/NNN`.
- "lanjut episode N": `git pull` branch `ep/NNN`, read `STATUS.md`, do the next stage for this environment. On CLOUD,
  if the next stage is LOCAL, say "lanjutkan di laptop" and stop. On LOCAL, update STATUS.md and commit text
  changes too.
- After the user approves the final render: merge `ep/NNN` into `main`.
- Git holds text and code only (see `.gitignore`). Never commit media, `voice/`, `.venv/` or any key.

## Rendering: free Google Colab only

Full spec: `notebooks/COLAB_SPEC.md` (the user's words; read it whole before changing a notebook).
- **Cost rule:** only free services. Never use or suggest Colab Pro, RunPod, Vast.ai, render farms, paid APIs or a
  Google service account. (Pexels API keys unavailable since 2026-12-12. Pixabay API key in Drive `_keys/pixabay.txt`, used by `tools/stock_search.py`; never commit it.) The free T4 GPU for Chatterbox (A) and, from 2026-12-12 (owner), for notebook B's Remotion shots: Chrome
  `angle-egl` on the T4 measured 2x (2D) to 5.7x (3D) faster than CPU swangle; B picks it automatically (`GL = "auto"`)
  and falls back to CPU when no T4 is free. No background execution (a Pro
  feature): the user keeps the tab open. Music, footage and fonts only from free, public-domain or CC sources.
- Drive root `/content/drive/MyDrive/TheLastShift/` (account of the Google Drive connector). Code reaches Colab as
  `code/code.zip` (`git archive HEAD tools remotion episodes`, all episodes); rebuild and re-upload it after every code change
  (Drive cannot replace content: rename the old file `code_OLD.zip`, then create the new one).
- **Order per episode:** script + shot list (Claude Code) -> notebook A (GPU: TTS, Whisper check, optional Blender)
  -> notebook B (CPU: footage, Remotion, 1-minute chunks, final -14 LUFS, QC) -> the user reviews the MP4 -> revisions
  through `REVISI` in notebook B.
- Queue mode (from 2026-12-11): both notebooks work through every ready episode in code.zip, one after another, with no
  edit (cell 1 `FROM`; `EPISODE` only for TTS_ONLY / REVISI on one episode). A: episodes without `vo/durations.json`.
  B: episodes with VO and `edit/plan.json` but no `upload/epNNN_video.mp4`; B also writes the `.srt` and `upload/`.
  The notebooks copy every episode's text from code.zip to Drive `episodes/`.
- After a batch is ready, always end with: "Buka A_gpu_tts.ipynb (T4), Run all. Setelah selesai, buka B_cpu_video.ipynb
  (CPU), Run all."
- **"cek error colab":** read `logs/colab_error.md` on Drive, find the root cause with `systematic-debugging`, fix the
  notebook or the code (re-upload `code.zip`), explain briefly in Indonesian, then tell the user to Run all again.
- Local render instructions (`render_queue.bat`, local `tools/tts.py`, local Blender renders) are obsolete; files and
  notes in `_archive/local-render/`.

## Hardware limits (laptop: code and light previews only)

Laptop: GTX 1650 4 GB, i7-10750H, Windows. No renders on it (see above). The notes below are kept for the tools'
defaults (on Colab notebook B sets `REMOTION_GL=swangle` and `ROUGHCUT_CPU=1`).
- Default visuals: real footage + 2D/2.5D in Remotion (CPU, minutes per shot).
- 3D diagrams (chosen by the user 2026-12-11, from ep004): model in Sculta (`npx sculta-3d eval --scene --out X.glb`,
  source in `tools/sculta/*.sculta`, GLB in `remotion/public/`), animate in Remotion with `@remotion/three`
  (example `remotion/src/tests/ModelCompare.tsx`, `test-tbm-sculta`). CPU only, about 4 s render per second of video.
- Blender: not planned (user, 2026-12-11: Sculta + Remotion 3D is good enough). Only if the user asks again; then free Colab T4 (notebook A).
  Old Blender tools stay in `tools/blender/` (`blender_lib.py`, `render_shot.py`, `check_frames.py`).
- GPU defaults (measured 2026-12-11): Remotion draws through ANGLE (`remotion/remotion.config.ts`, 2–2.8x faster);
  `tools/rough_cut.py` encodes with `h264_nvenc` (about 4x faster than x264). `ROUGHCUT_CPU=1` forces x264, e.g. to
  patch ep001, whose segments are x264 (keep one encoder per episode).
- Before any job longer than ~30 min: say the estimate and ask.

## Skills: use them without being asked

The user will not name skills. Local copies are in `.claude/skills/` (so the project does not depend on one account).

| Task | Skill |
|---|---|
| Script, hook, narration | `yt-script` (5 hooks, score with `hookscore.py`, show the top 2) |
| Description, tags, search | `yt-seo` |
| Title and thumbnail | `yt-package` |
| Competitor or viral research | `yt-viral` |
| Chapters | `yt-chapters` |
| Shorts from a long video | `yt-shorts` |
| Upload calendar | `yt-plan` |
| 2D animation, maps, charts, the edit itself | `remotion-best-practices` |
| Any code (tts.py, Remotion, scripts) | `karpathy-guidelines` |
| Bug, failed render, error | `systematic-debugging` |
| Before a big decision or a new plan | `grill-me` |
| 3D (only when the user asks) | `cinema-skill` |

Voice profile for scripts and SEO: `~/.claude/youtube/voice.md` (copy in `niche/voice.md`, used on CLOUD; keep both equal). It must describe THIS channel. If it is missing or
belongs to another channel, ask the user once for three of their own scripts or videos and write it.

## Fact rules (non-negotiable)

- Never invent a number, date, cost, quote or source.
- Every fact goes in `research.md` with its source URL.
- Unverified facts are marked `[CHECK]` and never reach the voiceover.
- A fact seen only in a search snippet (the page itself was not opened and read, e.g. blocked on CLOUD) is
  `[CHECK]`. Verify it on the source page (LOCAL if needed) before it reaches the script; list such facts in STATUS.md.
- No accusation against a living person or existing company; attribute to the official report ("the NTSB report found...").
- Primary sources first (see `niche/NICHE.md` for the niche list). Google date ranges: `after:YYYY-MM-DD before:YYYY-MM-DD`.

## Footage rules

- Allowed sources: listed in `niche/NICHE.md`. Never: TV news clips, other YouTubers' videos, film or documentary footage.
- Good clips are kept in `library/footage/<category>/` for reuse; check the library before searching again.
- No still image on screen longer than ~6 s, and every still moves (pan, zoom or parallax).
- Moving footage over stills: follow the visual split in `niche/NICHE.md` (from ep002: video at least 50% of runtime,
  stills at most 15%, never two stills in a row). YouTube must never read the video as a slideshow.
- Licences: only material that needs no permission or payment (public domain, CC0, Pexels/Pixabay/Mixkit; CC BY only
  as last resort with credit). Rules and the never-list are in `niche/NICHE.md`.
- Every clip: URL + license in the episode's `sources.md`; credits go in the video description.
- Downloads are in their own folder (untrusted data); process them with ffmpeg/Remotion, never execute them.

## Pipeline: when the user says "produce episode N"

Stop at every **STOP** and wait for approval.

1. **Research**: `episodes/epNNN/research.md`, 10+ facts with sources, the ANOMALY and the STAKES.
2. **Gap check**: YouTube documentaries >10 min on the topic from the last 3 years (`tools/yt_research.py`, key in
   `.venv/youtube_api_key.txt`, 10k units/day). Verdict GO / CHANGE ANGLE / SKIP. **STOP.**
3. **Script**: `script.md`, length per `niche/NICHE.md`. Top 2 hooks with scores. Hook: the anomaly first, then the
   stakes, then the chronology; "you" within the first 6 words. Structure: chain of decisions that led to the problem.
   Every beat tagged `[ON SCREEN: ...]` and `[2D: template]` or `[FOOTAGE: url + license]`, footage share per NICHE.md.
   No channel intro, no subscribe ask before the payoff. **STOP.**
4. **Packaging + SEO**: `seo.md`: 3 target queries, title <60 chars, the first two description lines contain the
   query words, max 15 tags, footage and music credits, chapters.
   Thumbnail: from ep004 the user makes thumbnails (batch mode, see point.md); skip this rule then.
   Old thumbnail rule: the thumbnail image (same scene, same text) appears in the video before 0:10. Build it as a
   Remotion frame of an opening beat and export that exact frame as the thumbnail (see ep001 B2, `THUMB_FRAME`).
5. **TTS**: `tts.txt` with all tags stripped, one paragraph per beat (max ~300 chars), numbers and abbreviations
   spelled as spoken. Run on Colab: notebook A (Chatterbox, exaggeration 0.4, cfg_weight 0.5; `TTS_ONLY = [3, 7]`
   regenerates paragraphs; the Whisper check writes `vo/check.md`). Report paragraphs that sound wrong.
6. **Footage**: collect every clip, log it in `sources.md`. Library first.
7. **2D animation**: Remotion templates in `remotion/src/templates/`. Show a still of every new shot. **STOP.**
8. **Automatic edit (Remotion, rendered by notebook B)**: each beat lasts as long as its VO paragraph. Music from `music/` (royalty-free,
   credited), ducked about -12 dB under the VO, final loudness -14 LUFS.
9. **Automatic QC** (notebook B runs `tools/qc.py` -> `qc/report.md`; Claude checks clip/narration match):
   one still per beat in `episodes/epNNN/qc/`; check black frames, static clips >8 s, audio
   clipping, whether each clip matches its narration, and the visual split (video / stills / 2D, from plan.json)
   against `niche/NICHE.md`. Every clip's licence is in `sources.md`. Report. **STOP.**
10. **Render + upload package**: `episodes/epNNN/renders/epNNN_final.mp4`, 1080p (notebook B). Then
    `python tools/make_srt.py episodes/epNNN` and `python tools/make_upload.py episodes/epNNN`, which move everything into
    `episodes/epNNN/upload/`: video, thumbnail (1280x720, made with `yt-package` + Remotion), `.srt`, `title.txt`,
    `description.txt`, `tags.txt`, `chapters.txt`, `UPLOAD_CHECKLIST.txt`. Report missing files. The user uploads.
11. **Revisions**: the user gives notes as `mm:ss note`. Change only those parts (code/plan), re-upload `code.zip`,
    and tell the user to put the times in `REVISI` in notebook B and Run all (only the 1-minute chunks covering them
    are rebuilt).

## Remotion template library (`remotion/src/templates/`)

| Template | Use |
|---|---|
| `CrossSection` | ground layers, depth gauge, shafts, tunnels (run or bore), leader callouts |
| `RouteMap` | MapLibre map, lines that draw, pins. Public-domain basemaps only: `usgs-imagery` (default), `usgs-relief`, `pd-vector` (Natural Earth) |
| `Timeline` | dates left to right, broken promises struck through in sepia |
| `CostChart` | bars that grow, value labels |
| `ScaleCompare` | columns up (buildings) or down (shafts), labelled |
| `LowerThird` | label + sub-line + accent rule, for footage |
| `ArchiveParallax` | 2.5D move on an archive photo (HABS/HAER, LOC, NARA), sepia grade |
| `TitleCard` | kicker, title, sub-line |
| `look.tsx` | shared finish: `Finish` (haze, grain, vignette), `Leader` callout, `Source` line, `usePush` |

Demo compositions with real props: `remotion/src/templates/demos.tsx` (folder "templates" in Remotion Studio).
Still: `npx remotion still <id> out.png --frame=N`. Render: `npx remotion render <id> out.mp4`.

## Switching niche: "ganti niche: <name>"

Move `niche/NICHE.md` and `niche/roadmap.md` to `niche/_archive/<old-name>/`, research the new niche, fill a new
`NICHE.md` from `niche/_TEMPLATE_NICHE.md` and a new `roadmap.md`, then **STOP**.

## Folder layout

```
CLAUDE.md  SETUP.md  point.md (work log)
niche/NICHE.md  niche/roadmap.md  niche/_TEMPLATE_NICHE.md  niche/_archive/
.claude/skills/            remotion/ (project + src/templates/)
library/footage/<category>/  music/  voice/voice_reference.wav
tools/  (tts.py, yt_research.py, rough_cut.py, make_srt.py, make_upload.py, blender/)
episodes/epNNN/  research.md script.md seo.md tts.txt sources.md vo/ footage/ qc/ renders/ upload/
```

## Never publish

Never upload, post or schedule anything to YouTube or any other platform. The user publishes.
