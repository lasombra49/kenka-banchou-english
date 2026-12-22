# Handoff: what the Kenka Bancho (KB1) English project learned, for Kenka Bancho 2

Written Dec 2026 at the end of the KB1 project, for a new session starting **Kenka Bancho 2: Full Throttle**
(喧嘩番長2 〜フルスロットル〜, PS2, Spike, 8 Mar 2007). KB1 shipped as v1.0 (= test build v0.9.41).

**Read before starting.** KB2 is by the same developer as KB1 (YSK / ワイズケイ), so the engine and file formats
are probably close. Nothing below is verified on the KB2 disc yet: check every format against the KB2 files before
relying on it. KB2 is bigger (the map is about 5 times larger), adds bikes and a level-up system ("漢の器"), and has
two story routes (極東連合編 / 東関狂走連合編). The hero is Takeda Tomoya, and KB1's hero Tanaka Yasuo returns as
the bancho to beat.

---

## 1. How the user works (keep doing this)

- **Repo from day one:** a separate private GitHub repo on `lasombra49` (e.g. `kenka-banchou-2-english`). Commit
  and push after every meaningful change and before every build sent to the user. KB1 lost its whole workspace once
  (script tables, tools, graphics) because they existed only in the container. Never commit the ISO or BIOS. Store
  the patched disc as a delta (`tools/isodelta.py`), so the repo can always rebuild the current build.
- **QA verdict files** (visual QA, story review) go in the repo too.
- **Deliveries:** private test builds in chat as a zip containing `KenkaBancho2_EN.ppf` (PPF 3.0),
  `applyppf.py` and `README.txt`, with the original and patched ISO SHA-1s and a "New in vX" changelog.
  **Never publish, upload or post a release without the user's say-so.**
- **Quality bar:** reads like an official localization, and every Japanese graphic is redrawn in English in the
  original style.
- **Research:** read Japanese sources and wikis so terms and tone are true to the period (Showa-style tsuppari
  culture).
- **The user's top cutscene priority:** no line skipped and no line cut mid-print. Matching the voice timing comes
  second (see §5).

## 2. Style rules the user approved for KB1 (a starting point, not binding)

The user's guidance for KB2: **choose the style by what fits the sequel best.** Treat the KB1 rules below as
defaults to weigh, not rules to copy. KB2 has new themes (bike gangs, route-specific factions), and some calls
(honorifics, which slang stays romanized, how ateji are handled) may go differently. Propose the KB2 style to the
user with reasons, and keep returning names consistent with KB1 unless there's a good reason to change one.

- **Slang, middle path:** keep only system, title and rank terms romanized: **bancho, shabazo / shabai,
  menchi beam, taiman**. Translate everyday slang into English slang.
- **Ateji** (gang-name kanji puns) are explained only in the slang dictionary, not in dialogue.
- **Names:** family name first (Tanaka Yasuo). Full given names, no initials. Pun names stay romanized, with a note.
- **Honorifics:** dropped, except **senpai** (it marks the school pecking order). A player asked why on the forum.
  The reasoning: honorifics in this series mostly show attitude, so that goes into the English wording instead.
- **Epithets** are translated ("Mad Dog" style).
- **Default player name** is in English letters. Player-name codes: `$PS` = surname, `$PF` = given name,
  `$HS` / `$HF` = the other name pair; in the English script they appear as "S" and "F", e.g. "the great F".

### KB1 glossary (reuse for characters, places and terms that return)

| Japanese | English | | Japanese | English |
|---|---|---|---|---|
| 田中ヤスオ | Tanaka Yasuo (default hero) | | 黒真連合 | the Kokushin Alliance |
| 極東線 | Kyokuto Line | | 四天王 | the Big Four |
| 國志摩高校 | Kunishima High (not "Kokushima") | | 番長 | bancho |
| 房曾工業 | Boso Tech | | シャバゾウ / シャバイ | shabazo / shabai |
| 剛田 | Goda | | タイマン | taiman |
| 本山 | Motoyama (Keizo) | | 啖呵 | tanka (big talk; "tanka battle") |
| 蜂屋 | Hachiya | | 舎弟 | underling |
| 菊永洋平 | Kikunaga Yohei | | パシリ | errand boy |
| 阿佐見 | Asami | | メンチビーム | menchi beam |
| 鈴原梅吉 | Suzuhara Umekichi | | ザコＡ / 不良Ａ / チンピラＡ | Thug A / Punk A / Hood A |
| 中西真奈美 | Nakanishi Manami | | 女ザコＡ | Girl Thug A |
| 大山田影照 | Oyamada Kageteru | | 極高生徒 | Kyokuto Student |
| 江田島一郎太 | Etajima Ichirota | | 岩淵先生 | Mr. Iwabuchi |
| 田城昌之 | Tashiro Masayuki | | 今井兄弟 | the Imai Twins |
| 岩淵正孝 | Iwabuchi Masataka | | | |

