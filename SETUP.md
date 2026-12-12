# SETUP: install on a new laptop or account

Windows 10/11, NVIDIA GPU optional (only TTS uses CUDA).

## 1. Tools

- Python 3.11, Node.js 20+, ffmpeg (on PATH), git.
- Claude Code (desktop app or CLI).

## 2. Python environment (TTS + research)

```powershell
cd "D:\THE LAST SHIFT"
python -m venv .venv
.venv\Scripts\pip install torch torchaudio --index-url https://download.pytorch.org/whl/cu121
.venv\Scripts\pip install chatterbox-tts requests
```

- Voice reference: `voice/voice_reference.wav` (your own voice, ~15–20 s, 24 kHz mono, quiet room).
- Test: `.venv\Scripts\python tools/tts.py episodes/ep001/tts.txt --only 1`.
- YouTube Data API key (gap checks): put it in `.venv/youtube_api_key.txt`. Never commit it.

## 3. Remotion

```powershell
cd remotion
npm install
npx remotion studio
```

Template demos are in the "templates" folder of the Studio.

## 4. Skills

Copies are in `.claude/skills/`. Claude Code picks up project skills from there. On a new account nothing else is needed.
Voice profile: `~/.claude/youtube/voice.md` (per user, not in the repo). Write it for this channel.

## 5. Git + hybrid work (cloud + laptop)

Text and code live in the private GitHub repo `the-last-shift`. Media, VO, footage, music, `voice/`, `.venv/` and keys
stay on the laptop (`.gitignore`). Who does what: CLAUDE.md, "Where to run".

### Open the project in Claude Code on the web (cloud)

1. Go to https://claude.ai/code, sign in, connect GitHub (install the Claude GitHub app on the `the-last-shift` repo).
2. Create an environment for the repo. In its environment variables add `YOUTUBE_API_KEY=<your key>` (for gap
   checks). Never paste the key into a file or a chat.
3. Start a session on the repo and say e.g. `lanjut episode 3` or `produce episode 3`. Cloud does research, script,
   SEO, `tts.txt`, the footage list and Remotion code, then pushes branch `ep/003` with `episodes/ep003/STATUS.md`.

### Continue on the laptop

```powershell
cd "D:\THE LAST SHIFT"
git fetch
git switch ep/003
git pull
```

Then tell Claude Code (desktop): `lanjut episode 3`. It reads STATUS.md and runs the local stages
(`python -I tools/download_footage.py episodes/ep003`, TTS, renders, QC, upload package).

### Clone on a new laptop

```powershell
git clone https://github.com/<your-account>/the-last-shift.git "D:\THE LAST SHIFT"
```

Then sections 2 and 3 above, put `voice/voice_reference.wav` back, download the map data (section 7), and run
`python -I tools/download_footage.py episodes/epNNN` for any episode you still work on. Music goes into `music/`
(credits are in each episode's `sources.md`).

## 6. New niche

Tell Claude: `ganti niche: <name>`. See CLAUDE.md.

## 7. Public-domain map data

Natural Earth GeoJSON for `basemap: "pd-vector"` maps, into `remotion/public/ne/` (44 MB, not in git):
ne_10m_land, ne_10m_lakes, ne_10m_rivers_lake_centerlines, ne_10m_admin_0_boundary_lines_land,
ne_10m_admin_1_states_provinces_lines from https://github.com/nvkelso/natural-earth-vector (geojson/ folder).
