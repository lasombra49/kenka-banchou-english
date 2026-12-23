import sys,os,re; sys.path[:0]=['tools']; import refile; import kbtext as K, honor as H, pack as P, padprint as pp, textev, cutrec, evenrun
rd=lambda p:open(p,'rb').read()
f,dl,ent=P.read('en46.iso'); f.close(); grow=[]; same=ch=0; other=[]; late=[]
for fn in sorted(os.listdir('pack_hon')):
    if not fn.endswith('.bin'): continue
    n=int(fn[:5]); d=rd('pack_hon/'+fn); o,s=ent[n]; nxt=min([a for a,_ in ent if a>o],default=None)
    if len(d)>nxt-o: grow.append((n,s,len(d),nxt-o))
    if n==1: continue
    j=rd('pack_jp/'+fn); e=rd('pack_46/'+fn); A=K.load(n,j,e)[1]; B=K.load(n,j,d)[1]
    strip=lambda b: re.sub('[` ]+',' ',re.sub(r'-(?:san|kun|chan|sama|sensei|neechan|niichan)','',re.sub(r'\$[SW]\d+','',H.clean(H.to_u(b)[0]))))
    ev={}
    if n<844:
        for x in textev.events(j):
            if x[2]>=0: ev.setdefault(x[2],[]).append(x[0])
        st=sorted(s for v in ev.values() for s in v); dls=pp.deadlines(j)
    for (q,jt,a),(_,_,b) in zip(A,B):
        if a==b: same+=1
        else:
            ch+=1
            named=H.NAMEC.search(H.to_u(a)[0])
            if not named and not re.search(b'-(san|kun|chan|sama|sensei|neechan|niichan|saaan|kuuun)',b): other.append((n,q,a,b))
        if n<844 and len(ev.get(int(q),[]))==1:
            s0=ev[int(q)][0]; dead=min([x for x in st if x>s0]+[x for x in dls if x>s0],default=9e9)
            ea,eb=[s0+pp.lead(t)+pp.visend(t) for t in (a,b)]
            if eb>dead-20 and eb>ea+1: late.append((n,q,round(ea),round(eb),dead,b))
print('same',same,'changed',ch,'grow beyond slack',len(grow),grow[:20]); print('changed without honorific or name:',len(other),*other[:10],sep='\n '); print('late:',len(late),*late,sep='\n ')
