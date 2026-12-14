# VOICE-DOCUMENT-ASSISTANT — Voice-Powered Visual Document Assistant

Speak a question about a document image and hear a spoken answer, with the source document named.

## Status

**Demonstration — small scale.**

This is our own small demonstration, built December 15, 2026 — the practical, user-facing edition of the voice-document road, paired with TEXTLESSRAG (one shared engine design, separate branding and samples, the same pattern as LOCALMIND + PRIVATE-DOCUMENT-QA in Wave 1). It runs end to end on this machine and the run is recorded in `docs/DEMO-RESULTS.md`. It is a demonstration, not a finished product.

**Read this plainly:** the upstream TextlessRAG research method answers spoken questions over document images *without* OCR and *without* speech-to-text. **This demo does not implement that method and does not claim it.** It lets a person speak a question about a document and hear the answer, using open tools that truly run on a CPU, with every step open and labelled: OCR reads the document, speech-to-text hears the question, word-matching retrieval finds the answer line, and text-to-speech speaks it.

## Why this foundation stands

Ordered by founder Nick Santiago on December 14, 2026, as one of the practical multimodal builds for future use. It stands beside the other multimodal foundation repositories created that day. Voice is a first-class door in this fleet — the founder's SPEAK ruling stands on MY PERSONAL BUDDY and SG BIBLE — and a person who cannot easily read a document should still be able to ask it a question out loud and hear the answer. That accessibility road is what this demonstration walks, at small scale.

## What works (proven by the recorded run)

- **Document images:** 2 original fictional documents in `samples/` — a public library member guide and a farmers market stallholder rules sheet, rendered cleanly with Pillow (big print, black on white).
- **OCR:** both images were read with RapidOCR (`make_samples.py --ocr`, following our MINICPM-OCR pipeline pattern). Real output is saved in `samples/output/ocr.json`: 18 lines indexed, and in this run all 18 lines were read exactly.
- **Retrieval:** a small TF-IDF index over the OCR lines (adapted from our own RAG-ANYTHING edition, pure Python standard library). The answer quotes the best-matching OCR line and cites the document image it came from. No made-up text.
- **Typed questions:** `run_demo.py` asks 6 prepared questions. Recorded result: **6/6 passed** (expected document ranked first, expected keyword in the quoted line).
- **Spoken questions, closed loop:** the demo speaks each question to a WAV file with eSpeak NG, transcribes it with the Vosk small English model, answers from the transcript, and speaks the answer to a WAV. Recorded result: **2/2 passed.**
  - Spoken: *"How many books can I borrow from the library?"* (2.21 s WAV) → heard exactly: *"how many books can i borrow from the library"* → answer: *"Members may borrow up to six books at one time."* (spoken answer 2.76 s WAV)
  - Spoken: *"Are plastic bags allowed at the market?"* (2.04 s WAV) → heard: *"the plastic bag allowed to the market"* → answer: *"Plastic bags are not allowed at the market."* (spoken answer 2.27 s WAV)
  - Honestly: an earlier spoken question, *"How much is the stall fee at the market?"*, was misheard as *"how much is left all the up to the market"* and failed. The demo's spoken questions are ones this small setup can hear well enough; not every question will survive. The transcripts above are shown exactly as heard.

## How to run

Typed questions need nothing beyond Python 3's standard library:

```bash
python3 voice_rag.py "How many books can I borrow?"
python3 run_demo.py    # 6 typed checks; speech part SKIPs cleanly if tools are missing
```

### Speech setup (free and open-source, fully offline)

```bash
python3 -m venv speech-venv
speech-venv/bin/pip install -r requirements.txt
# Download the small English speech model (about 40 MB) and unzip it:
#   https://alphacephei.com/vosk/models/vosk-model-small-en-us-0.15.zip
# Place the unzipped folder beside voice_rag.py, or point to it:
export VOSK_MODEL_DIR=/path/to/vosk-model-small-en-us-0.15

speech-venv/bin/python run_demo.py    # full demo, typed + spoken
speech-venv/bin/python voice_rag.py --say "Are plastic bags allowed at the market?" question.wav
speech-venv/bin/python voice_rag.py --ask-wav question.wav
speech-venv/bin/python voice_rag.py --speak-answer answer.wav "What day is the library closed?"
```

`--ask-wav` expects a 16 kHz mono 16-bit WAV (the format `--say` produces); it says so plainly and gives a conversion command if the file is different. If the speech tools are not installed, the speech commands fail with clear instructions — they never fake a result. Nothing leaves the device; there are no paid APIs.

Regenerating the samples (needs Pillow; OCR also needs rapidocr-onnxruntime):

```bash
python3 make_samples.py          # render the 2 document images
python3 make_samples.py --ocr    # render + OCR -> samples/output/ocr.json
```

## Honest ceilings

- **The upstream textless method is NOT implemented or claimed.** This demo uses OCR + speech-to-text + text-to-speech openly.
- **No generative LLM.** Answers are quoted OCR lines (extractive), not generated text.
- **Word-matching retrieval (TF-IDF), not embeddings.** A question phrased with very different words from the document may miss.
- **Speech is small-model quality.** eSpeak NG sounds robotic; the Vosk small model mishears words (see the real transcripts above, including the failed "stall fee" question). English only in this demo.
- **No live microphone or browser page in this edition.** Speech enters as a WAV file. A big-button page (show the document, press, speak, hear) is the natural next step, not part of this run.
- **Clean rendered English documents only were tested** — big print, black on white, generated by us. Photographs of real paper, handwriting, other languages, and messy layouts are not tested and not claimed.
- **Small scale:** 2 documents, 18 OCR lines. This proves the road end to end; it is not a large-corpus system.

## Upstream credit

This foundation is inspired by **TextlessRAG (xiepeijinhit-hue/textlessrag)**, credited by name.
License: unconfirmed — check upstream before use. No upstream code was copied, forked, or cloned into this
repository. Any future working edition must honour the upstream license and
credit the upstream project plainly.

The open tools this demo actually runs — RapidOCR, Vosk, eSpeak NG (via espeakng-loader), and Pillow — belong to their own projects under their own licenses; see `LICENSE-NOTE.md`.

## In this repository

- `voice_rag.py` — the engine: TF-IDF retrieval over OCR lines, extractive answers with document citations, speech in (Vosk) and speech out (eSpeak NG), clear errors when speech tools are missing
- `run_demo.py` — the demo harness: 6 typed checks + 2 closed-loop spoken checks, PASS/FAIL
- `make_samples.py` — renders the 2 sample document images; `--ocr` also runs RapidOCR into `samples/output/ocr.json`
- `samples/library-guide.png`, `samples/market-rules.png` — the original fictional document images
- `samples/output/ocr.json` — the real OCR output used by the engine
- `requirements.txt` — speech/OCR/sample dependencies (typed questions need none of them)
- `docs/DEMO-RESULTS.md` — the full real output of the recorded demo run
- `docs/WAVE-PLAN.md` — the Wave 2 plan, with the true results added
- `LICENSE-NOTE.md` — whose words are whose, in plain language

---

QUENNE Initiative · SAFEWAY GUARDIAN family · Every invention tells a story.
Every story protects a life.

*Founded by Nick Santiago · December 14, 2026. Demonstration edition built December 15, 2026.*
