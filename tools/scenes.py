# The places: tennis court, ball park, bowling lanes, boxing ring, basketball hall and the club house. Output: scenes.bin
import numpy as np, struct, sys, os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); from bake import bake
TX=dict(white=0,grass=1,dirt=2,court=3,canvas=4,concrete=5,lane=6,parquet=7,crowd=8,ads=9,camo=10,bball=11,net=18,logo=19,line=20,grape=25)
CULL,BLEND,NOWR,NOTEST=16,1,2,4; SOLID=70; order=SOLID; auto=[0,None]; Ld=np.array((.3,.9,.35)); Ld/=np.linalg.norm(Ld); S=[]; cur=None
def new(): global cur; cur={}; S.append(cur); auto[:]=[0,None]
def put(t,P,U,c,n,lit=1,fl=CULL,shade=None):
    k=1; L=cur.setdefault((order if order!=SOLID or not fl&BLEND else 90,fl,TX[t]),[])
    for p,u in zip(P,U): q=shade(p) if shade else 1; L.append((*p,*u,*[int(min(255,max(0,255*k*q*v))) for v in c[:3]],int(255*c[3]) if len(c)>3 else 255))
def quad(a,b,c,d,t='white',col=(1,1,1),uv=((0,1),(1,1),(1,0),(0,0)),lit=1,fl=CULL,sub=1,shade=None):
    """corners counter-clockwise seen from the front"""
    a,b,c,d=[np.array(p,float) for p in (a,b,c,d)]; n=np.cross(b-a,d-a); n/=np.linalg.norm(n)+1e-9; uv=[np.array(u,float) for u in uv]
    su,sv=(sub,sub) if np.isscalar(sub) else sub
    f=lambda Q,s,r:(Q[0]*(1-s)+Q[1]*s)*(1-r)+(Q[3]*(1-s)+Q[2]*s)*r
    for i in range(su):
        for j in range(sv):
            q=[(i/su,j/sv),((i+1)/su,j/sv),((i+1)/su,(j+1)/sv),(i/su,(j+1)/sv)]; P=[f((a,b,c,d),*x) for x in q]; U=[f(uv,*x) for x in q]
            put(t,(P[0],P[1],P[2]),(U[0],U[1],U[2]),col,n,lit,fl,shade); put(t,(P[0],P[2],P[3]),(U[0],U[2],U[3]),col,n,lit,fl,shade)
class ground: # flat pieces on the ground: painted one over the other, without a depth test, so that nothing flickers
    def __init__(s,t,y): s.on=-.05<y<.1; s.t=t
    def __enter__(s):
        global order
        if s.on:
            if auto[1]!=s.t: auto[0]+=1; auto[1]=s.t
            order=auto[0]
        return CULL|(NOTEST if s.on else 0)
    def __exit__(s,*a): global order; order=SOLID
def floor(x0,z0,x1,z1,y=0,t='white',col=(1,1,1),k=1,sub=1,lit=0,shade=None):
    with ground(t,y) as f_: quad((x0,y,z1),(x1,y,z1),(x1,y,z0),(x0,y,z0),t,col,((x0*k,z1*k),(x1*k,z1*k),(x1*k,z0*k),(x0*k,z0*k)),lit,f_,sub,shade)
def box(x0,y0,z0,x1,y1,z1,col=(1,1,1),t='white',k=.5,bottom=False):
    u=lambda w,h:((0,h*k),(w*k,h*k),(w*k,0),(0,0)); X,Y,Z=x1-x0,y1-y0,z1-z0
    quad((x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1),t,col,u(X,Y)); quad((x1,y0,z0),(x0,y0,z0),(x0,y1,z0),(x1,y1,z0),t,col,u(X,Y)); quad((x1,y0,z1),(x1,y0,z0),(x1,y1,z0),(x1,y1,z1),t,col,u(Z,Y)); quad((x0,y0,z0),(x0,y0,z1),(x0,y1,z1),(x0,y1,z0),t,col,u(Z,Y)); quad((x0,y1,z1),(x1,y1,z1),(x1,y1,z0),(x0,y1,z0),t,col,u(X,Z))
    if bottom: quad((x0,y0,z0),(x1,y0,z0),(x1,y0,z1),(x0,y0,z1),t,col,u(X,Z))
def cyl(x,z,r,y0,y1,col=(1,1,1),n=10,r2=None,cap=True):
    r2=r if r2 is None else r2; A=[2*np.pi*k/n for k in range(n+1)]
    for a,b in zip(A,A[1:]):
        p=lambda t,q,y:np.array((x+q*np.sin(t),y,z+q*np.cos(t))); quad(p(a,r,y0),p(b,r,y0),p(b,r2,y1),p(a,r2,y1),'white',col)
        if cap: put('white',(np.array((x,y1,z)),p(a,r2,y1),p(b,r2,y1)),((0,0),)*3,col,np.array((0,1.,0)))
def beam(a,b,w,col=(1,1,1)): # a thin square bar between two points
    a,b=np.array(a,float),np.array(b,float); d=(b-a)/np.linalg.norm(b-a); u=np.cross(d,(0,1,0)) if abs(d[1])<.95 else np.array((1.,0,0)); u/=np.linalg.norm(u); v=np.cross(u,d)
    for p,q in ((u,v),(v,-u),(-u,-v),(-v,u)):
        P=[a+(p-q)*w,a+(p+q)*w,b+(p+q)*w,b+(p-q)*w]; P=P if np.dot(np.cross(P[1]-P[0],P[3]-P[0]),p)>0 else P[::-1]; quad(*P,'white',col)
def tree(x,z,h,kind,g=1):
    cyl(x,z,h*.045,0,h*.35,(.50,.36,.24),6,cap=False)
    if kind: [cyl(x,z,h*(.27-.07*i),h*(.22+.22*i),h*(.56+.22*i),(.20*g,.52*g,.30*g),8,0.001) for i in range(3)]
    else:
        for yy,r in ((.5,.30),(.72,.22)): cyl(x,z,h*r*.7,h*(yy-r*.75),h*yy,(.30*g,.64*g,.28*g),8,h*r,False); cyl(x,z,h*r,h*yy,h*(yy+r*.8),(.36*g,.72*g,.32*g),8,h*r*.45)
