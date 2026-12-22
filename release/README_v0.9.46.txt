Kenka Bancho (PS2, SLPM-66035) - English translation patch v0.9.46 (test build, private)

Unofficial English fan translation of Kenka Bancho (喧嘩番長, Spike, 2005) for PlayStation 2.
Everything is in English: story, cutscenes, menus, items, the Bancho Dictionary, tanka battles, phone calls,
girlfriend scenes, and the Japanese graphics (titles, stamps, banners, stare-down shouts), plus English
narration in the opening movie.

You need: your own copy of the Japanese game as an ISO image.
  Original ISO SHA-1: 7d4535b91eca190ad2ec68bda046dd4b511b6f0b  (4,438,917,120 bytes)
  Patched  ISO SHA-1: a441fa739b61c25c0a6d1cc9799c8dd24dbd05d3

How to apply (work on a COPY of your ISO - patching changes the file in place):
  Option A: PPF-O-Matic (Windows) or any PPF 3.0 patcher -> select the ISO and KenkaBancho_EN.ppf, Apply.
  Option B: Python 3:  python applyppf.py "Kenka Banchou (Japan).iso" KenkaBancho_EN.ppf

Play in PCSX2 or on a PS2. Start a new game (or load a memory card save; save states from other versions may not work).

Reporting problems: post a screenshot of anything that looks wrong (text running out of a box, leftover
Japanese, odd spacing or graphics glitches), say roughly where in the game it was, and attach a memory card
save if you can.

Credits: translation and hacking by lasombra49, made with extensive AI assistance (Claude by Anthropic).
Source and tools: https://github.com/lasombra49/kenka-banchou-english
Kenka Bancho is (c) 2005 Spike. This is a free fan project, not affiliated with Spike. Do not share patched ISOs.

Test build history
New in v0.9.46:
  - Fixed: the last line of a scene could be cut off by the scene's fade-out (the Saki scene's
    "...can he make Saki happy?!"). Lines now also finish printing well before any fade or scene end.
  - Fixed a missing word in the Saki scene: "Yasuo couldn't say how he truly felt..."

New in v0.9.45:
  - Cutscene text now prints at the pace of the voice: each line prints over about the time the Japanese line
    took (median 93%, was 60%), and is always fully printed at least 0.75 s before the next line comes up.
  - Lines no longer disappear while the character is still talking: each line that closes by itself stays on
    screen as long as the Japanese line did (or until just before the next line).
  - Start times are unchanged (every line still starts at its scene event), and the text itself is unchanged.
  (v0.9.44 was withdrawn before testing: 95 lines would have shown a stray "$".)

v1.0 = test build v0.9.41
New in v0.9.41:
  - Shop and job-agency prompts: the O / X / triangle button icons redrawn cleanly (round white ring, bigger
    symbol); leftovers of the old Japanese icons next to them removed.

New in v0.9.40:
  - TRANSFERS title: removed the dotted slivers at the letter edges (the stripe art next to the letter cells was
    bleeding in), letters kept clear of their cell edges, widest gaps (N-S, R-S) narrowed.

New in v0.9.39:
  - SETUP screen: EFFECTS lowered so it sits centred in its box like VOICE and MUSIC.

New in v0.9.38:
  - Cutscene timing tightened across the whole game: every line now finishes printing at <= 70% of the
    Japanese print time (<= 55% when the English needs more lines than the Japanese, since the window has
    to scroll). Fixes lines cut before the end, e.g. Yoichi's "...the Alliance boss alone!".
  - SETUP screen: VOICE now the same size as EFFECTS / MUSIC and centred in its box.

New in v0.9.37:
  - Field BAG item descriptions: the box holds 2 lines; a 3rd line showed as a checker box ("stamina.[]Effect").
    15 descriptions rewritten to fit 2 lines (Stamina Reverse, legendary weapons, taxi pass, charm, etc.).
  - "Stamin Reverse" -> "Stamina Reverse".
  - Police "Gotcha!" centred in the BUSTED burst.

New in v0.9.36:
  - Tanka prompt banner: the game builds it as one line from repeated slices of the texture; redrawn around that
    order so it reads "FIRE A TANKA!  FIRE OFF A COMEBACK!" (was "PRESS A BUTTON TO FIRSS A BE AUTI TANKA!").

New in v0.9.35:
  - Full given names instead of initials: Suzuhara Umekichi, Nakanishi Manami, Oyamada Kageteru,
    Etajima Ichirota, Tashiro Masayuki, Iwabuchi Masataka (surname was cut to "Iwabu").

