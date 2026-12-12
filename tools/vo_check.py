"""Check rendered voiceover against tts.txt by transcribing each file with Whisper.

Usage:
    python tools/vo_check.py episodes/ep001/tts.txt [vo_dir_name]

Uses faster-whisper "small": on CUDA when available (Colab), else CPU (the laptop GPU is usually busy).
Prints paragraphs whose transcript differs from the text, and writes vo/check.md.
Regenerate the flagged ones with: tools/tts.py <tts.txt> --only N,M
"""
import difflib
import re
import sys
from pathlib import Path

from faster_whisper import WhisperModel

THRESHOLD = 0.90  # word-level similarity below this is flagged


ONES = "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def say(n):
    """Spoken form of an integer, as tts.txt spells it (years in pairs)."""
    if n < 20:
        return ONES[n]
    if n < 100:
        return TENS[n // 10] + ("" if n % 10 == 0 else " " + ONES[n % 10])
    if n < 1000:
        return ONES[n // 100] + " hundred" + ("" if n % 100 == 0 else " " + say(n % 100))
    if 1100 <= n <= 2099 and not (2000 <= n <= 2009):  # years: 1917 -> nineteen seventeen
        hi, lo = divmod(n, 100)
        return say(hi) + " " + ("hundred" if lo == 0 else ("oh " + ONES[lo] if lo < 10 else say(lo)))
    if n < 1_000_000:
        return say(n // 1000) + " thousand" + ("" if n % 1000 == 0 else " " + say(n % 1000))
    return str(n)


def words(s):
    s = s.lower().replace("-", " ").replace("%", " percent")
    s = re.sub(r"\$(\d)", r"\1", s)
    s = re.sub(r"(\d),(\d{3})", r"\1\2", s)
    s = re.sub(r"\d+", lambda m: say(int(m.group())), s)
    return re.findall(r"[a-z']+", s)


def main():
    tts = Path(sys.argv[1])
    paragraphs = [" ".join(p.split()) for p in tts.read_text(encoding="utf-8").split("\n\n") if p.strip()]
    vo = tts.parent / (sys.argv[2] if len(sys.argv) > 2 else "vo")
    import ctranslate2
    cuda = ctranslate2.get_cuda_device_count() > 0
    model = WhisperModel("small", device="cuda" if cuda else "cpu", compute_type="float16" if cuda else "int8")

    rows, flagged = [], []
    for i, text in enumerate(paragraphs, 1):
        wav = vo / f"{tts.parent.name}_{i:03d}.wav"
        if not wav.exists():
            rows.append(f"| {i} | missing | | |")
            flagged.append(i)
            continue
        try:  # decode with librosa when present: Colab's PyAV (pinned by chatterbox) breaks faster-whisper's decoder
            import librosa
            audio = librosa.load(str(wav), sr=16000)[0]
        except ImportError:
            audio = str(wav)
        try:
            segments, info = model.transcribe(audio, language="en", beam_size=5)
            heard = " ".join(s.text.strip() for s in segments)
        except RuntimeError as e:  # CUDA libraries missing (e.g. libcublas.so.12): fall back to CPU
            if not cuda:
                raise
            print(f"GPU failed ({e}); using CPU", flush=True)
            cuda = False
            model = WhisperModel("small", device="cpu", compute_type="int8")
            segments, info = model.transcribe(audio, language="en", beam_size=5)
            heard = " ".join(s.text.strip() for s in segments)
        ratio = difflib.SequenceMatcher(None, words(text), words(heard)).ratio()
        ok = ratio >= THRESHOLD
        if not ok:
            flagged.append(i)
        rows.append(f"| {i} | {ratio:.2f} | {info.duration:.1f}s | {'ok' if ok else 'CHECK: ' + heard} |")
        print(f"{i:03d} {ratio:.2f} {'ok' if ok else 'FLAG'}")

    report = ["| # | similarity | length | result |", "|---|---|---|---|", *rows, "",
              f"Flagged: {','.join(map(str, flagged)) or 'none'}"]
    (vo / "check.md").write_text("\n".join(report), encoding="utf-8")
    print("Flagged:", ",".join(map(str, flagged)) or "none")


if __name__ == "__main__":
    main()