Other speakers, written as in KB1: Reina (レイナ), Saki (早紀), Iijima, Otake, Ishida, Kinoshita, Ken, Shinji,
Iwaya, Mizutani, Hiroshi, Yoichi (陽一), Yoji (陽二), Shibahara, Charlie, Mochida, Takashima, Yoshino, Yamada,
Sakaguchi, Ryoko (遼子), Ono. Also: 島村高校 = Shimamura High, 陣場高校 = Jinba High, 極高 = Kyokuto High.
Full names come from KB1's character table (pack file 00001: surname, given name, one-line profile), which is
the place to check spellings; KB2 probably has a similar table.

## 3. KB1 disc and file formats (start here when examining the KB2 disc)

### Disc
- KB1: SLPM-66035, one DVD (4,438,917,120 bytes). Almost everything is in `/DATA/BAN_PACK.TBL` + `BAN_PACK.DAT`.
- **TBL:** a 16-byte header `(0x10, dat size, count, 0)`, then `count` × `(offset, size)` u32 pairs (KB1: 11465
  entries, referred to here as files `00000`–`11464`).
- The patched DAT can grow: KB1 re-laid the pack out, moved `TERM.DAT`, and updated the TBL and the ISO9660
  directory records. Gaps between entries are zero.
- Tools: `tools/iso9660.py` (walk), `tools/pack.py` (read / extract), `tools/inject.py` (same-size in-place write),
  `tools/mkppf.py` (PPF 3.0), `tools/isodelta.py` (repo delta). These should work on KB2 with little or no change
  if the pack format matches.

### Text encoding
- Shift-JIS (cp932). English goes in as half-width ASCII.
- The font has half-width Latin glyphs. A checker box on screen means a broken 2-byte alignment or a line past the
  box limit.
- Fragments that get joined into one string must keep 2-byte alignment, otherwise checker boxes appear (this hit
  the tanka battle text).
- A full-width digit right after a speed code is misread as part of the code (`$S1１…`).

### Cutscene scripts ("BCE" files: KB1 odd files 00603–00833)
- **Header:** `'BCE\0', 1, <end of text table>, …`. `u32[4]` = offset of the event-track section.
- **Text table:** consecutive records `[u32 recsize (multiple of 16)][00 00 00 03][u32 textlen incl. NUL][0]`,
  then the text, NUL and zero padding. The originals always have 0–15 bytes of padding; keep it that way.
  Records are found by signature, see `tools/cutrec.py`. Text is stored in scene order.
- **Event tracks:** `tools/scene.py` walks them. Each is `[u32 size][u16 type][u16 ffff][u32][u32 actor][u32]`,
  followed by `[u32 nkeys]`, then keys of 0x100 bytes. Types seen: 0x101 (actor tracks), 0x102, 0x103, 0x104, 0x2.
  Keys hold start/end frame pairs. This was only partly decoded. **This timeline decides when the scene moves on
  to the next line (see §5).**
- **Inline codes:** `$Sn` print speed (frames per character; default 8). `$Wn` wait n frames. `$ED` ends a block
  and waits for the scene. `$PS $PF $HS $HF` are names. `$V`/`$v` are voice codes. `$BT` also exists.
  A backtick (0x60) was used in English as a half-character filler pause.
- **Japanese limits worth keeping to:** no single `$W` above 240. No 3-digit `$W` right after a line's last
  character unless `$ED` follows: **the game prints it as text** ("…alone.$W224" appeared on screen in v0.9.42).
  The Japanese script puts long pauses at the start of a line instead.

### Other text (formats rebuilt before the workspace reset, details lost)
KB1 also translated talk/field text, the ELF's fixed strings, item and bag descriptions (2-line box: a 3rd line
shows a checker box), the Bancho Dictionary, tanka battles, phone calls, girlfriend dialogue, carry-the-elder
requests and loading tips. The extract and insert code for those was lost in the reset, so **rediscover these on
KB2** and commit the tools straight away. Known constraints:
- **Choice bubbles** allowed only 12 characters; KB1 patched the game to allow 24 half-width characters
  (= 12 full-width).
