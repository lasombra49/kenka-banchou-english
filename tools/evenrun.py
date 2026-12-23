"""The cutscene font draws half-width characters in pairs (two per full-width cell). A control code ($W, $S, $ED...)
is only recognised when an EVEN number of half-width characters precedes it since the last line break
(full-width characters in between do not restart the count; a line break itself needs an even count too, else it shows as
two checker boxes: both proven with probe lines in scene 785, Dec 2026); otherwise its '$' is drawn as text (v0.9.42 "alone.$W224", v0.9.45 "...?!$"). Every line of the shipped
v0.9.41 obeys this (14680 of 14680 codes). The backtick (0x60) is the filler that keeps the count even.
odd_codes(t) -> number of codes that break the rule (must be 0)."""
import re
TOK = re.compile(rb'\$(S[0-9]+|W[0-9]+|V[0-9]+|v[0-9]+|ED|BT|PS|PF|HS|HF)')
def odd_codes(t):
    bad = 0; i = 0; run = 0
    while i < len(t):
        m = TOK.match(t, i)
        if m: bad += run % 2; i = m.end(); continue
        b = t[i]
        if 0x81 <= b <= 0x9f or 0xe0 <= b <= 0xfc: i += 2
        elif b == 13 and t[i + 1:i + 2] == b'\n': bad += run % 2; run = 0; i += 2
        elif b in (13, 10): run = 0; i += 1
        else: run += 1; i += 1
    return bad
