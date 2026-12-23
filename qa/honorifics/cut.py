import sys,os; sys.path[:0]=['tools']; import padprint as pp,textev
pj0=lambda a: pp.lead(a[3])+pp.visend(a[3])-2
def sweep(src,fall=None):
    out=[]
    for n in range(603,834,2):
        f=f'{n:05d}.bin'
        if not os.path.exists('pack_jp/'+f): continue
        j=open('pack_jp/'+f,'rb').read(); p=f'{src}/{f}'
        if not os.path.exists(p): p=f'{fall}/{f}'
        d=open(p,'rb').read(); J=pp.lines(j); E=pp.lines(d); ev={}
        for x in textev.events(j):
            if x[2]>=0: ev.setdefault(x[2],[]).append(x[0])
        st=sorted(s for v in ev.values() for s in v); dl=pp.deadlines(j)
        for i,(a,b) in enumerate(zip(J,E)):
            for s in ev.get(i,[]):
                dead=min([x for x in st if x>s]+[x for x in dl if x>s+pj0(a)],default=9e9); pe=s+pp.lead(b[3])+pp.visend(b[3]); pj=s+pp.lead(a[3])+pp.visend(a[3])
                if pe>dead: out.append((n,i,s,round(dead-s),round(pe-s),round(pj-s),dead in st,b[3]))
    return out
for a in sys.argv[1:]:
    r=sweep(*a.split(',')); print(a,len(r)); [print('  ',*x) for x in r]
