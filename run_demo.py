#!/usr/bin/env python3
"""
VOICE-DOCUMENT-ASSISTANT demo harness - real checks, PASS/FAIL.

Part 1 (always runs, standard library only): 6 typed questions over the
OCR'd document images. A question passes when the expected document image
ranks first AND the expected keyword is in the quoted answer line.

Part 2 (runs when the speech tools are installed in this Python):
2 closed-loop spoken questions. For each one the demo:
  1. speaks the question to a WAV with eSpeak NG,
  2. transcribes the WAV with Vosk,
  3. answers from the transcript,
  4. speaks the answer to a WAV.
A spoken question passes when at least 2 expected keywords survive in the
transcript, the expected document ranks first, and both WAVs have real
duration. If the speech tools are missing, Part 2 prints SKIP with setup
instructions (it does not fake a pass).

WAV files are written to a temporary folder and their durations printed;
they are not kept in the repository.

Run:
  python3 run_demo.py                                   # typed part only
  ../venvs/speech/bin/python run_demo.py                # full, with speech
"""
import os
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import voice_rag

TYPED_QUESTIONS = [
    # (question, expected source image, expected keyword in answer line)
    ("How many books can I borrow?", "library-guide.png", "six"),
    ("What day is the library closed?", "library-guide.png", "monday"),
    ("Where can I study quietly?", "library-guide.png", "reading room"),
    ("How much is the stall fee?", "market-rules.png", "yen"),
    ("Are plastic bags allowed at the market?", "market-rules.png", "plastic"),
    ("What happens if heavy rain falls?", "market-rules.png", "cancelled"),
]

SPOKEN_QUESTIONS = [
    # (spoken question, keywords that must survive transcription (>=2),
    #  expected source image, expected keyword in answer line)
    (
        "How many books can I borrow from the library?",
        ["books", "borrow", "library"],
        "library-guide.png",
        "six",
    ),
    (
        "Are plastic bags allowed at the market?",
        ["plastic", "bags", "market"],
        "market-rules.png",
        "plastic",
    ),
]


def check_answer(query, expected_image, expected_keyword):
    text, results = voice_rag.answer(query)
    if not results:
        return False, text, "no result"
    top_score, top = results[0]
    ok = (
        top["source_image"] == expected_image
        and expected_keyword in top["text"].lower()
    )
    detail = f"top={top['source_image']} score={top_score:.3f}"
    return ok, text, detail


def main():
    passed = failed = 0
    print("=" * 70)
    print("VOICE-DOCUMENT-ASSISTANT demo - Part 1: typed questions over document images")
    print("=" * 70)
    passages = voice_rag.load_passages()
    docs = sorted({p["source_image"] for p in passages})
    print(f"Indexed {len(passages)} OCR lines from {len(docs)} document images: {docs}")
    for i, (q, image, keyword) in enumerate(TYPED_QUESTIONS, 1):
        ok, text, detail = check_answer(q, image, keyword)
        print(f"\n[{i}] {'PASS' if ok else 'FAIL'} ({detail})")
        print(text)
        passed += ok
        failed += not ok
    print(f"\nPart 1 result: {passed}/{passed + failed} typed questions passed.")

    print()
    print("=" * 70)
    print("VOICE-DOCUMENT-ASSISTANT demo - Part 2: closed-loop spoken questions")
    print("=" * 70)
    speech_passed = speech_total = 0
    try:
        import espeakng_loader  # noqa: F401
        import vosk  # noqa: F401

        if not voice_rag.find_vosk_model():
            raise RuntimeError("Vosk model folder not found (see README).")
    except Exception as e:
        print(f"SKIP: speech tools not available in this Python ({e}).")
        print("Install them as described in README 'Speech setup', then run")
        print("this demo with that Python to test the spoken loop.")
        print(f"\nTOTAL: typed {passed}/{passed + failed}, speech SKIPPED.")
        return 0 if failed == 0 else 1

    with tempfile.TemporaryDirectory() as tmp:
        for i, (q, keywords, image, keyword) in enumerate(SPOKEN_QUESTIONS, 1):
            speech_total += 1
            q_wav = os.path.join(tmp, f"question{i}.wav")
            a_wav = os.path.join(tmp, f"answer{i}.wav")
            q_dur = voice_rag.speak(q, q_wav)
            transcript = voice_rag.transcribe(q_wav)
            heard = [k for k in keywords if k in transcript.lower()]
            ok_answer, text, detail = check_answer(transcript, image, keyword)
            answer_line = ""
            _t, results = voice_rag.answer(transcript)
            if results:
                answer_line = results[0][1]["text"]
            a_dur = voice_rag.speak(answer_line, a_wav) if answer_line else 0.0
            ok = len(heard) >= 2 and ok_answer and q_dur > 0.5 and a_dur > 0.5
            speech_passed += ok
            print(f"\n[spoken {i}] {'PASS' if ok else 'FAIL'} ({detail})")
            print(f"  Spoken question : \"{q}\" ({q_dur:.2f} s WAV)")
            print(f"  Vosk transcript : \"{transcript}\"")
            print(f"  Keywords heard  : {heard} (need at least 2 of {keywords})")
            print(f"  Answer line     : \"{answer_line}\"")
            print(f"  Spoken answer   : {a_dur:.2f} s WAV")
    print(f"\nPart 2 result: {speech_passed}/{speech_total} spoken questions passed.")
    print(
        f"\nTOTAL: typed {passed}/{passed + failed}, "
        f"speech {speech_passed}/{speech_total}."
    )
    return 0 if failed == 0 and speech_passed == speech_total else 1


if __name__ == "__main__":
    raise SystemExit(main())
