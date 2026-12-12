# START HERE — hand-off template for a new Claude session, a new Claude account, or a new niche

Read this file first in every new session, then `CLAUDE.md` (the engine), `point.md` (decisions log),
`niche/NICHE.md` and `niche/roadmap.md` (the current channel). This file sums up everything the owner has approved
up to 2026-12-12 (engine copied from THE LAST SHIFT; channel TERRA UNVEILED), so a new session continues exactly where the last one stopped.

Talk to the owner in Indonesian, short. Videos are in the language set in `niche/NICHE.md`.

---

## 1. How to resume (new session or new Claude account)

1. Give the session the GitHub repo `bunganar/terra-unveiled` (claude.ai/code: connect GitHub, select the repo).
   The work branch is named in `point.md` (TERRA UNVEILED: `ep/010-chicxulub`). `git pull` it.
2. Connect the **Google Drive** connector (same Google account that holds `My Drive/TerraUnveiled/`).
3. Cloud environment network: **unrestricted** (needed to open source pages for fact checks). If a new account blocks
   hosts, ask for it with the environment tools (the owner approves on a card).
4. Read: this file → `CLAUDE.md` → `point.md` → `niche/NICHE.md` → `niche/roadmap.md` → the newest
   `episodes/epNNN/STATUS.md`.
5. Say in one line where you are (CLOUD or LOCAL) and what the next step is. Do not start a new batch without the
   owner's message (rule below).

Owner phrases and what they mean:

| Owner says | Do |
|---|---|
| "cek colab" | Look at Drive `episodes/epNNN/` and `logs/` (and the saved notebook output) and report progress |
| "cek error colab" | Read `logs/colab_error.md`, find the root cause, fix code or notebook, re-upload, tell them to Run all |
| "lanjut batch" / "batch 2" | Prepare the next 5 episodes from `niche/roadmap.md` to Colab-ready |
| "ganti niche: <name>" | Section 6 below |

---

## 2. Rules the owner approved (do not change without asking)

- **Free services only.** No Colab Pro, RunPod, Vast.ai, render farms, paid APIs. Pexels API keys are not available
  (issuance paused, 2026-12-12); Pixabay/Pexels web pages block the cloud browser. A free Pixabay API key works (owner's,
  2026-12-12): it lives ONLY in Drive `TerraUnveiled/_keys/pixabay.txt`, never in git or chat logs. Search with
  `tools/stock_search.py` (env PIXABAY_KEY on CLOUD, the Drive file on Colab), check the preview jpgs, log the direct
  cdn.pixabay.com mp4 in sources.md; skip AI-generated/CGI hits. Public-domain archive footage still comes first.
- **Laptop does no heavy work.** No renders, no TTS, no Whisper on the laptop. Everything heavy runs on Colab:
  notebook A on the free T4 (voice), notebook B on the T4 when free (faster shots), else CPU (footage, animation, video, QC, subtitles, upload folder).
- **Never upload or publish** anything to YouTube. The owner uploads.
- **Facts:** never invent a number, date, quote or source. Every fact in `research.md` with its URL, read on the page
  itself. Unverified = `[CHECK]`, never in the voiceover. No accusation against a living person or existing company:
  attribute to the report, jury or court.
- **Footage:** public domain first (U.S. federal: USGS, NPS, NOAA/CIRA, NASA, USACE/DVIDS, NARA, HABS/HAER, Prelinger
  films on archive.org), then credited CC BY / BY-SA own-work uploads on Wikimedia Commons. Never TV news, other
  YouTubers' videos (many Commons CC BY clips are YouTube re-uploads: skip them), film or documentary footage.
  Target ≥ 50% real moving footage, stills ≤ 15%, stills move and last ≤ 6 s, never two stills in a row.
- **3D:** Sculta models (`tools/sculta/*.sculta` → `remotion/public/epNNN/*.glb`) animated in Remotion with the
  `Model3D` template, CPU only. **No Blender** unless the owner asks again.
- **Maps:** public-domain basemaps only (USGS in the U.S., Natural Earth outside).
- **Thumbnails:** the owner makes them. Do not build thumbnails.
- **SEO every episode:** script built around 3 target search queries; title < 60 chars with the query first;
  description with the queries in the first two lines; ≤ 15 tags; sources and footage/music credits; chapters.
