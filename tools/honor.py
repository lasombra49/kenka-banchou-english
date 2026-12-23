"""Honorifics version of KB1 (method from Kenka Bancho 2: a separate build; only lines that differ; the tone decides the line).
 1. Where the Japanese puts an honorific on a NAME, the English name gets it (Mr. Tashiro -> Tashiro-san). Speaker labels, titles
    (bancho, council president) and words that are not names (big bro, sir) stay normal English, as in KB2.
 2. Lines whose tone needs more than a suffix (mocking, grovelling, elongated, about dropping the honorific) are written by hand
    in script_en/honorifics/overrides.txt, with a tone note.
 3. Lines are re-wrapped only when too long, never to more lines, and letters are re-paired (filler `) for the 2-letter cells."""
import re
NAMES = {'蜂屋':'Hachiya','田城':'Tashiro','山田':'Yamada','山':'Yama','大竹':'Otake','靖子':'Yasuko','高嶋':'Takashima','菊永':'Kikunaga','菊':'Kiku',
 '石田':'Ishida','木下':'Kinoshita','レイナ':'Reina','真奈美':'Manami','早紀':'Saki','本山':'Motoyama','剛田':'Goda','岩谷':'Iwaya','阿佐見鉄也':'Tetsuya','阿佐見':'Asami',
 'ケン':'Ken','ヒロシ':'Hiroshi','チャーリー':'Charlie','シバ':'Shiba','チバ':'Chiba','直子':'Naoko','裕子':'Yuko','水谷':'Mizutani','江田島':'Etajima',
 '飯島':'Iijima','陽一':'Yoichi','陽':'Yo','芝原':'Shibahara','アライ':'Arai','梅吉':'Umekichi','遼子':'Ryoko','岩淵':'Iwabuchi','お船':'Ofune','てっ':'Tetsu','ヒロ':'Hiro'}
SUF = {'さん':'-san','さーん':'-saaan','君':'-kun','くん':'-kun','クン':'-kun','ちゃん':'-chan','チャン':'-chan','様':'-sama','先生':'-sensei','姉ちゃん':'-neechan','兄ちゃん':'-niichan'}
S = '|'.join(sorted(SUF, key=len, reverse=True)); CODE = r'(?:\$[SWVv]\d+|[\ue200-\uefff`])'
CODES = {'$PS':r'\$PS','$PF':r'\$PF','$HS':r'\$HS','$HF':r'\$HF','\ue100':'\ue100'}
def to_u(b):
    """bytes -> str; control codes become private-use characters (table returned)"""
    o = ''; tb = {}; i = 0; run = b''
    def put(x):
        nonlocal o, run
        o += run.decode('cp932'); run = b''
        if x == b'\x17\0': o += '\ue100'
        elif x[:1] == b'\x14': o += chr(0xe000 + x[1])
        else: c = chr(0xe200 + len(tb)); tb[c] = x; o += c
    while i < len(b):
        c = b[i]
        if c == 0x14 and i + 1 < len(b) and b[i + 1] < 16: put(b[i:i + 2]); i += 2
        elif c == 0x17 and b[i + 1:i + 2] == b'\0': put(b[i:i + 2]); i += 2
        elif c in (0x15, 0x16) and i + 4 < len(b): put(b[i:i + 5]); i += 5
        elif 0x81 <= c <= 0x9f or 0xe0 <= c <= 0xfc: run += b[i:i + 2]; i += 2
        else: run += b[i:i + 1]; i += 1
    return o + run.decode('cp932'), tb
def from_u(s, tb):
    o = b''
    for c in s:
        if c in tb: o += tb[c]
        elif c == '\ue100': o += b'\x17\0'
        elif '\ue000' <= c < '\ue010': o += bytes([0x14, ord(c) - 0xe000])
        else: o += c.encode('cp932')
    return o