CR=np.random.RandomState(21); SKN=[(1,.88,.76),(.94,.75,.57),(.80,.57,.40),(.63,.42,.30),(.49,.33,.24)]; HRC=[(.23,.16,.14),(.14,.13,.15),(.55,.34,.21),(.89,.72,.41),(.78,.38,.18),(.60,.61,.63)]; SHC=[(.93,.28,.25),(.98,.77,.24),(.25,.55,.93),(.33,.77,.42),(.96,.96,.98),(.67,.38,.86),(.98,.55,.24),(.24,.77,.77),(.95,.50,.70)]
WUV=((.97,.97),)*3; PALC=[0,0]
FSK=[(0,1),(2,3),(4,5),(6,7),(8,9),(10,11),(12,13,14)] # which faces go together
def cpal(o,f,s=1.,tint=(1,1,1),far=0,up=None,seat=False):
    """an extremely low poly PAL that sits at o and looks along f (x,z): round face, hair, no back. far: 0 near, 1 middle, 2 back rows"""
    f=np.array((f[0],0,f[1]),float); f/=np.linalg.norm(f); r=np.array((f[2],0,-f[0])); o=np.array(o,float); R_=CR; k=SKN[R_.choice(5,p=(.26,.24,.2,.16,.14))]; h=HRC[R_.randint(6)]; c=SHC[R_.randint(9)]; c2=SHC[R_.randint(9)]; st=R_.choice(6,p=(.30,.24,.16,.08,.10,.12)); br=R_.uniform(.95,1.05); up=R_.rand()<.24 if up is None else up; g=3 if up else 1+R_.randint(2)
    face=R_.choice((1,3,5,7,9,10)) if up else R_.randint(15); fl=CULL|g<<5; hc=h if st!=2 else c2; tl=R_.uniform(-.05,.06); sq=R_.uniform(.94,1.06); PALC[0]+=1; n0=sum(map(len,cur.values()))
    fx,fy=(face%4)*.25,(face//4)*.25; O=np.array((0,1.,0))
    def pt(a,q,y): return o+(f*np.cos(a)+r*np.sin(a))*q*s+np.array((0,y*s,0))
    def V(p,n,q,u=(.97,.97)): k_=.66+.36*max(-.4,float(np.dot(n,Ld)))+.10*max(0,float(np.dot(n,f))); return (*p,*u,*[int(min(255,max(0,255*k_*v*t*br))) for v,t in zip(q,tint)],255)
    if far<0: return fine(o,f,r,s,up,k,h,hc,c,c2,st,tl,sq,(fx,fy),V,pt,fl)
    L=cur.setdefault((SOLID,fl,TX['crowd']),[])
    def band(A,r0,y0,r1,y1,q,uv=False,ny=0.):
        for i,(a,b) in enumerate(zip(A,A[1:])):
            col=q(i) if callable(q) else q
            if col is None: continue
            P=[(a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1)]; W=[]
            for t,rr,y in P:
                n=(f*np.cos(t)+r*np.sin(t))+O*(ny+(r0-r1)/max(.05,abs(y1-y0))*.6); n/=np.linalg.norm(n); u=(fx+.25*min(.98,max(.02,.5+np.sin(t)*rr/.50)),fy+.25*min(.985,max(.015,(1.13+tl-y)/.50))) if uv else (.97,.97); W.append(V(pt(t,rr,y),n,col,u))
            if r0>1e-4: L.extend((W[0],W[1],W[2]))
            if r1>1e-4: L.extend((W[0],W[2],W[3]))
    pi=np.pi; A5=(-pi*.56,-.62,0,.62,pi*.56); A3=(-pi*.55,-.72,.72,pi*.55); A=A5 if far==0 else A3; B=(-pi/2,-pi/6,pi/6,pi/2)
    # body: a shirt with a stripe or a dark jacket, then the neck
    if far==0: j=R_.randint(3); cc=lambda i:c2 if j==1 and i==1 else c; band(B,.255,.02,.215,.36,cc); band(B,.215,.36,.10,.68,c if j!=2 else c2)
    else: band(B if far==1 else (-pi/2,0,pi/2),.25,.02,.11,.68,c)
    # head: chin, cheeks, forehead
    if far<2: band(A,.0 if far else .06,.60+tl,.262*sq,.75+tl,k,True,-.4)
    band(A,.262*sq if far<2 else .16,.75+tl if far<2 else .62+tl,.300*sq,.95+tl,k,True); band(A,.300*sq,.95+tl,.262*sq,1.10+tl,(lambda i:k if st!=1 or 0<i<len(A)-2 else h),True)
    # hair
    if st==3: band(A,.262*sq,1.10+tl,0,1.215+tl,k,ny=1)
    else:
        H=.05 if st==4 else 0; R0=.292+H; y0=1.045 if st!=4 else 1.0
        band(A,R0,y0+tl,R0-.075+H*.4,1.17+tl+H,hc,ny=.4); band(A,R0-.075+H*.4,1.17+tl+H,0,1.245+tl+H*1.6,hc,ny=1.2)
        if st==1 and far<2: [band(q,.33,.66+tl,.322,1.06+tl,h) for q in ((-pi*.62,-.95),(.95,pi*.62))]
        if st==5 and far<2: z=o+O*(1.30+tl)*s-f*.04*s; e=[z+v*.10*s for v in (r,O,-r,-O*.8)]; m=z+f*.10*s; [L.extend((V(e[j],f,hc),V(e[(j+1)%4],f,hc),V(m,O,hc))) if np.dot(np.cross(e[(j+1)%4]-e[j],m-e[j]),f)>0 else L.extend((V(e[(j+1)%4],f,hc),V(e[j],f,hc),V(m,O,hc))) for j in range(4)]
        if st==2: a,b=pt(-.8,.30,1.06+tl),pt(.8,.30,1.06+tl); q=[pt(-.42,.47,1.03+tl),pt(.42,.47,1.03+tl)]; L2=cur.setdefault((SOLID,g<<5,TX['crowd']),[]); L2.extend((V(a,O,hc),V(q[0],O,hc),V(q[1],O,hc),V(a,O,hc),V(q[1],O,hc),V(b,O,hc)))
    if up or far==0:
        for q in (-1,1):
            z=(o+r*q*.37*s+f*.10*s+O*(1.14+R_.uniform(-.06,.10))*s) if up else (o+r*q*.20*s+f*.24*s+O*.40*s); H=.085*s; e=[z+v*H for v in (r,O,-r,-O)]; m=z+f*H*.9
            for j in range(4): x,y=(e[j],e[(j+1)%4]); x,y=(x,y) if np.dot(np.cross(y-x,m-x),f)>0 else (y,x); L.extend((V(x,x-z,k),V(y,y-z,k),V(m,f,k)))
    PALC[1]+=(sum(map(len,cur.values()))-n0)//3
CX_=np.random.RandomState(77)
def fine(o,f,r,s,up,k,h,hc,c,c2,st,tl,sq,fc,V,pt,fl):
    """a spectator of the front rows: shoulders, arms, round hands, ears, more hair and hats"""
    R_=CX_; O=np.array((0,1.,0)); pi=np.pi; L=cur.setdefault((SOLID,fl,TX['crowd']),[]); L2=cur.setdefault((SOLID,fl&~CULL,TX['crowd']),[]); n0=sum(map(len,cur.values())); fx,fy=fc
    W=lambda x,y,z:o+(r*x+O*y+f*z)*s # right, up, forward
    def rows(A,P,q,uv=False,T=None):
        T=T or L
        for (r0,y0),(r1,y1) in zip(P,P[1:]):
            for i,(a,b) in enumerate(zip(A,A[1:])):
                col=q(i,y0) if callable(q) else q
                if col is None: continue
                X=[]
                for t,rr,y in ((a,r0,y0),(b,r0,y0),(b,r1,y1),(a,r1,y1)):
                    n=(f*np.cos(t)+r*np.sin(t))+O*(r0-r1)/max(.04,abs(y1-y0))*.7; n/=np.linalg.norm(n); u=(fx+.25*min(.98,max(.02,.5+np.sin(t)*rr/.50)),fy+.25*min(.985,max(.015,(1.13+tl-y)/.50))) if uv else (.97,.97); X.append(V(pt(t,rr,y),n,col,u))
                if r0>1e-4: L.extend((X[0],X[1],X[2])) if T is L else T.extend((X[0],X[1],X[2]))
                if r1>1e-4: T.extend((X[0],X[2],X[3]))
    def rod(a,b,w0,w1,q): # a round arm: three visible sides
        d=(b-a)/np.linalg.norm(b-a); u=np.cross(d,f); u=u/np.linalg.norm(u) if np.linalg.norm(u)>.05 else r; v=np.cross(u,d); v=v if np.dot(v,f)>0 or abs(np.dot(v,f))<.1 else -v
        C=[(-1,0),(0,1),(1,0)]
        for (p0,p1),(q0,q1) in zip(C,C[1:]):
            e=[a+(u*p0+v*p1)*w0*s,a+(u*q0+v*q1)*w0*s,b+(u*q0+v*q1)*w1*s,b+(u*p0+v*p1)*w1*s]; N=[u*p0+v*p1,u*q0+v*q1]; N=[N[0],N[1],N[1],N[0]]; X=[V(p,n,q) for p,n in zip(e,N)]
            if np.dot(np.cross(e[1]-e[0],e[3]-e[0]),N[0]+N[1])<0: X=X[::-1]
            L.extend((X[0],X[1],X[2],X[0],X[2],X[3]))
    def hand(z,H=.078):
        z=np.array(z); ring=[z+(r*np.cos(t)+O*np.sin(t))*H*s for t in np.arange(6)*pi/3]; m=z+f*H*.95*s
        for j in range(6):
            x,y=ring[j],ring[(j+1)%6]; x,y=(x,y) if np.dot(np.cross(y-x,m-x),f)>0 else (y,x); L.extend((V(x,(x-z)/(H*s),k),V(y,(y-z)/(H*s),k),V(m,f,k)))
    # the shirt: plain, striped, two colors, or an open jacket over a white shirt
    j=R_.randint(5); wh=(.95,.95,.97); B=np.linspace(-pi*.56,pi*.56,6)
    cc=(lambda i,y:c) if j<2 else (lambda i,y:c2 if y in (.24,) else c) if j==2 else (lambda i,y:c2 if y<.2 else c) if j==3 else (lambda i,y:wh if i==2 else c)
    rows(B,[(.262,.02),(.250,.24),(.226,.40),(.196,.55),(.120,.645),(.075,.70)],cc)
    # arms: up in the air, clapping, or on the knees
    pose=2 if up else R_.randint(2); pr=R_.randint(9)
    for q in (-1,1):
        S_=W(q*.165,.575,.03)
        if pose==2: E_,Z=W(q*.335,.74,.08),W(q*(.36+R_.uniform(-.03,.03)),1.12+R_.uniform(-.05,.09),.12)
        elif pose==1: E_,Z=W(q*.31,.42,.12),W(q*.075,.54,.31)
        else: E_,Z=W(q*.31,.38,.10),W(q*.19,.30,.30)
        rod(S_,E_,.074,.060,c); rod(E_,Z,.050,.044,k if R_.rand()<.6 else c); hand(Z)
        if pose==2 and q==1 and pr<3: # a small flag, or a big foam finger
            if pr<2:
                t0,t1=Z-O*.05*s,Z+O*.42*s; w=r*.010*s; X=[V(p,f,(.92,.90,.84)) for p in (t0-w,t0+w,t1+w,t1-w)]; L2.extend((X[0],X[1],X[2],X[0],X[2],X[3])); X=[V(p,f,c2) for p in (t1,t1-O*.20*s,t1-O*.08*s+r*.30*s+f*.04*s)]; L2.extend(X)
            else:
                P_=[(-.09,0),(.09,0),(.10,.17),(-.10,.17)]; X=[V(Z+(r*x+O*y+f*.05)*s,f,c2) for x,y in P_]; L2.extend((X[0],X[1],X[2],X[0],X[2],X[3])); X=[V(Z+(r*x+O*y+f*.05)*s,f,c2) for x,y in ((-.015,.17),(.075,.17),(.07,.36),(-.01,.36))]; L2.extend((X[0],X[1],X[2],X[0],X[2],X[3]))
    # head with chin, cheeks and ears
    A=np.linspace(-pi*.60,pi*.60,7); g=lambda i,y:h if st==1 and i in (0,5) and y>.8 else k
    rows(A,[(.085,.605+tl),(.215*sq,.675+tl),(.288*sq,.80+tl),(.304*sq,.93+tl),(.286*sq,1.05+tl),(.245*sq,1.135+tl)],g,True)
    if st not in (1,):
        for q in (-1,1): z=pt(q*pi*.50,.300*sq,.885+tl); X=[V(p,f,tuple(v*.92 for v in k)) for p in (z-O*.045*s,z+r*q*.050*s+O*.005*s,z+O*.050*s)]; L2.extend(X)
    # hair and hats
    H=[(.312,.985+tl),(.306,1.09+tl),(.250,1.185+tl),(.130,1.250+tl),(0,1.265+tl)]; ex=R_.randint(4)
    if st==3 and ex==0: rows(A,[(.245*sq,1.135+tl),(.13,1.205+tl),(0,1.225+tl)],k) # bald
    elif st==3 or (st==2 and ex<2): # a straw hat or a sun hat with a wide brim
        q=(.93,.80,.50) if ex%2 else c2; A9=np.linspace(-pi*.72,pi*.72,8); rows(A9,[(.300,1.075+tl),(.275,1.22+tl),(.15,1.275+tl),(0,1.285+tl)],q); rows(A9,[(.302,1.075+tl),(.300,1.115+tl)],lambda i,y:c if ex<2 else (.25,.30,.45)); rows(A9,[(.470,1.045+tl),(.295,1.085+tl)],q,T=L2)
    elif st==2: # a cap with a round visor
        rows(A,H,hc); T=np.linspace(-.95,.95,6)
        for a,b in zip(T,T[1:]): X=[V(p,O,tuple(v*.86 for v in hc)) for p in (pt(a,.305,1.035+tl),pt(b,.305,1.035+tl),pt(b,.30+.20*np.cos(b),1.00+tl),pt(a,.30+.20*np.cos(a),1.00+tl))]; L2.extend((X[0],X[1],X[2],X[0],X[2],X[3]))
    elif st==4: rows(A,[(.330,.93+tl),(.385,1.06+tl),(.365,1.21+tl),(.250,1.335+tl),(0,1.385+tl)],h) # big round hair
    else:
        rows(A,H if ex!=1 else [(.312,1.01+tl),(.318,1.11+tl),(.262,1.215+tl),(.12,1.275+tl),(0,1.275+tl)],lambda i,y:h)
        if ex==2: rows(A,[(.318,1.030+tl),(.318,1.075+tl)],c2) # a headband
        if st==1: [rows(q,[(.330,.60+tl),(.352,.80+tl),(.330,1.06+tl)],h) for q in (np.linspace(-pi*.72,-1.08,3),np.linspace(1.08,pi*.72,3))]
        if st==5: # a bun on top
            z=W(0,1.33+tl,-.02); [L.extend((V(z+(r*np.cos(a)+O*np.sin(a))*.105*s,r*np.cos(a)+O*np.sin(a),h),V(z+(r*np.cos(b)+O*np.sin(b))*.105*s,r*np.cos(b)+O*np.sin(b),h),V(z+f*.10*s,f,h))[::1 if np.dot(np.cross((r*np.cos(b)+O*np.sin(b))-(r*np.cos(a)+O*np.sin(a)),f*.95-(r*np.cos(a)+O*np.sin(a))),f)>0 else -1]) for a,b in zip(np.arange(6)*pi/3,np.arange(1,7)*pi/3)]
        if ex==3 and st==0: [L.extend((V(pt(a-.14,.29,1.13+tl),O,h),V(pt(a+.14,.29,1.13+tl),O,h),V(pt(a,.33,1.27+tl),f,h))) for a in (-.75,-.38,0,.38,.75)] # a spiky fringe
    PALC[0]+=0; PALC[1]+=(sum(map(len,cur.values()))-n0)//3; FN[0]+=1; FN[1]+=(sum(map(len,cur.values()))-n0)//3
FN=[0,0]
def bowl(W,*a,close=False,skip=(),**kw):
    """stands along a chain of corners: the rows of neighbors meet, so the corners have seats too"""
    W=[np.array(p,float) for p in W]; n=len(W)-1; D=[(b-a_)/np.linalg.norm(b-a_) for a_,b in zip(W,W[1:])]; N=[np.array((d[1],-d[0])) for d in D]
    def mit(i): # direction of the edge at corner i, one unit of depth long
        if i in (0,n) and not close: return N[0] if i==0 else N[-1]
        u,v=N[(i-1)%n],N[i%n]; m=u+v; return m/np.dot(m,v)
    for i in range(n):
        if i not in skip: stand(W[i],W[i+1],*a,bp=mit(i),bq=mit(i+1),**kw)
def stand(p,q,depth,h0,h1,tint=(1,1,1),wall=(.20,.36,.70),ads=True,rows=None,far=False,roof=False,bp=None,bq=None,gap=None,lod=None,dim=1.,board=None,big=1.):
    """a stand along p-q (x,z), seen from the left of p->q: steps with PALs on them, rising away from the viewer"""
    p,q=np.array(p,float),np.array(q,float); L=np.linalg.norm(q-p); d=(q-p)/L; back=np.array((d[1],-d[0])); bp=back if bp is None else bp; bq=back if bq is None else bq; f=lambda r,y:(r[0],y,r[1]); m=max(1,round(L/6)); wt=tuple(w*t for w,t in zip(wall,tint)); mul=lambda c,k:tuple(v*k for v in c)
    if board: quad(f(p,0),f(q,0),f(q,h0),f(p,h0),'white',board,lit=0,sub=(max(1,int(L/4)),1),shade=lambda P:.72+.34*P[1]/h0); w=min(L*.62,5.2); c=(p+q)/2-back*.02; h=w*86/512; y=h0/2; a,b=c-d*w/2,c+d*w/2; quad(f(a,y-h/2),f(b,y-h/2),f(b,y+h/2),f(a,y+h/2),'logo',(1,1,1,.95),((0,.334),(1,.334),(1,.002),(0,.002)),0,CULL|BLEND) if L>5 else None
    elif ads:
        for i in range(m): a,b=p+d*L*i/m,p+d*L*(i+1)/m; k=(4,1,5,2,6,0,3)[int(i*5+round(p[0]*.37+p[1]*.21))%7]; quad(f(a,0),f(b,0),f(b,h0),f(a,h0),'ads',tint,((0,(k+1)/8-.002),(1,(k+1)/8-.002),(1,k/8+.002),(0,k/8+.002)),0)
    else: quad(f(p,0),f(q,0),f(q,h0),f(p,h0),'white',wall)
    quad(f(p,h0),f(q,h0),f(q+bq*.12,h0+.05),f(p+bp*.12,h0+.05),'white',(.95,.96,1) if ads or board else mul(wt,1.6))
    s=(1.45 if far else 1.)*big; n=rows or max(2,round(depth/(1.0*s))); dd=depth/n; dy=(h1-h0)/n; gap=(gap or (.95 if far else .80))*s; al=max(1,round(L/9)) if L>7 else 0
    for i in range(n):
        A,B,A2,B2=p+bp*dd*i,q+bq*dd*i,p+bp*dd*(i+1),q+bq*dd*(i+1); y=h0-.12+dy*i; k=.62+.38*i/n; con=tuple(v*t*k for v,t in zip((.62,.66,.78),tint)); quad(f(A,y),f(B,y),f(B2,y),f(A2,y),'white',mul(con,.72),lit=0); quad(f(A2,y),f(B2,y),f(B2,y+dy),f(A2,y+dy),'white',mul(wt,.55+.35*i/n),lit=0)
        a_,b_=p+bp*dd*(i+.55),q+bq*dd*(i+.55); l=np.linalg.norm(b_-a_); cnt=max(1,int(l/gap)); q_=np.dot(b_-a_,d)
        for j in range(cnt):
            t=(j+.5+(.22 if i%2 else -.22))/cnt; z=a_+(b_-a_)*t; w=np.dot(z-p,d); ai=min([abs(w-L*(v+.5)/al) for v in range(al)] or [9])
            if (ai<.62*s and al) or CR.rand()<.04: continue
            v=(.84+.16*(1-i/n))*dim; cpal((z[0]+CR.uniform(-.06,.06),y,z[1]),-back+d*CR.uniform(-.12,.12),s*CR.uniform(.95,1.06),tuple(t_*v for t_ in tint) if dim==1 else tuple(t_*(1.12-.62*i/n)*dim for t_ in tint),(lod[min(i,len(lod)-1)] if lod else 2 if far else 0 if i<1 else 1 if i<4 else 2))
        for j in range(al): # the stairs
            z=p+d*L*(j+.5)/al; w=.55*s; a,b=z+back*dd*i,z+back*dd*(i+1); quad(f(a-d*w+back*.02,y+.012),f(a+d*w+back*.02,y+.012),f(b+d*w,y+.012),f(b-d*w,y+.012),'white',mul(con,1.5),lit=0); quad(f(b-d*w-back*.02,y),f(b+d*w-back*.02,y),f(b+d*w-back*.02,y+dy),f(b-d*w-back*.02,y+dy),'white',mul(con,1.15),lit=0)
    P,Q=p+bp*depth,q+bq*depth; quad(f(P,h1-.12),f(Q,h1-.12),f(Q,h1+1.5),f(P,h1+1.5),'white',wt,lit=0); quad(f(P-back*.02,h1+1.30),f(Q-back*.02,h1+1.30),f(Q-back*.02,h1+1.5),f(P-back*.02,h1+1.5),'white',(.95,.96,1) if ads or board else mul(wt,1.8),lit=0)
    if roof:
        a,b=p+bp*depth*.38,q+bq*depth*.38; quad(f(a,h1+3.1),f(b,h1+3.1),f(Q,h1+2.7),f(P,h1+2.7),'white',mul(wt,.62),lit=0,fl=0); quad(f(a,h1+3.1),f(b,h1+3.1),f(b,h1+3.45),f(a,h1+3.45),'white',(.96,.97,1),lit=0)
        for j in range(m+1): z=P+(Q-P)*j/m; beam(f(z,h1+1.4),f(z,h1+2.75),.07,(.85,.88,.95)); beam(f(z-back*.1,h1+1.6),f(z-back*depth*.45,h1+3.0),.05,(.85,.88,.95))
def shirt(o,f,col,cap,s=1.): # a helper in a plain uniform: ball kids, line judges
    n=len(cur.get((SOLID,CULL|1<<5,TX['crowd']),[])); cpal(o,f,s,(1,1,1),0,False)
def mark(a,b,y,w=.05,col=(1,1,1)):
    """a painted line with soft edges: the picture fades to clear beside the line, so it stays whole when it is far away"""
    global order
    a,b=np.array(a,float),np.array(b,float); d=(b-a)/(np.linalg.norm(b-a)+1e-9); n=np.array((-d[1],d[0]))*w*2; a,b=a-d*w,b+d*w; lo=y<.1; order=50 if lo else 80; f=lambda r:(r[0],y,r[1]); quad(f(a+n),f(b+n),f(b-n),f(a-n),'line',col,((0,.5),(0,.5),(1,.5),(1,.5)),0,CULL|BLEND|NOWR|(NOTEST if lo else 0)); order=SOLID
def line(x0,z0,x1,z1,y,w=.05,col=(1,1,1)): mark((x0,z0),(x1,z1),y,w,col)
def arc(cx,cz,r,a0,a1,y,w=.05,col=(1,1,1),n=24):
    global order
    lo=y<.1; order=50 if lo else 80
    for i in range(n):
        a,b=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; g=lambda t,k:(cx+k*np.sin(t),y,cz-k*np.cos(t)); P=[g(a,r-w*2),g(b,r-w*2),g(b,r+w*2),g(a,r+w*2)]; U=((0,.5),(0,.5),(1,.5),(1,.5))
        if np.cross(np.array(P[1])-P[0],np.array(P[3])-P[0])[1]<0: P=P[::-1]; U=U[::-1]
        quad(*P,'line',col,U,0,CULL|BLEND|NOWR|(NOTEST if lo else 0))
    order=SOLID
def logo(cx,cz,w,y=0,alpha=.9,turn=0): # the game's logo on a floor
    global order
    order=51; h=w*86/512/2; w/=2; c,s_=np.cos(turn),np.sin(turn); f=lambda x,z:(cx+x*c+z*s_,y,cz-x*s_+z*c); quad(f(-w,h),f(w,h),f(w,-h),f(-w,-h),'logo',(1,1,1,alpha),((0,.334),(1,.334),(1,.002),(0,.002)),0,CULL|BLEND|NOWR|NOTEST); order=SOLID
def fan(c,pts,y,t,col,k=.12):
    with ground(t,y) as f_: fan_(c,pts,y,t,col,k,f_)
def fan_(c,pts,y,t,col,k,f_):
    for a,b in zip(pts,pts[1:]):
        P=[np.array((c[0],y,c[1]),float),np.array((a[0],y,a[1]),float),np.array((b[0],y,b[1]),float)]
        if np.cross(P[1]-P[0],P[2]-P[0])[1]<0: P=[P[0],P[2],P[1]]
        put(t,P,[(p[0]*k,p[2]*k) for p in P],col,np.array((0,1.,0)),0,f_)
def glow(X,x,y,z,rx,ry,col):
    """soft light around a lamp, added to what is behind it"""
    quad(X(x-rx,z,y-ry),X(x+rx,z,y-ry),X(x+rx,z,y+ry),X(x-rx,z,y+ry),'white',col,lit=0,fl=1|2|8,sub=(6,6),shade=lambda P,c=np.array(X(x,z,y),float):max(0,1-np.hypot(np.hypot(P[0]-c[0],P[2]-c[2])/rx,(P[1]-c[1])/ry))**2)
def refl(a,b,c,d,col,k=.2,fade=False): # something bright, mirrored in a polished floor: painted onto the ground before anything that stands there
    global order
    order=52; m=lambda p:(p[0],-p[1],p[2]); quad(m(d),m(c),m(b),m(a),'white',tuple(v*k for v in col),lit=0,fl=1|2|4|8,sub=(1,3) if fade else 1,shade=(lambda P,y0=min(-a[1],-c[1]),y1=max(-a[1],-c[1]):((P[1]-y0)/(y1-y0))**1.6) if fade else None); order=SOLID
R=np.random.RandomState(3)
# ================================================= tennis: x -4.05..4.05, z -11.25..11.25
new(); G=noise2=lambda P:1+.10*np.sin(P[0]*.35+1.3*np.sin(P[2]*.22))*np.cos(P[2]*.29)
for i in range(13): floor(-26,-30+i*5,26,-25+i*5,-.02,'grass',(.36,.70,.30) if i%2 else (.42,.77,.34),.25,(8,1),shade=G)
ao=lambda P:1-.22*max(0,(abs(P[0])-6.9)/2)-.16*max(0,(-P[2]-13.5)/2.5)
floor(-8.9,-16,8.9,16,0,'court',(.13,.50,.42),.25,(10,10),shade=ao); floor(-5.45,-13.6,5.45,13.6,0,'court',(.16,.58,.48),.25,(2,4)); floor(-4.05,-11.25,4.05,11.25,.008,'court',(.20,.44,.82),.25,(2,4)); floor(-4.05,-6.05,4.05,6.05,.008,'court',(.23,.49,.88),.25,(2,4))
for x in (-4.05,4.05): line(x,-11.25,x,11.25,.016)
for z in (-11.25,11.25): line(-4.05,z,4.05,z,.016,.06)
for z in (-6.05,6.05): line(-4.05,z,4.05,z,.016,.05)
line(0,-6.05,0,6.05,.016,.05); [line(0,z,0,z-np.sign(z)*.3,.016,.05) for z in (-11.25,11.25)]; logo(0,-14.7,5.2,alpha=.75)
for x in (-4.75,4.75): cyl(x,0,.05,0,1.02,(.95,.95,.95),8); cyl(x,0,.16,0,.05,(.3,.34,.4),8)
quad((-4.75,.02,0),(4.75,.02,0),(4.75,.90,0),(-4.75,.90,0),'white',(.06,.09,.18,.22),lit=0,fl=BLEND); quad((-4.75,.02,.005),(4.75,.02,.005),(4.75,.9,.005),(-4.75,.9,.005),'net',(.9,.95,1,.8),((0,1),(10.6,1),(10.6,0),(0,0)),0,BLEND); box(-4.75,.88,-.02,4.75,.97,.02,(1,1,1)); box(-.03,.0,-.022,.03,.9,.022,(1,1,1))
NV=(.10,.20,.42)
bowl([(-8.9,17),(-8.9,-12.6),(-5.7,-16),(5.7,-16),(8.9,-12.6),(8.9,17)],6.4,1.15,5.4,wall=(.17,.31,.62),roof=True,board=NV,big=1.6,lod=(-1,-1,1,2)); print("front rows",FN)
for s_ in (-1,1): # light boards along the side walls, handrails over the wall
    for z0,k in ((-9.6,0),(-3.2,2),(3.2,1)): P=[(s_*8.88,.16,z0-1.5),(s_*8.88,.16,z0+1.5),(s_*8.88,.98,z0+1.5),(s_*8.88,.98,z0-1.5)]; quad(*(P if s_<0 else [P[1],P[0],P[3],P[2]]),'ads',(1,1,1),((0,(k+1)/8-.002),(1,(k+1)/8-.002),(1,k/8+.002),(0,k/8+.002)) if s_>0 else ((0,(k+1)/8-.002),(1,(k+1)/8-.002),(1,k/8+.002),(0,k/8+.002)),0)
# the scoreboards on the back corners and flags on the roof
for s_ in (-1,1):
    c=np.array((s_*9.1,0,-18.6)); d=np.array((.77,0,s_*.64)); up_=np.array((0,1.,0)); Q=lambda a,y,k=0:tuple(c+d*a+up_*y+np.array((-s_*.64,0,.77))*k); quad(Q(-2.1,5.0),Q(2.1,5.0),Q(2.1,7.0),Q(-2.1,7.0),'white',(.08,.11,.22),lit=0,fl=0); quad(Q(-1.9,5.2,.04),Q(1.9,5.2,.04),Q(1.9,6.8,.04),Q(-1.9,6.8,.04),'white',(.12,.24,.50),lit=0); quad(Q(-1.75,5.65,.06),Q(1.75,5.65,.06),Q(1.75,6.24,.06),Q(-1.75,6.24,.06),'logo',(1,1,1,.98),((0,.334),(1,.334),(1,.002),(0,.002)),0,CULL|BLEND)
for i,x in enumerate(np.linspace(-6,6,7)): beam((x,8.8,-18.6),(x,10.6,-18.6),.03,(.9,.92,.96)); fc=SHC[(i*2)%9]; quad((x,9.8,-18.6),(x+.95,9.7,-18.5),(x+.95,10.4,-18.5),(x,10.5,-18.6),'white',fc,lit=0,fl=0)
# ball kids kneel at the net posts and line judges stand at the back wall
# the umpire's chair, benches and a cooler
[beam((-5.80+.28*a,0,.28*b),(-5.80+.20*a,1.45,.20*b),.03,(.93,.94,.98)) for a in (-1,1) for b in (-1,1)]; box(-6.05,1.42,-.26,-5.55,1.5,.26,(.95,.95,1)); box(-6.07,1.5,-.26,-6.01,2.0,.26,(.20,.36,.70)); [beam((-5.53,y,-.24),(-5.53,y,.24),.02,(.93,.94,.98)) for y in (.35,.7,1.05)]
box(-5.57,1.80,-.22,-5.43,1.84,.22,(.95,.95,1)); [box(-6.05,1.74,z-.02,-5.45,1.79,z+.02,(.20,.36,.70)) for z in (-.27,.27)]; beam((-5.50,1.84,-.12),(-5.57,2.02,-.05),.010,(.12,.12,.15)); box(-5.60,2.01,-.075,-5.54,2.06,-.025,(.12,.12,.15)); beam((-6.13,1.2,0),(-6.13,3.25,0),.022,(.92,.93,.97)); [put('white',[np.array(q_) for q_ in ((-5.95,3.38,0),(-5.95+1.05*np.sin(a+np.pi/4),3.05,1.05*np.cos(a+np.pi/4)),(-5.95+1.05*np.sin(a),3.05,1.05*np.cos(a)))],((0,0),)*3,(.20,.36,.70) if i%2 else (.96,.97,1),np.array((0,1.,0)),0,0) for i,a in enumerate(np.arange(8)*np.pi/4)]
for z in (-3.2,3.2): box(-6.65,.32,z-.9,-6.15,.40,z+.9,(.94,.95,1)); [box(-6.55,0,z+k-.05,-6.25,.32,z+k+.05,(.35,.40,.5)) for k in (-.7,.7)]
cyl(-6.35,-1.6,.2,0,.55,(.98,.62,.2),8); cyl(-6.35,-1.6,.21,.55,.62,(1,1,1),8)
for x in (-7.6,7.6): box(x-.45,0,-15.6,x+.45,.45,-15.1,(.80,.50,.36)); cyl(x,-15.35,.42,.45,.95,(.25,.60,.30),7,.12)
[tree(x+R.uniform(-1,1),-27+R.uniform(-2,2),8+R.uniform(0,3),i%2) for i,x in enumerate(range(-24,25,5)) if abs(x)>8]; [tree(s_*(17+R.uniform(0,3)),z,6+R.uniform(0,3),i%2) for s_ in (-1,1) for i,z in enumerate(range(-16,14,6))]
# ================================================= ball park: home (0,0), first (12,-12), second (0,-24), third (-12,-12)
new(); D=lambda i:(.34,.72,.30) if i%2 else (.40,.79,.34)
for i in range(17): floor(-62,-70+i*5,62,-65+i*5,-.03,'grass',D(i),.25,(12,1),shade=G)
an=np.linspace(-np.pi/4-.10,np.pi/4+.10,22); fr=[(17.2*np.sin(a),-11.5-17.2*np.cos(a)) for a in np.linspace(-2.05,2.05,30)]; fan((0,-11.5),fr,0.0,'dirt',(.80,.56,.38)); fan((0,-11.5),[fr[-1],(1.6,2.2),(-1.6,2.2),fr[0]],0.0,'dirt',(.80,.56,.38)); fan((0,0),[(2.6*np.sin(a),2.6*np.cos(a)) for a in np.linspace(0,2*np.pi,20)],.006,'dirt',(.80,.56,.38))
ins=[(0,-3.0),(9.2,-12),(0,-21.0),(-9.2,-12),(0,-3.0)]; fan((0,-12),ins,.02,'grass',(.42,.80,.35),.25); fan((0,-11),[(1.7*np.sin(a),-11+1.7*np.cos(a)) for a in np.linspace(0,2*np.pi,18)],.03,'dirt',(.84,.60,.42)); floor(-.3,-11.06,.3,-10.94,.045)
for s in (-1,1):
    a,b=np.array((s*.3,-.3)),np.array((s*33,-33)); n=np.array((.05,s*.05)); P=[(a[0]-n[0],.028,a[1]-n[1]),(b[0]-n[0],.028,b[1]-n[1]),(b[0]+n[0],.028,b[1]+n[1]),(a[0]+n[0],.028,a[1]+n[1])]; P=P if np.cross(np.array(P[1])-P[0],np.array(P[3])-P[0])[1]>0 else P[::-1]; mark(a,b,.028,.06); cyl(s*32.6,-32.6,.12,0,7,(1,.85,.2),8)
    x0,x1=sorted((s*.35,s*1.25)); [line(x0,z,x1,z,.02,.04) for z in (-.95,.95)]; [line(x,-.95,x,.95,.02,.04) for x in (x0,x1)]
for x,z in ((12,-12),(0,-24),(-12,-12)): box(x-.24,0,z-.24,x+.24,.10,z+.24,(1,1,1))
fan((0,0),[(-.22,-.22),(.22,-.22),(.22,0),(0,.22),(-.22,0),(-.22,-.22)],.035,'white',(1,1,1))
rad=lambda a:46+7*np.cos(2*a); W=[(rad(a)*np.sin(a),-rad(a)*np.cos(a)) for a in np.linspace(-np.pi/4,np.pi/4,9)]; W=[(-17,9),(-31,-20)]+W+[(31,-20),(17,9)]
bowl(W,9,2.2,7.6,rows=5,far=True)
stand((17,9),(-17,9),7,1.4,5.4,roof=True)
box(-9,7.6,-64,9,14.5,-63,(.12,.16,.30)); box(-8.6,8,-63.0,8.6,14.1,-62.9,(.16,.34,.24)); quad((-7,11.4,-62.8),(7,11.4,-62.8),(7,13.8,-62.8),(-7,13.8,-62.8),'ads',(1,1,1),((0,.124),(1,.124),(1,.001),(0,.001)),0); [cyl(x,-63.5,.3,0,8,(.5,.55,.65),6) for x in (-7,7)]
[tree(x,-70+abs(x)*.25,9+R.uniform(0,3),i%2) for i,x in enumerate(range(-56,57,9)) if abs(x)>12]
# ================================================= bowling: the middle lane runs from z 0 to -19.6
new(); floor(-7.2,0,7.2,8,0,'parquet',(.92,.86,.80),.5,(4,3)); lw=.53
for i in range(-3,4):
    x=i*1.75; sh=lambda p:1.0 if p[2]>-15 else .92; floor(x-lw,-19.6,x+lw,0,0,'lane',(1.05,1.0,.94),.95,(1,8)); [floor(min(x+s*lw,x+s*(lw+.24)),-19.6,max(x+s*lw,x+s*(lw+.24)),0,-.07,'white',(.20,.21,.27),1,(1,4)) for s in (-1,1)]; [quad(*(P if s>0 else P[::-1]),'white',(.45,.36,.30)) for s in (1,-1) for P in [((x+s*lw,-.07,0),(x+s*lw,-.07,-19.6),(x+s*lw,0,-19.6),(x+s*lw,0,0))]]
    line(x-lw+.05,-.02,x+lw-.05,-.02,.006,.035,(.12,.12,.16)); [put('white',[np.array(p) for p in ((x+k*.14-.035,.006,-4.3+abs(k)*.32),(x+k*.14+.035,.006,-4.3+abs(k)*.32),(x+k*.14,.006,-4.62+abs(k)*.32))],((0,0),)*3,(.45,.20,.12),np.array((0,1.,0)),0) for k in range(-3,4)]
    c=((.95,.35,.35),(.30,.55,.95),(.98,.75,.25),(.35,.80,.50))[i%4]; k=(i+3)%7; quad((x-.875,.62,-18.9),(x+.875,.62,-18.9),(x+.875,1.75,-18.9),(x-.875,1.75,-18.9),'white',c,lit=0); quad((x-.72,.80,-18.88),(x+.72,.80,-18.88),(x+.72,1.52,-18.88),(x-.72,1.52,-18.88),'ads',(1,1,1),((0,(k+1)/8-.002),(1,(k+1)/8-.002),(1,k/8+.002),(0,k/8+.002)),0)
    box(x+.80,-.07,-19.9,x+.95,.62,-18.9,(.30,.32,.42)); floor(x+.77,-19.6,x+.98,0,.02,'white',(.42,.32,.26),1,(1,3))
quad((-7.2,-.1,-20.4),(7.2,-.1,-20.4),(7.2,.7,-20.4),(-7.2,.7,-20.4),'white',(.05,.05,.08),lit=0); quad((-7.2,1.75,-18.9),(7.2,1.75,-18.9),(7.2,3.4,-18.9),(-7.2,3.4,-18.9),'white',(.20,.17,.34),lit=0)
for s in (-1,1):
    P=[(s*7.2,-.1,8),(s*7.2,-.1,-20.4),(s*7.2,3.4,-20.4),(s*7.2,3.4,8)]; quad(*(P if s<0 else P[::-1]),'white',(.26,.22,.44),lit=0,sub=(6,1)); [quad(*(Q if s<0 else Q[::-1]),'white',c,lit=0) for y,c in ((1.2,(.95,.35,.65)),(1.5,(.30,.85,.95)),(1.8,(.98,.80,.30))) for Q in [[(s*7.18,y,8),(s*7.18,y,-20.4),(s*7.18,y+.09,-20.4),(s*7.18,y+.09,8)]]]
quad((-7.2,3.4,-20.4),(7.2,3.4,-20.4),(7.2,3.4,8),(-7.2,3.4,8),'white',(.30,.26,.50),lit=0)
for z in (4,-1,-6,-11,-16):
    for x0,x1 in ((-6.2,-2.4),(-1.9,1.9),(2.4,6.2)): quad((x0,3.38,z-.14),(x1,3.38,z-.14),(x1,3.38,z+.14),(x0,3.38,z+.14),'white',(1,.96,.86),lit=0); refl((x0,3.38,z-.14),(x1,3.38,z-.14),(x1,3.38,z+.14),(x0,3.38,z+.14),(1,.92,.78),.30); refl((x0-.1,3.38,z-.45),(x1+.1,3.38,z-.45),(x1+.1,3.38,z+.45),(x0-.1,3.38,z+.45),(1,.90,.74),.10)
for i in range(-3,4): x=i*1.75; c=((.95,.35,.35),(.30,.55,.95),(.98,.75,.25),(.35,.80,.50))[i%4]; refl((x-.86,.64,-18.9),(x+.86,.64,-18.9),(x+.86,1.75,-18.9),(x-.86,1.75,-18.9),c,.30,True); quad((x-.8,.60,-18.95),(x+.8,.60,-18.95),(x+.8,.60,-18.75),(x-.8,.60,-18.75),'white',(1,.96,.86),lit=0)
for s in (-1,1):
    for y,c in ((1.2,(.95,.35,.65)),(1.5,(.30,.85,.95)),(1.8,(.98,.80,.30))): Q=[(s*7.18,y,8),(s*7.18,y,-20.4),(s*7.18,y+.09,-20.4),(s*7.18,y+.09,8)]; refl(*(Q if s<0 else Q[::-1]),c,.45)
box(1.05,0,1.4,1.75,.62,3.0,(.30,.34,.50)); [cyl(1.4,1.7+i*.32,.12,.60,.80,c,9,.09) for i,c in enumerate(((.9,.2,.25),(.2,.5,.9),(.95,.7,.2),(.3,.75,.4)))]
# ================================================= boxing: the ring is 6.4 wide and its floor is y 0
new(); floor(-3.2,-3.2,3.2,3.2,0,'canvas',(.80,.86,.96),.3,2); arc(0,0,1.15,0,2*np.pi,.012,.08,(.90,.30,.30),32); logo(0,0,1.9,alpha=.85)
for s in (-1,1): floor(-3.9,min(s*3.2,s*3.9),3.9,max(s*3.2,s*3.9),0,'white',(.55,.14,.18)); floor(min(s*3.2,s*3.9),-3.2,max(s*3.2,s*3.9),3.2,0,'white',(.55,.14,.18))
box(-3.9,-1.0,-3.9,3.9,-.01,3.9,(.16,.26,.62)); floor(-20,-20,20,20,-1,'concrete',(.13,.14,.24),.3,4)
for x,z,c in ((-3.1,-3.1,(.92,.22,.25)),(3.1,3.1,(.24,.42,.95)),(3.1,-3.1,(1,1,1)),(-3.1,3.1,(1,1,1))): cyl(x,z,.09,0,1.42,(.75,.78,.85),8); box(x-.13,.30,z-.13,x+.13,1.35,z+.13,c)
for y,c in ((.45,(1,1,1)),(.82,(.95,.25,.28)),(1.19,(1,1,1))):
    for s in (-1,1): beam((-3.1,y,s*3.1),(3.1,y,s*3.1),.026,c); beam((s*3.1,y,-3.1),(s*3.1,y,3.1),.026,c)
K_=5.7
bowl([(-K_,K_),(-K_,-K_),(K_,-K_),(K_,K_),(-K_,K_)],4.6,-.35,1.12,(.42,.42,.56),(.08,.09,.22),False,rows=6,close=True,gap=.74,lod=(0,0,1,1,1,2,2),dim=.9)
# around the ring: a barrier with the logo, the judges' tables, and the dark hall behind the stands
for t in range(4):
    c,s_=((1,0),(0,1),(-1,0),(0,-1))[t]; X=lambda x,z,y:(x*c-z*s_,y,x*s_+z*c); quad(X(-5.6,-5.6,-1),X(5.6,-5.6,-1),X(5.6,-5.6,-.25),X(-5.6,-5.6,-.25),'white',(.16,.20,.46),lit=0); [quad(X(x-1.4,-5.57,-.86),X(x+1.4,-5.57,-.86),X(x+1.4,-5.57,-.39),X(x-1.4,-5.57,-.39),'logo',(1,1,1,.9),((0,.334),(1,.334),(1,.002),(0,.002)),0,CULL|BLEND) for x in (-3.4,3.4)]; quad(X(-5.6,-5.6,-.25),X(5.6,-5.6,-.25),X(5.6,-5.72,-.20),X(-5.6,-5.72,-.20),'white',(.80,.84,1),lit=0)
    quad(X(-12.4,-12.4,1.2),X(12.4,-12.4,1.2),X(12.4,-12.4,11),X(-12.4,-12.4,11),'white',(.09,.10,.24),lit=0,sub=(1,3),shade=lambda P:max(.12,1-(P[1]-2.4)/5)); quad(X(-4.6,-12.3,5.0),X(4.6,-12.3,5.0),X(4.6,-12.3,6.5),X(-4.6,-12.3,6.5),'white',(.07,.09,.20),lit=0); quad(X(-4.3,-12.28,5.03),X(4.3,-12.28,5.03),X(4.3,-12.28,6.47),X(-4.3,-12.28,6.47),'logo',(1,1,1,1),((0,.334),(1,.334),(1,.002),(0,.002)),0,CULL|BLEND)
    for x,k in ((-8.4,t%4),(8.4,(t+2)%4)): quad(X(x-2.4,-12.3,5.1),X(x+2.4,-12.3,5.1),X(x+2.4,-12.3,6.3),X(x-2.4,-12.3,6.3),'ads',(.8,.8,.9),((0,(k+1)/8-.002),(1,(k+1)/8-.002),(1,k/8+.002),(0,k/8+.002)),0)
    # stadium lights: banks of lamps on masts over the stands, each with a glow and beams that fall to the ring
    for x in (-8.4,-5.0,-1.7,1.7,5.0,8.4):
        z=-10.2; y=2.12 if abs(x)>5 else 2.16; quad(X(x-1.15,z,y-.42),X(x+1.15,z,y-.42),X(x+1.15,z,y+.42),X(x-1.15,z,y+.42),'white',(.05,.06,.12),lit=0); beam(X(x,z-.05,y+.4),X(x,z-.05,8.5),.06,(.16,.18,.30))
        for a in range(5):
            for b in range(2): u,v=x+(a-2)*.44,y+(b-.5)*.40; quad(X(u-.17,z+.03,v-.15),X(u+.17,z+.03,v-.15),X(u+.17,z+.03,v+.15),X(u-.17,z+.03,v+.15),'white',(1,1,.92),lit=0)
        glow(X,x,y,z+.12,2.6,1.5,(.50,.55,.75))
        tx=x*.16; w0,w1=.8,1.5; A,B_=X(x-w0,z+.1,y),X(x+w0,z+.1,y); C,D=X(tx+w1,-1.6,.6),X(tx-w1,-1.6,.6); cy=y; quad(D,C,B_,A,'white',(.085,.09,.125),lit=0,fl=1|2|8,sub=(1,5),shade=lambda P,cy=cy:max(0,(P[1]-.6)/(cy-.6))**1.3)
    for x in (-2.0,0,2.0): # light falls from the lamps over the ring
        quad(X(x-.8,-3.0,1.4),X(x+.8,-3.0,1.4),X(x+.25,-3,5.2),X(x-.25,-3,5.2),'white',(.10,.095,.065),lit=0,fl=1|2|8,sub=(1,4),shade=lambda P:max(0,(P[1]-1.4)/3.8)); glow(X,x,5.32,-2.78,.75,.5,(.6,.56,.42))
for s in (-1,1): beam((-3,5.6,s*3),(3,5.6,s*3),.10,(.3,.32,.4)); beam((s*3,5.6,-3),(s*3,5.6,3),.10,(.3,.32,.4)); [box(x-.25,5.2,s*3-.18,x+.25,5.5,s*3+.18,(1,1,.85),bottom=True) for x in (-2,0,2)]
# ================================================= basketball: x -6..6, z -10.5..10.5, hoops at z -9.4 and 9.4
new(); floor(-6.9,-12,6.9,12,0,'parquet',(1.04,1,.94),.33,(3,5))
for s in (-1,1):
    floor(-1.7,min(s*10.5,s*6.1),1.7,max(s*10.5,s*6.1),.006,'parquet',(.95,.42,.36),.33,1); [line(x,s*10.5,x,s*6.1,.014,.035) for x in (-1.7,1.7)]; line(-1.7,s*6.1,1.7,s*6.1,.014,.035); arc(0,s*6.1,1.25,0 if s<0 else np.pi,2*np.pi if s<0 else 3*np.pi,.014,.035)
    t=1.18; A=np.linspace(-t,t,2); arc(0,s*9.4,5.6,(np.pi if s<0 else 0)-1.36,(np.pi if s<0 else 0)+1.36,.014,.035,n=22)
    cyl(0,s*11.3,.10,0,2.6,(.25,.30,.45),8); beam((0,2.6,s*11.3),(0,2.95,s*9.95),.07,(.25,.30,.45)); box(-.95,2.35,min(s*9.86,s*9.92),.95,3.55,max(s*9.86,s*9.92),(.96,.97,1),bottom=True); box(-.18,0,min(s*11.05,s*11.55),.18,1.5,max(s*11.05,s*11.55),(.92,.30,.28))
    f=s*9.852; [quad(*((a,b,c,d) if s<0 else (b,a,d,c)),'white',(.92,.28,.24),lit=0) for a,b,c,d in [((x0,y0,f),(x1,y0,f),(x1,y1,f),(x0,y1,f)) for x0,y0,x1,y1 in ((-.32,2.55,.32,2.60),(-.32,3.02,.32,3.07),(-.32,2.55,-.27,3.07),(.27,2.55,.32,3.07),(-.95,2.35,.95,2.40),(-.95,3.50,.95,3.55),(-.95,2.35,-.90,3.55),(.90,2.35,.95,3.55))]]
    for k in range(14): a,b=2*np.pi*k/14,2*np.pi*(k+1)/14; beam((.30*np.sin(a),2.6,s*9.4+.30*np.cos(a)),(.30*np.sin(b),2.6,s*9.4+.30*np.cos(b)),.018,(1,.42,.14))
    beam((0,2.6,s*9.70),(0,2.6,s*9.86),.05,(1,.42,.14))
    for k in range(10): a,b=2*np.pi*k/10,2*np.pi*(k+1)/10; quad((.17*np.sin(a),2.12,s*9.4+.17*np.cos(a)),(.17*np.sin(b),2.12,s*9.4+.17*np.cos(b)),(.29*np.sin(b),2.6,s*9.4+.29*np.cos(b)),(.29*np.sin(a),2.6,s*9.4+.29*np.cos(a)),'net',(1,1,1),((k*.35,.9),(k*.35+.35,.9),(k*.35+.35,0),(k*.35,0)),0,BLEND)
[line(x,-10.5,x,10.5,.014,.04) for x in (-6,6)]; [line(-6,z,6,z,.014,.04) for z in (-10.5,10.5)]; line(-6,0,6,0,.014,.04); arc(0,0,1.5,0,2*np.pi,.014,.04,n=32); logo(0,0,2.7,turn=np.pi/2,alpha=.95)
stand((-6.9,12),(-6.9,-12),9,.95,6.4,(.86,.88,.96),rows=3); stand((-6.9,-12),(6.9,-12),9,.95,6.4,(.86,.88,.96),rows=3); stand((6.9,12),(-6.9,12),9,.95,6.4,(.86,.88,.96),rows=3)
for s in (-1,1): P=[(-16,-1,s*22),(16,-1,s*22),(16,13,s*22),(-16,13,s*22)]; quad(*(P if s<0 else P[::-1]),'white',(.14,.18,.34),lit=0)
quad((-16,13,-24),(16,13,-24),(16,13,24),(-16,13,24),'white',(.09,.11,.22),lit=0)
for z in (-8.4,-2.8,2.8,8.4):
    beam((-7,9.3,z),(7,9.3,z),.07,(.40,.44,.56))
    for x in (-5.2,-1.75,1.75,5.2): box(x-.55,8.9,z-.32,x+.55,9.2,z+.32,(.22,.25,.36)); quad((x-.5,8.89,z-.27),(x+.5,8.89,z-.27),(x+.5,8.89,z+.27),(x-.5,8.89,z+.27),'white',(1,.97,.86),lit=0); refl((x-.5,8.89,z-.27),(x+.5,8.89,z-.27),(x+.5,8.89,z+.27),(x-.5,8.89,z+.27),(1,.94,.82),.24); refl((x-.9,8.89,z-.7),(x+.9,8.89,z-.7),(x+.9,8.89,z+.7),(x-.9,8.89,z+.7),(1,.94,.82),.08)
quad((-16,-1,24),(-16,-1,-24),(-16,12,-24),(-16,12,24),'white',(.14,.18,.34),lit=0); [quad((-15.9,8.6,z+1.6),(-15.9,8.6,z-1.6),(-15.9,9.1,z-1.6),(-15.9,9.1,z+1.6),'white',(1,.97,.86),lit=0) for z in range(-20,21,5)]
# ================================================= club house: x -9..9, z -7..7
new(); floor(-9,-7,9,17,0,'parquet',(.70,.46,.33),.4,(22,28)); wl,wd=(.24,.42,.46),(.40,.25,.17)
def wall(p,q): # p to q with the room on the left
    f=lambda r,y:(r[0],y,r[1]); quad(f(p,0),f(q,0),f(q,1.0),f(p,1.0),'white',wd,sub=(14,1),lit=0); quad(f(p,1.0),f(q,1.0),f(q,1.07),f(p,1.07),'white',(.62,.42,.26),lit=0,sub=(14,1)); quad(f(p,1.07),f(q,1.07),f(q,3.8),f(p,3.8),'white',wl,sub=(14,3),lit=0,shade=lambda P:1.12-.12*P[1]); 
    d=np.array(q,float)-p; L=np.linalg.norm(d); d/=L; n=np.array((-d[1],d[0]))*-.012; [quad(f(np.array(p)+d*k-n,.12),f(np.array(p)+d*(k+.75)-n,.12),f(np.array(p)+d*(k+.75)-n,.88),f(np.array(p)+d*k-n,.88),'white',(.46,.30,.20),lit=0) for k in np.arange(.15,L-.7,1.0)]
wall((-9,-7),(9,-7)); wall((9,-7),(9,17)); wall((-9,17),(-9,-7)); wall((9,17),(-9,17))
floor(-2.3,1.3,2.3,5.9,.01,'court',(.60,.20,.24),.3,(5,5)); floor(-2.1,1.5,2.1,5.7,.015,'court',(.82,.34,.32),.3,(6,6))
# poker table
cyl(0,3.6,.16,0,.55,(.30,.18,.12),8); cyl(0,3.6,.98,.52,.62,(.36,.20,.13),28,1.02); cyl(0,3.6,.90,.62,.632,(.12,.48,.34),28,.90)
arc(0,3.6,.55,0,2*np.pi,.636,.008,(.75,.85,.55),24)
for a in range(4): t=a*np.pi/2; x,z=1.45*np.sin(t),3.6+1.45*np.cos(t); cyl(x,z,.05,0,.22,(.4,.4,.45),6); cyl(x,z,.25,.22,.28,(.70,.20,.22),12)
# pool table 2.7 x 1.4, felt y .66; ping pong 1.5 x 2.7; air hockey 1.2 x 2.2; beer table .8 x 2.4
def legs(cx,cz,w,l,h,c): [box(cx+sx*w-.07,0,cz+sz*l-.07,cx+sx*w+.07,h,cz+sz*l+.07,c) for sx in (-1,1) for sz in (-1,1)]
px,pz=-5.2,-1.0; legs(px,pz,1.2,.55,.5,(.34,.18,.11)); box(px-1.35,.42,pz-.70,px+1.35,.655,pz+.70,(.42,.23,.13)); floor(px-1.27,pz-.62,px+1.27,pz+.62,.66,'court',(.10,.52,.42),.6,1)
for s in (-1,1): box(px-1.47,.42,min(pz+s*.63,pz+s*.78),px+1.47,.72,max(pz+s*.63,pz+s*.78),(.50,.28,.16)); box(min(px+s*1.28,px+s*1.47),.42,pz-.78,max(px+s*1.28,px+s*1.47),.72,pz+.78,(.50,.28,.16)); [box(px+k*.32-.012,.72,min(pz+s*.70,pz+s*.72),px+k*.32+.012,.723,max(pz+s*.70,pz+s*.72),(1,.95,.8)) for k in range(-3,4)]
for x in (-1.27,0,1.27):
    for s in (-1,1): cyl(px+x,pz+s*(.62 if x else .655),.085 if x else .078,.60,.7235,(.03,.03,.04),12)
gx,gz=5.2,-1.2; legs(gx,gz,.62,1.1,.6,(.3,.32,.38)); box(gx-.76,.60,gz-1.37,gx+.76,.66,gz+1.37,(.14,.34,.66)); [line(gx+x,gz-1.37,gx+x,gz+1.37,.664,.012) for x in (-.745,.745,0)]; [line(gx-.76,gz+z,gx+.76,gz+z,.664,.012) for z in (-1.355,1.355)]
quad((gx-.86,.66,gz),(gx+.86,.66,gz),(gx+.86,.80,gz),(gx-.86,.80,gz),'net',(1,1,1),((0,.55),(6,.55),(6,0),(0,0)),0,BLEND); box(gx-.86,.795,gz-.006,gx+.86,.81,gz+.006,(1,1,1))
hx,hz=5.2,4.2; box(hx-.52,0,hz-.95,hx+.52,.5,hz+.95,(.16,.18,.34)); box(hx-.66,.5,hz-1.16,hx+.66,.655,hz+1.16,(.90,.24,.28)); floor(hx-.56,hz-1.06,hx+.56,hz+1.06,.66,'court',(.84,.90,.98),.5); line(hx-.56,hz,hx+.56,hz,.663,.010,(.9,.2,.25)); arc(hx,hz,.2,0,2*np.pi,.663,.008,(.2,.4,.9),18); [arc(hx,hz+s*1.06,.26,(0 if s>0 else np.pi)-np.pi/2,(0 if s>0 else np.pi)+np.pi/2,.663,.008,(.9,.2,.25),12) for s in (-1,1)]
for s in (-1,1): box(min(hx+s*.56,hx+s*.66),.5,hz-1.16,max(hx+s*.56,hx+s*.66),.72,hz+1.16,(.90,.24,.28)); [box(min(hx+q*.20,hx+q*.66),.5,min(hz+s*1.06,hz+s*1.16),max(hx+q*.20,hx+q*.66),.72,max(hz+s*1.06,hz+s*1.16),(.90,.24,.28)) for q in (-1,1)]
bx,bz=-5.2,3.9; legs(bx,bz,.32,1.05,.6,(.6,.62,.68)); box(bx-.46,.56,bz-1.26,bx+.46,.645,bz+1.26,(.20,.12,.09)); floor(bx-.43,bz-1.23,bx+.43,bz+1.23,.66,'parquet',(.86,.58,.40),1.1,(4,10)) # the party table: planks, a blue and a red end with a mat for the cups, neon edges
for s,c,k in ((1,(.10,.14,.34),(.45,.75,1.25)),(-1,(.34,.10,.14),(1.25,.45,.45))):
    z0,z1=sorted((bz+s*.56,bz+s*1.23)); floor(bx-.43,z0,bx+.43,z1,.662,'court',c,.5,(3,3)); line(bx-.42,bz+s*.56,bx+.42,bz+s*.56,.6645,.012,(1,1,1))
    [quad((bx+q*.462,.60,bz if (q*s>0) else bz+s*1.26),(bx+q*.462,.60,bz+s*1.26 if (q*s>0) else bz),(bx+q*.462,.63,bz+s*1.26 if (q*s>0) else bz),(bx+q*.462,.63,bz if (q*s>0) else bz+s*1.26),'white',k,lit=0,fl=1) for q in (-1,1)]; quad((bx-.46,.60,bz+s*1.262),(bx+.46,.60,bz+s*1.262),(bx+.46,.63,bz+s*1.262),(bx-.46,.63,bz+s*1.262),'white',k,lit=0,fl=1)
with ground('logo',0) as f_: quad((bx-.40,.664,bz+.135),(bx+.40,.664,bz+.135),(bx+.40,.664,bz-.135),(bx-.40,.664,bz-.135),'logo',(1,1,1),((0,86/256),(1,86/256),(1,0),(0,0)),0,f_|BLEND)
# darts on the back wall, TV, jukebox, bar, lamps, posters
dx,dy=-6.4,1.25; box(dx-.42,dy-.42,-7,dx+.42,dy+.42,-6.95,(.22,.13,.09)); SEG=[20,1,18,4,13,6,10,15,2,17,3,19,7,16,8,11,14,9,12,5]
for i in range(20):
    a0,a1=(i-.5)*np.pi/10,(i+.5)*np.pi/10; g=lambda t,r:(dx+r*np.sin(t),dy+r*np.cos(t),-6.935)
    for r0,r1,k in ((.026,.165,0),(.165,.185,1),(.185,.28,0),(.28,.30,1)): c=((.10,.10,.12) if i%2==0 else (.94,.88,.72)) if not k else ((.86,.20,.20) if i%2==0 else (.14,.60,.34)); quad(g(a0,r0),g(a0,r1),g(a1,r1),g(a1,r0),'white',c,lit=0) if np.cross(np.array(g(a0,r1))-g(a0,r0),np.array(g(a1,r0))-g(a0,r0))[2]>0 else quad(g(a1,r0),g(a1,r1),g(a0,r1),g(a0,r0),'white',c,lit=0)
def dsc(x,y,z,r,c,n=16):
    for k in range(n): a,b=2*np.pi*k/n,2*np.pi*(k+1)/n; put('white',[np.array(p,float) for p in ((x,y,z),(x+r*np.cos(a),y+r*np.sin(a),z),(x+r*np.cos(b),y+r*np.sin(b),z))],((0,0),)*3,c,np.array((0,0,1.)),0)
dsc(dx,dy,-6.939,.37,(.09,.09,.10),24); dsc(dx,dy,-6.932,.027,(.14,.60,.34)); dsc(dx,dy,-6.930,.013,(.90,.18,.18)); floor(dx-.5,-4.68,dx+.5,-4.62,.012,'white',(1,.9,.4))
TVZ=-1.0; box(-9,1.25,TVZ-1.55,-8.90,3.05,TVZ+1.55,(.07,.07,.09)); box(-9,1.12,TVZ-.9,-8.72,1.18,TVZ+.9,(.40,.24,.16)) # the TV hangs by the pool table
for i in range(22): # behind the singer: a red stage curtain in folds, gold trim and the logo in lights
    x0,x1=-2.42+i*.22,-2.42+(i+1)*.22; z0,z1=(-6.93,-6.80) if i%2 else (-6.80,-6.93); quad((x0,.28,z0),(x1,.28,z1),(x1,3.18,z1),(x0,3.18,z0),'white',(.66,.10,.16) if i%2 else (.50,.06,.12),lit=0,shade=lambda P:.72+.10*P[1])
for i in range(11): # the pelmet with its scallops
    x0,x1=-2.42+i*.44,-2.42+(i+1)*.44; xm=(x0+x1)/2; quad((x0,3.02,-6.74),(x1,3.02,-6.74),(x1,3.40,-6.74),(x0,3.40,-6.74),'white',(.72,.12,.18),lit=0); put('white',[np.array(p,float) for p in ((x0,3.02,-6.74),(xm,2.86,-6.74),(x1,3.02,-6.74))],((0,0),)*3,(.98,.78,.30),np.array((0,0,1.)),0)
box(-2.46,3.38,-6.95,2.46,3.46,-6.70,(.95,.74,.28)); quad((-1.55,2.18,-6.73),(1.55,2.18,-6.73),(1.55,2.70,-6.73),(-1.55,2.70,-6.73),'logo',(1.15,1.12,1.02),((0,.334),(1,.334),(1,.002),(0,.002)),0,CULL|BLEND)
box(2.5,0,-6.95,3.7,1.7,-6.35,(.72,.22,.26)); cyl(3.1,-6.65,.60,1.7,1.71,(.95,.75,.3),16); [quad((2.62+i*.27,.55,-6.34),(2.84+i*.27,.55,-6.34),(2.84+i*.27,1.55,-6.34),(2.62+i*.27,1.55,-6.34),'white',c,lit=0) for i,c in enumerate(((1,.8,.3),(.3,.85,.95),(.95,.4,.7),(.5,.9,.45)))]
box(5.4,0,-5.4,8.6,1.0,-4.9,(.44,.26,.16)); box(5.3,1.0,-5.5,8.7,1.06,-4.8,(.70,.48,.30)); [box(5.6,y,-7,8.6,y+.05,-6.7,(.55,.36,.22)) for y in (1.4,2.0,2.6)]; [cyl(5.8+i*.24,-6.85,.055,y+.05,y+.36,((.3,.7,.45),(.85,.35,.25),(.9,.75,.3),(.35,.5,.85))[(i+int(y*5))%4],7,.03) for y in (1.4,2.0,2.6) for i in range(12)]
for i,x in enumerate((-3.6,-2.3)): quad((x-.5,1.5,-6.98),(x+.5,1.5,-6.98),(x+.5,1.76,-6.98),(x-.5,1.76,-6.98),'ads',(1,1,1),((0,(i+1)/8),(1,(i+1)/8),(1,i/8),(0,i/8)),0)
# ---- the lobby, z 7..17: a door to every sport, chess, the prize machine, the mirror, trophies, results
floor(-3.4,7.3,3.4,16.6,.01,'court',(.13,.52,.50),.3,(6,8)); floor(-3.2,7.5,3.2,16.4,.012,'court',(.20,.68,.64),.3,(8,11))
with ground('logo',0) as f_: quad((-2.7,.013,14.75),(2.7,.013,14.75),(2.7,.013,12.95),(-2.7,.013,12.95),'logo',(1,1,1),((0,86/256),(1,86/256),(1,0),(0,0)),0,f_|BLEND)
DOORS=((-9,9,(.36,.72,.34)),(-9,12,(.92,.36,.30)),(-9,15,(.30,.62,.95)),(9,9,(.92,.26,.34)),(9,12,(.98,.58,.18)),(9,15,(.62,.36,.86)))
for x,z,c in DOORS:
    s_=1 if x<0 else -1; X=lambda d:x+s_*d; bx_=lambda d0,y0,z0,d1,y1,z1,c_:box(min(X(d0),X(d1)),y0,z0,max(X(d0),X(d1)),y1,z1,c_)
    bx_(0,0,z-.92,.16,2.5,z-.72,(.92,.90,.84)); bx_(0,0,z+.72,.16,2.5,z+.92,(.92,.90,.84)); bx_(0,2.3,z-.72,.16,2.5,z+.72,(.92,.90,.84)); bx_(0,2.55,z-.86,.22,3.35,z+.86,c); bx_(.22,2.62,z-.79,.235,3.28,z+.79,tuple(v*.45 for v in c))
    e=[(X(.02),0,z+.72*s_),(X(.02),0,z-.72*s_),(X(.02),2.3,z-.72*s_),(X(.02),2.3,z+.72*s_)]; quad(*e,'white',(1,.97,.80),lit=0,shade=lambda P:.62+.17*P[1])
    floor(min(X(.2),X(1.5)),z-.8,max(X(.2),X(1.5)),z+.8,.014,'white',c); floor(min(X(.28),X(1.42)),z-.72,max(X(.28),X(1.42)),z+.72,.015,'white',tuple(v*.72 for v in c))
# chess: a small table with an inlaid board, two stools
cyl(0,9.9,.36,0,.04,(.30,.19,.13),12); cyl(0,9.9,.07,.04,.58,(.36,.22,.14),8); box(-.62,.58,9.28,.62,.655,10.52,(.44,.26,.16)); box(-.52,.655,9.38,.52,.659,10.42,(.24,.14,.10))
for i in range(8):
    for j in range(8): x0,z0=-.48+i*.12,9.42+j*.12; quad((x0,.6605,z0+.12),(x0+.12,.6605,z0+.12),(x0+.12,.6605,z0),(x0,.6605,z0),'white',(.95,.90,.78) if (i+j)%2==0 else (.42,.58,.44),lit=0)
for z in (8.78,11.02): cyl(0,z,.05,0,.22,(.4,.4,.45),6); cyl(0,z,.25,.22,.28,(.22,.50,.46),12)
# the stage under the TV
box(-2.2,0,-6.6,2.2,.26,-5.0,(.34,.20,.15)); box(-2.2,.26,-6.6,2.2,.28,-5.0,(.56,.36,.24)); [cyl(-2+i*.8,-4.985,.045,.10,.19,(1,.86,.45),8) for i in range(6)]
for s_ in (-1,1): box(s_*2.0-.24,.28,-6.55,s_*2.0+.24,1.28,-6.15,(.11,.11,.13)); [ (lambda y,r:[put('white',[np.array(p,float) for p in ((s_*2.0,y,-6.14),(s_*2.0+r*np.cos(a),y+r*np.sin(a),-6.14),(s_*2.0+r*np.cos(a+.5236),y+r*np.sin(a+.5236),-6.14))],((0,0),)*3,(.32,.33,.38),np.array((0,0,1.)),0) for a in np.arange(12)*.5236])(y,r) for y,r in ((.62,.17),(1.02,.10))]
# mirror with a clothes rail
box(3.05,0,7.78,3.75,.06,8.02,(.70,.50,.30)); box(3.00,.06,7.86,3.80,2.05,7.94,(.72,.52,.32)); quad((3.72,.14,7.85),(3.08,.14,7.85),(3.08,1.97,7.85),(3.72,1.97,7.85),'white',(.70,.86,.94),lit=0,shade=lambda P:.85+.12*P[1]); quad((3.08,.14,7.95),(3.72,.14,7.95),(3.72,1.97,7.95),(3.08,1.97,7.95),'white',(.74,.90,.97),lit=0,shade=lambda P:.80+.14*P[1])
[cyl(x_,7.9,.025,0,1.5,(.75,.77,.82),6) for x_ in (4.05,5.25)]; box(4.03,1.48,7.88,5.27,1.52,7.92,(.75,.77,.82)); [(box(4.15+i*.15,.75,7.72,4.22+i*.15,1.40,8.08,c),box(4.165+i*.15,1.40,7.89,4.205+i*.15,1.49,7.91,(.8,.8,.85))) for i,c in enumerate(((.9,.25,.25),(.98,.8,.25),(.25,.5,.9),(.95,.95,.97),(.3,.7,.4),(.55,.35,.8),(.98,.55,.2)))]
# south wall: glass doors, trophy case, results board
box(-1.3,0,16.84,1.3,2.75,17,(.90,.88,.82)); [quad((x1,.06,16.83),(x0,.06,16.83),(x0,2.6,16.83),(x1,2.6,16.83),'white',(.58,.82,.94),lit=0,shade=lambda P:.62+.17*P[1]) for x0,x1 in ((-1.18,-.05),(.05,1.18))]; [box(x_-.02,.9,16.76,x_+.02,1.5,16.80,(.85,.80,.55)) for x_ in (-.16,.16)]
box(3.2,0,16.45,6.4,.8,17,(.40,.25,.17)); box(3.2,.8,16.9,6.4,2.7,17,(.20,.34,.40)); [box(3.2,y,16.55,6.4,y+.05,16.9,(.62,.42,.26)) for y in (.8,1.4,2.0,2.65)]; [box(x_,.8,16.55,x_+.06,2.7,16.9,(.62,.42,.26)) for x_ in (3.2,4.77,6.34)]
for i in range(12): x_,y=3.55+(i%6)*.52,(.85,1.45,2.05)[i//6]; c=((1,.80,.26),(.84,.87,.92),(.84,.54,.30))[i%3]; cyl(x_,16.72,.07,y,y+.05,(.25,.18,.14),8); cyl(x_,16.72,.02,y+.05,y+.16,c,6); cyl(x_,16.72,.045,y+.16,y+.32,c,10,.10)
box(-6.4,.9,16.88,-3.2,2.8,17,(.62,.42,.26)); quad((-3.3,1.0,16.87),(-6.3,1.0,16.87),(-6.3,2.7,16.87),(-3.3,2.7,16.87),'white',(.10,.16,.30),lit=0); quad((-3.4,2.42,16.865),(-6.2,2.42,16.865),(-6.2,2.62,16.865),(-3.4,2.62,16.865),'white',(1,.82,.30),lit=0)
for i in range(6): y=2.18-i*.2; quad((-3.5,y,16.865),(-4.1,y,16.865),(-4.1,y+.1,16.865),(-3.5,y+.1,16.865),'white',(.55,.80,1),lit=0); quad((-4.3,y,16.865),(-5.6+.12*(i%3),y,16.865),(-5.6+.12*(i%3),y+.1,16.865),(-4.3,y+.1,16.865),'white',(.86,.90,.96),lit=0)
for x_,z_ in ((-8.3,7.2),(8.3,7.2),(-8.3,16.3),(8.3,16.3)): # plants
    cyl(x_,z_,.24,0,.42,(.80,.44,.28),10,.30)
    for k in range(9): a=k*.698; r=.34+.10*(k%3); h=1.0+.22*(k%4); p0=np.array((x_,.40,z_)); p1=np.array((x_+r*np.sin(a),h,z_+r*np.cos(a))); w=np.array((np.cos(a),0,-np.sin(a)))*.09; m_=(p0+p1)/2+np.array((0,.12,0)); [quad(p0-w*q*.3,p0+w*q*.3,m_+w*q,m_-w*q,'white',(.24,.60,.32)) or put('white',[m_-w*q,m_+w*q,p1],((0,0),)*3,(.32,.70,.38),np.array((0,1.,0))) for q in (1,-1)]
for x,z,c in ((0,3.6,(.9,.35,.3)),(px,pz,(.2,.6,.45)),(gx,gz,(.95,.75,.3)),(hx,hz,(.35,.5,.9)),(bx,bz,(.9,.5,.7)),(0,9.9,(.35,.8,.75))): cyl(x,z,.012,2.75,3.8,(.1,.1,.1),5,cap=False); cyl(x,z,.36,2.5,2.75,c,14,.08)
quad((-9,3.8,-7),(9,3.8,-7),(9,3.8,17),(-9,3.8,17),'white',(.34,.25,.22),lit=0); [box(-9,3.62,z_-.12,9,3.80,z_+.12,(.36,.22,.15),bottom=True) for z_ in (-3.6,.9,7,11,14.4)]
SC=[(-9,-3.4),(-9,1.6),(-9,5.6),(9,-3.4),(9,4.6),(9,6.6),(-9,10.5),(-9,13.5),(9,10.5),(9,13.5),(-7.9,-7),(-4.4,-7),(4.5,-7),(-2.3,17),(2.3,17)] # lamps on the walls
for x_,z_ in SC:
    a_,b_=(np.sign(x_)*8.90,z_) if abs(x_)==9 else (x_,np.sign(z_-5)*(abs(z_-5)-.10)+5); cyl(a_,b_,.075,2.02,2.30,(1,.95,.75),8,.12); cyl(a_,b_,.05,1.92,2.02,(.72,.56,.26),8)
# the Kernel's advertisement on the wall by the bar
box(8.90,1.42,.70,9.0,2.78,3.30,(.30,.18,.11)); quad((8.89,1.48,.76),(8.89,1.48,3.24),(8.89,2.72,3.24),(8.89,2.72,.76),'grape',(1,1,1),((.004,.998),(.996,.998),(.996,.752),(.004,.752)),0)
# Grape Escape on the wall across, and Dragon Drool between the two lamps further down
box(-9.0,1.42,2.30,-8.90,2.78,4.90,(.30,.18,.11)); quad((-8.89,1.48,4.84),(-8.89,1.48,2.36),(-8.89,2.72,2.36),(-8.89,2.72,4.84),'grape',(1,1,1),((.004,.248),(.996,.248),(.996,.002),(.004,.002)),0)
box(8.90,1.62,4.78,9.0,2.54,6.42,(.30,.18,.11)); quad((8.89,1.67,4.83),(8.89,1.67,6.37),(8.89,2.49,6.37),(8.89,2.49,4.83),'grape',(1,1,1),((.004,.748),(.996,.748),(.996,.502),(.004,.502)),0)
# light: the club house is dim, and bright under its lamps. The same list lights the PALs (src/lamps.h)
for x_,z_ in ((-6.4,-5.4),(-6.2,9.4),(-3.6,9.4),(4.0,8.9),(-4.8,15.6),(4.8,15.6)): cyl(x_,z_,.012,3.05,3.8,(.1,.1,.1),5,cap=False); cyl(x_,z_,.20,2.86,3.05,(.80,.64,.30),12,.07) # small brass lamps
def shaft(x,z,y1,r1,y0,r0,k,c=(1,.86,.58),n=12): # light that hangs in the air below a lamp
    for i in range(n):
        a,b=2*np.pi*i/n,2*np.pi*(i+1)/n; p=lambda t,r,y:(x+r*np.sin(t),y,z+r*np.cos(t)); quad(p(a,r0,y0),p(b,r0,y0),p(b,r1,y1),p(a,r1,y1),'white',tuple(v*k for v in c),lit=0,fl=CULL|BLEND|NOWR|8,shade=lambda P:max(0,(P[1]-y0)/(y1-y0)))
for x_,z_ in ((0,3.6),(px,pz),(gx,gz),(hx,hz),(bx,bz),(0,9.9)): shaft(x_,z_,2.5,.32,.75,1.05,.22); dsc_=None; put('white',[np.array((x_+.30*np.sin(a_),2.51,z_+.30*np.cos(a_))) for a_ in (0,4.19,2.09)],((0,0),)*3,(1,.95,.75),np.array((0,-1.,0)),0)
for x_,z_ in ((-6.4,-5.4),(-6.2,9.4),(-3.6,9.4),(4.0,8.9),(-4.8,15.6),(4.8,15.6)): shaft(x_,z_,2.86,.18,.6,.95,.17)
# ================================================= the light. Every place: (x,y,z), color, strength, reach, size
W=(1,.90,.72); BR=[(-6.4,-5.4),(-6.2,9.4),(-3.6,9.4),(4.0,8.9),(-4.8,15.6),(4.8,15.6)]
TB=[(0,3.6),(px,pz),(gx,gz),(hx,hz),(bx,bz),(0,9.9)]
LT=[dict(amb=((.72,.80,.95),(.52,.52,.50)),sun=((.42,.85,.36),(.52,.46,.32)),L=[]),dict(amb=((.72,.80,.95),(.52,.52,.50)),sun=((.42,.85,.36),(.52,.46,.32)),L=[]),
 dict(amb=((.30,.29,.44),(.26,.22,.34)),L=[((x,3.3,z),W,.62,3.4,.35) for z in (4,-1,-6,-11,-16) for x in (-4.3,0,4.3)]+[((x,1.5,-18.4),(1,.97,.9),.8,1.6,.1) for x in (-5,-2.5,0,2.5,5)]+[((s*6.7,1.5,z),c,.75,1.7,0) for s in (-1,1) for z,c in ((5,(1,.35,.7)),(0,(.3,.8,1)),(-5,(1,.35,.7)),(-10,(.3,.8,1)),(-15,(1,.35,.7)))]),
 dict(amb=((.20,.22,.38),(.14,.15,.26)),L=[((x,5.2,z),(1,.96,.86),.42,5.2,.25) for x in (-2,0,2) for z in (-3,3)]+[((s*10,3.6,z),(.55,.68,1),.55,6,.4) for s in (-1,1) for z in (-6,0,6)]+[((z,3.6,s*10),(.55,.68,1),.55,6,.4) for s in (-1,1) for z in (-6,0,6)]),
 dict(amb=((.34,.36,.50),(.32,.27,.26)),L=[((x,8.8,z),(1,.94,.82),.42,7.5,.4) for z in (-8.4,-2.8,2.8,8.4) for x in (-4.2,4.2)]),
 dict(amb=((.46,.45,.54),(.40,.34,.34)),L=[((x,2.42,z),W,1.45,2.1,.22) for x,z in TB]+[((x,2.80,z),W,1.15,1.7,.12) for x,z in BR]+[((x*.91,1.6,z),tuple(.55+.45*v for v in c),.85,1.7,.15) for x,z,c in DOORS]+[((x*.945 if abs(x)==9 else x,2.25,z if abs(x)==9 else 5+(z-5)*.955),(1,.84,.60),.62,1.7,.06) for x,z in SC]+[((-8.3,2.1,TVZ),(.55,.75,1),.9,2.0,.3),((0,2.5,-5.9),(1,.80,.55),.8,1.9,.2),((-1.9,2.9,-4.6),W,.8,1.8,.1),((1.9,2.9,-4.6),W,.8,1.8,.1),((3.1,1.2,-5.9),(1,.5,.75),.7,1.1,0),((6.4,2.8,-5.9),W,.7,1.7,.1),((7.9,2.8,-5.9),W,.7,1.7,.1),((8.1,3.1,2.0),W,.9,1.5,.1),((-6.4,2.15,-5.9),W,1.5,1.3,.1),((-4.9,3.0,7.4),W,.9,1.9,.2),((0,2.2,16.0),(.6,.75,1),.7,1.9,.3),((0,3.2,6.9),W,.6,2.4,.2)])]
NEON=((.95,.35,.65),(.30,.85,.95),(.98,.80,.30)); EM=[(1,1,.92),(1,.96,.86),(1,.97,.86),(1,1,.85),(1,.95,.75)]
def court(P): d=np.hypot(np.maximum(0,abs(P[:,0])-7),np.maximum(0,abs(P[:,2])-12)); return (.44+.62*np.exp(-(d/4.2)**2-np.maximum(0,P[:,1]-1.2)*.10))[:,None]*np.array((1,.97,.98))
def ringside(P): d=np.maximum(abs(P[:,0]),abs(P[:,2])); return (.66+.62*np.exp(-((d-5.2)/2.2)**2))[:,None]*np.array((.98,.96,1.08))
def shade_(P): return np.where((P[:,1]>4.4)[:,None],np.array((.80,.86,.98)),np.array((1.04,1.02,.97)))
OPT=[dict(longest=9,short=1.1,tol=.14,depth=3,crowd=shade_),dict(longest=30,short=3.0,tol=.16,depth=3),dict(longest=1.6,short=.5,tol=.07,depth=5,glow=EM+list(NEON),part=(9,)),dict(longest=5,short=.9,tol=.10,depth=3,glow=EM,part=(9,),crowd=ringside),dict(longest=3.5,short=.9,tol=.07,depth=3,glow=EM,part=(9,),crowd=court),dict(longest=2.8,short=.5,tol=.11,depth=3,glow=EM+[(1,.82,.30),(1,.86,.45),(.84,.90,.98)],part=())]
REF=[None,None,((0,0,-8),1.04),((0,0,0),1.06),((0,0,0),1.05),((0,.63,3.6),1.12)] # as bright as this in the middle
for l,r in zip(LT,REF):
    if not r: continue
    e=sum(k/(1+sum((a-b)**2 for a,b in zip(p,r[0]))/rc**2)**2*(p[1]-r[0][1])/np.linalg.norm(np.array(p)-r[0]) for p,c,k,rc,z in l['L'] if p[1]>r[0][1]); f=(r[1]-l['amb'][0][1])/e; print('lamps x %.2f'%f); l['L']=[(p,c,k*f,rc,z) for p,c,k,rc,z in l['L']]
print([sum(len(L) for L in s.values())//3 for s in S],'before the light')
for s,l,p in zip(S,LT,OPT): bake(s,ao=.62 if s is S[5] else .8,amb=l['amb'],lights=l['L'],sun=l.get('sun'),**p)
f3=lambda v:'{'+','.join('%.3ff'%x for x in v)+'}'
with open('src/lamps.h','w') as f:
    f.write('// written by tools/scenes.py: the light in every place, so that the PALs stand in it too\ntypedef struct{float x,y,z,reach,c[3];}Lamp;\n')
    for i,l in enumerate(LT): f.write('static const Lamp LAMPS%d[]={'%i+','.join('{%.2ff,%.2ff,%.2ff,%.2ff,%s}'%(*p,r,f3(np.array(c)*k)) for p,c,k,r,z in l['L'] or [((0,0,0),(0,0,0),0,1,0)])+'};\n')
    f.write('static const struct{const Lamp*l;int n;float up[3],dn[3];}PLACE[]={'+','.join('{LAMPS%d,%d,%s,%s}'%(i,len(l['L']),f3(l['amb'][0]),f3(l['amb'][1])) for i,l in enumerate(LT))+'};\n')
o=b'';h=[];n=0
for s in S:
    h.append(len(s))
    for (od,fl,t),L in sorted(s.items(),key=lambda k:k[0]): h+=[t,n,len(L),fl]; n+=len(L); o+=b''.join(struct.pack('<5f4B',*v) for v in L)
open(sys.argv[1]+'/scenes.bin','wb').write(struct.pack('<i%di'%len(h),n,*h)+o); print([sum(len(L) for L in s.values())//3 for s in S],[len(s) for s in S],n//3,'triangles')
