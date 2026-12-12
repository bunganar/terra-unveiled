"""Write notebooks/A_gpu_tts.ipynb and notebooks/B_cpu_video.ipynb (queue mode). Run from the repo root: python tools/make_notebooks.py"""
import json
from pathlib import Path

COMMON = r'''ROOT = "/content/drive/MyDrive/TerraUnveiled"
import os, sys, re, subprocess, json, time, traceback, datetime, platform, shutil, zipfile
from pathlib import Path
from google.colab import drive
drive.mount("/content/drive")
R = Path(ROOT); LOGS = R / "logs"; CACHE = R / "_cache"; LOGS.mkdir(parents=True, exist_ok=True)
WORK = Path("/content/work")                    # local disk: code snapshot (code.zip) + copies of the inputs
NCPU = os.cpu_count() or 2
CUR = {"ep": "-"}                               # episode being worked on, for the error log

def versions():
    v = {"python": platform.python_version()}
    for k, cmd in {"node": ["node", "--version"], "ffmpeg": ["ffmpeg", "-version"]}.items():
        try: v[k] = subprocess.run(cmd, capture_output=True, text=True).stdout.splitlines()[0]
        except Exception: v[k] = "not installed"
    return v

def fail(stage, err=""):
    smi = subprocess.run("nvidia-smi", shell=True, capture_output=True, text=True).stdout or "nvidia-smi: no GPU (CPU runtime)"
    (LOGS / "colab_error.md").write_text(
        f"# Colab error\n\n- time: {datetime.datetime.now().isoformat(timespec='seconds')}\n- notebook: {NOTEBOOK}\n"
        f"- episode: {CUR['ep']}\n- stage: {stage}\n- versions: {versions()}\n\n"
        f"## Traceback / output\n\n```\n{err[-8000:]}\n```\n\n## nvidia-smi\n\n```\n{smi}\n```\n", encoding="utf-8")
    raise SystemExit(f"Error di {CUR['ep']}, tahap {stage}. Ketik 'cek error colab' di Claude Code.")

def sh(stage, cmd, cwd=None, env=None, quiet=None):
    t0, log = time.time(), []
    p = subprocess.Popen(cmd, cwd=cwd, env=dict(os.environ, PYTHONUNBUFFERED="1", **(env or {})), stdout=subprocess.PIPE,
                         stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        log.append(line)
        if not (quiet and line.startswith(quiet)): print(line, end="")
    if p.wait(): fail(stage, "".join(log[-300:]))
    print(f"[{CUR['ep']} {stage}] {(time.time() - t0) / 60:.1f} min")

def status(ep, text):
    st = R / "episodes" / ep / "STATUS.md"
    st.write_text((st.read_text(encoding="utf-8") if st.exists() else f"# {ep} status\n")
                  + f"\n- {datetime.datetime.now().isoformat(timespec='seconds')} {text}\n", encoding="utf-8")

try:
    if not (R / "code/code.zip").exists(): fail("start", f"Missing: {R / 'code/code.zip'}")
    shutil.rmtree(WORK, ignore_errors=True); WORK.mkdir(parents=True)
    zipfile.ZipFile(R / "code/code.zip").extractall(WORK)
    # every episode's text (script, tts.txt, seo.md, sources.md, edit/*.json ...) from the code snapshot -> Drive
    for f in (WORK / "episodes").rglob("*"):
        dst = R / "episodes" / f.relative_to(WORK / "episodes")
        if f.is_file() and not (f.name == "STATUS.md" and dst.exists()):   # Drive STATUS.md keeps the Colab lines
            dst.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, dst)
    ALL = sorted(p.name for p in (WORK / "episodes").iterdir() if re.fullmatch(r"ep\d{3}", p.name))
except SystemExit: raise
except Exception: fail("start", traceback.format_exc())
'''

