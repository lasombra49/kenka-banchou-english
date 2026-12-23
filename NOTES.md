# Kenka Banchou (SLPM-66035) English — working notes

Never commit the ISO or BIOS. Original JP ISO SHA-1: 7d4535b91eca190ad2ec68bda046dd4b511b6f0b

## Rebuild the current English disc
    python3 tools/isodelta.py apply orig.iso delta/ en.iso      # then sha1sum en.iso == delta/layout.json sha1
`delta/` = the latest release disc stored as XOR/zlib against the JP ISO (pack entries, ELF, movies, TERM.DAT, TBL, directory sectors).
Refresh after every build:  python3 tools/isodelta.py make orig.iso en.iso delta/

## Tools
- iso9660.py  walk(f) -> (path, lba, size, dirrec offset)
- pack.py     /DATA/BAN_PACK.TBL (hdr 0x10,datsize,count=11465,0 then (off,size) pairs) + BAN_PACK.DAT
- cutrec.py   cutscene text records: [u32 recsize %16][00 00 00 03][u32 textlen incl NUL][0]{text}\0 pad
- cuttime.py  timing model: frames = cells * $S (default 8); SJIS char = 1 cell, ASCII/backtick = 0.5, $PS/$PF/$HS/$HF = 3, $Wn adds n; lines chain inside a block until $ED
- padwait.py  v0.9.42 re-pacing: adds end-of-line $W only (print speed untouched) so each line starts >= 0.95x JP start, never after it
- pacecheck.py  report EN/JP line-start ratios

## History
Latest: release/README_v0.9.43.txt (full changelog). delta/ = v0.9.41 disc (42/43 reverted, see below). NEVER add a wait after the last character of a line without $ED (game prints 3-digit ones literally) - leading waits only.



