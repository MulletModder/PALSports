# Light for the places, worked out once on the PC: lamps with soft shadows, light from the sky or the room, and dark corners.
# Every corner of every triangle gets its light; where the light changes quickly the triangle is cut into smaller ones.
import numpy as np
from embreex import rtcore_scene as rs
from embreex.mesh_construction import TriangleMesh
R=np.random.RandomState(5)
def sphere(n): i=np.arange(n)+.5; p=np.arccos(1-2*i/n); t=np.pi*(1+5**.5)*i; return np.stack((np.cos(t)*np.sin(p),np.cos(p),np.sin(t)*np.sin(p)),1)
DIRS=sphere(56)
class Bake:
    """amb: light from above, from below; lights: (pos, color, strength, reach, size); sun: (dir, color); crowd: light on the crowd at a place"""
    def __init__(s,tris,amb,lights=(),sun=None,aor=1.6,ao=.8,cap=1.2,bounce=.55):
        s.up,s.dn=[np.array(a,float) for a in amb]; s.L=[(np.array(p,float),np.array(c,float)*k,r,z) for p,c,k,r,z in lights]; s.sun=None if sun is None else (np.array(sun[0],float)/np.linalg.norm(sun[0]),np.array(sun[1],float)); s.aor,s.ao,s.cap,s.bounce=aor,ao,cap,bounce; s.mem={}
        s.sc=rs.EmbreeScene(); TriangleMesh(s.sc,np.array(tris,'f4').reshape(-1,3),np.arange(len(tris)*3,dtype='i4').reshape(-1,3))
    def hit(s,o,d,dist):
        q=s.sc.run(o.astype('f4'),d.astype('f4'),query='DISTANCE'); return q<dist-.03
    def light(s,P,N):
        """the light at the points P with the normals N"""
        n=len(P); O=P+N*.02; y=N[:,1:2]*.5+.5; amb=s.dn*(1-y)+s.up*y
        D=DIRS[None]*1.; k=len(DIRS); d=np.broadcast_to(D,(n,k,3)).reshape(-1,3); w=np.maximum(0,(np.repeat(N,k,0)*d).sum(1)); on=w>.02; h=np.zeros(n*k); 
        if on.any(): q=s.sc.run(np.repeat(O,k,0)[on].astype('f4'),d[on].astype('f4'),query='DISTANCE'); h[on]=np.clip(1-q/s.aor,0,1)
        occ=(h*w).reshape(n,k).sum(1)/w.reshape(n,k).sum(1); E=amb*(1-s.ao*occ)[:,None]
        for p,c,r,z in s.L:
            v=p-O; l=np.linalg.norm(v,axis=1); nl=np.clip(((v/l[:,None])*N).sum(1)*.9+.1,0,1); f=nl/(1+(l/r)**2)**2; go=f*c.max()>.012
            if not go.any(): continue
            vis=np.zeros(n); m=4 if z else 1
            for j in range(m):
                q=p+(np.array(((-1,0,-1),(1,0,-1),(-1,0,1),(1,0,1))[j])*z if z else 0); v=q-O[go]; l=np.linalg.norm(v,axis=1); vis[go]+=~s.hit(O[go],v/l[:,None],l-.02)/m
            E+=(f*vis)[:,None]*c
        if s.sun:
            nl=np.clip(N@s.sun[0],0,1); go=nl>0
            if go.any(): vis=np.zeros(n); vis[go]=~s.hit(O[go],np.repeat(s.sun[0][None],go.sum(),0),1e9); E+=(nl*vis)[:,None]*s.sun[1]
        return np.minimum(E,s.cap)
    def at(s,P,N):
        K=[(*map(int,np.round(p*200)),*map(int,np.round(n*20))) for p,n in zip(P,N)]; new={}
        for i,k in enumerate(K):
            if k not in s.mem and k not in new: new[k]=i
        if new:
            I=np.fromiter(new.values(),int)
            for a in range(0,len(I),4000): j=I[a:a+4000]; E=s.light(P[j],N[j]); [s.mem.__setitem__(K[i],e) for i,e in zip(j,E)]
        return np.array([s.mem[k] for k in K])
    def mesh(s,V,longest=2.5,short=.45,tol=.055,depth=4):
        """V: (n,3,9) corners x y z u v r g b a. Gives (m,3,9), lit"""
        V=np.array(V,float).reshape(-1,3,9); N=np.cross(V[:,1,:3]-V[:,0,:3],V[:,2,:3]-V[:,0,:3]); N/=np.linalg.norm(N,axis=1)[:,None]+1e-12; I=np.arange(len(V))
        for _ in range(depth):
            E=[s.at(V[:,i,:3],N) for i in range(3)]; cut=[]; M=[]
            for i in range(3):
                j=(i+1)%3; m=(V[:,i]+V[:,j])/2; l=np.linalg.norm(V[:,i,:3]-V[:,j,:3],axis=1); e=s.at(m[:,:3],N); M.append(m); cut.append((l>longest)|((l>short)&(np.abs(e-(E[i]+E[j])/2).max(1)>tol)))
            c=np.stack(cut,1); k=c.sum(1); 
            if not k.any(): break
            out=[V[k==0]]; on=[N[k==0]]; oi=[I[k==0]]
            def add(T,n,i): out.append(np.stack(T,1)); on.append(n); oi.append(i)
            q=k==3
            if q.any(): a,b,d=V[q,0],V[q,1],V[q,2]; x,y,z=[M[i][q] for i in range(3)]; [add(t,N[q],I[q]) for t in ((a,x,z),(x,b,y),(z,y,d),(x,y,z))]
            for i in range(3):
                j,h=(i+1)%3,(i+2)%3; q=(k==1)&c[:,i]
                if q.any(): m=M[i][q]; add((V[q,i],m,V[q,h]),N[q],I[q]); add((m,V[q,j],V[q,h]),N[q],I[q])
                q=(k==2)&~c[:,i] # the edges after i are cut
                if q.any(): m,o=M[j][q],M[h][q]; add((V[q,i],V[q,j],m),N[q],I[q]); add((V[q,i],m,o),N[q],I[q]); add((o,m,V[q,h]),N[q],I[q])
            I=np.concatenate(oi); r=np.argsort(I,kind='stable'); I=I[r]; V=np.concatenate(out)[r]; N=np.concatenate(on)[r] # painted floors stay in their order
        V=V.copy()
        for i in range(3): V[:,i,5:8]*=s.at(V[:,i,:3],N)
        return V
