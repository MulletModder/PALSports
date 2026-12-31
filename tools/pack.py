# Packs models.bin and scenes.bin for the graphics chip: python3 tools/pack.py RAWDIR romfs
# Every corner is stored once and the triangles name it by number, and the places are cut into pieces with a box around each,
# so that pieces outside the picture are left out. What is seen stays exactly the same.
# Layout: 'PAK2', bytes of the head, numbers, corners, blocks | (first number, first corner) per block | head | numbers (u16) | corners
import sys,struct,numpy as np
src,dst=sys.argv[1:3]; PIECE=500 # triangles
def write(name,head,draws):
    idx=[];vtx=[];blk=[];seen={};base=0;nv=0;ni=0
    for tri in draws:
        new=len(set(tri)-seen.keys())
        if not blk or nv-base+new>65535: blk.append((ni,nv)); base=nv; seen={}
        for c in tri:
            k=seen.get(c)
            if k is None: k=seen[c]=nv-base; vtx.append(c); nv+=1
            idx.append(k)
        ni+=len(tri)
    i=np.array(idx,'<u2').tobytes(); i+=bytes(-len(i)%16)
    open(dst+'/'+name,'wb').write(struct.pack('<4s4i',b'PAK2',len(head),len(i)//2,nv,len(blk))+b''.join(struct.pack('<2i',*b) for b in blk)+head+i+b''.join(vtx))
    print(name,ni//3,'triangles,',ni,'corners now',nv,'in',len(blk),'blocks')
def corners(d,o,n): a=np.frombuffer(d,'V24',n,o); return [x.tobytes() for x in a]
d=open(src+'/models.bin','rb').read(); m,n=struct.unpack('<ii',d[:8]); o=8+m*8; T=np.frombuffer(d,'<i4',m*2,8).reshape(-1,2); V=corners(d,o,n)
write('models.bin',d[:o],[V[a:a+k] for a,k in T]) if (T[:,0]==np.cumsum(np.r_[0,T[:-1,1]])).all() else sys.exit('models out of order')
d=open(src+'/scenes.bin','rb').read(); n,=struct.unpack('<i',d[:4]); o=len(d)-n*24; q=np.frombuffer(d,'<i4',(o-4)//4,4); V=corners(d,o,n); P=np.frombuffer(d,np.dtype([('p','<3f4'),('r','V12')]),n,o)['p']
def cut(t): # t: numbers of triangles, in their order
    if len(t)<=PIECE: return [t]
    c=P[(t[:,None]*3+np.arange(3)).ravel()].reshape(-1,3,3).mean(1); a=np.ptp(c,axis=0).argmax(); s=np.median(c[:,a]); l=c[:,a]<s
    return [t] if l.all() or not l.any() else cut(t[l])+cut(t[~l])
head=b'';draws=[];p=first=0;cnt=[]
while p<len(q):
    k=q[p];rec=[]
    for tx,a,m,fl in q[p+1:p+1+4*k].reshape(-1,4):
        tr=np.arange(a//3,(a+m)//3)
        assert a%3==0
        for t in ([tr] if fl&1 or fl&4 else cut(tr)): # see-through pieces keep their order
            i=(t[:,None]*3+np.arange(3)).ravel(); b=P[i]; lo,hi=b.min(0),b.max(0)
            rec.append(struct.pack('<4i6f',tx,first,len(i),fl,*((lo+hi)/2),*((hi-lo)/2))); draws.append([V[j] for j in i]); first+=len(i)
    head+=struct.pack('<i',len(rec))+b''.join(rec);cnt.append(len(rec));p+=1+4*k
write('scenes.bin',head,draws);print('pieces per place',cnt)
