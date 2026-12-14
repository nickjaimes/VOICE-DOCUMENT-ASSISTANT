# Demo results — VOICE-DOCUMENT-ASSISTANT

Real output of the recorded run, December 15, 2026. Nothing here is
edited or invented; transcripts are shown exactly as the speech model
heard them.

Command (speech tools installed in that Python; see README "Speech
setup"). The same demo under a plain Python runs the typed part and
prints an honest SKIP for the speech part:

```bash
../venvs/speech/bin/python run_demo.py
```

Before this run, the sample images were rendered and OCR'd with
`make_samples.py --ocr` (RapidOCR): 18 lines indexed, all 18 read
exactly in this run. The saved OCR output is
`samples/output/ocr.json`.

The spoken-question and spoken-answer WAV files are written to a
temporary folder during the run and their durations printed below;
they are not kept in the repository. Re-running the demo reproduces
them.

```text
======================================================================
VOICE-DOCUMENT-ASSISTANT demo - Part 1: typed questions over document images
======================================================================
Indexed 18 OCR lines from 2 document images: ['library-guide.png', 'market-rules.png']

[1] PASS (top=library-guide.png score=0.368)
Question: How many books can I borrow?

Answer (quoted from the document image):
  "Members may borrow up to six books at one time."

Sources (ranked):
- samples/library-guide.png - Sunnyvale Public Library - Member Guide (score 0.368): "Members may borrow up to six books at one time."
- samples/library-guide.png - Sunnyvale Public Library - Member Guide (score 0.144): "You can renew a book by phone or at the front desk."
- samples/library-guide.png - Sunnyvale Public Library - Member Guide (score 0.130): "Books may be kept for three weeks before they are due."

[2] PASS (top=library-guide.png score=0.748)
Question: What day is the library closed?

Answer (quoted from the document image):
  "The library is closed all day on Monday."

Sources (ranked):
- samples/library-guide.png - Sunnyvale Public Library - Member Guide (score 0.748): "The library is closed all day on Monday."
- samples/library-guide.png - Sunnyvale Public Library - Member Guide (score 0.198): "Sunnyvale Public Library - Member Guide"
- samples/market-rules.png - Green Valley Farmers Market - Stallholder Rules (score 0.169): "The stall fee is eight hundred yen for one day."

[3] PASS (top=library-guide.png score=0.245)
Question: Where can I study quietly?

Answer (quoted from the document image):
  "The reading room has quiet desks for study and homework."

Sources (ranked):
- samples/library-guide.png - Sunnyvale Public Library - Member Guide (score 0.245): "The reading room has quiet desks for study and homework."

[4] PASS (top=market-rules.png score=0.401)
Question: How much is the stall fee?

Answer (quoted from the document image):
  "The stall fee is eight hundred yen for one day."

Sources (ranked):
- samples/market-rules.png - Green Valley Farmers Market - Stallholder Rules (score 0.401): "The stall fee is eight hundred yen for one day."
- samples/market-rules.png - Green Valley Farmers Market - Stallholder Rules (score 0.173): "Stallholders may set up their stalls from 6 in the morning."

[5] PASS (top=market-rules.png score=0.880)
Question: Are plastic bags allowed at the market?

Answer (quoted from the document image):
  "Plastic bags are not allowed at the market."

Sources (ranked):
- samples/market-rules.png - Green Valley Farmers Market - Stallholder Rules (score 0.880): "Plastic bags are not allowed at the market."
- samples/market-rules.png - Green Valley Farmers Market - Stallholder Rules (score 0.106): "Green Valley Farmers Market - Stallholder Rules"
- samples/market-rules.png - Green Valley Farmers Market - Stallholder Rules (score 0.101): "If heavy rain falls, the market is cancelled for safety."

[6] PASS (top=market-rules.png score=0.608)
Question: What happens if heavy rain falls?

Answer (quoted from the document image):
  "If heavy rain falls, the market is cancelled for safety."

Sources (ranked):
- samples/market-rules.png - Green Valley Farmers Market - Stallholder Rules (score 0.608): "If heavy rain falls, the market is cancelled for safety."

Part 1 result: 6/6 typed questions passed.

======================================================================
VOICE-DOCUMENT-ASSISTANT demo - Part 2: closed-loop spoken questions
======================================================================

[spoken 1] PASS (top=library-guide.png score=0.335)
  Spoken question : "How many books can I borrow from the library?" (2.21 s WAV)
  Vosk transcript : "how many books can i borrow from the library"
  Keywords heard  : ['books', 'borrow', 'library'] (need at least 2 of ['books', 'borrow', 'library'])
  Answer line     : "Members may borrow up to six books at one time."
  Spoken answer   : 2.76 s WAV

[spoken 2] PASS (top=market-rules.png score=0.880)
  Spoken question : "Are plastic bags allowed at the market?" (2.04 s WAV)
  Vosk transcript : "the plastic bag allowed to the market"
  Keywords heard  : ['plastic', 'market'] (need at least 2 of ['plastic', 'bags', 'market'])
  Answer line     : "Plastic bags are not allowed at the market."
  Spoken answer   : 2.27 s WAV

Part 2 result: 2/2 spoken questions passed.

TOTAL: typed 6/6, speech 2/2.
```