New in v0.9.34:
  - Opening movie narration: tight dark edge around the letters instead of the wide soft glow, slightly wider
    word spacing, and steadier encoding (no quality drop on in-between frames).
  - Choice bubbles (e.g. "Leave it to me!" / "Reina, I really..."): options were cut at 12 letters; the game now
    allows the full 24 half-width characters, like 12 Japanese characters.
  - School name: Kokushima High -> Kunishima High everywhere (text and graphics).

New in v0.9.33:
  - Cutscene timing: lines that the scene moves on from without waiting (interrupted lines) now finish printing
    well before the cut (e.g. Reina's "...ganging up on one guy!" was cut at "ganging up o").
  - 12 lines that were timed far too slow (a full-width digit right after a speed code was misread) fixed, incl.
    the Asami narration ("...the last one standing...") and lines in the Reina episode.
  - Short interjections ("Raaah!", "D-d-dammit...") print fast so they are not cut after 2 letters.

New in v0.9.32:
  - Stare-down shouts (OI! / HEY! / HUH?!): clean drawn burst behind the words (no leftover edges).
  - Opening narration: full-width "？！" and curly apostrophes replaced (5 lines).
  - Face option "Usual face" -> "Usual Face".

New in v0.9.31:
  - Stare-down shouts (OI! / HEY! / HUH?!): redrawn bigger and bolder, slanted with a 3D drop like the original.
  - FIGHT OVER!: letters spaced by the actual letter shapes, so no more gaps inside the words.
  - GIVE UP / GET UP: tighter letter spacing.
  - Tanka prompt now reads "PRESS A BUTTON TO / FIRE A TANKA!" (the second line had two stray "!").

New in v0.9.30:
  - Speech bubbles that started a page with an empty first line (15 lines, e.g. "It wasn't such an awful").
  - Tanka battle: checker-box glyph fixed (fragments are kept 2-byte aligned again).
  - Tanka battle: 46 awkward winning lines reworded.

New in v0.9.29:
  - Crew names on the status screen: space between surname and given name; names too long
    for the slot are shortened to "Surname G." (e.g. "Otake M.").
  - Play time spacing on the status screen ("1 h 53 m 20s").
  - SHABAZO KING label redrawn taller to match SHABAI.
  - CHANGE menu: HAIR, SHOES, TOPS, ACC.1, ACC.2 and FACE centred in their tabs.
  - Transfers screen: specks and stray marks removed, TRANSFERS letter spacing evened out,
    Kuroyama Seaside Park tag made bigger.
  - CALLED stamp now covers the whole badge, tilted like the original.
  - MOVES tab in My Room: line through the E removed.
  - Call list: "Nakanishi M." gap fixed; school labels shortened the same way (Kyoku, Shima, Kshin...).
  - Loading tips: full stops added where lines looked unfinished.

New in v0.9.28:
  - FIGHT OVER!: the fill moves with the outline.

New in v0.9.27:
  - TURF TAKEN: the red fill moves with the outline.

New in v0.9.26:
  - TURF TAKEN: the two words sit together, centred under the school name.
  - FIGHT OVER! (behind GAME OVER): no gaps inside the words, the "!" right after, centred.

New in v0.9.25:
  - Carry-the-elder requests translated (all 15 of them, every reply and reaction).
  - Girlfriend scenes translated: Saki, Reina and Manami's dating talks, and what the
    other two girls say to you once you're going out with one of them.
  - Bento choice "Take <name>'s bento" translated.
  - About saves: in-game saves on the memory card carry over between builds; save states don't.

New in v0.9.24:
  - Police officer red bubbles ("Keep this up...", "Freeeeeze!", "Gotcha!"): text centred.

New in v0.9.23:
  - My Room menu: the highlighted word is centred in its tab for every option.
  - Field menu: the BAG title stays inside its frame.
  - Loading tips: the checkered box in place of a comma is gone (3 tips reworded).
  - The faint vertical line after some words (e.g. "White High Neck") at high resolution is gone.

New in v0.9.22:
  - Legend Book: two titles that ran past the edge of the list shortened (003, 019);
    small wording fixes in a few descriptions.

New in v0.9.21:
  - Opening movie: the walking shot with the narration no longer stutters (the picture behind each
    Japanese line was being held still while it flew in, then jumped; and the re-encoded part ran one
    frame late). Every picture now carries its own timestamp, also in the two subtitled movies.
  - Cutscene text prints faster: every line now finishes well before the scene moves on
    (e.g. "...kill 'em all!").
  - HUD: the stray dot under SP is gone.
  - Difficulty menu: EASY / NORMAL / HARD centred in their bars.