def bake(scene,glow=(),crowd=None,part=(),longest=2.5,short=.45,tol=.055,depth=4,**kw):
    """scene: {(order,flags,texture): [corner,...]}. glow: colors (0..255) that shine by themselves; part: textures that shine a little; crowd: what the light does to the crowd"""
    occ=[[v[:3] for v in L] for (o,fl,t),L in scene.items() if o==70 and not fl&1 and t!=8]; T=np.array([p for L in occ for p in L]).reshape(-1,3,3); b=Bake(T,**kw); G={tuple(int(255*x) for x in c) for c in glow}
    for key,L in scene.items():
        o,fl,t=key
        if fl&8: continue
        V=np.array(L,float).reshape(-1,3,9)
        if t==8: # the crowd is painted already
            if crowd: P=V[...,:3].reshape(-1,3); V[...,5:8]*=crowd(P).reshape(*V.shape[:2],3)
        else:
            sh=np.array([tuple(map(int,v[0,5:8])) in G for v in V],bool); A=V[~sh]
            if len(A): B=b.mesh(A,longest,short,tol,depth); 
            else: B=A
            if t in part and len(A): A2=B.copy(); A2[...,5:8]=B[...,5:8]*.55+100; B=A2
            V=np.concatenate((V[sh],B))
        V[...,5:9]=np.clip(V[...,5:9],0,255); scene[key]=[(*v[:5],*map(int,v[5:])) for v in V.reshape(-1,9)]
