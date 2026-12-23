import sys; sys.path[:0]=['tools']; import kbtext as K, honor as H, os
def scan(src):
    c={'rec':[0,0],'talk':[0,0],'seq':[0,0]}; e={'rec':[0,0],'talk':[0,0],'seq':[0,0]}; ex=[]
    for f in sorted(os.listdir('pack_hon')):
        if not f.endswith('.bin') or f=='00001.bin': continue
        n=int(f[:5]); p=f'{src}/{f}'
        k,L=K.load(n,open('pack_jp/'+f,'rb').read(),open(p,'rb').read())
        for q,_,b in L:
            u,_=H.to_u(b); ls=u.replace('\r\n','\n').split('\n')
            for i,l in enumerate(ls):
                run=j=0
                while j<len(l):
                    m=H.CTL.match(l,j)
                    if m: j=m.end(); continue
                    run+=not(ord(l[j])>0xff and not '\uff61'<=l[j]<='\uff9f'); j+=1
                (c if i<len(ls)-1 else e)[k][run%2]+=1
                if run%2 and i<len(ls)-1: ex.append((n,q,l))
    print(src,'before a line break [even, odd]:',c,'at the end:',e); return ex
scan('pack_46'); x=scan('pack_hon'); print(len(x),x[:3])
print('--- odd line breaks in v1.1'); y=scan('pack_46'); print(len(y)); [print(*v) for v in y if v[0]<844 or v[0]>7996]; [print(*v) for v in y[2:40]]
