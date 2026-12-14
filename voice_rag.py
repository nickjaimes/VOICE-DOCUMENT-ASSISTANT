#!/usr/bin/env python3
"""
VOICE-DOCUMENT-ASSISTANT - Demonstration edition, small scale.
Our own small implementation. No upstream code is used.

Honest shape of this demo (read this first):
- This is the practical, user-facing edition of the voice-document road,
  inspired by the upstream TextlessRAG idea (speech-based question
  answering over document images). The upstream research method skips OCR
  and speech-to-text entirely; this demo does NOT implement that method.
  It lets a person speak a question about a document image and hear the
  answer, using open tools that truly run on a CPU: OCR + speech-to-text
  + word-matching retrieval + text-to-speech. Every step is labelled.
- Document side: the sample document images in samples/ were read with
  RapidOCR (see make_samples.py --ocr); the OCR text is saved in
  samples/output/ocr.json. Each OCR line is one retrievable passage.
- Retrieval: a small TF-IDF index (adapted from our own RAG-ANYTHING
  edition), pure Python standard library. Answers are extractive: the
  best-matching OCR line is quoted, with the document image named as
  the source. There is no generative LLM in this edition.
- Speech in: Vosk small English model (offline). Speech out: eSpeak NG
  via espeakng-loader (offline). Both are optional: typed questions work
  with the standard library alone.

Usage:
  python3 voice_rag.py "How many books can I borrow?"
  speech-venv/bin/python voice_rag.py --say "your question" question.wav
  speech-venv/bin/python voice_rag.py --ask-wav question.wav
  speech-venv/bin/python voice_rag.py --speak-answer answer.wav "your question"
"""
import json
import math
import os
import re
import struct
import sys
import wave
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
OCR_PATH = os.path.join(BASE, "samples", "output", "ocr.json")
BRAND = "VOICE-DOCUMENT-ASSISTANT"

STOP = set("""a an the is are was were be been of to in on at for and or by with from as it its
this that these those what which who when where how why can do does should would i you we they he she
about into per may must if""".split())


def stem(word):
    """Very small stemmer so 'opens' matches 'open' and 'checks' matches 'check'."""
    for suffix in ("ing", "ed", "es"):
        if word.endswith(suffix) and len(word) > len(suffix) + 2:
            return word[: -len(suffix)]
    if word.endswith("s") and not word.endswith("ss") and len(word) > 3:
        return word[:-1]
    return word


def tokens(text):
    out = []
    for t in re.findall(r"[a-z0-9]+", text.lower()):
        if t in STOP:
            continue
        if len(t) > 1 or t.isdigit():
            out.append(stem(t))
    return out


def load_passages(path=OCR_PATH):
    """Each OCR line of each document image becomes one passage."""
    if not os.path.exists(path):
        raise FileNotFoundError(
            f"OCR output not found at {path}. "
            "Regenerate it with: python make_samples.py --ocr "
            "(needs Pillow + rapidocr-onnxruntime)."
        )
    data = json.load(open(path, encoding="utf-8"))
    passages = []
    for doc in data["documents"]:
        for line in doc["lines"]:
            passages.append(
                {
                    "source_image": doc["image"],
                    "title": doc["title"],
                    "text": line["text"],
                    "confidence": line.get("confidence"),
                }
            )
    return passages


class Index:
    """TF-IDF index, adapted from our own RAG-ANYTHING edition."""

    def __init__(self, passages):
        self.passages = passages
        self.N = len(passages)
        df = Counter()
        tfs = []
        for p in passages:
            c = Counter(tokens(p["text"]))
            tfs.append(c)
            for t in c:
                df[t] += 1
        self.idf = {t: math.log((self.N + 1) / (n + 1)) + 1.0 for t, n in df.items()}
        self.vecs, self.norms = [], []
        for c in tfs:
            v = {t: (1 + math.log(n)) * self.idf[t] for t, n in c.items()}
            self.vecs.append(v)
            self.norms.append(math.sqrt(sum(x * x for x in v.values())) or 1.0)

    def search(self, query, top_k=3):
        q = Counter(tokens(query))
        if not q:
            return []
        qv = {
            t: (1 + math.log(n)) * self.idf.get(t, math.log(self.N + 1) + 1.0)
            for t, n in q.items()
        }
        qn = math.sqrt(sum(x * x for x in qv.values())) or 1.0
        scored = []
        for i, v in enumerate(self.vecs):
            s = sum(qv[t] * v.get(t, 0.0) for t in qv) / (qn * self.norms[i])
            if s > 0:
                scored.append((s, i))
        scored.sort(reverse=True)
        return [(s, self.passages[i]) for s, i in scored[:top_k]]


def answer(query, top_k=3):
    """Extractive answer: quote the best OCR line, cite its document image."""
    idx = Index(load_passages())
    results = idx.search(query, top_k=top_k)
    if not results:
        return "No matching line was found in the document images.", []
    lines = [f"Question: {query}", "", "Answer (quoted from the document image):"]
    lines.append(f'  "{results[0][1]["text"]}"')
    lines += ["", "Sources (ranked):"]
    for s, p in results:
        lines.append(
            f"- samples/{p['source_image']} - {p['title']} (score {s:.3f}): \"{p['text']}\""
        )
    return "\n".join(lines), results


# ---------------------------------------------------------------- speech out

