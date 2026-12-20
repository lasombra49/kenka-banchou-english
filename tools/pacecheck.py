"""Report, per cutscene line, EN start time vs JP start time inside $ED blocks (1.0 = in sync)."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__)); import cutrec, padwait as pw
def check(pj, pe, alt=None):
    res = []
    for n in range(603, 834, 2):
        f = f'{n:05d}.bin'
        if not os.path.exists(f'{pj}/{f}'): continue
        src = f'{alt}/{f}' if alt and os.path.exists(f'{alt}/{f}') else f'{pe}/{f}'
        J = cutrec.find(open(f'{pj}/{f}', 'rb').read()); E = cutrec.find(open(src, 'rb').read())
        cj = ce = 0
        for i, (j, e) in enumerate(zip(J, E)):
            if cj > 60: res.append((ce / cj, f, i, cj, ce))
            cj += pw.total(j[3]); ce += pw.total(e[3])
            if b'$ED' in j[3]: cj = ce = 0
    return res
if __name__ == '__main__':
    import statistics
    for lab, alt in (('v0.9.41', None), ('new', 'pack_new')):
        r = check('pack_jp', 'pack_en', alt); rr = [x[0] for x in r]
        print(lab, 'lines', len(r), 'median start ratio', round(statistics.median(rr), 2), 'starting < 0.8 of JP:', sum(x < 0.8 for x in rr), ' > 1.0:', sum(x > 1.0 for x in rr))
