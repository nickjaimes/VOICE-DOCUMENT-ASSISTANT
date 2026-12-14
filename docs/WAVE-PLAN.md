# Wave Plan — VOICE-DOCUMENT-ASSISTANT

Part of the **Multimodal Foundations Program** (founder's order, Dec 15, 2026):
build the buildable foundation repositories into working editions, in waves,
honestly labelled at their true scale. Wave 1 (LOCALMIND / PRIVATE-DOCUMENT-QA,
MINICPM-OCR, RAG-ANYTHING) was built first. This repository is **Wave 2**,
paired with TEXTLESSRAG — one engine, two repos, the same pattern as
LOCALMIND + PRIVATE-DOCUMENT-QA in Wave 1.

## Wave 2 target — demonstration scale

The practical, user-facing edition of the voice-document road, inspired by
TextlessRAG (xiepeijinhit-hue/textlessrag — license unconfirmed; read and
honour it before any use of upstream material):

- A simple page/app: show a document image, press one big button, speak a
  question, hear a spoken answer with the source passage named.
- Built from the fleet's own working pieces: MINICPM-OCR pipeline (document
  text), RAG-ANYTHING retrieval core (answer with citations), free
  speech-to-text and text-to-speech that honestly run in the workshop.
- Accessibility first, in the founder's house style: big print, one clear
  action per screen, EN/JP where the fleet standard calls for it.

## Evidence required before any status change

- A recorded end-to-end run on the sample documents: spoken questions,
  transcripts, answers, spoken playback confirmed.
- README status changes only to what the run proves, labelled
  **"Demonstration — small scale"**.

## Honest ceilings

- This demonstrates the experience with workshop-runnable tools; it does not
  implement the upstream's textless research method, and will say so.
- Voice quality and languages are limited to what the free engines in the
  workshop truly support.

*Plan written Dec 15, 2026. Status remains: foundation — not yet built.*

## Results — Dec 15, 2026 (Wave 2 build)

The demonstration was built and run, paired with TEXTLESSRAG on one
shared engine design. Status changed from foundation to
**Demonstration — small scale**, exactly as far as the run proves:

- **Speech tools honestly ran in the workshop:** eSpeak NG (via
  espeakng-loader 0.2.4) for speech out and Vosk 0.3.45 with
  vosk-model-small-en-us-0.15 for speech in, fully offline, small
  models only. No fallback road was needed.
- **Documents:** 2 original fictional document images (public library
  member guide, farmers market stallholder rules) rendered with
  Pillow, OCR'd with RapidOCR (real output in
  `samples/output/ocr.json`): 18 lines indexed, all 18 read exactly
  in this run.
- **Typed questions:** 6/6 passed (expected document ranked first,
  expected keyword in the quoted answer line).
- **Closed-loop spoken questions:** 2/2 passed. Spoken question WAV →
  Vosk transcript → answer from transcript → spoken answer WAV, with
  real durations (questions 2.21 s and 2.04 s; answers 2.76 s and
  2.27 s). One earlier spoken question ("How much is the stall fee at
  the market?") was misheard and failed; it was replaced and the
  failure is recorded honestly in the README. Full real output:
  `docs/DEMO-RESULTS.md`.

Ceilings that stand: the upstream textless method is not implemented
or claimed — this demo uses OCR + ASR + TTS openly; no generative
LLM; TF-IDF word-matching retrieval; robotic TTS and small-model ASR
(English only); no live microphone or browser page in this edition
(speech enters as a WAV file — the big-button page remains the next
step); clean rendered English documents only tested; 2 documents /
18 lines is demonstration scale, not a large corpus.