clean = lambda s: re.sub(CODE, '', s)
JL = re.compile(r'^((?:%s)*[^「\n]{1,14}「)' % CODE); EL = re.compile(r'^((?:%s)*(?:\$[PH][SF]|[A-Z&][^:"\n]{0,24}?)`?%s*: ?%s*")' % (CODE, CODE, CODE))
def auto(jp, en):
    """-> (new English, problem or None). '' if nothing to do"""
    j = clean(jp); m = JL.match(j); jb = j[m.end():] if m and '「' in j else j
    # KB1 cutscenes can hold two speakers in one line: drop every later label as well
    jb = re.sub(r'(?m)^[^「\n]{1,10}「', '「', jb)
    out = en.replace('`', ''); prob = []
    pats = [(k, v, re.escape(v)) for k, v in NAMES.items()] + [(k, k, re.escape(k)) for k in CODES]
    for k, name, rx in sorted(pats, key=lambda x: -len(x[0])):
        tail = '[\ue000-\ue00f\r\n]*'
        hit = re.findall('%s%s(%s)' % (re.escape(k), tail, S), jb)
        if not hit: continue
        if k in ('山','菊','陽','ケン') and not re.search(r'(?<![\u4e00-\u9fff\u30a0-\u30ff])%s%s(?:%s)' % (k, tail, S), jb): continue
        if k == '水谷' and '裕子' in jb and '水谷さん' not in jb: continue
        suf = {SUF[h] for h in hit}
        if len(suf) > 1: prob.append('mixed suffix ' + k); continue
        suf = suf.pop(); bare = len(re.findall(re.escape(k), jb)) - len(hit)
        lab = EL.match(out); st = lab.end() if lab else 0; body = out[st:]
        first = '' if k in CODES else name[0]
        P = re.compile(r"(?:(?P<st>(?<![A-Za-z])[A-Z])-(?=(?:%s)*(?:Mr|Ms)\.)(?:%s)*)?(?:(?<![A-Za-z])(?:Mr|Ms)\.(?P<sp>(?:[ \r\n]|%s)+))?(?<![A-Za-z])%s(?P<col>`?[\ue000])?(?![A-Za-z]|-(?:san|kun|chan|sama|sensei|neechan|niichan|saaan))" % (CODE, CODE, CODE, rx))
        n = len(P.findall(body))
        if n == 0: prob.append('no "%s"' % name); continue
        if bare and n != len(hit): prob.append('%d of %d "%s"' % (len(hit), n, name))
        c = [0]
        def rep(m):
            c[0] += 1
            if bare and n != len(hit) and c[0] > len(hit): return m[0]
            keep = re.sub('[ `]', '', m['sp'] or '')
            s = (first + '-') if m['st'] else ''
            col = m['col'] or ''
            if k == '\ue100' or not col: return keep + s + name + (col + suf if col else suf)
            return keep + s + name + suf + col.replace('`', '')            # coloured fixed name: suffix takes the colour too
        out = out[:st] + P.sub(rep, body)
    lb = re.search('岩淵先生「', j)
    if lb: out = out.replace('Mr. Iwabuchi:', 'Iwabuchi-sensei:').replace('Mr. Iwabuchi`:', 'Iwabuchi-sensei:')
    if out == en.replace('`', ''): out = en
    return out, '; '.join(prob) or None