def speak(text, out_wav):
    """Synthesize speech to a 16 kHz mono WAV with eSpeak NG (offline).

    Raises RuntimeError with plain instructions if espeakng-loader is missing.
    Returns the duration in seconds.
    """
    try:
        import espeakng_loader
    except ImportError as e:
        raise RuntimeError(
            "Speech output needs espeakng-loader, which is not installed in "
            "this Python. Install the speech tools (see README 'Speech setup') "
            "and run with that Python. Typed questions work without it."
        ) from e
    import ctypes

    lib = ctypes.CDLL(espeakng_loader.get_library_path())
    samples = []
    callback_type = ctypes.CFUNCTYPE(
        ctypes.c_int, ctypes.POINTER(ctypes.c_short), ctypes.c_int, ctypes.c_void_p
    )

    def _collect(wav, n, events):
        if wav and n > 0:
            samples.extend(wav[i] for i in range(n))
        return 0

    callback = callback_type(_collect)
    lib.espeak_Initialize.restype = ctypes.c_int
    # AUDIO_OUTPUT_RETRIEVAL = 1: samples come back through the callback.
    rate = lib.espeak_Initialize(
        1, 0, espeakng_loader.get_data_path().encode(), 0
    )
    if rate <= 0:
        raise RuntimeError("eSpeak NG failed to initialize.")
    lib.espeak_SetSynthCallback(callback)
    lib.espeak_SetVoiceByName(b"en-us")
    data = text.encode("utf-8")
    lib.espeak_Synth(data, len(data) + 1, 0, 0, 0, 0, None, None)
    lib.espeak_Synchronize()
    if not samples:
        raise RuntimeError("eSpeak NG produced no audio for that text.")
    # Resample to 16 kHz (what the Vosk model expects) by linear interpolation.
    ratio = rate / 16000.0
    out = []
    for i in range(int(len(samples) / ratio)):
        pos = i * ratio
        j = int(pos)
        frac = pos - j
        a = samples[j]
        b = samples[j + 1] if j + 1 < len(samples) else a
        out.append(int(a + (b - a) * frac))
    with wave.open(out_wav, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(16000)
        w.writeframes(struct.pack("<%dh" % len(out), *out))
    return len(out) / 16000.0


# ----------------------------------------------------------------- speech in

def find_vosk_model():
    """Locate the Vosk small English model folder, or return None."""
    candidates = []
    env = os.environ.get("VOSK_MODEL_DIR")
    if env:
        candidates.append(env)
    candidates += [
        os.path.join(BASE, "vosk-model-small-en-us-0.15"),
        os.path.join(BASE, "..", "venvs", "speech", "vosk-model-small-en-us-0.15"),
        os.path.expanduser("~/vosk-model-small-en-us-0.15"),
    ]
    for c in candidates:
        if os.path.isdir(c):
            return os.path.abspath(c)
    return None


def transcribe(wav_path, model_dir=None):
    """Transcribe a 16 kHz mono 16-bit WAV with Vosk (offline).

    Raises RuntimeError with plain instructions if Vosk or the model is
    missing, or if the WAV is not in the expected format.
    """
    try:
        from vosk import KaldiRecognizer, Model, SetLogLevel
    except ImportError as e:
        raise RuntimeError(
            "Speech input needs the vosk package, which is not installed in "
            "this Python. Install the speech tools (see README 'Speech setup') "
            "and run with that Python. Typed questions work without it."
        ) from e
    model_dir = model_dir or find_vosk_model()
    if not model_dir:
        raise RuntimeError(
            "Vosk model folder not found. Download vosk-model-small-en-us-0.15 "
            "from https://alphacephei.com/vosk/models, unzip it, and either "
            "place it beside voice_rag.py or set VOSK_MODEL_DIR to its path."
        )
    with wave.open(wav_path, "rb") as w:
        if w.getnchannels() != 1 or w.getsampwidth() != 2 or w.getframerate() != 16000:
            raise RuntimeError(
                f"{wav_path} must be 16 kHz mono 16-bit WAV for this demo "
                f"(got {w.getframerate()} Hz, {w.getnchannels()} channel(s), "
                f"{w.getsampwidth() * 8}-bit). Convert it first, for example: "
                f"ffmpeg -i in.wav -ar 16000 -ac 1 out.wav"
            )
        frames = w.readframes(w.getnframes())
    SetLogLevel(-1)
    rec = KaldiRecognizer(Model(model_dir), 16000)
    rec.AcceptWaveform(frames)
    return json.loads(rec.FinalResult()).get("text", "").strip()


def wav_duration(path):
    with wave.open(path, "rb") as w:
        return w.getnframes() / float(w.getframerate())


# ----------------------------------------------------------------------- CLI

def main(argv):
    if not argv:
        print(__doc__)
        return 1
    try:
        if argv[0] == "--say" and len(argv) == 3:
            dur = speak(argv[1], argv[2])
            print(f"Spoke {len(argv[1])} characters -> {argv[2]} ({dur:.2f} s)")
            return 0
        if argv[0] == "--ask-wav" and len(argv) == 2:
            transcript = transcribe(argv[1])
            print(f"Heard: \"{transcript}\"")
            text, _ = answer(transcript)
            print(text)
            return 0
        if argv[0] == "--speak-answer" and len(argv) >= 3:
            query = " ".join(argv[2:])
            text, results = answer(query)
            print(text)
            if results:
                dur = speak(results[0][1]["text"], argv[1])
                print(f"Spoken answer -> {argv[1]} ({dur:.2f} s)")
            return 0
        text, _ = answer(" ".join(argv))
        print(text)
        return 0
    except (RuntimeError, FileNotFoundError) as e:
        print(f"[{BRAND}] {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
