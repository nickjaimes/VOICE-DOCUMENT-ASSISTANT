# License note — VOICE-DOCUMENT-ASSISTANT

Whose words are whose, in plain language.

## Ours

The code in this repository (`voice_rag.py`, `run_demo.py`,
`make_samples.py`), the sample documents and images, and the founding
notes are our own work, written for the QUENNE Initiative. The retrieval
core is adapted from our own RAG-ANYTHING edition, and the OCR step
follows our own MINICPM-OCR pipeline pattern.

## Upstream (not ours)

This foundation is inspired by **TextlessRAG
(xiepeijinhit-hue/textlessrag)**, credited by name. License: unconfirmed
— check upstream before use. No upstream code was copied, forked, or
cloned into this repository. All credit for the upstream work belongs
to its authors.

## Open tools this demo runs (not ours)

These are installed separately (see `requirements.txt`); none of their
code is copied into this repository. Each belongs to its own project
under its own license, as stated by that project — read and follow
those licenses before any redistribution:

- **RapidOCR / rapidocr-onnxruntime** — OCR engine (Apache License 2.0,
  as stated by the RapidAI project).
- **Vosk** — offline speech recognition (Apache License 2.0, as stated
  by the Vosk project), plus the `vosk-model-small-en-us-0.15` model,
  downloaded separately from alphacephei.com under its stated terms.
- **eSpeak NG** via **espeakng-loader** — text-to-speech (eSpeak NG is
  GPL version 3, as stated by the eSpeak NG project; espeakng-loader
  packages its library and data).
- **Pillow** — image rendering for the samples (HPND license, as stated
  by the Pillow project).

Nothing in this repository presents any of the above work as ours.