NW = 6                                                  # letters allowed for a player name when measuring
def width(l): return sum(2 if ord(c) > 0xff and not '\ue000' <= c <= '\uf000' and not '\uff61' <= c <= '\uff9f' else 1 for c in re.sub(r'\$[PH][SF]|\ue100', 'N' * NW, re.sub(r'\$(?:[SWVv]\d+|ED|BT|c\d)|[\ue000-\ue00f\ue200-\uefff]', '', l)))
def rewrap(s, nl, lim, grow=False, old=''):
    """move words down only from changed lines that are too long, never past a voice/page code; keeps the number of lines. -> (text, fits)"""
    L = s.split(nl); keep = set(old.replace('`', '').split(nl)); i = 0; ok = True
    while i < len(L):
        while width(L[i].rstrip()) > lim and L[i] not in keep and ' ' in L[i].strip():
            a, b = L[i].rstrip().rsplit(' ', 1); nx = L[i + 1] if i + 1 < len(L) else None
            if nx is None and grow and len(L) == 1: L.append('')         # a one-line cutscene line may use the second line
            elif nx is None or not clean(nx).strip() or '\ue200' <= nx[0] < '\uf000': break
            L[i] = a; L[i + 1] = (b + ' ' + L[i + 1].lstrip()).rstrip(' ')
        if width(L[i].rstrip()) > lim and L[i] not in keep: ok = False
        i += 1
    return nl.join(L), ok
def loose(t):
    """regex for a piece of English that may have codes, fillers or a line break inside"""
    g = '(?:%s|[\r\n])*' % CODE
    return g.join('(?:[ \r\n]|%s)+' % CODE if c == ' ' else re.escape(c) for c in t)
def load_overrides(path):
    O = {}; tone = ''
    for l in open(path, encoding='utf8'):
        l = l.rstrip('\n')
        if l.startswith('#'): tone = l[1:].strip(); continue
        if not l.strip(): continue
        k, t = l.split('|', 1); O[k] = (tone, t)
    return O
def override(en, auto_en, rule, nl):
    """rule: 'ok' | '=full text' (/ line break, { } player/hero colour, [ } place colour, <N> name, ¤ next voice/page code) | old=>new||old=>new"""
    if rule == 'ok': return auto_en
    if rule[0] == '=':
        cs = [c for c in en if '\ue200' <= c < '\uf000']; o = ''
        for c in rule[1:].replace('<N>', '\ue100'): o += cs.pop(0) if c == '¤' else {'/': nl, '{': '\ue001', '[': '\ue003', '}': '\ue000'}.get(c, c)
        assert not cs, ('codes left', rule); return o
    s = auto_en.replace('`', '')
    for p in rule.replace('<N>', '\ue100').split('||'):
        a, b = p.split('=>'); s, n = re.subn(loose(a), lambda m: b.replace('/', nl), s, count=1); assert n, ('not found', a, clean(s))
    return s
CTL = re.compile(r'\$(?:S\d+|W\d+|V\d+|v\d+|ED|BT|PS|PF|HS|HF|c\d)|[\ue000-\ue00f\ue100\ue200-\uefff]')
NAMEC = re.compile(r'\$[PH][SF]|\ue100')
def repair(s, nl):
    """letters are drawn two per cell: a code is only read after an even number of letters. Rebuild all fillers (`)."""
    out = []
    ls = s.replace('`', '').split(nl)
    for ln, L in enumerate(ls):
        L = L.rstrip(' ')
        o = ''; i = 0; run = 0; rs = 0                  # rs = where the current run of letters starts in o
        while i < len(L):
            m = CTL.match(L, i)
            if m:
                if run % 2:
                    seg = o[rs:]; p = None
                    if NAMEC.match(m[0]) or m[0] == '\ue001':       # before a name put the filler where a gap looks natural
                        q = [x.end() for x in re.finditer(r'(?:\.\.\.|[.!?,:]"?) (?=\S)|: "', seg)]
                        p = rs + q[-1] if q else rs
                    if p is None: o += '`'
                    else: o = o[:p] + '`' + o[p:]
                    run += 1
                o += m[0]; i = m.end(); rs = len(o)
                continue
            c = L[i]
            if ord(c) > 0xff and not '\uff61' <= c <= '\uff9f': o += c          # full-width characters do NOT restart the count (probe, scene 785)
            else: run += 1; o += c
            i += 1
        if run % 2 and (nl == '\n' or ln < len(ls) - 1): o += ' '         # a line break needs an even count as well (seen in scene 685)
        out.append(o)
    return nl.join(out)