# ---------------------------------------------------------------- A
A_MD = """# A: voiceover (Chatterbox) for every episode in the queue, on the free Colab T4 GPU

Runtime > Change runtime type > **T4 GPU**. Then Runtime > **Run all**. Keep this tab open while it runs.
Queue: every episode in `code/code.zip` from `FROM` on whose voiceover is not finished (`vo/durations.json` missing).
Episodes go one after another; a rerun resumes (finished paragraphs and episodes are skipped).
Output on Drive per episode: `episodes/epNNN/vo/*.wav`, `vo/durations.json`, `vo/check.md`.
Errors: `logs/colab_error.md` on Drive, then type **cek error colab** in Claude Code. Next: notebook B (CPU).
Free tier only: no Colab Pro, no paid GPUs, no background execution.
"""

A_P = """# 1. Parameters (usually nothing to edit)
FROM = "ep004"     # queue starts at this episode
EPISODE = ""       # one episode only, e.g. "ep005" (needed for TTS_ONLY); empty = the whole queue
TTS_ONLY = []      # with EPISODE: e.g. [3, 7] regenerates only these paragraphs
"""

A_START = "# 2. Drive, GPU, code, queue\nNOTEBOOK = \"A_gpu_tts\"\n" + COMMON + r'''
if subprocess.run(["nvidia-smi"], capture_output=True).returncode != 0:
    raise SystemExit("GPU T4 tidak tersedia, coba lagi beberapa jam lagi. (Runtime > Change runtime type > T4 GPU)")
if not (R / "voice/voice_reference.wav").exists(): fail("start", f"Missing: {R / 'voice/voice_reference.wav'}")
TOOLS = WORK / "tools"
(WORK / "voice").symlink_to(R / "voice")              # tts.py reads <root>/voice/voice_reference.wav
if EPISODE:
    QUEUE = [EPISODE]
else:
    QUEUE = [e for e in ALL if e >= FROM and (R / "episodes" / e / "tts.txt").exists()
             and not (R / "episodes" / e / "vo" / "durations.json").exists()]
print("GPU ok. Queue:", QUEUE or "empty (nothing to do)")
'''

A_INSTALL = r'''# 3. Install Chatterbox (wheels cached in Drive/_cache/pip, models in Drive/_cache/hf.tar) and Whisper
if QUEUE:
    try:
        wheels = CACHE / "pip"; wheels.mkdir(parents=True, exist_ok=True)
        os.environ["HF_HOME"] = "/content/hf"  # local disk: a Drive-backed HF cache gave a corrupt ve.safetensors
        HF_TAR = CACHE / "hf.tar"              # so the models are cached on Drive as one tar, unpacked to local disk
        if HF_TAR.exists() and not Path("/content/hf").exists():
            subprocess.run(["tar", "-xf", str(HF_TAR), "-C", "/content"], check=True)
        r = subprocess.run([sys.executable, "-m", "pip", "download", "-q", "-d", str(wheels), "chatterbox-tts"],
                           capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stderr[-3000:])
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-index", "--find-links", str(wheels),
                            "chatterbox-tts"], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stderr[-3000:])
        # chatterbox pins its own torch; Colab's preinstalled torchvision no longer matches it
        # ("operator torchvision::nms does not exist"). Chatterbox does not use torchvision: remove it.
        subprocess.run([sys.executable, "-m", "pip", "uninstall", "-y", "-q", "torchvision"], capture_output=True)
        r = subprocess.run([sys.executable, "-m", "pip", "install", "-q", "faster-whisper",
                            "nvidia-cublas-cu12", "nvidia-cudnn-cu12==9.*"], capture_output=True, text=True)
        if r.returncode: raise RuntimeError(r.stderr[-3000:])
        # ctranslate2 needs CUDA 12 cuBLAS/cuDNN; Colab's image does not ship them on the library path
        import glob, site
        libs = [os.path.dirname(f) for sp in site.getsitepackages() for f in glob.glob(f"{sp}/nvidia/*/lib/*.so*")]
        WENV = dict(os.environ, LD_LIBRARY_PATH=":".join(sorted(set(libs)) + [os.environ.get("LD_LIBRARY_PATH", "")]))
        print("chatterbox-tts + faster-whisper installed")
    except Exception:
        fail("install", traceback.format_exc())
'''