- **Crew-name slots** on the status screen are short; long names become "Surname G.".

### Graphics
- Every Japanese texture was redrawn in English in the original style: titles, stamps, TURF TAKEN, FIGHT OVER!,
  stare-down shouts (OI! / HEY! / HUH?!), BUSTED / Gotcha!, CALLED, button prompts.
- Some banners are **built by the game from repeated slices of one texture** (the tanka prompt). Redraw around
  the slice order. Changing the wording beyond what the slices allow would need a code change, which the user
  turned down as too risky.
- Low-resolution menu labels (WEAPON / ITEMS) look pixelated by design: that's the source resolution.

### Movies
- The KB1 opening movie (PSS) was re-encoded with English narration lettering, and two more movies got subtitles.
- Lessons: give every picture its own timestamp (otherwise the shot stutters). Keep the lettering's dark edge tight
  rather than a soft glow. Watch for quality drops on in-between frames.

## 4. QA setup that worked

- **PCSX2 v2.9.243 AppImage**, downloaded from the official GitHub releases page. The user's save states only load
  in that exact version; memory card saves work in any version and carry over between builds. Run it headless on
  `Xvfb :1` with the software renderer (`Renderer = 13`). Settings and steps are in `NOTES.md` ("Emulator QA").
- **Input:** `qa/xkey.py` sends keys through XTEST (no xdotool needed). **Screenshots:** `import -display :1`.
- **Audio:** this machine has no sound device. Use **PCSX2's video capture (hotkey F10)**: it records the game's
  picture *and audio* at real game speed even when emulation is slow. This is how to check text against the voices.
- **OCR:** tesseract on the subtitle strip, to read every line automatically.
- **Check that every line actually appears**, not just that nothing is cut. v0.9.43 passed a "no codes, no
  cut-off" check while a whole line was missing.
- Ask the user for save states one step before the scene to test (navigating free roam blind is slow).

## 5. The cutscene-timing lesson (most important)

- English lines are longer, so at the original speed they got cut off when the scene moved on. KB1 v0.9.38 sped
  the text up (each line finishes in ≤ 70% of the Japanese print time, ≤ 55% if it needs more lines). Result: no
  cut-offs, but in some scenes text finishes and clears while the character is still talking. A forum player
  noticed. **That is the shipped state, and the user chose to keep it.**
- The fix attempted in v0.9.42/43 (extra waits between lines, assuming each line waits for the previous one)
  **was wrong**. The scene's own event timeline also moves lines on. A delayed line can be replaced before it ever
  appears (Girl Thug A's line in the intro vanished). The user reverted the build.
- **For KB2, do this properly from the start:** decode the event tracks to find each line's scene-driven start
  time. Then time each English line to fit its slot (start with its voice, finish before the next event), and check
  every scene in a capture with audio. Don't add pauses blindly.
- Short interjections ("Raaah!") must print fast, or they get cut after 2 letters.

## 6. Other pitfalls hit in KB1

- **Saves:** player-name spacing is stored in the save, so name-format changes need a new game. Save states made
  on another build can misbehave.
- **Texture edges:** text drawn too close to a texture cell's edge bleeds (dotted slivers) at high resolution.
  Keep letters clear of cell edges.
- **Centring:** check centring in every tab or bar (My Room, CHANGE, SETUP, difficulty menus all needed it).
- **Line breaks:** speech bubbles must not start a page with an empty first line.
- **Release:** the PPF is about 480 MB (movies dominate). The release zip was about 270 MB, fine for GitHub
  releases.

## 7. Suggested first steps for KB2

1. Get the user's KB2 ISO, record its serial and SHA-1, and create the private repo.
2. Check whether `/DATA/BAN_PACK.TBL/.DAT` exists with the same layout. Run `tools/pack.py` and
   `tools/cutrec.py` on it.
3. Inventory all text (cutscenes, talk, ELF, menus) and graphics; build extract and insert tools; commit them.
4. Agree a glossary with the user: reuse KB1 names for returning characters and places, and research new ones
   in Japanese sources.
5. Decode the cutscene event timeline before timing any English cutscene text (§5).
