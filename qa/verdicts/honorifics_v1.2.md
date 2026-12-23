# QA - Honorifics v1.2 (first built as "v1.1", same disc) (ISO SHA-1 38b5e18843a151f3fd8bbed5dd07157b01718c75)
- Automatic: 0 codes / line breaks at an odd count; 0 cutscene lines cut mid-print; every changed line has the honorific the Japanese
  uses (512 unique lines read by eye); all 11,465 pack entries read back; PPF applied to the original ISO gives the same SHA-1.
- PCSX2, cold boot + user's old memory card save: load screen, tutorial, scene 607 ("Yasuo: ..." no gap), status screen,
  street talk with Chiba (chiba_talk.png: "Yasuo-chan, right?" / "Chiba-chan").
- Scene jump: 785 ("Yasuo-kun...") and 685 to the end (scene685_subtitles.png).
- Found and fixed on the way: line breaks at an odd count (685 line 19); old saves kept the gap in cutscenes.
- NOT tested in the emulator: side events 7997-8072, phone texts, dating talk (format checks only), a full playthrough.