A_LOOP = r'''# 4. Every episode in the queue: voiceover (resumes), Whisper check (vo/check.md), durations.json, STATUS.md
for ep in QUEUE:
    CUR["ep"] = ep; EP = R / "episodes" / ep
    try:
        cmd = [sys.executable, "-u", str(TOOLS / "tts.py"), str(EP / "tts.txt"), "--out", "vo",
               "--exaggeration", "0.4", "--cfg-weight", "0.5"]
        cmd += ["--only", ",".join(map(str, TTS_ONLY))] if (EPISODE and TTS_ONLY) else ["--skip-existing"]
        vf = EP / "voice.txt"   # episode's voice reference file in Drive voice/ (default voice_reference.wav)
        voice = vf.read_text().strip() if vf.exists() else "voice_reference.wav"
        if not (R / "voice" / voice).exists(): fail("TTS", f"Missing voice file: {R / 'voice' / voice}")
        sh("TTS", cmd, quiet="Sampling", env={"VOICE_REF": voice})
        if not HF_TAR.exists() and Path("/content/hf").exists():   # first run: keep the downloaded models on Drive
            subprocess.run(["tar", "-cf", str(HF_TAR), "-C", "/content", "hf"], check=True)
        r = subprocess.run([sys.executable, "-u", str(TOOLS / "vo_check.py"), str(EP / "tts.txt"), "vo"],
                           capture_output=True, text=True, env=WENV)
        if r.returncode: fail("VO check", (r.stdout + r.stderr)[-3000:])
        print(ep, (r.stdout.strip().splitlines() or ["check done"])[-1])
        import soundfile as sf
        dur = {w.name: round(sf.info(str(w)).duration, 2) for w in sorted((EP / "vo").glob(f"{ep}_*.wav"))}
        (EP / "vo" / "durations.json").write_text(json.dumps(dur, indent=1), encoding="utf-8")
        status(ep, f"Colab A: {len(dur)} VO files ({sum(dur.values()) / 60:.1f} min). Next: notebook B.")
        print(f"{ep}: {len(dur)} wav files, {sum(dur.values()) / 60:.1f} min of voice")
    except SystemExit: raise
    except Exception: fail("TTS", traceback.format_exc())
(LOGS / "colab_error.md").unlink(missing_ok=True)
(LOGS / "colab_ok.md").write_text(f"A_gpu_tts ok: {QUEUE}, {datetime.datetime.now().isoformat(timespec='seconds')}\n",
                                  encoding="utf-8")
print("Selesai:", QUEUE, "-> sekarang buka B_cpu_video.ipynb (runtime CPU), Run all.")
'''

END = """# 5. Finish: write everything to Drive and free the runtime (saves quota)
from google.colab import drive, runtime
drive.flush_and_unmount()
runtime.unassign()
"""

# ---------------------------------------------------------------- B
B_MD = """# B: footage + video + upload folder for every episode in the queue (T4 GPU when free, else CPU)

Runtime > Change runtime type > **T4 GPU** (2D shots ~2x, 3D shots ~5x faster than CPU); if Colab has no T4 left today,
choose **CPU**: it works, only slower. Then Runtime > **Run all**. Keep the tab open.
Queue: every episode in `code/code.zip` from `FROM` on whose voiceover is done (notebook A) and whose upload folder
is not (`upload/epNNN_video.mp4` missing). Episodes go one after another; a rerun resumes where it stopped
(footage, 2D shots and 1-minute chunks already on Drive are skipped).
Output on Drive per episode: `episodes/epNNN/upload/` = video, `.srt`, title, description, tags, chapters, checklist.
Also `chunks/` and `qc/report.md`. Thumbnails: your own.
Planned revisions run by themselves: `episodes/epNNN/edit/revisi.json` from code.zip (done once, marked in
`revisi_done.txt`). Manual revisions: set `EPISODE` and `REVISI` (e.g. `["01:20", "03:05"]`) and Run all: only the 1-minute chunks covering them
are rebuilt. Errors: `logs/colab_error.md` on Drive, then type **cek error colab** in Claude Code.
"""