- **Subtitles:** `.srt` (English), made by notebook B for every final video.
- **Batch mode:** 5 episodes per batch, prepared in one go to Colab-ready without asking for script review.
  **After a batch is done, stop and wait for the owner's message before the next batch.**
- **One command per episode/batch:** the owner only clicks Run all (A, then B).
- **YouTube monetization safety (owner, 2026-12-12), from batch 2:** vary each episode's opening and ending (no fixed
  chain card at the end every time); fewer same-looking quote/stat cards, more real footage and topic-specific maps;
  every description keeps the AI-voice disclosure (ep001-ep008: "an AI voice generated with Chatterbox from a recording of a member of the creator's family, used with permission"; batch 2 on, male voice = the owner's own: "the creator's own voice, generated with Chatterbox from a recording of their voice"); the owner
  uploads 1-2 videos a week, not a whole batch at once. Our topic is not health/legal/finance/politics advice.
- **Visual upgrade from batch 2 (owner, 2026-12-12):** each episode gets one signature map (route drawing or a terrain
  flyover; MapLibre + USGS imagery/3DEP elevation in the U.S., Natural Earth elsewhere; no Mapbox/MapTiler/Cesium
  imagery: not public domain); HUD overlays on real footage (gauges, timeline bars, callouts; skills `remotion-maps`,
  `remotion-markup`) replace part of the quote/stat cards; 3D terrain at most 1-2 shots per episode on CPU (slow).
  No burned-in word captions (the .srt is enough). Read any third-party skill repo before using it.
- **Documentary grammar from batch 2 (owner, 2026-12-12; ideas only, our own Remotion code; voice stays Chatterbox):**
  evidence-board recipes (scanned primary-source pages from reports/court rulings pinned on a board; underline or
  highlighter sweep on the exact quoted phrase; magnifier lift of a key line; year stamp badge; "old assumption" struck
  through, then the fact); rotate board surfaces per chapter; at least 4 different recipes per chapter; split any beat
  over ~8 s into 2-3 shots cut on narration words; first 7 s cut fast (3-4 shots). Never AI-generated plates or faces,
  never fake newspaper mastheads; scans only from public-domain/CC sources with the page URL in sources.md.
- **Narration voice (owner, 2026-12-12):** batch 1 (ep001-ep008) = `voice/voice_reference.wav`; from batch 2 the male
  reference `voice/voice_reference_man.wav` (11.5 s, 24 kHz, on Drive only, never in git). Each batch-2 episode gets
  `episodes/epNNN/voice.txt` containing `voice_reference_man.wav`; notebook A passes it to tts.py as VOICE_REF.
  No ElevenLabs, no Suno: free tools only.
- Replies to the owner: Indonesian, short, no filler.

---

## 3. The production machine (what exists and works)

| Stage | Where | Tool / file |
|---|---|---|
| Research (sources read in full) | Claude, cloud | `episodes/epNNN/research.md` (facts table: # · fact · source · V) |
| Script + hooks | Claude | `script.md`: `**B1** [FOOTAGE: ID]` / `[2D: id]` / `[3D: id]` / `[STILL: ID]` + `[ON SCREEN: ...]`, narration written as spoken, `### mm:ss — Chapter title` headings |
| Edit files from the script | Claude | `python tools/script_to_edit.py episodes/epNNN` → `tts.txt`, `shots.md`, `edit/plan.json`, `edit/vo_map.json` ("A01+D01f" = two clips in one beat) |
| Footage list | Claude | `sources.md`: Video table (ID · content · URL · licence), Cuts table (clip · source · start s · length s), Stills, 3D models, Music (Kevin MacLeod, CC BY 4.0) |
| 2D/3D animation | Claude | `remotion/src/epNNN/scenes.tsx`, one composition per 2D/3D beat (`epNNN-b7`), lengths from `remotion/src/epNNN/durations.json`; templates in `remotion/src/templates/` (`Cards.tsx`: Quote, Stat, ListCard, Bars, Chain, DateCard; `Model3D.tsx`; `Graphics.tsx`; `CrossSection.tsx`; `look.tsx`; `MapScene`) |
| Estimated timing (before VO) | Claude | `python tools/vo_timing.py episodes/epNNN remotion/src/epNNN/durations.json` (then restore `vo_map.json`) |
| SEO | Claude | `seo.md` with `{{CHAPTERS}}` placeholder (filled on Colab from the real VO) |
| Hand-off | Claude | commit + push; `git archive HEAD tools remotion episodes` → upload `code.zip` to Drive `TerraUnveiled/code/` (rename the old one `code_OLDn.zip` first; Drive cannot replace content) |
| Voice | Colab A (T4) | `notebooks/A_gpu_tts.ipynb`: Chatterbox (exaggeration 0.4, cfg 0.5) + Whisper check, every episode without `vo/durations.json` |
| Video | Colab B (CPU) | `notebooks/B_cpu_video.ipynb`: footage download + cuts, VO timing, Remotion shots (each copied to Drive at once), 1-minute chunks, final −14 LUFS, QC, `.srt`, `upload/` folder; resumes after a closed tab |
| Notebook source | repo | `tools/make_notebooks.py` writes both notebooks; `notebooks/COLAB_SPEC.md` = the owner's Colab spec |

Drive layout: `My Drive/TerraUnveiled/` → `code/code.zip`, `notebooks/`, `episodes/epNNN/` (vo, footage, renders,
chunks, qc, upload), `logs/` (`colab_ok.md` / `colab_error.md`), `voice/voice_reference.wav`, `_cache/`.

Free footage sources that worked from the cloud: DVIDS pages via headless Chromium (Playwright, preinstalled) for the
cloudfront `.mp4` link; USGS video pages (S3 `.mp4`, "Public Domain"); Commons API (slow down: rate limits);
archive.org advancedsearch + metadata API; Pixabay API via tools/stock_search.py. Pexels/Pixabay web pages block the cloud.

Skills in `.claude/skills/` (used without being asked): yt-script, yt-seo, yt-package, yt-chapters, yt-viral, yt-plan,
yt-shorts, remotion-best-practices, karpathy-guidelines, systematic-debugging, grill-me, cinema-skill (3D only on request).

---

## 4. Batch checklist (per episode)

1. Topic from `niche/roadmap.md` (next 5). Research: 15–40 facts, primary sources, ANOMALY + STAKES.
2. Script: hook with "you" in the first 6 words, anomaly → stakes → chain of decisions; 2,300–3,000 words target
   (shorter is allowed only when verified facts run out: say so in STATUS.md).
3. `script_to_edit.py` → check the word count and the footage/2D split.
4. Footage: find, check licences, pick cut times (contact sheets when possible), write `sources.md`.
5. Sculta models (if any) + `scenes.tsx` + register in `remotion/src/Root.tsx`; `npx tsc --noEmit`; render a few
   stills to check (`--browser-executable=/opt/pw-browsers/chromium_headless_shell-1243/...`, `--gl=swangle`).
6. `edit/music.json`, `seo.md`, `STATUS.md`. Commit + push.
7. After all 5: rebuild and upload `code.zip`, tell the owner:
   "Buka A_gpu_tts.ipynb (T4), Run all. Setelah selesai, buka B_cpu_video.ipynb (CPU), Run all." Then stop.

---

## 5. State on 2026-12-12 (TERRA UNVEILED)

- Repo created from the THE LAST SHIFT engine (tools, remotion templates, notebooks, skills). That channel keeps its own repo
  `bunganar/the-last-shift`; never mix the two.
- EP01–EP05 and EP09 were made with the old local pipeline (`D:/Dokumenter/EXTREME_EARTH_STUDIO`); EP09 airs 18 Dec 2026.
- Next: EP10 Chicxulub (`episodes/ep010`), then EP11 Tambora, EP12 Vajont, EP13 Mount St. Helens, EP14 Alaska 1964.
- Owner 2026-12-12: EP10, EP11, EP12 and onward use this Colab workflow. Owner answer word for word: "Cara Colab (START_HERE)".
- TERRA licence list stays stricter than the engine: no CC BY-SA, no Pixabay unless the owner allows it (see niche/NICHE.md).

## 6. New niche ("ganti niche: <name>")

The engine is channel-agnostic. Keep everything in sections 2–4 (rules, tools, notebooks, batch mode). Then:

1. Move `niche/NICHE.md`, `niche/roadmap.md` and `niche/voice.md` to `niche/_archive/<old-name>/`.
2. Research the new niche (yt-viral for demand, gap checks if a YouTube API key exists), fill a new `niche/NICHE.md`
   from `niche/_TEMPLATE_NICHE.md`: channel, audience, language, format, visual mix, series look
   (`remotion/src/theme.ts` palette), allowed sources, description, keywords.
3. Write a new `niche/roadmap.md` (ordered topics, each with demand evidence and free-footage availability).
4. Ask the owner for three of their own scripts or videos to write a new `niche/voice.md` (voice profile).
5. STOP: show the owner the new NICHE.md + first 10 roadmap topics before producing anything.
6. Episodes continue numbering in a new folder set or a new repo, as the owner prefers (ask).

## Drive connector

This channel uses ONLY the Drive connector labelled "Zandy Tampan" (folder `My Drive/TerraUnveiled`), owner choice
2026-12-12 ("Zandy Tampan"). Open Colab with the same Google account so `/content/drive/MyDrive/TerraUnveiled` exists.
The other "Google Drive" connector belongs to THE LAST SHIFT: never write TERRA files there.

## 7. Known Colab problems and their fixes (2026-12-12; all fixed in the code)

| Symptom | Cause | Fix now in place |
|---|---|---|
| Black frames in QC (0.9–2.4 s) | DVIDS/USGS B-roll reels have black between shots and a black opening; cuts crossed them | `prep_footage.py` drops every black stretch ≥ 0.2 s from each clip (`drop_black`, not if > 50% of the clip is dark). When picking cut times, check the source with `ffmpeg -vf blackdetect=d=0.2:pix_th=0.10` (CLOUD may download a source only for this, in the scratchpad, then delete it) |
| `delayRender() "Loading map" ... not cleared`, 404 `public/ne/ne_10m_*.geojson` | Natural Earth layers (pd-vector basemap) are not in git / code.zip | Notebook B downloads them once to Drive `_cache/ne/` and copies them to `remotion/public/ne/` |
| Map never loads (worker) | MapLibre worker was fetched from unpkg at render time | `remotion/ensure_static.mjs` copies the worker to `public/maplibre/` (run by `render_folder.mjs`; run it by hand before Studio or `npx remotion render`) |
| Shots very slow on Colab CPU | SVG film grain redrawn every frame; x264 `medium` per shot | Grain removed from `Finish`; shots encoded `veryfast` crf 18 (re-encoded by rough_cut). Measured on Colab: 2D 0.66 → 0.33 s/frame |
| Footage prep slow | ffmpeg wrote frame by frame to the Drive folder | `prep_footage.py` encodes to local disk, then one copy to Drive |
| Notebook B queue misses an episode | B builds its queue once, when cell 2 runs | Run all again after A has finished the missing VO; finished episodes are skipped |
| Second notebook "Runtime disconnected" / "Active sessions" | Free Colab allows ONE session at a time | One notebook at a time. Never click "Terminate other sessions" while a render runs |
| "Your daily free of charge resource allowance has run out" | Free daily quota used (A on T4 + many CPU hours) | Keep the tab open; if cut off, wait for the reset and Run all (every shot and chunk is on Drive, the run resumes). No second Google account (Colab FAQ: multiple accounts to dodge limits is abuse) |
| T4 render test showed `nvidia-smi: not found` | Quota gone: Colab gave a CPU runtime | Re-test `notebooks/C_gpu_render_test.ipynb` on a real T4 after the reset. Without a GPU, `angle-egl` is slower for 2D and cannot create a WebGL context for 3D: T4 re-test (15:26 UTC, after the quota reset) worked once NVIDIA EGL + Vulkan ICD were set up: `angle-egl` is 2.1x (2D) to 5.7x (3D) faster. Notebook B now uses `GL = "auto"` (T4 if attached, else CPU swangle); rough_cut stays x264 (`ROUGHCUT_CPU=1`) so chunks match |
| QC reports long "black frames" on a title card | Dark card with short text (STUCK, THE ROOF) counted as black | `qc.py` blackdetect `pic_th=0.995`: only frames that are 99.5% black count |
| Stills on screen longer than 6 s | One still for a whole long beat | `[STILL: S04+D01b]`: the still shares the beat with a clip (script_to_edit splits the time) |
| Two Drive connectors attached | Owner's second account | Use only "Google Drive" (folder `TerraUnveiled`), never the "Zandy Tampan" one |
| Whisper `CHECK` lines in `vo/check.md` | Mostly number formatting or homophones (Landes/Landis) | Listen only to real mispronunciations (e.g. ep004 #35 "Des Plaines" heard as "Day Plains"); fix spelling in `tts.txt`, then `TTS_ONLY = [n]` with `EPISODE` |
