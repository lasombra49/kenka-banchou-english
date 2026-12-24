# Kenka Bancho English translation

Unofficial English fan translation of **Kenka Bancho** (喧嘩番長; PlayStation 2, Spike, 2005; SLPM-66035): the
tools and build data behind the patch.

**Just want to play?** Download the patch from [Releases](../../releases) and follow its README. This repository holds
no game you can play; you need your own copy of the Japanese game as an ISO.

**Found a bug?** [Report it](../../issues/new): untranslated text, typos, text running out of a box, graphics glitches,
crashes. A screenshot and a memory card save (`Mcd001.ps2`) help most.

## Two versions

| Patch | Names | Example |
|---|---|---|
| Normal (`KenkaBancho_EN`) | Natural English, honorifics dropped except senpai | "Mr. Tashiro" |
| Honorifics (`KenkaBancho_EN_Honorifics`) | Keeps the honorific the Japanese line uses | "Tashiro-san" |

Apart from the honorifics, the two are the same. You only need one: apply it to a clean copy of the original ISO, not on
top of the other one or an older version.

## What's translated

- Story, every cutscene, phone calls, girlfriend scenes, carry-the-elder requests and the tanka battles
- Menus, status screens, items and bag descriptions, loading tips and the Bancho Dictionary
- The Japanese graphics, redrawn in the original style: titles, TURF TAKEN / FIGHT OVER!, stare-down shouts,
  BUSTED / Gotcha!, button prompts and more
- The opening movie narration and the two subtitled movies
- Choice bubbles allow 24 half-width letters, so English options are not cut

Style: names are family name first (Tanaka Yasuo), and the game's own slang
terms (bancho, shabazo, menchi beam, taiman) stay romanized and are explained in the Bancho Dictionary.

## What's here

| Path | What it is |
|---|---|
| `delta/` | The current English disc (normal version) stored as a compact difference against the Japanese ISO (`tools/isodelta.py`). |
| `tools/` | Python tools: ISO9660 and `BAN_PACK` pack reading, cutscene text records, PPF 3.0 maker, injector. |
| `script_en/honorifics/`, `honorifics/` | The honorifics version: every line that differs, and its changed files. |
| `release/` | The README shipped with each release, with the full change history. |
| `qa/` | Headless PCSX2 test helpers and check records. |
| `NOTES.md` | Working notes: file formats, build steps, and decisions with their reasons. |

## Build the patched ISO yourself

Needs Python 3 with NumPy, and your own ISO of the Japanese game (SHA-1 `7d4535b91eca190ad2ec68bda046dd4b511b6f0b`,
4,438,917,120 bytes).

```sh
git clone https://github.com/lasombra49/kenka-banchou-english
cd kenka-banchou-english
python3 tools/isodelta.py apply "Kenka Banchou (Japan).iso" delta/ KenkaBancho_EN.iso
sha1sum KenkaBancho_EN.iso       # must match "sha1" in delta/layout.json
python3 tools/mkppf.py "Kenka Banchou (Japan).iso" KenkaBancho_EN.iso KenkaBancho_EN.ppf "Kenka Bancho English"
```

This gives the normal version. To turn that ISO into the honorifics version, see "Current state" in `NOTES.md`.

## Licence

Tools: MIT. Kenka Bancho is (c) 2005 Spike; this project is not affiliated with Spike. Do not share patched ISOs.

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are very welcome.