B_P = """# 1. Parameters (usually nothing to edit)
FROM = "ep003"     # queue starts at this episode
EPISODE = ""       # one episode only, e.g. "ep005" (needed for REVISI); empty = the whole queue
REVISI = []        # with EPISODE: e.g. ["01:20", "03:05"]
RUN_FOOTAGE = True
GL = "auto"        # "auto": angle-egl on a T4 runtime (2-6x faster, measured 2026-12-12), swangle on CPU
"""

B_START = "# 2. Drive, code, queue, Node 20 + Remotion + Chrome\nNOTEBOOK = \"B_cpu_video\"\n" + COMMON + r'''
def todo(e):
    d = R / "episodes" / e
    return ((d / "vo" / "durations.json").exists() and (WORK / "episodes" / e / "edit" / "plan.json").exists()
            and not (d / "upload" / f"{e}_video.mp4").exists())
def revisi_of(e):
    """Planned revision from code.zip: episodes/epNNN/edit/revisi.json {"id": ..., "times": [...]}; done once its id
    is in Drive episodes/epNNN/revisi_done.txt. Lets Claude queue revisions without editing this notebook."""
    f = WORK / "episodes" / e / "edit" / "revisi.json"
    if not f.exists(): return None
    r = json.loads(f.read_text())
    done = R / "episodes" / e / "revisi_done.txt"
    return None if done.exists() and r["id"] in done.read_text() else r
REV = {EPISODE: REVISI} if EPISODE else {e: r["times"] for e in ALL if e >= FROM and (r := revisi_of(e))}
QUEUE = [EPISODE] if EPISODE else [e for e in ALL if e >= FROM and (todo(e) or e in REV)]
print(f"{NCPU} CPU. Queue:", QUEUE or "empty (nothing to do)")
if QUEUE:
    try:
        # Node 20 (>= 20.19: the Remotion CLI bundles with Rspack); node_modules cached on Drive _cache/node/
        node = Path("/content/node20")
        if not (node / "bin/node").exists():
            subprocess.run("curl -fsSL https://nodejs.org/dist/v20.20.2/node-v20.20.2-linux-x64.tar.xz | tar -xJ -C /content"
                           " && mv /content/node-v20.20.2-linux-x64 /content/node20", shell=True, check=True)
        os.environ["PATH"] = f"{node}/bin:" + os.environ["PATH"]
        subprocess.run("apt-get -qq update && apt-get -qq install -y fonts-liberation libnss3 libatk-bridge2.0-0 libgbm1 "
                       "libxkbcommon0 libcups2 libxcomposite1 libxdamage1 libxrandr2 libpango-1.0-0 libasound2t64 "
                       "|| apt-get -qq install -y libasound2", shell=True, capture_output=True)
        rem = WORK / "remotion"; cache = R / "_cache/node" / "node_modules.tar"
        lock = (rem / "package-lock.json").read_bytes() if (rem / "package-lock.json").exists() else b""
        stamp = cache.with_suffix(".lock")
        ok = cache.exists() and stamp.exists() and stamp.read_bytes() == lock
        if ok and subprocess.run(["tar", "-xf", str(cache), "-C", str(rem)]).returncode != 0:
            print("node_modules cache unreadable: npm ci and a fresh cache")   # 2026-12-13: tar exit 2 on Drive
            shutil.rmtree(rem / "node_modules", ignore_errors=True); ok = False
        if not ok:
            sh("npm install", ["npm", "ci", "--no-audit", "--no-fund"], cwd=rem)
            cache.parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["tar", "-cf", str(cache), "node_modules"], cwd=rem, check=True); stamp.write_bytes(lock)
        if GL == "auto":
            GL = "angle-egl" if subprocess.run("nvidia-smi", shell=True, capture_output=True).returncode == 0 else "swangle"
        if GL == "angle-egl":   # Chrome on the T4: NVIDIA EGL from Colab's driver libraries (worked in C_gpu_render_test)
            subprocess.run("apt-get -qq install -y libegl1 libvulkan1 vulkan-tools mesa-utils libgtk-3-0 libxss1 libdrm2",
                           shell=True, capture_output=True)
            nv = Path("/usr/lib64-nvidia")
            vend = Path("/usr/share/glvnd/egl_vendor.d/10_nvidia.json")
            if not vend.exists():
                vend.parent.mkdir(parents=True, exist_ok=True)
                vend.write_text('{"file_format_version": "1.0.0", "ICD": {"library_path": "libEGL_nvidia.so.0"}}\n')
            icd = Path("/usr/share/vulkan/icd.d/nvidia_icd.json")
            if not icd.exists():
                icd.parent.mkdir(parents=True, exist_ok=True)
                icd.write_text('{"file_format_version": "1.0.0", "ICD": {"library_path": "libGLX_nvidia.so.0", "api_version": "1.3"}}\n')
            os.environ["LD_LIBRARY_PATH"] = f"{nv}:" + os.environ.get("LD_LIBRARY_PATH", "")
        print("Remotion GL:", GL)
        sh("chrome", ["npx", "remotion", "browser", "ensure"] + (["--chrome-mode=chrome-for-testing"] if GL == "angle-egl" else []), cwd=rem)
        # Natural Earth layers for the "pd-vector" map basemap (public domain; not in git), cached on Drive _cache/ne/
        ne_cache, ne_dir = R / "_cache/ne", rem / "public/ne"
        ne_cache.mkdir(parents=True, exist_ok=True); ne_dir.mkdir(parents=True, exist_ok=True)
        for f in ["ne_10m_land", "ne_10m_lakes", "ne_10m_rivers_lake_centerlines", "ne_10m_admin_0_boundary_lines_land",
                  "ne_10m_admin_1_states_provinces_lines"]:
            c = ne_cache / f"{f}.geojson"
            if not c.exists():
                subprocess.run(["curl", "-fsSL", "-o", f"{c}.part",
                                f"https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/{f}.geojson"],
                               check=True)
                Path(f"{c}.part").rename(c)
            shutil.copy2(c, ne_dir / c.name)
    except SystemExit: raise
    except Exception: fail("setup", traceback.format_exc())
'''

