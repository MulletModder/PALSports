# joins the sport lines (sports.txt) and the lines of every kind of PAL (kinds.txt) into dialogue.txt
import sys,os
D=os.path.dirname(os.path.abspath(__file__)); W={'arrive':'When they arrive at a match','start':'Before the match','good':'Something goes well for them','bad':'Something goes badly for them','idle':'Small talk and thinking','win':'They win','lose':'They lose','greet':'You talk to them in the club house','any':'Whatever happens'}
out=open(D+'/sports.txt',encoding='utf-8').read().rstrip('\n').split('\n'); n=0
out+=['# What each kind of PAL says. A special PAL always uses its own lines, an everyday PAL about half of the time.','# Hazard suits and Threeman never speak.']
for l in open(D+'/kinds.txt',encoding='utf-8'):
    l=l.rstrip('\n')
    if l.startswith('@'): k,name=l[1:].split(' ',1); continue
    if not l: continue
    c,*L=l.split('|'); out.append('[%s.%s] %s | %s | %s'%(k,c,name,W[c],name)); L=list(dict.fromkeys(L)) if c!='arrive' else L
    for x in L:
        x=x.replace('Å','A'); assert len(x)<80 and all(31<ord(ch)<127 for ch in x),x; out.append(x); n+=1
NM={}; SP={}; cur=None
for f in ('pairs1.txt','pairs2.txt','pairs3.txt'):
    for l in open(D+'/'+f,encoding='utf-8'):
        l=l.rstrip('\n')
        if not l: continue
        if l[0]=='@': cur,nm=l[1:].split(' ',1); NM[cur]=nm; SP[cur]=[]; continue
        t,o,r=l.split('|'); assert all(len(x)<80 and all(31<ord(c)<127 for c in x) for x in (o,r)),l; SP[cur].append((t,o,r))
ALL=list(NM)+['silent','threeman','headhugger']; seen={frozenset((a,t)) for a in SP for t,_,_ in SP[a]}; miss=[(a,b) for i,a in enumerate(ALL) for b in ALL[i:] if frozenset((a,b)) not in seen and not (a==b or a in ALL[-3:])]
assert not miss,miss
out.append('# Poker: what one kind of PAL says to another. Each line: who it is for: the line | the answer')
for a in SP: out.append('[pair.%s] Texas hold\'em | %s talk to the others (for whom: line, then the answer) | two rivals'%(a,NM[a])); out+=['%s: %s | %s'%x for x in SP[a]]; n+=len(SP[a])
print(sum(map(len,SP.values())),'exchanges between kinds')
open(sys.argv[1],'w').write('\n'.join(out)+'\n'); print(n,'lines,',sum(x.startswith('[') for x in out),'sections')
