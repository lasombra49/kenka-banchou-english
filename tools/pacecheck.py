"""Report, per cutscene line, EN start time vs JP start time inside $ED blocks (1.0 = in sync)."""
import sys, os, re; sys.path.insert(0, os.path.dirname(__file__)); import cutrec, padwait as pw
def check(pj, pe, alt=None):
    res = []
    for n in range(603, 834, 2):
        f = f'{n:05d}.bin'
        if not os.path.exists(f'{pj}/{f}'): continue
        src = f'{alt}/{f}' if alt and os.path.exists(f'{alt}/{f}') else f'{pe}/{f}'
        J = cutrec.find(open(f'{pj}/{f}', 'rb').read()); E = cutrec.find(open(src, 'rb').read())
        cj = ce = 0
        for i, (j, e) in enumerate(zip(J, E)):
            m = re.match(rb'\$W([0-9]+)', e[3]); lw = int(m.group(1)) if m else 0     # a leading wait delays the visible start
            if cj > 60: res.append(((ce + lw) / cj, f, i, cj, ce + lw))
            cj += pw.total(j[3]); ce += pw.total(e[3])
            if b'$ED' in j[3]: cj = ce = 0
    return res
def late_end(pj, pe, alt=None):
    """lines whose English finishes printing after the Japanese line did (block-relative)"""
    out = []
    for n in range(603, 834, 2):
        f = f'{n:05d}.bin'
        if not os.path.exists(f'{pj}/{f}'): continue
        src = f'{alt}/{f}' if alt and os.path.exists(f'{alt}/{f}') else f'{pe}/{f}'
        J = cutrec.find(open(f'{pj}/{f}', 'rb').read()); E = cutrec.find(open(src, 'rb').read())
        for i, s in enumerate(pw.starts(J, E, [e[3] for e in E])):
            if s[5] > s[4] + 0.5: out.append((f, i, s[4], s[5]))
    return out
if __name__ == '__main__':
    import statistics
    for lab, alt in (('v0.9.41', None), ('new', 'pack_new')):
        r = check('pack_jp', 'pack_en', alt); rr = [x[0] for x in r]
        print(lab, 'lines', len(r), 'median start ratio', round(statistics.median(rr), 2), 'starting < 0.8 of JP:', sum(x < 0.8 for x in rr), ' > 1.0:', sum(x > 1.0 for x in rr), ' finish printing after JP:', len(late_end('pack_jp', 'pack_en', alt)))