B_LOOP = r'''# 3. Every episode in the queue: footage -> 2D/3D shots -> 1-minute chunks -> final (-14 LUFS) -> QC -> .srt + upload/
for ep in QUEUE:
    CUR["ep"] = ep; REVISI = REV.get(ep) or []
    EPD = R / "episodes" / ep; WEP = WORK / "episodes" / ep
    final = EPD / "renders" / f"{ep}_final.mp4"
    env = {"LIBRARY_ROOT": str(R)}
    try:
        if RUN_FOOTAGE:
            sh("footage download", [sys.executable, "-I", "tools/download_footage.py", str(EPD)], cwd=WORK, env=env)
            sh("footage prep", [sys.executable, "-I", "tools/prep_footage.py", str(EPD)], cwd=WORK, env=env)
        for sub in ["vo", "footage/raw", "music", "renders/remotion"]:      # inputs to local disk
            if (EPD / sub).exists(): shutil.copytree(EPD / sub, WEP / sub, dirs_exist_ok=True)
        rdur = WORK / "remotion" / "src" / ep / "durations.json"
        if rdur.exists():   # batch episodes: beat lengths from this VO -> vo_map.json + Remotion durations
            sh("vo timing", [sys.executable, "-I", "tools/vo_timing.py", str(WEP), str(rdur)], cwd=WORK)
            shutil.copy2(WEP / "edit" / "vo_map.json", EPD / "edit" / "vo_map.json")
        if REVISI or not (final.exists() and (EPD / "qc" / "report.md").exists()):
            # Remotion shots: each finished shot goes to Drive at once (COPY_TO), so a rerun skips it
            sh("remotion", ["node", "render_folder.mjs", f"{ep}-", str(WEP / "renders/remotion")], cwd=WORK / "remotion",
               env={"REMOTION_GL": GL, "REMOTION_CHROME_MODE": "chrome-for-testing" if GL == "angle-egl" else "headless-shell", "SKIP_EXISTING": "1", "REMOTION_CONCURRENCY": str(NCPU),
                    "COPY_TO": str(EPD / "renders/remotion")})
            sh("video", [sys.executable, "-I", "tools/rough_cut.py", str(WEP)], cwd=WORK,
               env={"ROUGHCUT_CPU": "1", "RESUME": "1", "CHUNK_DIR": str(EPD / "chunks"),
                    "REVISI": ",".join(REVISI), "FINAL": str(final)}, quiet="SEG")
            sh("qc", [sys.executable, "-I", "tools/qc.py", str(WEP), str(final)], cwd=WORK)
            shutil.copytree(WEP / "qc", EPD / "qc", dirs_exist_ok=True)
        # subtitles from script.md + beat timing, then the upload folder (moves the final video into upload/)
        sh("srt", [sys.executable, "-I", "tools/make_srt.py", str(WEP)], cwd=WORK)
        shutil.copy2(WEP / "renders" / f"{ep}_subtitles.en.srt", EPD / "renders" / f"{ep}_subtitles.en.srt")
        if REVISI: (EPD / "upload" / f"{ep}_video.mp4").unlink(missing_ok=True)
        sh("upload folder", [sys.executable, "-I", "tools/make_upload.py", str(EPD)], cwd=WORK)
        if not EPISODE and revisi_of(ep):
            with open(R / "episodes" / ep / "revisi_done.txt", "a") as fh: fh.write(revisi_of(ep)["id"] + "\n")
        status(ep, f"Colab B: upload/ ready (video, .srt, title, description, tags, chapters). revisi={REVISI or 'none'}")
    except SystemExit: raise
    except Exception: fail("video", traceback.format_exc())
(LOGS / "colab_error.md").unlink(missing_ok=True)
(LOGS / "colab_ok.md").write_text(f"B_cpu_video ok: {QUEUE}, revisi={REV}, "
                                  f"{datetime.datetime.now().isoformat(timespec='seconds')}\n", encoding="utf-8")
print("Selesai:", QUEUE, "-> video siap upload di episodes/<ep>/upload/")
'''


def cell(src, kind="code"):
    c = {"cell_type": kind, "metadata": {}, "source": src.splitlines(keepends=True)}
    if kind == "code":
        c.update(execution_count=None, outputs=[])
    return c


def nb(cells, gpu):
    meta = {"kernelspec": {"name": "python3", "display_name": "Python 3"}, "language_info": {"name": "python"},
            "colab": {"provenance": []}}
    if gpu:
        meta["accelerator"] = "GPU"; meta["colab"]["gpuType"] = "T4"
    return {"nbformat": 4, "nbformat_minor": 0, "metadata": meta, "cells": cells}


out = Path("notebooks")
(out / "A_gpu_tts.ipynb").write_text(json.dumps(nb([cell(A_MD, "markdown"), cell(A_P), cell(A_START), cell(A_INSTALL),
                                                    cell(A_LOOP), cell(END)], True), indent=1, ensure_ascii=False) + "\n")
(out / "B_cpu_video.ipynb").write_text(json.dumps(nb([cell(B_MD, "markdown"), cell(B_P), cell(B_START), cell(B_LOOP),
                                                      cell(END)], True), indent=1, ensure_ascii=False) + "\n")
print("written")
