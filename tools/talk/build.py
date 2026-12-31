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
open(sys.argv[1],'w').write('\n'.join(out)+'\n'); print(n,'lines,',sum(x.startswith('[') for x in out),'sections')