## Emulator QA (headless)
- PCSX2 v2.9.243 AppImage (user's version, save states need it) from GitHub releases; Xvfb :1; qa/xkey.py sends keys via XTEST.
- Pad: arrows, C=circle(confirm), X=cross, Return=Start. Hotkeys: F1 save state, F10 video capture (records game video+AUDIO at real speed, no sound device needed).
- ~/.config/PCSX2/inis/PCSX2.ini: Renderer=13 (software); [EmuCore/GS] EnableVideoCapture/EnableAudioCapture.
- v0.9.43 Motoyama scene (before Goda): all lines print fully, no stray codes (qa/motoyama_v0.9.43_ocr.txt).

## !! v0.9.42 / v0.9.43 cutscene re-pacing REVERTED - current base is v0.9.41 (delta/ = v0.9.41)
User reverted after v0.9.43 skipped Girl Thug A's line in the intro (00603 line 7).
Cause: the "lines chain inside a $ED block" model is WRONG. Lines are also advanced by the scene's own events.
Line 7 got a leading $W224 (would start at frame ~424); the scene moved on to line 8 before it showed, so it was never seen.
v0.9.42 also printed 3-digit trailing waits literally ("$W224" on screen).
Rule: do NOT add waits to cutscene lines until the scene event timeline (BCE track section, header u32[4]) is
understood and every changed scene is checked in a capture with audio. Tools padwait/textfix kept for reference only.

## v0.9.44: cutscene timing DECODED (supersedes the reverted 42/43 approach)
- tools/textev.py: each line has a scene event (text index + voice id) in the BCE event tracks; it starts there (+ leading $W).
- Line ending in $ED closes at event + print + all waits; a line without $ED stays until the next text event.
  Verified frame-exact on the intro (qa/intro_v0.9.41_linetimes.txt vs qa/intro_v0.9.44_linetimes.txt, qa/linetimes.py).
- tools/padclose.py: raises only the wait before $ED so EN closes when JP did (or 3 frames before the next text event).
- 41 of 2765 lines have no event (game-logic triggered): left alone.
- delta/ was v0.9.46 here (now v1.2, see the end). Build: scriptfix (pack_en->pack_base46), padprint (pack_base46->pack_print), inject both.

## !! Even half-width run before every code (evenrun.py) - the REAL cause of literal "$W224"/"$" on screen
The font draws half-width chars in pairs; a $ code is only recognised after an EVEN number of half-width chars
since the last full-width char / line break. The backtick 0x60 is the filler that keeps it even. v0.9.41: 14680/14680
codes obey it. v0.9.42 and v0.9.44/45-draft broke it by "folding" backticks into waits. Folding is removed;
padwait.fits() now rejects any line with odd_codes() > 0. Never delete or add a backtick or ASCII char without re-checking.
## v0.9.45: padprint.py - print at the Japanese pace (all $S x k, <=30) with the line done >= 0.75 s before the next event

## Scene jump tool (tools/scenejump.py)
- BAN_PACK.TBL lives in EE RAM at 0x0038E300 (entries from 0x0038E310). A pnach cheat (EnableCheats = true) rewrites
  entries 766/767 (Motoyama scene, triggered from qa/states/gate_before_motoyama.p2s, PCSX2 2.9.243) to scene N-1/N.
- Works: 757 (post-final-fight), 681 (Kikunaga). Froze: 603 (intro: needs the new-game setup; test it from New Game).
- Trigger from the gate state: Return (close notice), Up 3s, Right 1s, Up 4s, Circle. F10 = capture with audio.

## Known, accepted: double space after odd-length player names
The player name is stored padded to an even length ("Yasuo " in RAM) because letters are drawn in pairs; the script's
own space after $PS then shows as a wide gap ("Yasuo  couldn't", "Yasuo :"). Even-length names look normal.
User decided (Dec 2026) to leave it: the proper fix is a code change in the name-drawing routine, which can't be
verified without a full playthrough.

## Honorifics version (separate patch, Dec 2026; same method as Kenka Bancho 2)
- Normal patch untouched. script_en/honorifics/overrides.txt = hand-written lines with tone notes; the other .txt files there are
  GENERATED lists of every line that differs. The engine (tools/honor.py) adds the suffix the Japanese uses to the English name.
- Build: tools/build_honor.py pack_jp pack_en(v0.9.41) pack_base46(scriptfix) pack_hon -> tools/elfhonor.py en.elf hon.elf
  -> tools/inject2.py copy_of_v1.1.iso pack_hon hon.elf -> tools/mkppf.py. All files still fit in their 2048-aligned disc slots.
  Changed files are kept in honorifics/pack_changed_vs_v1.1.tar.xz.
- Program change (honorifics only): the player's name keeps its half-cell filler in FRONT ("`Yasuo") so "-kun" follows directly.
  Unit test: qa/honorifics/qa_elf.py. Old memory card saves ("Yasuo ") are converted when the character is created.
- Patched ISO SHA-1 38b5e18843a151f3fd8bbed5dd07157b01718c75, ELF CRC B4BD7137 (normal patch: BB39CE9F).

## Two bugs found in public v1.1 (normal patch) - fixed in the honorifics version and in v1.2
1. padprint used cutrec.find, which skips some records, so in scenes 605, 747 (Goda final battle) and 805 lines were timed with
   a neighbour's event. Effect: 3 lines are replaced up to 0.5 s before they finish printing (747 lines 14 and 37, 805 line 47).
2. Side events 8006, 8013, 8025, 8039, 8060: 4 animation offsets were not moved when the text grew.
Fixed in v1.2 (Dec 23, 2026): tools/build_v12.py, 8 pack files; only $S speeds / $W waits and animation offsets change.

## Letter-pair rule, corrected (probe lines on screen, scene 785)
Count half-width characters from the last line break; full-width characters do NOT restart the count. A $ code AND a line
break are only recognised at an even count (odd line break = two checker boxes, codes after it print as text).
v1.1: 0 exceptions in ~10,000 line breaks. tools/evenrun.py and build_honor.odd() check this.

## Current state (Dec 23, 2026)
- delta/ = v1.2 normal patch, ISO SHA-1 82c067c6e92c37fb02c3b651095d3bdb1f12f092 (same program as v1.1, CRC BB39CE9F).
- Honorifics from the repo alone: apply delta/ -> unpack honorifics/pack_changed_vs_v1.1.tar.xz -> tools/elfhonor.py on the disc's
  ELF -> tools/inject2.py. Gives 38b5e18843a151f3fd8bbed5dd07157b01718c75 (checked, also on top of v1.2).
- The honorifics patch is numbered v1.2 to match the normal one (first test zip was called v1.1; the patched disc is identical).
