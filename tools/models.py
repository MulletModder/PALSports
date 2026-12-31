# Original low-poly models for PAL SPORTS, made from lathes and boxes. White parts are tinted by the game.
import numpy as np, struct, sys
M=[]; cur=None
Ld=np.array((.32,.88,-.24)); Ld/=np.linalg.norm(Ld)
def new(n): global cur; cur=[]; M.append((n,cur))
def tri(P,Nn,uv,c):
    for p,n,t in zip(P,Nn,uv):
        s=.72+.29*max(-.6,float(np.dot(n,Ld))); cur.append((*p,*t,*[int(min(255,max(0,255*s*k))) for k in c],255))
def lathe(prof,n=12,at=(0,0,0),sc=(1,1,1),c=(1,1,1),axis='y',uv=0):
    at=np.array(at,float); sc=np.array(sc,float); prof=np.array(prof,float); R=[]
    for i,(r,y) in enumerate(prof):
        a=prof[max(0,i-1)]; b=prof[min(len(prof)-1,i+1)]; d=b-a; nn=np.array((d[1],-d[0])); nn/=np.linalg.norm(nn)+1e-9; row=[]
        for k in range(n):
            t=2*np.pi*k/n; ca,sa=np.sin(t),np.cos(t); p=np.array((r*ca,y,r*sa)); q=np.array((nn[0]*ca,nn[1],nn[0]*sa))
            if axis=='z': p=np.array((p[0],p[2],-p[1])); q=np.array((q[0],q[2],-q[1]))
            if axis=='x': p=np.array((p[1],p[2],p[0])); q=np.array((q[1],q[2],q[0]))
            q=q/sc; q/=np.linalg.norm(q)+1e-9; row.append((p*sc+at,q))
        R.append(row)
    for i in range(len(R)-1):
        for k in range(n):
            a,b,cc,d=R[i][k],R[i][(k+1)%n],R[i+1][(k+1)%n],R[i+1][k]
            U=[(uv*k/n,uv*prof[i][1]*.8),(uv*(k+1)/n,uv*prof[i][1]*.8),(uv*(k+1)/n,uv*prof[i+1][1]*.8),(uv*k/n,uv*prof[i+1][1]*.8)]
            if prof[i][0]>1e-6: tri((a[0],b[0],cc[0]),(a[1],b[1],cc[1]),U[:3],c)
            if prof[i+1][0]>1e-6: tri((a[0],cc[0],d[0]),(a[1],cc[1],d[1]),(U[0],U[2],U[3]),c)
def ball(r,at=(0,0,0),sc=(1,1,1),c=(1,1,1),n=10,m=6): lathe([(r*np.sin(np.pi*i/m),-r*np.cos(np.pi*i/m)) for i in range(m+1)],n,at,sc,c)
def box(x0,y0,z0,x1,y1,z1,c=(1,1,1)):
    p=lambda i:np.array((x1 if i&1 else x0,y1 if i&2 else y0,z1 if i&4 else z0),float)
    for q,n in (((4,5,7,6),(0,0,1)),((1,0,2,3),(0,0,-1)),((5,1,3,7),(1,0,0)),((0,4,6,2),(-1,0,0)),((6,7,3,2),(0,1,0)),((0,1,5,4),(0,-1,0))):
        n=np.array(n,float); P=[p(i) for i in q]; tri(P[:3],[n]*3,((0,0),)*3,c); tri([P[0],P[2],P[3]],[n]*3,((0,0),)*3,c)
def tube(z0,z1,r,y=0,x=0,c=(1,1,1),n=8): # along -z, z0 near, z1 far (both as forward distance)
    lathe([(0,z0),(r,z0),(r,z1),(0,z1)],n,(x,y,0),(1,1,1),c,'z')
def ext(poly,hw,c=(1,1,1),x=0,taper=1.0):
    """convex side view (forward, up) given thickness 2*hw; taper narrows the top points"""
    poly=[np.array(p,float) for p in poly]; ym=min(p[1] for p in poly); yM=max(p[1] for p in poly); m=sum(poly)/len(poly)
    pt=lambda p,s:np.array((x+s*hw*(1+(taper-1)*(p[1]-ym)/(yM-ym+1e-9)),p[1],-p[0])); n=len(poly)
    def put(P,nn):
        if np.dot(np.cross(P[1]-P[0],P[2]-P[0]),nn)<0: P=[P[0],P[2],P[1]]
        tri(P,[nn]*3,((0,0),)*3,c)
    for s in (1,-1):
        for i in range(1,n-1): put([pt(poly[0],s),pt(poly[i],s),pt(poly[i+1],s)],np.array((s,0,0.)))
    for i in range(n):
        a,b=poly[i],poly[(i+1)%n]; e=b-a; q=np.array((e[1],-e[0])); q/=np.linalg.norm(q)+1e-9
        if np.dot(q,(a+b)/2-m)<0: q=-q
        nn=np.array((0,q[1],-q[0])); put([pt(a,1),pt(b,1),pt(b,-1)],nn); put([pt(a,1),pt(b,-1),pt(a,-1)],nn)
def bar(f0,y0,f1,y1,hw,c,x=0): ext([(f0,y0),(f1,y0),(f1,y1),(f0,y1)],hw,c,x)
# ---- character parts: origin at the feet, facing -z
HR=.31; HY=1.30
new('HEAD'); ball(HR,(0,HY,0),(1,1.0,.97),n=16,m=10)
new('BODY'); lathe([(0,.27),(.235,.27),(.262,.32),(.25,.5),(.205,.74),(.15,.95),(.09,1.01),(0,1.02)],16,uv=2)
new('LEG'); lathe([(.08,.13),(.092,.17),(.083,.33),(0,.33)],9,(0,0,-.015),(1,1,1.2),uv=1)
new('BOOT'); lathe([(0,0),(.10,0),(.105,.025),(.10,.05),(.088,.10),(.09,.17),(.07,.175)],10,(0,0,-.022),(1,1,1.42))
new('HAND'); ball(.082,n=9,m=6)
def patch(n,a,y0,y1,cells,k=1.012,K=8,J=4):
    new(n)
    def pt(u,v):
        th=(u-.5)*2*a; ph=y0+(y1-y0)*v; r=HR*k; return np.array((-r*np.sin(th)*np.cos(ph)*-1*-1,HY+r*np.sin(ph),-r*np.cos(th)*np.cos(ph)*.97))
    for i in range(K):
        for j in range(J):
            us=[i/K,(i+1)/K]; vs=[j/J,(j+1)/J]; Q=[(us[1],vs[0]),(us[0],vs[0]),(us[0],vs[1]),(us[1],vs[1])]
            # seen from the front (-z), +x is on the viewer's left
            P=[pt(*q) for q in Q]; nn=[(p-np.array((0,HY,0)))/HR for p in P]; uv=[(q[0]*cells[0],(1-q[1])*cells[1]) for q in Q]
            tri((P[0],P[2],P[1]),(nn[0],nn[2],nn[1]),(uv[0],uv[2],uv[1]),(1.2,)*3); tri((P[0],P[3],P[2]),(nn[0],nn[3],nn[2]),(uv[0],uv[3],uv[2]),(1.2,)*3)
patch('EYES',1.0,-.30,.56,(.25,.125),1.0165)
SZ=(.62,.80,1,1.25,1.5) # the five mouth and nose sizes; the game turns them round the head to place them
for i,z in enumerate(SZ): patch('MOUTH%d'%i,.55*z,-.59-.41*z,-.59+.41*z,(.125,.125),1.021)
for i,z in enumerate(SZ): patch('NOSE%d'%i,.54*z,-.11-.49*z,-.11+.49*z,(.125,.125),1.028)
# head toppers
new('TOP1'); lathe([(.318,1.36),(.332,1.38),(.332,1.45),(.312,1.46),(.27,1.56),(.16,1.645),(0,1.67)],14) # watch cap
new('TOP2'); [ball(.13,(x,1.58+y,z),(1,1,1),n=8,m=5) for x,y,z in ((0,.05,0),(.16,-.03,.02),(-.16,-.03,.02),(0,-.02,.17),(.09,0,-.13),(-.09,0,-.13),(.2,-.14,.12),(-.2,-.14,.12),(0,-.16,.25))] # curls
new('TOP3'); lathe([(.322,1.38),(.31,1.47),(.22,1.59),(0,1.63)],14); lathe([(0,1.40),(.2,1.40),(.19,1.43),(0,1.43)],10,(0,0,-.30),(1,1,1.05)) # cap
new('TOP4'); lathe([(.318,1.30),(.325,1.40),(.29,1.52),(.17,1.62),(0,1.645)],14,(0,0,.035),(1.02,1,1)); ball(.16,(.25,1.18,.12),(.8,1.3,1),n=8,m=5); ball(.16,(-.25,1.18,.12),(.8,1.3,1),n=8,m=5); ball(.17,(0,1.2,.22),(1.3,1.3,.7),n=8,m=5) # bob
new('TOP5'); lathe([(.29,-.025),(.33,-.025),(.33,.025),(.29,.025)],16,(0,1.32,0),(1,1,1),(.45,.45,.48),'z') # headset with a mic
for sx in (-1,1): lathe([(0,-.035),(.095,-.035),(.105,0),(.095,.035),(0,.035)],10,(sx*.325,1.3,0),(1,1,1),(.9,.9,.9),'x')
ext([(.02,1.19),(.05,1.18),(.25,1.10),(.24,1.115)],.008,(.3,.3,.32),.30)
new('TOP6'); lathe([(.42,1.38),(.43,1.40),(.30,1.44),(.24,1.62),(0,1.64)],14); lathe([(.29,1.44),(.302,1.45),(.285,1.50),(.27,1.50)],14,(0,0,0),(1,1,1),(.35,.35,.38)) # bucket hat
new('TOP7'); lathe([(.345,1.36),(.362,1.38),(.362,1.42),(.352,1.50),(.30,1.61),(.18,1.69),(0,1.715)],16,(0,0,.015),(1,1,1.05)) # helmet with mount, rails and strap
ext([(.315,1.47),(.375,1.47),(.355,1.55),(.30,1.55)],.05,(.45,.45,.47)); 
for sx in (-1,1): ext([(-.14,1.40),(.12,1.40),(.10,1.45),(-.12,1.45)],.012,(.45,.45,.47),sx*.365); ext([(-.01,1.03),(.025,1.03),(.03,1.38),(-.03,1.38)],.006,(.35,.33,.30),sx*.318)
# ---- hair: a shell grown over the head from a hairline. th 0 is the front, pi the back.
def sph(th,ph,r): return np.array((r*np.sin(th)*np.cos(ph),HY+r*np.sin(ph),-r*np.cos(th)*np.cos(ph)*.97))
def shell(low,rad,post=None,K=20,J=5,hi=np.pi/2,c=(1,1,1)):
    def pt(i,j):
        th=2*np.pi*i/K; th=th-2*np.pi if th>np.pi else th; lo=low(th); ph=lo+(hi-lo)*j/J; p=sph(th,ph,HR*rad(th,ph,j/J)); return post(p) if post else p
    G=[[pt(i%K,j) for i in range(K+1)] for j in range(J+1)]; C=np.array((0,HY,0))
    for j in range(J):
        for i in range(K):
            for t in ((G[j][i],G[j][i+1],G[j+1][i+1]),(G[j][i],G[j+1][i+1],G[j+1][i])):
                n=np.cross(t[1]-t[0],t[2]-t[0]); l=np.linalg.norm(n)
                if l<1e-9: continue
                n/=l; m=(t[0]+t[1]+t[2])/3-C; P=t
                if np.dot(n,m)<0: n=-n; P=(t[0],t[2],t[1])
                m/=np.linalg.norm(m); tri(P,[(lambda q:n*.2+.8*q/np.linalg.norm(q))(p-C) for p in P],((0,0),)*3,c)
def line(front=.58,side=.02,back=-.55): # hairline height by direction
    return lambda th:(front if abs(th)<.75 else front+(side-front)*(abs(th)-.75)/.45 if abs(th)<1.2 else side+(back-side)*min(1,(abs(th)-1.2)/.8))
edge=lambda v:min(1,v*3.2)
def spike(th,ph,r0,h,w): # a cone that stands on the head
    c=sph(th,ph,HR*r0); d=(c-np.array((0,HY,0))); d/=np.linalg.norm(d); u=np.cross(d,(1,.1,0)); u/=np.linalg.norm(u); v=np.cross(d,u); tip=c+d*h
    for k in range(5):
        a,b=2*np.pi*k/5,2*np.pi*(k+1)/5; p=c+(u*np.cos(a)+v*np.sin(a))*w; q=c+(u*np.cos(b)+v*np.sin(b))*w; n=np.cross(q-p,tip-p); n/=np.linalg.norm(n); P=(p,q,tip)
        if np.dot(n,(p+q)/2-c)<0: n=-n; P=(p,tip,q)
        tri(P,[n]*3,((0,0),)*3,(1,1,1))
new('TOP8'); shell(line(),lambda th,ph,v:1.02+.05*edge(v)) # crew cut
new('TOP9'); shell(line(.52),lambda th,ph,v:1.02+(.09+.06*np.sin(th+.9)*np.cos(ph))*edge(v)-(.05 if abs(th-.9)<.17 and v<.95 else 0),K=24) # side part
new('TOP10'); shell(line(),lambda th,ph,v:1.02+.05*edge(v)); [spike(th,ph,1.03,h,.05) for th,ph,h in ((-.45,.75,.13),(0,.72,.15),(.45,.75,.13),(-.9,.95,.13),(.9,.95,.13),(0,1.1,.16),(-1.9,.9,.12),(1.9,.9,.12),(3.1,.9,.12),(3.1,1.35,.15),(-2.5,.5,.10),(2.5,.5,.10))] # spikes
new('TOP11'); shell(line(.56),lambda th,ph,v:1.03+(.04+.34*max(0,np.sin(ph))**2)*edge(v),lambda p:np.array((p[0]*(1.0 if p[1]<1.5 else 1.08),min(p[1],1.655),p[2]))) # flat top
new('TOP12'); shell(line(.66,.05,-.75),lambda th,ph,v:1.02+(.05+.10*(1-np.cos(th))/2+.03*np.cos(th*9)*np.cos(ph))*edge(v),K=30) # slicked back
new('TOP13'); shell(line(.56,-.05,-.6),lambda th,ph,v:1.03+(.20+.02*np.sin(th*7+ph*9))*min(1,v*5+.25),K=22,J=6) # afro
new('TOP14'); shell(line(.75,.25,-.3),lambda th,ph,v:1.012+.012*edge(v),c=(.55,.55,.55)); [spike(0 if a<np.pi/2 else np.pi,a if a<np.pi/2 else np.pi-a,1.0,.17,.075) for a in np.linspace(.78,3.3,15)] # mohawk
# chicken hat: a round knitted hen. TOP15 takes the colour, HENBITS stay as they are
new('TOP15'); lathe([(.318,1.37),(.35,1.39),(.35,1.44),(.335,1.46),(.355,1.52),(.33,1.64),(.24,1.75),(.12,1.81),(0,1.825)],16)
for sx in (-1,1): ball(.10,(sx*.345,1.55,.05),(.35,.8,1.25),(.93,.93,.93),8,5)
for k in (-1,0,1): ball(.075,(k*.065,1.66+(.03 if k==0 else 0),.34),(.55,1.5,.6),(.93,.93,.93),7,5)
new('TOP16'); shell(line(.56,.08,-.35),lambda th,ph,v:1.02+(.055+.015*np.cos(th*8)*np.cos(ph))*edge(v),K=26) # ponytail
lathe([(.035,-.02),(.052,0),(.035,.02)],8,(0,1.47,.335),(1,1,1),(.35,.35,.38),'z')
def tail(S,K=9): # one smooth swept shape through (height, depth, radius)
    C=np.array(S,float); R=[]
    for i,(y,z,q) in enumerate(C):
        t=C[min(i+1,len(C)-1),:2]-C[max(i-1,0),:2]; t/=np.hypot(*t); o=np.array((0,-t[1],t[0])) # across the sweep, in the y-z plane
        R.append([(np.array((0,y,z))+q*(np.cos(a)*np.array((1.,0,0))+np.sin(a)*o),np.cos(a)*np.array((1.,0,0))+np.sin(a)*o) for a in np.arange(K)*2*np.pi/K])
    for i in range(len(R)-1):
        for k in range(K):
            A,B,D,E=R[i][k],R[i][(k+1)%K],R[i+1][(k+1)%K],R[i+1][k]
            for T in ((A,B,D),(A,D,E)):
                if np.dot(np.cross(T[1][0]-T[0][0],T[2][0]-T[0][0]),T[0][1]+T[1][1]+T[2][1])<0: T=(T[0],T[2],T[1])
                tri([p[0] for p in T],[p[1] for p in T],[(0,0)]*3,(1,1,1))
tail(((1.475,.30,.045),(1.50,.36,.062),(1.485,.42,.082),(1.42,.468,.092),(1.33,.488,.090),(1.23,.485,.078),(1.14,.468,.058),(1.07,.445,.034),(1.03,.43,.002)))
new('HENBITS'); [ball(r,(0,y,z),(.5,1.1,1),(.86,.16,.13),8,5) for r,y,z in ((.065,1.80,-.13),(.08,1.86,-.02),(.065,1.84,.09))]
lathe([(.055,0),(.04,.05),(0,.12)],8,(0,1.565,-.345),(1.1,.8,1),(.96,.62,.14),'z'); [ball(.03,(x,1.49,-.385),(.8,1.4,.7),(.86,.16,.13),7,4) for x in (-.022,.022)]; [ball(.027,(x,1.63,-.325),(1,1,.6),(.08,.07,.09),7,4) for x in (-.12,.12)]
patch('IRIS',1.0,-.30,.56,(.25,.125),1.0225); patch('BEARD',1.5,-1.25,.15,(.25,.5),1.012,22,10)
new('BUSH'); ball(.17,(0,.995,-.165),(1.15,.78,.80),n=12,m=7); ball(.09,(0,.90,-.20),(1.0,1.0,.8),n=8,m=5) # the bushy part of a big beard
# ---- glasses: G parts take the colour, L parts are dark lenses
EX=.118; GF=.336
def strut(p,q,t=.006,c=(1,1,1)): # thin beam between two points
    p,q=np.array(p,float),np.array(q,float); d=(q-p)/np.linalg.norm(q-p); u=np.cross(d,(0,1,0)); u=u/np.linalg.norm(u) if np.linalg.norm(u)>1e-3 else np.array((1.,0,0)); v=np.cross(u,d)
    for a,b in ((u,v),(v,-u),(-u,-v),(-v,u)):
        P=[p+(a-b)*t,p+(a+b)*t,q+(a+b)*t,q+(a-b)*t]
        if np.dot(np.cross(P[1]-P[0],P[2]-P[0]),a)<0: P=P[::-1]
        tri(P[:3],[a]*3,((0,0),)*3,c); tri([P[0],P[2],P[3]],[a]*3,((0,0),)*3,c)
def ringz(x,y,r,w,sx=1,sy=1): lathe([(r-w,0),(r,0),(r,.016),(r-w,.016),(r-w,0)],14,(x,y,-GF),(sx,sy,1),(1,1,1),'z')
def rimsq(x,y,w,h,t): bar(GF,y+h-t,GF+.016,y+h,w,(1,1,1),x); bar(GF,y-h,GF+.016,y-h+t,w,(1,1,1),x); [bar(GF,y-h,GF+.016,y+h,t/2,(1,1,1),x+s*(w-t/2)) for s in (-1,1)]
def arms(y,w=.212):
    for sx in (-1,1): strut((sx*w,y,-GF-.004),(sx*.322,y,-.10)); strut((sx*.322,y,-.10),(sx*.326,y-.004,.05)); strut((sx*.326,y-.004,.05),(sx*.318,y-.06,.10))
new('G1'); [ringz(sx*EX,1.30,.100,.014) for sx in (-1,1)]; bar(GF,1.31,GF+.014,1.322,.02,(1,1,1)); arms(1.31) # round
new('G2'); [rimsq(sx*EX,1.295,.100,.075,.017) for sx in (-1,1)]; bar(GF,1.31,GF+.014,1.325,.02,(1,1,1)); arms(1.335) # square
new('G3'); [rimsq(sx*EX,1.295,.108,.078,.02) for sx in (-1,1)]; bar(GF,1.32,GF+.016,1.345,.02,(1,1,1)); arms(1.345,.22) # sunglasses
new('G4'); [ringz(sx*EX,1.285,.104,.010,1.0,.95) for sx in (-1,1)]; bar(GF,1.355,GF+.01,1.364,.06,(1,1,1)); bar(GF,1.31,GF+.01,1.318,.02,(1,1,1)); arms(1.335) # wire-frame shades
new('G5'); lathe([(.322,-.022),(.334,-.022),(.334,.022),(.322,.022)],18,(0,1.31,.0)); patch('L5',1.0,-.26,.27,(0,0),1.13) # sport visor
s_=(.13,.14,.17); s2=(.42,.47,.55)
new('L3'); [bar(GF+.003,1.222,GF+.011,1.37,.096,s_,sx*EX) for sx in (-1,1)]; [ext([(GF+.0115,1.27),(GF+.0125,1.27),(GF+.0125,1.35),(GF+.0115,1.35)],.012,s2,sx*EX-.04) for sx in (-1,1)]
new('L4'); [lathe([(0,.004),(.097,.004),(.097,.010),(0,.010)],14,(sx*EX,1.285,-GF),(1.03,.95,1),s_,'z') for sx in (-1,1)]; [ext([(GF+.0105,1.27),(GF+.0115,1.27),(GF+.0115,1.33),(GF+.0105,1.33)],.010,s2,sx*EX-.035) for sx in (-1,1)]
# ---- face masks, all tinted. uv lets the camo pattern show when chosen
def region(keep,k,K=26,J=14,p0=-1.25,p1=1.5,uv=2.2,c=(1,1,1)):
    for i in range(K):
        for j in range(J):
            t0,t1=-np.pi+2*np.pi*i/K,-np.pi+2*np.pi*(i+1)/K; a0,a1=p0+(p1-p0)*j/J,p0+(p1-p0)*(j+1)/J
            if not keep((t0+t1)/2,(a0+a1)/2): continue
            Q=[(t0,a0),(t1,a0),(t1,a1),(t0,a1)]; P=[sph(t,a,HR*k) for t,a in Q]; N_=[(p-np.array((0,HY,0)))/HR for p in P]; U=[(t*uv/3,a*uv/2) for t,a in Q]
            for q in ((0,1,2),(0,2,3)): tri([P[x] for x in q],[N_[x] for x in q],[U[x] for x in q],c)
new('F1'); region(lambda t,a:abs(t)<1.15 and a<-.10-.10*max(0,abs(t)-.6),1.035,30,14,-1.2,-.10) # cloth mask with ear loops
for sx in (-1,1):
    e=(sx*.325,1.30,.03)
    for ph in (-.22,-.62): strut(sph(sx*1.14,ph,HR*1.035),e,.004,(.9,.9,.9))
new('F2'); region(lambda t,a:a<-.10-.16*max(0,abs(t)-1),1.045,30,14,-1.2,-.10); ext([(.17,.98),(.262,1.02),(.225,1.10),(.18,1.10)],.12,(1,1,1),0,1.25); ext([(.18,.90),(.215,.90),(.275,1.02),(.20,1.0)],.07,(1,1,1),0,2.0); [ext([(-.44,1.02+s*.03),(-.40,1.0+s*.03),(-.30,1.22),(-.31,1.25)],.025,(.9,.9,.9),s*.045) for s in (-1,1)] # bandana
new('F3'); region(lambda t,a:not(abs(t)<.82 and -.20<a<.44),1.04,32,18,-1.25,1.571) # balaclava
new('F4'); region(lambda t,a:abs(t)<.62 and a<-.14,1.05,30,10,-1.0,-.14); lathe([(0,0),(.05,0),(.055,.02),(.05,.05),(0,.055)],10,(0,1.165,-.29),(1,1,1),(.35,.35,.38),'z') # filter mask
for sx in (-1,1): lathe([(0,0),(.055,0),(.06,.015),(.06,.05),(.05,.06),(0,.06)],10,(sx*.165,1.14,-.225),(1,1,1),(.45,.45,.48),'z'); bar(-.32,1.225,.24,1.243,.005,(.3,.3,.33),sx*.327)
new('F5'); GB=(.42,.42,.44); GL=(.07,.085,.10) # gas mask: a rubber face piece, two round lenses, a voice valve and one big filter on the side
region(lambda t,a:abs(t)<1.02-.28*max(0,-a-.35) and -1.02<a<.52,1.055,34,20,-1.05,.55); region(lambda t,a:abs(t)<.95 and .40<a<.52 or .93<abs(t)<1.02 and -.6<a<.52,1.085,40,24,-1.05,.55,c=(.78,.78,.80))
for s in (1,-1):
    x=s*.118; lathe([(.098,0),(.104,.012),(.100,.034),(.082,.040),(.080,.026)],16,(x,1.352,-.283),(1,1,1),GB,'z'); lathe([(.083,.028),(.055,.036),(0,.040)],16,(x,1.352,-.283),(1,1,1),GL,'z'); ball(.016,(x-.030,1.385,-.322),(1.5,.8,.35),(.75,.85,.95),6,4)
for y0,y1 in ((1.415,1.455),(1.195,1.230)): # two straps round the back
    N_=22; A=np.linspace(.90,2*np.pi-.90,N_+1); K=lambda a:1.062+.038*max(0,np.sin((a-.90)/(2*np.pi-1.8)*np.pi))**.5; P=lambda a,y:np.array((np.sin(a)*(HR**2-(y-HY)**2)**.5*K(a),y,-np.cos(a)*(HR**2-(y-HY)**2)**.5*K(a)))
    for a,b in zip(A,A[1:]):
        p=[P(a,y0),P(b,y0),P(b,y1),P(a,y1)]; n=sum(p)/4-np.array((0,(y0+y1)/2,0)); n/=np.linalg.norm(n); f=np.dot(np.cross(p[1]-p[0],p[2]-p[0]),n)>0; p=p if f else p[::-1]; tri(p[:3],[n]*3,((0,0),)*3,(.55,.55,.57)); tri([p[0],p[2],p[3]],[n]*3,((0,0),)*3,(.55,.55,.57))
ball(.108,(0,1.165,-.268),(1,.92,.85),(.88,.88,.90),12,8); lathe([(0,0),(.052,0),(.058,.012),(.056,.040),(.040,.048),(0,.044)],14,(0,1.165,-.345),(1,1,1),GB,'z'); [box(-.030,1.142+i*.018,-.396,.030,1.149+i*.018,-.386,(.16,.16,.18)) for i in range(3)]
def can(x,y,z,yaw): # the filter, turned out to the side
    global cur; keep=cur; tmp=[]; cur=tmp; lathe([(0,0),(.040,0),(.040,.03),(.078,.036),(.082,.050),(.082,.105),(.076,.118),(.060,.120),(.056,.112),(0,.112)],16,(0,0,0),(1,1,1),(.62,.62,.64),'z'); lathe([(.0825,.066),(.0855,.068),(.0855,.086),(.0825,.088)],16,(0,0,0),(1,1,1),(.95,.95,.96),'z'); cur=keep; c_,s_=np.cos(yaw),np.sin(yaw)
    for v in tmp: X,Y,Z=v[:3]; NX,NY,NZ=0,0,0; cur.append((x+X*c_+Z*s_,y+Y,z-X*s_+Z*c_,*v[3:]))
can(.125,1.135,-.235,-.85)
# ---- hats for sports
new('TOP17'); shell(line(.60,.02,-.55),lambda th,ph,v:1.02+.045*edge(v),c=(.16,.13,.12)); lathe([(.316,1.385),(.336,1.39),(.332,1.455),(.306,1.465)],18,(0,0,0),(1,1,.99)) # headband over short hair
new('TOP18'); lathe([(.318,1.375),(.332,1.38),(.330,1.445),(.312,1.45)],18); lathe([(0,1.385),(.215,1.385),(.20,1.41),(0,1.415)],12,(0,0,-.29),(1.05,1,1.05)) # sun visor
new('BAND'); lathe([(.330,1.385),(.350,1.39),(.348,1.455),(.322,1.465)],18)
new('VISOR'); lathe([(.330,1.375),(.348,1.38),(.346,1.445),(.328,1.45)],18); lathe([(0,1.385),(.215,1.385),(.20,1.41),(0,1.415)],12,(0,0,-.30),(1.05,1,1.05))
new('HEADGEAR'); region(lambda t,a:not(abs(t)<.80 and a<.46) and a>-.62,1.13,28,14,-1.25,1.571); lathe([(.335,1.40),(.365,1.41),(.362,1.475),(.32,1.485)],18,(0,0,.0),(1,1,1),(.86,.86,.86))
# ---- shirts: the same body twice, the second one a little larger and carrying the pattern
SH=[(.235,.27),(.262,.32),(.25,.5),(.205,.74),(.15,.95),(.09,1.01)]
def skinuv(prof,n,k,V=.25):
    y0,y1=prof[0][1],prof[-1][1]
    for i in range(len(prof)-1):
        for q in range(n):
            P=[];N_=[];U=[]
            for (r,y),a in ((prof[i],q),(prof[i],q+1),(prof[i+1],q+1),(prof[i+1],q)):
                t=2*np.pi*a/n; P.append(np.array((r*k*np.sin(t),y,r*k*np.cos(t)))); v=np.array((np.sin(t),.25,np.cos(t))); N_.append(v/np.linalg.norm(v)); U.append((((a/n)*.96+.02)*.25,(1-(y-y0)/(y1-y0))*V*.97+.0035))
            tri(P[:3],N_[:3],U[:3],(1,1,1)); tri([P[0],P[2],P[3]],[N_[0],N_[2],N_[3]],[U[0],U[2],U[3]],(1,1,1))
new('JERSEY'); skinuv(SH,16,1.012)
new('SUIT'); skinuv(SH,16,1.012,.5)
new('SHORTS'); lathe([(.0,.255),(.115,.235),(.128,.24),(.118,.36),(0,.37)],10,(0,0,-.005),(1,1,1.2))
# the seat of the shorts goes around the bottom of the body, so that no skin shows through
new('TRUNKS'); lathe([(.10,.205),(.292,.215),(.298,.30),(.284,.44),(.276,.475),(.2,.476)],16)
new('WAIST'); lathe([(.281,.455),(.285,.462),(.276,.515),(.24,.52)],16)
new('HIPS'); lathe([(.10,.215),(.284,.222),(.292,.27),(.288,.335),(.24,.336)],16)
# tennis: a polo collar with its open neck, short sleeves with cuffs, bands for the wrists and socks; the referee's bowtie
new('COLLAR'); lathe([(.150,.925),(.168,.935),(.142,.985),(.108,1.005)],16); [ext([(.150,.90),(.178,.905),(.158,.965),(.128,.975)],.026,(1,1,1),x) for x in (-.045,.045)]
def sleeve(y0,y1,r0,r1,k): # around an axis from the shoulder outward and down
    for s in (-1,1):
        n0=len(cur); lathe([(r0*.6,y0),(r0,y0),((r0+r1)/2,(y0+y1)/2),(r1,y1),(r1*.80,y1+.004),(0,y1-.012)],10,uv=2)
        for i in range(n0,len(cur)):
            v=cur[i]; x,y,z=v[0],v[1],v[2]; a=.80; X=x*np.cos(a)+y*np.sin(a); Y=x*np.sin(a)-y*np.cos(a); cur[i]=(s*(X+.085),Y+.860,z*1.0,*v[3:])
        if s>0: cur[n0:]=[cur[n0+3*(j//3)+(0,2,1)[j%3]] for j in range(len(cur)-n0)]
new('SLEEVES'); sleeve(.0,.150,.070,.098,1)
new('CUFFS'); sleeve(.128,.158,.098,.103,1)
new('WRIST'); lathe([(.045,.070),(.066,.066),(.068,.100),(.045,.104)],10)
new('SOCK'); lathe([(.092,.150),(.099,.152),(.098,.178),(.088,.180)],10,(0,0,-.012),(1,1,1.1))
new('BOWTIE'); lathe([(.150,.925),(.168,.935),(.142,.985),(.108,1.005)],16)
new('BOWTIE2')
for s in (-1,1): ext([(.176,.945-.012),(.176+.022,.945-.012),(.176+.022,.945+.012),(.176,.945+.012)],.014)
n0=len(cur)
for s in (-1,1):
    for a,b in ((0,1),):
        P=[(s*.010,.957,-.172),(s*.085,.990,-.176),(s*.085,.900,-.176),(s*.010,.933,-.172)]; Q=[(x,y,z-.030) for x,y,z in P]; F=[(Q[0],Q[1],Q[2],Q[3]),(P[3],P[2],P[1],P[0]),(P[0],P[1],Q[1],Q[0]),(P[1],P[2],Q[2],Q[1]),(P[2],P[3],Q[3],Q[2])]
        for f in F:
            f=[np.array(v) for v in f]; n=np.cross(f[1]-f[0],f[2]-f[0]); c=sum(f)/4-np.array((s*.05,.945,-.189)); 
            if np.dot(n,c)<0: f=f[::-1]; n=-n
            n=n/np.linalg.norm(n); tri(f[:3],(n,)*3,((0,0),)*3,(1,1,1)); tri((f[0],f[2],f[3]),(n,)*3,((0,0),)*3,(1,1,1))
for y in (.80,.66,.52): lathe([(.0,0),(.013,0),(.010,.010),(0,.012)],6,(0,y,-(.262-(y-.32)*.17)),(1,1,1),(.7,.7,.7),'z') if 0 else None
# ---- gear. Rackets, bats and clubs start at the grip and point up (clubs point down)
new('RACKET'); lathe([(0,-.07),(.017,-.07),(.016,.10),(0,.10)],8,c=(.16,.16,.18)); [strut((0,.09,0),(s*.05,.24,0),.008) for s in (-1,1)]
def hoopz(cx,cy,rx,ry,t,n=16,c=(1,1,1)):
    for k in range(n):
        a,b=2*np.pi*k/n,2*np.pi*(k+1)/n; strut((cx+rx*np.cos(a),cy+ry*np.sin(a),0),(cx+rx*np.cos(b),cy+ry*np.sin(b),0),t,c)
hoopz(0,.385,.125,.155,.011)
new('STRINGS')
for k in range(12):
    a,b=2*np.pi*k/12,2*np.pi*(k+1)/12; P=[np.array((0,.385,0)),np.array((.125*np.cos(a),.385+.155*np.sin(a),0)),np.array((.125*np.cos(b),.385+.155*np.sin(b),0))]
    tri(P,[np.array((0,1.,0))]*3,[((p[0])*22,(p[1])*22) for p in P],(1,1,1))
new('BAT'); lathe([(0,-.09),(.028,-.09),(.028,-.075),(.017,-.065),(.018,.15)],10,c=(.22,.22,.25)); lathe([(.018,.15),(.024,.32),(.040,.48),(.044,.66),(.034,.70),(0,.71)],10,c=(1,1,1))
new('DRIVER'); lathe([(0,.10),(.014,.10),(.012,-.14),(0,-.14)],7,c=(.18,.18,.2)); lathe([(.007,-.14),(.006,-.66)],6,c=(.75,.77,.8)); ball(.058,(-.0,-.68,-.045),(.9,.62,1.25),n=9,m=6)
new('IRON'); lathe([(0,.10),(.014,.10),(.012,-.14),(0,-.14)],7,c=(.18,.18,.2)); lathe([(.007,-.14),(.006,-.66)],6,c=(.75,.77,.8)); box(-.012,-.715,-.11,.014,-.635,.01,(.80,.82,.86))
new('PUTTER'); lathe([(0,.10),(.015,.10),(.013,-.16),(0,-.16)],7,c=(.7,.2,.18)); lathe([(.007,-.16),(.006,-.68)],6,c=(.75,.77,.8)); box(-.02,-.715,-.075,.02,-.675,.05,(.55,.58,.64))
new('BALL'); ball(1,n=12,m=8)
new('BALLLOW'); ball(1,n=8,m=5)
def uvball(n,m):
    for i in range(m):
        for k in range(n):
            q=[]
            for a,b in ((k,i),(k+1,i),(k+1,i+1),(k,i+1)):
                t=2*np.pi*a/n; f=np.pi*b/m; q.append((np.array((np.sin(f)*np.sin(t),-np.cos(f),np.sin(f)*np.cos(t))),(a/n,b/m)))
            if i>0: tri([x[0] for x in q[:3]],[x[0] for x in q[:3]],[x[1] for x in q[:3]],(1,1,1))
            if i<m-1: tri([q[0][0],q[2][0],q[3][0]],[q[0][0],q[2][0],q[3][0]],[q[0][1],q[2][1],q[3][1]],(1,1,1))
new('BBALL'); uvball(14,9)
new('PIN'); lathe([(0,0),(.026,0),(.042,.05),(.058,.12),(.052,.18),(.030,.25),(.024,.285)],10,c=(1,1,.98)); lathe([(.0245,.283),(.026,.295),(.0275,.305)],10,c=(.88,.16,.16)); lathe([(.0275,.305),(.034,.335),(.028,.368),(.012,.382),(0,.384)],10,c=(1,1,.98))
new('MITT'); ball(.115,(0,.01,0),(1,1.15,.55),n=9,m=6); [ball(.038,(x,y,-.01),(.8,1.7,.9),n=6,m=4) for x,y in ((-.075,.10),(-.027,.125),(.022,.125),(.068,.105))]; ball(.04,(.115,.03,-.02),(.9,1.5,.9),n=6,m=4)
new('GLOVE'); ball(.125,(0,.01,-.02),(1.0,.95,1.12),n=11,m=7); ball(.05,(-.085,.035,-.04),(.8,.8,1.4),n=7,m=5); lathe([(0,-.185),(.076,-.185),(.092,-.175),(.088,-.105),(.080,-.09)],10,c=(.95,.95,.95),axis='z'); lathe([(.0915,-.150),(.094,-.148),(.093,-.130),(.090,-.128)],10,c=(.80,.80,.80),axis='z')
new('FLAG'); lathe([(.016,0),(.014,2.3),(0,2.31)],7,c=(.96,.96,.94)); 
for s in (1,-1): tri([np.array(p) for p in ((( .012,2.26,0),(.012,1.86,0),(.62,2.06,0)) if s>0 else ((.012,2.26,0),(.62,2.06,0),(.012,1.86,0)))],[np.array((0,.6,.8*s))]*3,((0,0),)*3,(1.05,.25,.2))
new('PCAP'); ball(1,n=10,m=6)
# club house gear
new('PADDLE'); lathe([(0,-.06),(.016,-.06),(.015,.05),(0,.05)],7,c=(.75,.55,.32)); lathe([(0,-.011),(.082,-.011),(.082,.011),(0,.011)],14,(0,.125,0),(1,1.08,1),(1,1,1),'z')
new('CUE'); lathe([(0,-.15),(.018,-.15),(.016,.35),(.012,.80),(.008,1.28),(0,1.28)],8,c=(.86,.62,.36)); lathe([(.019,-.15),(.017,.22)],8,c=(.24,.16,.14)); lathe([(.0085,1.27),(.0085,1.295),(0,1.296)],7,c=(.4,.62,.85))
new('DART'); lathe([(0,-.075),(.0035,-.03),(.011,-.02),(.011,.05),(.004,.06),(.004,.10)],7,c=(.72,.74,.80),axis='z'); [box(*b,c=(1,1,1)) for b in ((-.022,-.0015,.075,.022,.0015,.125),(-.0015,-.022,.075,.0015,.022,.125))]
new('HOLDCARDS'); [box(x-.032,.02,-.012+z,x+.032,.115,-.010+z,(.80,.18,.20)) for x,z in ((-.018,0),(.018,.004))]
new('MALLET'); lathe([(0,0),(.075,0),(.078,.018),(.05,.026),(.026,.035),(.024,.07),(.03,.085),(0,.09)],16)
new('PUCK'); lathe([(0,0),(.05,0),(.052,.006),(.05,.014),(0,.014)],16)
new('CUP'); lathe([(0,.002),(.030,.002),(.044,.115)],12,c=(1,1,1)); lathe([(.0445,.108),(.0475,.112),(.0445,.118)],12,c=(1.3,1.3,1.3)); lathe([(.044,.115),(.030,.03),(0,.03)],12,c=(1.6,1.45,1.35)); lathe([(.038,.075),(0,.075)][::-1],12,c=(1.5,1.25,.6))
new('CHIP'); lathe([(0,0),(.03,0),(.03,.009),(0,.009)],10); lathe([(0,.0092),(.018,.0092)][::-1],10,c=(1.35,1.35,1.35))
new('GEM'); lathe([(0,-.09),(.62,-.09),(.66,0),(.62,.09),(0,.09)],20,c=(1,1,1),axis='z'); lathe([(.70,-.06),(.76,0),(.70,.06),(.60,.05)],20,c=(.82,.82,.82),axis='z') # medal
# ---- officials and the film crew: things that sit on the body, and their gear
def br_(y): return float(np.interp(y,[p[1] for p in SH],[p[0] for p in SH]))
def bz(x,y,k): r=br_(y); return -np.sqrt(max(1e-4,r*r-x*x))*k
def onb(a,b,c=(1,1,1),k=1.03,n=4,m=2):
    """a strip on the chest: a and b are (x0,x1,y) of its lower and upper edge"""
    for i in range(n):
        for j in range(m):
            f=lambda u,v:(lambda L,R,y:(lambda x:np.array((x,y,bz(x,y,k))))(L+(R-L)*u))(a[0]+(b[0]-a[0])*v,a[1]+(b[1]-a[1])*v,a[2]+(b[2]-a[2])*v)
            P=[f((j+1)/m,i/n),f(j/m,i/n),f(j/m,(i+1)/n),f((j+1)/m,(i+1)/n)]; Nn=[(lambda q:q/np.linalg.norm(q))(np.array((p[0],.06,p[2]))) for p in P]; tri(P[:3],Nn[:3],((0,0),)*3,c); tri([P[0],P[2],P[3]],[Nn[0],Nn[2],Nn[3]],((0,0),)*3,c)
def ringb(y0,y1,c,k=1.035): lathe([(br_(y0)*k-.02,y0),(br_(y0)*k,y0+.004),(br_(y1)*k,y1-.004),(br_(y1)*k-.02,y1)],16,(0,0,0),(1,1,1),c)
for q_ in (1,-1): # a black eye: a soft dark spot on the skin around one eye
    new('SHINER%d'%(q_<0)); K_=9; tc=np.arcsin(q_*.118/HR); pc=-.02
    for i in range(K_):
        for j in range(K_):
            def pt(u,v): th=tc+(u-.5)*.86; ph=pc+(v-.5)*.80; r=HR*1.006; return np.array((r*np.sin(th)*np.cos(ph),HY+r*np.sin(ph),-r*np.cos(th)*np.cos(ph)*.97))
            Q=[(i/K_,j/K_),((i+1)/K_,j/K_),((i+1)/K_,(j+1)/K_),(i/K_,(j+1)/K_)]; P=[pt(*x) for x in Q]; tri(P[:3],[np.array((0,1.,0))]*3,Q[:3],(1,1,1)); tri([P[0],P[2],P[3]],[np.array((0,1.,0))]*3,[Q[0],Q[2],Q[3]],(1,1,1))
new('REFBITS'); ringb(.445,.485,(.12,.12,.15)); onb((-.035,.035,.440),(-.035,.035,.490),(.92,.80,.42),1.075,1,1); [onb((x-.013,x+.013,.485),(x*.62-.010,x*.62+.010,.935),(.14,.14,.18),1.03,6,1) for x in (-.115,.115)]; onb((-.018,.018,.49),(-.016,.016,.92),(.90,.91,.95),1.022,5,1); [onb((-.007,.007,y),(-.007,.007,y+.014),(.35,.37,.45),1.05,1,1) for y in (.55,.63,.71,.79,.86)]; onb((.085,.150,.60),(.080,.142,.68),(.20,.42,.85),1.045,2,2); onb((.098,.137,.625),(.096,.132,.655),(1,1,1),1.06,1,1)
new('BLAZER'); onb((-.004,.004,.60),(-.075,.075,.955),(.97,.97,1),1.03,5,2); onb((-.013,.013,.64),(-.013,.013,.90),(.82,.16,.20),1.055,4,1); onb((-.018,.018,.895),(-.024,.024,.935),(.70,.12,.16),1.07,1,1)
for s in (-1,1): onb(tuple(sorted((s*.002,s*.030)))+(.60,),tuple(sorted((s*.072,s*.125)))+(.90,),(.16,.24,.46),1.06,5,1); onb(tuple(sorted((s*.085,s*.135)))+(.90,),tuple(sorted((s*.060,s*.095)))+(.965,),(.18,.27,.50),1.065,1,1)
[onb((-.012,.012,y),(-.012,.012,y+.024),(.95,.82,.40),1.05,1,2) for y in (.40,.48,.56)]; onb((.080,.140,.725),(.078,.134,.785),(.95,.82,.40),1.045,2,2); onb((.090,.130,.737),(.088,.126,.773),(.16,.30,.62),1.06,1,1); [onb((s*.17-.05,s*.17+.05,.40),(s*.165-.05,s*.165+.05,.425),(.10,.17,.36),1.05,1,2) for s in (-1,1)]
new('CREWBITS'); [onb((x-.009,x+.009,.70),(x*3.2-.009,x*3.2+.009,.965),(.25,.70,.95),1.035,5,1) for x in (-.03,.03)]; onb((-.055,.055,.585),(-.055,.055,.705),(1,1,1),1.045,2,2); onb((-.040,.0,.625),(-.040,.0,.690),(.95,.72,.55),1.06,1,1); [onb((.008,.044,y),(.008,.044,y+.012),(.30,.40,.60),1.06,1,1) for y in (.675,.65,.625)]; onb((-.055,.055,.585),(-.055,.055,.605),(.95,.30,.30),1.055,1,2); ringb(.40,.44,(.30,.32,.36)); box(.20,.33,-.10,.285,.47,.02,(.16,.17,.20)); lathe([(0,0),(.008,0),(.006,.14)],6,(.25,.47,-.02),(1,1,1),(.1,.1,.12))
new('HEADSET'); [ (ball(.088,(s*.322,1.29,0),(.42,1,1),(.13,.14,.17),10,6), ball(.066,(s*.350,1.29,0),(.34,1,1),(.45,.75,.95),9,5)) for s in (-1,1)]
for i in range(12):
    a,b=np.pi*i/12,np.pi*(i+1)/12; f=lambda t,r:np.array((r*np.cos(t),1.31+r*1.03*np.sin(t),0.))
    for q in range(4):
        d=[(-.028,.350),(.028,.350),(.028,.366),(-.028,.366)]; (z0,r0),(z1,r1)=d[q],d[(q+1)%4]; P=[f(a,r0)+(0,0,z0),f(b,r0)+(0,0,z0),f(b,r1)+(0,0,z1),f(a,r1)+(0,0,z1)]; n_=np.array((np.cos(a),np.sin(a),0)) if q==2 else np.array((0,0,1. if q==1 else -1.)); tri(P[:3],[n_]*3,((0,0),)*3,(.18,.19,.22)); tri([P[0],P[2],P[3]],[n_]*3,((0,0),)*3,(.18,.19,.22))
strut((-.33,1.24,-.03),(-.17,1.135,-.30),.010,(.12,.12,.14)); ball(.028,(-.155,1.13,-.315),(1,1,1),(.12,.12,.14),7,5)
new('CAMBODY') # the lens looks along -z, the middle of the body is the origin
G0,G1,G2=(.17,.18,.22),(.28,.30,.35),(.55,.58,.64)
box(-.095,-.10,-.20,.095,.12,.24,G0); box(-.10,-.02,-.12,.10,.045,.16,(.22,.42,.85)); box(-.075,-.085,.24,.075,.10,.36,G1); lathe([(0,-.20),(.075,-.20),(.078,-.30),(.066,-.31),(.066,-.40),(.095,-.41),(.098,-.50),(.080,-.50),(.074,-.45),(0,-.44)][::-1],14,(0,.01,0),(1,1,1),G0,'z') if 0 else None
[box(-r,.01-r,z1,r,.01+r,z0,c) for r,z0,z1,c in ((.062,-.20,-.38,G1),(.070,-.25,-.29,G2))]; box(-.115,-.075,-.52,.115,.095,-.38,G0); box(-.095,-.055,-.525,.095,.075,-.515,(.05,.06,.10)); box(-.05,-.02,-.528,.02,.045,-.52,(.35,.55,.95))
box(-.018,.17,-.14,.018,.20,.16,G0); box(-.018,.12,-.14,.018,.18,-.11,G0); box(-.018,.12,.13,.018,.18,.16,G0); box(-.175,.06,-.10,-.095,.14,.10,G1); box(-.165,.07,.10,-.105,.13,.17,(.08,.08,.10)); ball(.018,(.05,.14,-.18),(1,1,1),(1.5,.25,.22),7,5); [box(.096,y,z,.102,y+.022,z+.022,G2) for y in (.055,.085) for z in (-.02,.03,.08)]; lathe([(0,-.10),(.022,-.10),(.022,.12),(0,.12)],8,(.08,.165,-.10),(1,1,1),(.10,.10,.12),'z')
new('TRIPOD'); [ (strut((0,.98,0),(.36*np.sin(t),.02,.36*np.cos(t)),.020,(.24,.25,.30)), strut((.20*np.sin(t),.45,.20*np.cos(t)),(0,.55,0),.010,(.45,.47,.52)), ball(.03,(.36*np.sin(t),.025,.36*np.cos(t)),(1,.8,1),(.1,.1,.12),7,4)) for t in (0,2.094,4.189)]; lathe([(0,.94),(.055,.94),(.06,1.0),(.045,1.05),(.075,1.06),(.075,1.09),(0,1.09)],10,c=(.30,.32,.38)); [strut((s*.05,1.03,.04),(s*.15,.98,.42),.012,(.20,.21,.25)) for s in (-1,1)]
new('BOOM'); strut((.0,0,.35),(.0,0,-1.45),.012,(.20,.21,.25)); [ball(.055,(0,-.06,-1.45+z),(1,1,1.25),c,8,5) for z,c in ((-.09,(.55,.55,.60)),(0,(.62,.62,.68)),(.09,(.55,.55,.60)))]; box(-.02,-.03,-.16,.02,.03,.10,(.10,.10,.12))
new('DUFFEL') # a sports bag along z, on its feet
RD,RD2,W_=(.86,.20,.24),(.62,.12,.17),(.96,.97,1); lathe([(0,-.40),(.10,-.40),(.150,-.375),(.168,-.33),(.170,.33),(.150,.375),(.10,.40),(0,.40)],14,(0,.165,0),(1.05,.95,1),RD,'z')
[lathe([(.150,z-.022),(.176,z-.020),(.176,z+.020),(.150,z+.022)],14,(0,.165,0),(1.05,.96,1),W_,'z') for z in (-.20,.20)]; box(-.012,.322,-.30,.012,.334,.30,(.20,.20,.24)); box(-.022,.330,-.26,.022,.342,-.215,(.92,.80,.42)); [box(-.03,.0,z-.03,.03,.02,z+.03,(.15,.15,.18)) for z in (-.28,.28)]
for s in (-1,1):
    box(min(s*.165,s*.205),.07,-.14,max(s*.165,s*.205),.215,.14,RD2); box(min(s*.200,s*.210),.175,-.15,max(s*.200,s*.210),.225,.15,W_); box(min(s*.205,s*.214),.105,-.075,max(s*.205,s*.214),.150,.075,(.24,.44,.88))
    P=[(s*.172,.24,-.20),(s*.115,.41,-.13),(s*.095,.44,0),(s*.115,.41,.13),(s*.172,.24,.20)]; [strut(a,b,.014,W_) for a,b in zip(P,P[1:])]
strut((0,.27,-.395),(-.24,.03,-.30),.012,(.30,.30,.36)); strut((-.24,.03,-.30),(-.26,.02,.28),.012,(.30,.30,.36)); strut((-.26,.02,.28),(0,.27,.395),.012,(.30,.30,.36))
new('WBOTTLE'); lathe([(0,0),(.042,0),(.045,.02),(.045,.09),(.036,.105),(.045,.12),(.045,.17),(.020,.20),(.020,.205)],10,c=(.55,.82,1.0)); lathe([(.024,.20),(.024,.225),(.012,.23),(.012,.25),(0,.25)],8,c=(.92,.30,.28)); lathe([(.046,.055),(.0465,.06),(.0465,.085),(.046,.09)],10,c=(1,1,1))
# goofy hats: HATn takes the hat color, HATBn keeps its own colors. PROP spins on top of hat 0
def hat(i,main,bits): new(f'HAT{i}'); main(); new(f'HATB{i}'); bits()
CAPP=[(.322,1.38),(.325,1.42),(.30,1.50),(.21,1.60),(.10,1.645),(0,1.655)]; GOLD=(.98,.78,.24)
def wedge(cols,prof,n=16,k0=1.004):
    for q,cc in enumerate(cols):
        keep=[]
        for i in range(len(prof)-1):
            for k in (0,1):
                a0,a1=2*np.pi*(q+k/2)/len(cols),2*np.pi*(q+(k+1)/2)/len(cols); P=lambda r,y,a:np.array((r*k0*np.sin(a),y+.002,r*k0*np.cos(a)))
                a,b,c_,d=P(*prof[i],a0),P(*prof[i],a1),P(*prof[i+1],a1),P(*prof[i+1],a0); N=lambda v:(v-np.array((0,1.28,0)))/np.linalg.norm(v-np.array((0,1.28,0)))
                tri((a,b,c_),(N(a),N(b),N(c_)),((0,0),)*3,cc)
                if prof[i+1][0]>1e-6: tri((a,c_,d),(N(a),N(c_),N(d)),((0,0),)*3,cc)
hat(0,lambda:lathe([(0,1.40),(.2,1.40),(.19,1.43),(0,1.43)],10,(0,0,-.30),(1,1,1.05)),lambda:(wedge([(.90,.24,.24),(.98,.80,.22),(.22,.50,.92),(.30,.74,.36)]*2,CAPP),lathe([(.012,1.64),(.012,1.735),(0,1.735)],6,c=(.8,.82,.86))))
new('PROP'); [(box(min(0,q*.19),-.006,-.030,max(0,q*.22),.006,.034,cc),ball(.055,(q*.22,0,0),(1.2,.18,1),cc,8,4)) for q,cc in ((1,(.95,.25,.25)),(-1,(.98,.82,.22)))]; ball(.026,(0,.008,0),c=(.22,.50,.92),n=7,m=5)
hat(1,lambda:(lathe([(.0,1.415),(.46,1.415),(.47,1.43),(.46,1.442),(.30,1.445)],18),lathe([(.285,1.44),(.275,1.60),(.30,1.93),(.29,1.945),(0,1.945)],18)),lambda:lathe([(.287,1.445),(.292,1.45),(.284,1.515),(.278,1.52)],18,c=(.80,.16,.20)))
def crown():
    lathe([(.318,1.385),(.334,1.39),(.334,1.46),(.318,1.465)],16,c=GOLD)
    for k in range(8):
        a=2*np.pi*k/8; Q=lambda t,r,y:np.array((r*np.sin(t),y,-r*np.cos(t))); da=np.pi/8; n=Q(a,1,0)
        A,B,C_=Q(a-da,.33,1.455),Q(a+da,.33,1.455),Q(a,.355,1.60); tri((A,C_,B),(n,)*3,((0,0),)*3,GOLD); tri(tuple(x-n*.012 for x in (A,B,C_)),(-n,)*3,((0,0),)*3,(.78,.58,.16)); ball(.022,C_,c=(1,.95,.8),n=6,m=4)
        ball(.024,Q(a,.336,1.425),(1,1,1),((.90,.18,.24),(.20,.50,.92))[k%2],6,4)
hat(2,lambda:ball(.285,(0,1.40,0),(1,.62,1),n=12,m=6),crown)
def star(x,y,z,r,c=GOLD): ball(r,(x,y,z),(1,1,.5),c,5,3)
def cone(prof,n=14): lathe(prof,n)
hat(3,lambda:(lathe([(0,1.405),(.47,1.405),(.485,1.42),(.30,1.445)],18),lathe([(.30,1.43),(.21,1.66),(.13,1.86)],14),lathe([(.13,1.86),(.07,2.0),(0,2.07)],10,(0,0,.0))),lambda:(lathe([(.303,1.435),(.306,1.44),(.284,1.50),(.278,1.50)],16,c=GOLD),[star(r*np.sin(a),y,-r*np.cos(a),q) for a,y,r,q in ((0,1.62,.235,.040),(.75,1.74,.19,.028),(-.7,1.72,.20,.032),(2.2,1.6,.245,.04),(-2.3,1.66,.222,.035),(.15,1.86,.14,.026),(3.1,1.8,.165,.03))]))
hat(4,lambda:lathe([(.225,1.52),(.15,1.71),(.075,1.90),(0,2.06)],12),lambda:([ball(.05,(.045*np.cos(a),2.06+.02*np.sin(a*2),.045*np.sin(a)),(1,1,1),cc,6,4) for a,cc in zip(np.arange(5)*1.257,((.98,.35,.45),(.98,.85,.3),(.35,.75,.98),(.5,.88,.45),(1,1,1)))],[lathe([(r*1.02,y),(r*1.035,y+.012),(r*.985,y+.04),(r*.96,y+.045)],12,c=cc) for r,y,cc in ((.205,1.565,(1,1,1)),(.147,1.71,(.98,.85,.3)),(.09,1.85,(1,1,1)))]))
def horn(s):
    P=[(s*.30,1.48),(s*.42,1.50),(s*.50,1.59),(s*.52,1.71)]; R_=(.07,.058,.036,.004)
    for i in range(3):
        a,b=np.array((*P[i],0)),np.array((*P[i+1],0)); d=(b-a)/np.linalg.norm(b-a); u=np.array((0,0,1.)); w=np.cross(d,u)
        for k in range(8):
            t0,t1=k*np.pi/4,(k+1)*np.pi/4; n0,n1=u*np.cos(t0)+w*np.sin(t0),u*np.cos(t1)+w*np.sin(t1); q=[a+n0*R_[i],a+n1*R_[i],b+n1*R_[i+1],b+n0*R_[i+1]]; cc=(.97,.93,.82) if i<2 else (.70,.62,.50)
            tri((q[0],q[2],q[1]),(n0,n1,n1),((0,0),)*3,cc); tri((q[0],q[3],q[2]),(n0,n0,n1),((0,0),)*3,cc)
hat(5,lambda:lathe([(.328,1.36),(.335,1.44),(.30,1.55),(.18,1.65),(0,1.68)],16),lambda:(horn(1),horn(-1),lathe([(.336,1.365),(.350,1.37),(.350,1.42),(.336,1.425)],16,c=GOLD),[ball(.018,(.352*np.sin(a),1.396,-.352*np.cos(a)),c=(.95,.95,.98),n=5,m=3) for a in np.arange(10)*.628]))
def brim(R0,R1,y,curl,c,n=20):
    P=lambda r,a,up:np.array((r*np.sin(a),y+up*curl*np.sin(a)**2-.03*up*np.cos(a)**2,-r*np.cos(a)))
    for k in range(n):
        a,b=2*np.pi*k/n,2*np.pi*(k+1)/n
        for r0,r1,u0,u1 in ((R0,(R0+R1)/2,0,.25),((R0+R1)/2,R1,.25,1)):
            q=[P(r0,a,u0),P(r0,b,u0),P(r1,b,u1),P(r1,a,u1)]
            for sg in (1,-1):
                n_=(np.array((0,1.*sg,0)),)*3; dy=np.array((0,.008*sg,0)); w=[x+dy for x in q]; o=((0,1,2),(0,2,3)) if sg<0 else ((0,2,1),(0,3,2))
                [tri([w[i] for i in t],n_,((0,0),)*3,c if sg>0 else tuple(x*.8 for x in c)) for t in o]
hat(6,lambda:(brim(.29,.52,1.42,.16,(1,1,1)),lathe([(.305,1.41),(.29,1.50),(.25,1.66),(.19,1.70),(0,1.655)],14,(0,0,0),(1,1,1.1))),lambda:(lathe([(.306,1.425),(.311,1.43),(.303,1.475),(.295,1.48)],14,(0,0,0),(1,1,1.1),(.42,.24,.14)),ball(.03,(0,1.455,-.343),(1,1,.4),GOLD,5,3)))
hat(7,lambda:0,lambda:(box(-.33,1.42,-.33,.33,1.46,.33,(.95,.42,.12)),lathe([(.255,1.46),(.205,1.60)],14,c=(.98,.46,.14)),lathe([(.207,1.60),(.158,1.74)],14,c=(1,1,1)),lathe([(.158,1.74),(.105,1.89)],14,c=(.98,.46,.14)),lathe([(.105,1.89),(.065,2.0),(0,2.0)],14,c=(1,1,1))))
def burger():
    lathe([(.0,1.40),(.35,1.40),(.375,1.43),(.365,1.47),(0,1.47)],16,c=(.88,.62,.32)); lathe([(0,1.47),(.385,1.47),(.40,1.495),(.385,1.52),(0,1.52)],16,c=(.40,.22,.13))
    for k in range(16):
        a=k*np.pi/8; ball(.065,(.375*np.sin(a),1.545+.012*(k%2),.375*np.cos(a)),(1,.35,1),(.42,.78,.28),6,4)
    [tri(P_,(np.array((0,.3,0)),)*3,((0,0),)*3,(1,.80,.2)) for s in (0,1,2,3) for P_ in [[np.array(v) for v in ((.28*np.cos(s*np.pi/2+.2),1.53,.28*np.sin(s*np.pi/2+.2)),(.41*np.cos(s*np.pi/2+.4),1.45,.41*np.sin(s*np.pi/2+.4)),(.28*np.cos(s*np.pi/2+.6),1.53,.28*np.sin(s*np.pi/2+.6)))]] for P_ in (P_,P_[::-1])]
    lathe([(.37,1.555),(.385,1.59),(.35,1.68),(.23,1.77),(0,1.80)],16,c=(.92,.64,.32)); [ball(.016,(r*np.sin(a),y,r*np.cos(a)),(1,.6,1.6),(1,.95,.78),5,3) for r,y,a in ((.12,1.793,.4),(.2,1.782,1.5),(.17,1.79,2.8),(.24,1.765,4.0),(.13,1.795,5.0),(.30,1.725,.9),(.31,1.72,2.3),(.31,1.72,3.4),(.30,1.725,5.4))]
hat(8,lambda:0,burger)
hat(9,lambda:(ball(.25,(0,1.66,.03),(1,.72,1.22),n=12,m=7),ball(.155,(0,1.90,-.13),n=11,m=7),ball(.11,(0,1.78,.31),(.8,.6,1.1),n=8,m=5),ball(.12,(.225,1.68,.05),(.4,.7,1.2),n=7,m=5),ball(.12,(-.225,1.68,.05),(.4,.7,1.2),n=7,m=5)),lambda:(ball(.07,(0,1.875,-.29),(1.1,.36,1.15),(.98,.52,.14),8,5),[ball(.024,(s*.075,1.935,-.262),c=(.08,.08,.10),n=6,m=4) for s in (1,-1)]))
hat(10,lambda:lathe([(.32,1.375),(.335,1.38),(.330,1.55),(.315,1.56)],16),lambda:([ball(.155,(x,1.68+y,z),(1,1,1),(.99,.99,.97),8,6) for x,y,z in ((.17,0,-.12),(-.17,0,-.12),(.20,.01,.10),(-.20,.01,.10),(0,.0,.20),(0,.02,-.2),(0,.08,0))]))
hat(11,lambda:lathe([(.20,1.50),(.215,1.51),(.265,1.65),(.285,1.655),(.285,1.70),(.26,1.70),(0,1.69)],12,(0,.06,0)),lambda:(lathe([(.11,1.74),(.125,1.80),(.125,2.0),(.09,2.09),(0,2.12)],10,c=(.34,.68,.36)),ball(.06,(.19,1.92,0),(1.2,1,1),(.34,.68,.36),7,5),ball(.055,(.235,1.99,0),(1,1.5,1),(.34,.68,.36),7,5),ball(.055,(-.18,1.86,0),(1.3,1,1),(.34,.68,.36),7,5),ball(.05,(-.225,1.93,0),(1,1.5,1),(.34,.68,.36),7,5),[ball(.034,(.03*np.cos(a),2.13,.03*np.sin(a)),(1,.7,1),(.98,.45,.68),6,3) for a in np.arange(5)*1.257]))
new('TOP40'); shell(line(.60,.10,-.35),lambda th,ph,v:1.02+(.045+.02*np.cos(th*11)*np.cos(ph))*edge(v),K=26) # dreads: ropes that hang from the crown
for row_,(ph0,n0,len_) in enumerate(((.62,13,.40),(.95,9,.46),(.30,12,.34))):
    for i in range(n0):
        th=.95+(2*np.pi-1.9)*(i+.5*(row_&1))/(n0-1+.5*(row_&1)); c0=sph(th,ph0,HR*1.05); d=c0-np.array((0,HY,0)); d[1]=0; d/=np.linalg.norm(d)+1e-9; q=[c0,c0+d*.055+np.array((0,-.03,0)),c0+d*.085+np.array((0,-len_*.45,0)),c0+d*(.05+.02*((i*7)%3))+np.array((0,-len_-.03*((i*5)%3),0))]
        [strut(a,b,t_,(1,1,1) if (i+row_)%3 else (.86,.86,.86)) for a,b,t_ in zip(q,q[1:],(.024,.025,.021))]
for th in (-.62,-.30,.05,.40,.70): c0=sph(th,.80,HR*1.06); d=c0-np.array((0,HY,0)); d[1]=0; d/=np.linalg.norm(d); e=np.array((np.sign(th+.01),0,0)); [strut(a,b,.023) for a,b in ((c0,c0+d*.045+e*.05+np.array((0,.0,0))),(c0+d*.045+e*.05,c0+d*.05+e*.13+np.array((0,-.12,0))))]
new('TOP41'); shell(line(.60,.20,-.98),lambda th,ph,v:1.02+(.05+(.10*(1-np.cos(th))/2)*(1 if ph<.4 else .55)+.014*np.cos(th*10)*(ph<.6))*edge(v),K=28,J=7) # mullet: business in front, party at the back
for i in range(9):
    th=np.pi+(i-4)*.30; a=sph(th,-.55,HR*1.13); d=a-np.array((0,HY,0)); d[1]=0; d/=np.linalg.norm(d); b=a+d*.03+np.array((0,-.17,0)); e=b+d*.05+np.array((0,-.08+.02*(i&1),0)); strut(a+np.array((0,.10,0)),b,.040); strut(b,e,.032)
new('TOP42'); shell(line(.60,-.10,-.75),lambda th,ph,v:1.03+(.38+.022*np.sin(th*8+ph*9))*min(1,v*5+.25),K=24,J=7) # the big afro
# fades: a band around the sides whose alpha runs from skin to hair, and the hair on top of it
def fade(nm,lo,hi):
    new(nm); K=26; J=5; th=np.linspace(.86,2*np.pi-.86,K+1)
    def low(t): t=min(t,2*np.pi-t); return -.12 if t<1.25 else -.12+(lo+.12)*min(1,(t-1.25)/.7)
    P=[[(sph(t,low(t)+(hi-low(t))*j/J,HR*(1.010+.022*j/J)),j/J) for t in th] for j in range(J+1)]
    for j in range(J):
        for k in range(K):
            for q in ((P[j][k],P[j][k+1],P[j+1][k+1]),(P[j][k],P[j+1][k+1],P[j+1][k])):
                n0=len(cur); tri([x[0] for x in q],[(x[0]-np.array((0,HY,0)))/HR for x in q],((0,0),)*3,(1,1,1))
                for i,x in enumerate(q): v=cur[n0+i]; cur[n0+i]=(*v[:8],int(255*min(1,x[1]**1.25*1.02)))
fade('FADE',-.50,.34); fade('FADEH',-.42,.56)
new('TOP43'); shell(line(.58,.27,.25),lambda th,ph,v:1.026+.05*edge(v),K=24) # fade
new('TOP44'); shell(line(.56,.27,.25),lambda th,ph,v:1.026+.06*edge(v),K=20)
for ph,n,r in ((.52,9,.072),(.86,8,.078),(1.22,4,.080)): # curls on a fade
    for i in range(n): t=2*np.pi*(i+.5*(ph>.8))/n; ball(r,sph(t,ph+(.12 if abs(np.sin(t/2))<.4 and ph<.6 else 0),HR*1.14),(1,.9,1),(.88+.12*(i&1),)*3,7,4)
new('TOP54'); shell(line(.60,.24,-.30),lambda th,ph,v:1.004+.022*edge(v),K=24) # buzz cut
new('TOP45'); shell(line(.60,.50,.48),lambda th,ph,v:1.03+(.05+.62*max(0,np.sin(ph))**2.2)*edge(v),lambda p:np.array((p[0]*(1 if p[1]<1.5 else 1.10),min(p[1],1.775),p[2]*(1 if p[1]<1.5 else 1.06))),K=24,J=7) # high top fade
# ---- long hair
def rope(P,R,c=(1,1,1),n=7,sub=3,flat=1.0): # a smooth rope through points with their radii
    P=np.array(P,float); R=np.array(R,float); m=len(P); Q=[]; S=[]
    for i in range(m-1):
        a,b,cc,d=P[max(0,i-1)],P[i],P[i+1],P[min(m-1,i+2)]
        for k in range(sub): t=k/sub; Q.append(.5*(2*b+(cc-a)*t+(2*a-5*b+4*cc-d)*t*t+(3*b-a-3*cc+d)*t**3)); S.append(R[i]+(R[i+1]-R[i])*t)
    Q.append(P[-1]); S.append(R[-1]); G=[]; u=np.array((1.,0,0))
    for i,q in enumerate(Q):
        d=Q[min(i+1,len(Q)-1)]-Q[max(i-1,0)]; d/=np.linalg.norm(d); u=u-d*np.dot(u,d); u/=np.linalg.norm(u); w=np.cross(d,u); G.append([(q+S[i]*(np.cos(a)*u+flat*np.sin(a)*w),np.cos(a)*u+np.sin(a)*w) for a in 2*np.pi*np.arange(n)/n])
    for i in range(len(G)-1):
        for k in range(n):
            A,B,D,E=G[i][k],G[i][(k+1)%n],G[i+1][(k+1)%n],G[i+1][k]
            for T in ((A,B,D),(A,D,E)):
                x=np.cross(T[1][0]-T[0][0],T[2][0]-T[0][0])
                if np.linalg.norm(x)<1e-9: continue
                if np.dot(x,T[0][1]+T[1][1]+T[2][1])<0: T=(T[0],T[2],T[1])
                tri([p[0] for p in T],[p[1] for p in T],((0,0),)*3,c)
def curtain(rows,wave=0,rip=.018,K=22,freq=9): # hair that falls behind the head: (height, radius, first angle)
    G=[]
    for i,(y,r,a0) in enumerate(rows):
        row=[]
        for k in range(K+1):
            t=a0+(2*np.pi-2*a0)*k/K; q=r*(1+rip*(1 if k&1 else -1))+wave*np.sin(y*24+.8*np.cos(t)); last=i==len(rows)-1
            row.append(np.array((q*np.sin(t),y+(.030*(1 if k%3 else -1)+.05*(1-np.sin(np.pi*k/K)) if last else 0),-q*np.cos(t)*.97)))
        G.append(row)
    for i in range(len(G)-1):
        for k in range(K):
            for T in ((G[i][k],G[i][k+1],G[i+1][k+1]),(G[i][k],G[i+1][k+1],G[i+1][k])):
                n=np.cross(T[1]-T[0],T[2]-T[0]); n/=np.linalg.norm(n)+1e-9; o=sum(T)/3; o=np.array((o[0],0,o[2])); 
                if np.dot(n,o)<0: n=-n; T=(T[0],T[2],T[1])
                s=.90 if k%2 else 1; tri(T,[n]*3,((0,0),)*3,(s,s,s))
part_=lambda b=.05:(lambda th,ph,v:1.02+(b+.012*np.cos(th*12)*np.cos(ph))*edge(v)-(.03 if abs(th)<.10 and v<.95 else 0))
new('TOP46'); shell(line(.66,.02,-.35),part_(.07),K=30); curtain([(1.40,.334,1.12),(1.28,.352,1.16),(1.15,.355,1.22),(1.02,.340,1.42),(.90,.318,1.72),(.78,.300,1.95),(.64,.285,2.08)]) # long and straight
new('TOP47'); shell(line(.56),lambda th,ph,v:1.02+(.10+.05*np.sin(th+.9)*np.cos(ph))*edge(v)-(.045 if abs(th-.7)<.15 and v<.95 else 0),K=26); curtain([(1.42,.345,1.10),(1.34,.365,1.13),(1.26,.380,1.16),(1.18,.388,1.20),(1.10,.385,1.28),(1.02,.372,1.42),(.94,.358,1.58),(.86,.345,1.74),(.78,.335,1.88),(.70,.320,2.00),(.62,.290,2.10)],.022,.022) # long waves
BP=((.95,.25,.30),(.99,.80,.20),(.25,.78,.45),(.25,.55,.98),(.95,.45,.75),(1,1,1),(.98,.55,.18),(.62,.40,.92))
BD={}
def tie(i,p,r,sc=(1,1,1),n=6,m=4): BD.setdefault(HN_,[]).append((i,p,r,sc,n,m))
HN_=48; new('TOP48'); shell(line(.62,.05,-.45),part_(.05),K=28)
for s in (1,-1): rope([(s*.31,1.37,.05),(s*.40,1.385,.06),(s*.49,1.29,.07),(s*.515,1.12,.07),(s*.495,.94,.05),(s*.455,.78,.03),(s*.43,.70,.02)],[.050,.062,.098,.104,.086,.054,.003],n=8); tie(0 if s>0 else 3,(s*.365,1.385,.055),.062,(.55,1,1),8,5)
HN_=49; new('TOP49'); shell(line(.64,.14,-.28),lambda th,ph,v:1.02+(.04+.010*np.cos(th*12)*np.cos(ph))*edge(v),K=30); rope([(0,1.57,.17),(0,1.66,.25),(0,1.70,.36),(0,1.60,.47),(0,1.40,.52),(0,1.18,.505),(0,.96,.46),(0,.78,.40),(0,.68,.37)],[.055,.060,.085,.105,.115,.108,.092,.060,.003],n=9); tie(4,(0,1.625,.215),.072,(1,.8,.8),9,5)
HN_=50; new('TOP50'); shell(line(.64,.02,-.35),part_(.05),K=28); curtain([(1.40,.334,1.12),(1.28,.350,1.16),(1.15,.350,1.24),(1.02,.335,1.48),(.90,.312,1.80),(.80,.290,2.0)])
for s in (1,-1):
    ball(.125,(s*.225,1.625,.02),(1,.92,1),n=10,m=6); [ball(.05,(s*.225+.085*np.cos(a),1.665,.02+.085*np.sin(a)),(1,.8,1),(.88,.88,.88),6,4) for a in np.arange(5)*2*np.pi/5]; tie(1 if s>0 else 4,(s*.200,1.560,.02),.118,(1,.42,1),10,4)
def plait(P,r,k): # three strands: two rows of beads of hair that overlap
    P=[np.array(p,float) for p in P]; L_=[0]
    for a,b in zip(P,P[1:]): L_.append(L_[-1]+np.linalg.norm(b-a))
    at=lambda t:np.array([np.interp(t*L_[-1],L_,[p[j] for p in P]) for j in range(3)])
    for i in range(k): q=at(i/(k-1)); w=r*(1-.35*i/k); ball(w,q+np.array((w*.42*(1 if i&1 else -1),0,-.01*(i&1))),(1,1.05,.92),(1,1,1) if i&1 else (.88,.88,.88),7,4)
    return at(1)
HN_=51; new('TOP51'); shell(line(.66,-.10,-.55),part_(.06),K=30)
for s in (1,-1): e=plait([(s*.300,1.20,.02),(s*.335,1.05,-.06),(s*.300,.90,-.17),(s*.235,.76,-.245),(s*.205,.62,-.285)],.068,11); tie(2 if s>0 else 5,e+np.array((0,-.045,0)),.040,(1,.7,1),7,4); lathe([(.012,0),(.034,-.035),(.030,-.07),(0,-.115)],6,tuple(e+np.array((0,-.055,0))))
HN_=52; new('TOP52'); shell(line(.62,.08,-.66),lambda th,ph,v:1.02+(.040+.020*np.cos(th*14)*np.cos(ph))*edge(v),K=28) # braids with beads
N_=17
for i in range(N_):
    f=i/(N_-1); th=1.08+(2*np.pi-2.16)*f; b=1-abs(2*f-1); a=sph(th,.10,HR*1.075); d=a-np.array((0,HY,0)); d[1]=0; d/=np.linalg.norm(d); L_=.34+.26*min(1,b*1.7)+.03*((i*5)%3); q=a+d*.030+np.array((0,-.17,0)); e=a+d*(.018-.05*min(1,b*1.7))+np.array((0,-L_,0)); strut(a+np.array((0,.03,0)),q,.022,(1,1,1) if i&1 else (.86,)*3); strut(q,e,.019,(1,1,1) if i&1 else (.86,)*3)
    for k in range(4): tie(i+k*3,q+(e-q)*(1.0-.0)+np.array((0,.055-.042*k,0)),.029,(1,.72,1),6,3)
for s in (1,-1):
    a=sph(s*.92,.42,HR*1.08); q=a+np.array((s*.045,-.14,-.03)); e=a+np.array((s*.030,-.36,-.01)); strut(a,q,.020); strut(q,e,.018); [tie(k+(s>0),e+np.array((0,.03-.040*k,0)),.027,(1,.72,1),6,3) for k in range(3)]
for h in range(48,53):
    new('BD%d'%h); [ball(r,p,sc,(1,1,1),n,m) for i,p,r,sc,n,m in BD[h]]
for h in range(48,53):
    new('BR%d'%h); [ball(r,p,sc,BP[i%8],n,m) for i,p,r,sc,n,m in BD[h]]
# ---- the club house: prize machine, capsule, chess men, door, microphone, token
new('GACHA'); RD_=(.90,.22,.28); CR=(.86,.88,.93); lathe([(0,0),(.40,0),(.42,.05),(.38,.10),(.34,.62),(.40,.70),(.40,.78),(0,.78)],14,c=RD_); lathe([(0,1.56),(.30,1.56),(.40,1.52),(.40,1.58),(.26,1.72),(.06,1.78),(0,1.78)],14,c=RD_); ball(.05,(0,1.82,0),c=GOLD,n=8,m=5); lathe([(.402,.695),(.415,.70),(.415,.735),(.402,.74)],14,c=CR)
box(-.17,.26,-.42,.17,.58,-.30,CR); box(-.11,.10,-.44,.11,.24,-.30,(.14,.14,.18)); box(-.14,.06,-.52,.14,.10,-.30,CR)
CB=((.95,.35,.40),(.30,.65,.98),(.99,.82,.28),(.45,.85,.50),(.75,.50,.95),(1,.60,.30)); RS=np.random.RandomState(4)
for i in range(30):
    a=RS.rand()*6.28; r=.26*np.sqrt(RS.rand()); y=.86+.42*(i/30)*(1-.4*r/.26); ball(.075,(r*np.sin(a),y,r*np.cos(a)),c=CB[i%6],n=6,m=4)
new('GACHAGLASS'); lathe([(.36,.78),(.44,.92),(.46,1.14),(.43,1.38),(.36,1.54)],16)
new('KNOB'); lathe([(0,0),(.085,0),(.085,.03),(.06,.045),(0,.045)],10,c=CR,axis='z'); box(-.085,-.022,-.075,.085,.022,-.04,(.55,.58,.66))
new('CAPTOP'); lathe([(0.10*np.sin(t),.10*np.cos(t)) for t in np.linspace(np.pi/2,0,5)],12); new('CAPLOW'); lathe([(0.10*np.sin(t),-.10*np.cos(t)) for t in np.linspace(0,np.pi/2,5)],12,c=(1,1,1))
new('CTOKEN'); lathe([(0,-.012),(.085,-.012),(.10,-.006),(.10,.006),(.085,.012),(0,.012)],14,c=GOLD,axis='z'); [box(-.012-.035*abs(k),-.05+.0,.012 if k>0 else -.018,.012+.035*abs(k),.05,.018 if k>0 else -.012,(.80,.56,.14)) for k in (1,-1)]
def piece(nm,prof,extra=None):
    new(nm); lathe([(0,0),(.042,0),(.044,.010),(.036,.018),(.030,.026)]+prof,10); extra and extra()
piece('CH_P',[(.016,.034),(.013,.060),(.024,.066),(.012,.072)],lambda:ball(.023,(0,.088,0),n=8,m=5))
piece('CH_N',[(.024,.034),(.022,.045),(0,.046)],lambda:(ext([(-.024,.044),(.018,.044),(.010,.070),(.040,.082),(.040,.098),(.012,.122),(-.004,.134),(-.022,.112),(-.028,.080)],.013),))
piece('CH_B',[(.018,.036),(.012,.075),(.026,.082),(.014,.088),(.024,.105),(.018,.126),(.006,.138),(0,.140)],lambda:ball(.008,(0,.144,0),n=6,m=4))
piece('CH_R',[(.022,.036),(.019,.080),(.030,.086),(.030,.112),(.020,.112),(.020,.100),(0,.100)],lambda:[box(.024*np.sin(a)-.007,.110,.024*np.cos(a)-.007,.024*np.sin(a)+.007,.122,.024*np.cos(a)+.007) for a in np.arange(5)*1.257])
piece('CH_Q',[(.020,.036),(.013,.095),(.028,.102),(.015,.108),(.031,.142),(.022,.138),(0,.148)],lambda:(ball(.010,(0,.155,0),n=6,m=4),[ball(.006,(.029*np.sin(a),.145,.029*np.cos(a)),n=5,m=3) for a in np.arange(7)*.8976]))
piece('CH_K',[(.021,.036),(.015,.100),(.030,.107),(.016,.113),(.027,.148),(.010,.158),(0,.158)],lambda:(box(-.005,.156,-.005,.005,.188,.005),box(-.014,.168,-.005,.014,.178,.005)))
new('DOOR'); box(0,0,-.03,1.44,2.3,.03,(1,1,1)); [box(.16+a*.62,b,-.045,.66+a*.62,b+c_,.045,(.80,.80,.80)) for a in (0,1) for b,c_ in ((.2,.75),(1.15,.95))]; [ball(.05,(1.33,1.08,z),c=GOLD,n=8,m=5) for z in (-.07,.07)]
new('MICSTAND'); lathe([(0,0),(.15,0),(.15,.02),(.02,.03),(.014,.04),(.014,1.02),(0,1.02)],10,c=(.30,.31,.36)); lathe([(.016,1.0),(.022,1.10),(.034,1.115),(.034,1.13)],8,c=(.16,.16,.20)); ball(.042,(0,1.155,0),c=(.72,.74,.80),n=9,m=6)
# ---- the eight suits in three dimensions (SX: on the body) and their matching hats (HAT 12..19)
def petal(a,p0,p1,p2,w,c,ci):
    """a strip that bends outward: three points (radius, height), pointed at the end; c outside, ci inside"""
    P=lambda r,y,s:np.array((r*np.sin(a)+s*w*np.cos(a),y,r*np.cos(a)-s*w*np.sin(a))); n=np.array((np.sin(a),.3,np.cos(a)))
    A,B,C_,D,E_=P(*p0,-1),P(*p0,1),P(*p1,1),P(*p1,-1),P(*p2,0)
    for sg,cc in ((1,c),(-1,ci)):
        for t in ((A,B,C_),(A,C_,D),(D,C_,E_)):
            t=[x+n*.006*sg for x in t]; t=t if np.dot(np.cross(t[1]-t[0],t[2]-t[0]),n)*sg>0 else [t[0],t[2],t[1]]; tri(t,[n*sg]*3,((0,0),)*3,cc)
def bend(prof,n,fn,c):
    """a lathe whose rings are moved by fn(y) -> (dx, dz): bananas and sausages"""
    global cur; keep=cur; tmp=[]; cur=tmp; lathe(prof,n,c=c); cur=keep
    for v in tmp: dx,dz=fn(v[1]); cur.append((v[0]+dx,v[1],v[2]+dz,*v[3:]))
YE,YD,CRM,BRN=(.99,.84,.22),(.88,.68,.14),(1,.96,.78),(.36,.24,.13); BUN,BUI,SAU,MUS=(.90,.62,.32),(1,.88,.64),(.80,.30,.20),(1,.82,.16)
def cap(rx_,y0,y1,x,z,c,sz=1,n=10): h=(y1-y0)/2; m=(y0+y1)/2; lathe([(rx_*np.cos(t),m+(h-rx_)*np.sign(np.sin(t))+rx_*np.sin(t)) for t in (-np.pi/2,-.9,-.4,-.001,.001,.4,.9,np.pi/2)],n,(x,0,z),(1,1,sz),c)
new('SX0'); [ext([(.10,.70),(.245,.52),(.215,.72),(.165,.93)],.008,(1,.90,.52),x) for x in (-.105,.105)]; ball(.034,(0,.90,-.165),(.7,.8,.6),(.10,.09,.11),6,4); [ball(.05,(s*.055,.90,-.160),(1,.75,.45),(.12,.11,.13),6,4) for s in (1,-1)]; [ball(.017,(0,y,-r),c=(.55,.10,.16),n=6,m=4) for y,r in ((.60,.232),(.48,.258))]
new('SX1')
for y,r,k in ((.86,.178,1.0),(.76,.202,1.05),(.66,.226,1.08),(.56,.243,1.0)):
    for s in (1,-1): P=[np.array((s*r*k*np.sin(a),y-.035*np.sin(a)**2,-r*k*np.cos(a))) for a in np.linspace(.10,1.75,6)]; [strut(a,b,.017,(.97,.97,.94)) for a,b in zip(P,P[1:])]
[ball(.030,(0,y,-r),(1,.8,1),(.97,.97,.94),6,4) for y,r in ((.90,.168),(.80,.196),(.70,.218),(.60,.238),(.50,.25),(.41,.262))]; [ball(.075,(s*.085,.335,-.225),(1,.9,.6),(.97,.97,.94),8,5) for s in (1,-1)]
new('SX2'); WH_=(.95,.96,.99); lathe([(.135,.90),(.185,.905),(.190,.955),(.140,.97)],16,c=(.62,.68,.78)); box(-.19,.42,.17,.19,.93,.36,WH_); box(-.15,.50,.36,.15,.84,.385,(.70,.75,.84)); [lathe([(0,.40),(.055,.40),(.055,.80),(0,.86)],8,(s*.10,0,.40),(1,1,1),(.86,.32,.22)) for s in (1,-1)]; box(-.11,.55,-.275,.11,.72,-.20,(.80,.84,.90)); [box(x,.65,-.288,x+.05,.69,-.27,c) for x,c in ((-.09,(.9,.25,.25)),(-.025,(.25,.6,.95)),(.04,(.35,.85,.4)))]; box(-.085,.575,-.288,.085,.625,-.27,(.10,.20,.28)); [P_ for s in (1,-1) for P_ in [[strut(np.array(a),np.array(b),.022,(.55,.60,.70)) for a,b in (((s*.10,.62,-.26),(s*.24,.55,-.12)),((s*.24,.55,-.12),(s*.24,.60,.10)),((s*.24,.60,.10),(s*.15,.66,.22)))]]]; lathe([(.262,.40),(.280,.41),(.278,.45),(.258,.46)],16,c=(.52,.58,.68))
new('SX3'); RDH=(.86,.14,.18); K_=9; R0=[(.155,.965,.02),(.23,.70,.05),(.30,.42,.10),(.36,.16,.17)]
def capept(i,k): r,y,z=R0[i]; a=(k/K_-.5)*2*(1.25+.10*i); w=1+.05*np.cos(k*2.1)*i/3; return np.array((r*w*np.sin(a),y,z+r*w*np.cos(a)*.95))
for i in range(3):
    for k in range(K_):
        q=[capept(i,k),capept(i,k+1),capept(i+1,k+1),capept(i+1,k)]; n=np.cross(q[2]-q[0],q[1]-q[0]); n=n/np.linalg.norm(n); n=n if n[2]>0 else -n
        for sg,cc in ((1,RDH),(-1,(.98,.76,.20))):
            for t in ((0,1,2),(0,2,3)): t=[q[j]+n*.006*sg for j in t]; t=t if np.dot(np.cross(t[1]-t[0],t[2]-t[0]),n)*sg>0 else [t[0],t[2],t[1]]; tri(t,[n*sg]*3,((0,0),)*3,cc)
[ball(.034,(s*.125,.925,-.105),(1,1,.6),GOLD,7,4) for s in (1,-1)]; lathe([(.264,.39),(.279,.40),(.275,.45),(.256,.46)],16,c=GOLD); ball(.055,(0,.425,-.272),(1.2,.8,.4),(1,.93,.62),8,5)
new('SX4'); bend([(.10,.20),(.215,.23),(.285,.36),(.292,.52),(.250,.72),(.185,.90),(.13,.97)],6,lambda y:(0,.05*np.sin((y-.2)*3.6)),YE); [petal(k*np.pi/2+.785,(.135,.955),(.30,.99),(.36,.80),.095,YE,CRM) for k in range(4)]; lathe([(.05,.185),(.115,.19),(.125,.235)],8,c=BRN); [ball(.02,(.27*np.sin(a),y,.27*np.cos(a)),(1,1.7,1),(.52,.36,.14),5,3) for a,y in ((.4,.45),(2.3,.40),(3.6,.52),(4.4,.36),(5.4,.58),(1.3,.55))]
new('SX5'); [ext([(.10,.93),(.235,.60),(.20,.80),(.13,.995)],.010,(1,1,1),x) for x in (-.115,.115)]; [petal(np.pi+s*.55,(.15,.965),(.235,.955),(.285,.80),.07,(1,1,1),(.9,.9,.95)) for s in (1,-1)]; P=[np.array((.105*np.sin(a),.80+.13*(-np.cos(a))*(1 if np.cos(a)>0 else .9)+.03,-.185-.03*np.cos(a))) for a in np.linspace(-2.2,2.2,12)]; [strut(a,b,.010,GOLD) for a,b in zip(P,P[1:])]; ball(.040,(0,.70,-.232),(1,1,.45),GOLD,8,5); lathe([(.264,.38),(.279,.39),(.276,.43),(.258,.44)],16,c=(.98,.98,1)); ball(.055,(0,.41,-.272),(1.3,.9,.4),GOLD,8,5)
new('SX6'); STL=(.74,.78,.86); [(ball(.105,(s*.205,.865,0),(1,.80,1.1),STL,9,5),lathe([(.10,-.10),(.115,-.10),(.115,-.06),(.10,-.05)],10,(s*.215,.90,0),(1,1,1.1),(.56,.60,.70))) for s in (1,-1)]; lathe([(.14,.90),(.175,.91),(.170,.965),(.135,.975)],14,c=(.62,.66,.75)); lathe([(.264,.42),(.280,.43),(.276,.48),(.256,.49)],16,c=(.44,.27,.15)); ball(.05,(0,.455,-.272),(1.2,.9,.4),GOLD,8,5); box(-.025,.52,-.262,.025,.88,-.17,(.80,.14,.18)); box(-.115,.70,-.243,.115,.75,-.17,(.80,.14,.18))
new('SX7'); [cap(.125,.13,1.02,s*.205,.015,BUN,1.45) for s in (1,-1)]; cap(.15,.12,.98,0,.10,BUN,1.0); [cap(.075,.18,.98,s*.165,-.115,BUI,1.0,8) for s in (1,-1)]; cap(.135,.06,1.00,0,-.165,SAU,1.0,12); P=[np.array((.075*(1 if i%2 else -1),.90-i*.085,-.292)) for i in range(9)]; [(strut(a,b,.026,MUS),ball(.027,b,c=MUS,n=6,m=4)) for a,b in zip(P,P[1:])]
E0=lambda:0
tri0=tri; hzo=[]; hzy=[]
def tri(P,Nn,uv,c): # the armor's orange and yellow parts go to models of their own, white, for the game to color
    global cur
    to,cc=(hzo,(1,1,1)) if c is HZ else (hzo,(.73,.70,.68)) if c is HD else (hzy,(1,1,1)) if c is LY else (cur,c)
    keep=cur; cur=to; tri0(P,Nn,uv,cc); cur=keep
new('SX8'); HZ=(.96,.47,.09); HD=(.70,.31,.05); BK=(.13,.13,.16); GR=(.36,.37,.42); LY=(1,.86,.16) # hazard armor: plates over a black undersuit, a lambda on the chest
def plate(y0,y1,k,c,a0=0,a1=2*np.pi,n=16,lip=BK): # a bent plate from angle a0 to a1 (0 = front), with a dark edge
    ys=np.linspace(y0,y1,5); 
    def P(a,y,q): r=br_(y)*q; return np.array((r*np.sin(a),y,-r*np.cos(a)))
    m=max(2,int(n*(a1-a0)/(2*np.pi)+.5)); A=np.linspace(a0,a1,m+1)
    def q4(p,cc):
        nn=np.cross(p[1]-p[0],p[2]-p[0]); nn=nn/(np.linalg.norm(nn)+1e-9); mid=sum(p)/4; o=mid-np.array((0,mid[1]-.12*(mid[1]-(y0+y1)/2)/.1,0)); 
        if np.dot(nn,o)<0: p=[p[0],p[3],p[2],p[1]]; nn=-nn
        tri(p[:3],[nn]*3,((0,0),)*3,cc); tri([p[0],p[2],p[3]],[nn]*3,((0,0),)*3,cc)
    for a,b in zip(A,A[1:]):
        for u,v in zip(ys,ys[1:]): q4([P(a,u,k),P(b,u,k),P(b,v,k),P(a,v,k)],c)
        for y in (y0,y1): q4([P(a,y,1.0),P(b,y,1.0),P(b,y,k),P(a,y,k)],lip)
    if a1-a0<6.2:
        for a in (a0,a1):
            for u,v in zip(ys,ys[1:]): q4([P(a,u,1.0),P(a,u,k),P(a,v,k),P(a,v,1.0)],lip)
lathe([(br_(y)*1.012,y) for y in (.27,.32,.42,.5,.6,.74,.86,.95,1.0)],16,c=BK)
lathe([(.125,.93),(.185,.935),(.188,.985),(.150,1.005),(.125,.99)],16,c=GR)
plate(.655,.925,1.17,HZ,-1.12,1.12); plate(.66,.925,1.15,HZ,np.pi-1.0,np.pi+1.0); plate(.665,.80,1.10,HD,1.22,2.04,16); plate(.665,.80,1.10,HD,-2.04,-1.22,16)
[plate(y,y+.042,1.07,GR,-.62,.62) for y in (.49,.545,.60)]; plate(.485,.645,1.11,HZ,.74,1.5); plate(.485,.645,1.11,HZ,-1.5,-.74); plate(.49,.64,1.09,HZ,np.pi-1.3,np.pi+1.3)
lathe([(.255,.405),(.285,.41),(.283,.462),(.250,.468)],16,c=BK); [box(x-.032,.408,-.306,x+.032,.460,-.25,GR) for x in (-.10,.10)]; box(-.040,.402,-.314,.040,.468,-.25,HZ)
plate(.285,.395,1.09,HZ,-.95,.95); plate(.285,.395,1.09,HZ,np.pi-.95,np.pi+.95)
[(ball(.110,(s*.212,.862,0),(1,.82,1.12),HZ,10,6),lathe([(.095,-.105),(.118,-.10),(.118,-.055),(.10,-.045)],10,(s*.222,.905,0),(1,1,1.1),BK)) for s in (1,-1)]
box(-.10,.56,.20,.10,.88,.285,GR); [lathe([(0,.58),(.036,.585),(.036,.84),(0,.875)],8,(s*.058,0,.285),(1,1,1),HZ) for s in (1,-1)]
def onz(x,y,d=.012): r=br_(y)*1.17; return np.array((x,y,-np.sqrt(max(1e-4,r*r-x*x))-d))
def stroke(pts,w,c,d):
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]):
        v=np.array((x1-x0,y1-y0)); v=v/np.linalg.norm(v); o=np.array((-v[1],v[0]))*w/2; K=4
        for i in range(K):
            f=lambda t,s: onz(x0+(x1-x0)*t+o[0]*s,y0+(y1-y0)*t+o[1]*s,d); p=[f(i/K,-1),f((i+1)/K,-1),f((i+1)/K,1),f(i/K,1)]; nn=np.cross(p[1]-p[0],p[2]-p[0]); nn/=np.linalg.norm(nn)+1e-9
            if nn[2]>0: nn=-nn; p=p[::-1]
            tri(p[:3],[nn]*3,((0,0),)*3,c); tri([p[0],p[2],p[3]],[nn]*3,((0,0),)*3,c)
def disk(x,y,r,c,d,n=14):
    o=onz(x,y,d)
    for i in range(n): a,b=2*np.pi*i/n,2*np.pi*(i+1)/n; p=[o,onz(x+r*np.cos(a),y+r*np.sin(a),d),onz(x+r*np.cos(b),y+r*np.sin(b),d)]; nn=np.cross(p[1]-p[0],p[2]-p[0]); p=p if nn[2]<0 else [p[0],p[2],p[1]]; tri(p,[np.array((0,.1,-1.))]*3,((0,0),)*3,c)
disk(0,.785,.108,BK,.006); LAM=[(.058,.862),(.034,.866),(.018,.846),(-.040,.712),(-.062,.708)]; stroke(LAM,.024,LY,.012); stroke([(.004,.802),(.048,.706)],.024,LY,.012)
tri=tri0
new('SX9'); V=(.40,.42,.27); P1=(.50,.51,.34); XB=(.24,.25,.19) # soldier: Counter Force's plate carrier with webbing, pouches, radio and belt
lathe([(.225,.50),(.262,.51),(.232,.80),(.20,.83)],14,(0,0,0),(1.0,1,1.06),V)
for sx in (-1,1): ext([(-.17,.80),(.17,.80),(.13,.94),(-.13,.94)],.028,V,sx*.115)
for px in (-.115,0,.115): ext([(.235,.51),(.325,.51),(.315,.665),(.235,.665)],.046,P1,px); ext([(.235,.635),(.333,.635),(.325,.69),(.235,.69)],.049,V,px)
ext([(.20,.72),(.275,.72),(.265,.80),(.20,.80)],.05,P1,-.06); ext([(-.33,.52),(-.22,.52),(-.20,.80),(-.29,.80)],.13,P1); ext([(-.02,.72),(.045,.72),(.045,.90),(-.02,.90)],.022,(.16,.16,.17),.215); ext([(.0,.90),(.02,.90),(.02,1.06),(.0,1.06)],.005,(.16,.16,.17),.215)
lathe([(.255,.40),(.274,.41),(.27,.47),(.25,.48)],14,(0,0,0),(1,1,1),XB); ext([(.25,.41),(.29,.41),(.29,.47),(.25,.47)],.035,(.72,.64,.42)); [ext([(.20,.735+i*.028),(.268-i*.007,.735+i*.028),(.268-i*.007,.747+i*.028),(.20,.747+i*.028)],.036,XB,.075) for i in range(3)]
new('SX10'); WC=(.97,.98,1.0); SM=(.80,.83,.88); SI=(.66,.70,.77); CH=(.30,.32,.36); GY=(.47,.49,.53); GD=(.56,.58,.62) # white bodysuit with its own fitted body: high collar, crest, wide belt, front tab
SB=[(0,.258),(.212,.258),(.222,.285),(.216,.36),(.198,.45),(.184,.53),(.197,.62),(.224,.73),(.238,.81),(.234,.865),(.207,.912),(.158,.95),(.118,.98),(0,.99)]; lathe(SB,20,c=WC)
o_onz=onz; rs_=lambda y: float(np.interp(y,[p[1] for p in SB],[p[0] for p in SB]))
def onz(x,y,d=.012): r=rs_(y); return np.array((x,y,-np.sqrt(max(1e-4,r*r-x*x))-d))
for s in (1,-1):
    stroke([(s*.155,.852),(s*.150,.74),(s*.118,.62),(s*.110,.555)],.0045,SM,.003)
lathe([(rs_(y)*1.0+(.004 if k in (0,5) else .013),y) for k,y in enumerate((.868,.874,.895,.915,.935,.948))],24,c=GY) # a grey ring around the neck, joined to a line down to the belt
stroke([(0,.885),(0,.80),(0,.70),(0,.60),(0,.530)],.050,GY,.011)
for s in (1,-1): stroke([(s*.198,.880),(s*.150,.900),(s*.128,.925)],.0045,SM,.004)
lathe([(.160,.930),(.176,.940),(.186,1.045),(.184,1.056),(.176,1.054),(.150,.955)],20,c=(1.06,1.07,1.09)); lathe([(.184,1.018),(.192,1.022),(.193,1.040),(.184,1.046)],20,c=SI); lathe([(.168,.930),(.187,.934),(.188,.950),(.172,.956)],20,c=CH) # collar
lathe([(.196,.445),(.212,.450),(.207,.535),(.188,.540)],20,c=GY); [lathe([(.205,y),(.2145,y+.002),(.2135,y+.010),(.203,y+.012)],20,c=SI) for y in (.448,.526)]; box(-.050,.446,-.224,.050,.540,-.19,SI); box(-.034,.460,-.229,.034,.526,-.21,GD)
ext([(.212,.452),(.226,.452),(.262,.165),(.248,.165)],.074,GD); [ext([(.2275,.450),(.2295,.450),(.2655,.166),(.2635,.166)],.006,CH,s*.067) for s in (1,-1)]; ext([(.246,.160),(.266,.160),(.264,.182),(.248,.190)],.076,CH)
onz=o_onz
new('DOME'); ball(.395,(0,1.315,-.02),n=16,m=9)
hat(12,E0,lambda:(lathe([(0,1.415),(.46,1.415),(.47,1.43),(.46,1.442),(.30,1.445)],18,c=(.98,.76,.24)),lathe([(.285,1.44),(.275,1.60),(.30,1.93),(.29,1.945),(0,1.945)],18,c=(1,.80,.28)),lathe([(.287,1.445),(.292,1.45),(.284,1.515),(.278,1.52)],18,c=(.10,.09,.12)),ball(.045,(.10,1.485,-.275),(1,1,.5),(1,.96,.80),6,4)))
def skull(): 
    B_=(.97,.97,.94); region(lambda t,a:a>.12+.10*np.cos(t) or abs(t)>1.05 and a>-.35,1.09,24,12,-1.0,1.571,c=B_); [ball(.075,(s*.115,1.475,-.268),(1,1.1,.5),(.09,.08,.11),8,5) for s in (1,-1)]; ball(.028,(0,1.415,-.318),(.8,1.2,.4),(.09,.08,.11),5,3); [box(-.115+i*.0475,1.335,-.352,-.075+i*.0475,1.385,-.31,B_) for i in range(5)]
hat(13,E0,skull)
hat(14,E0,lambda:(region(lambda t,a:abs(t)>1.12 and a>-.95,1.17,24,12,-1.15,1.571,c=(.95,.96,.99)),region(lambda t,a:a>.88,1.165,24,12,-1.15,1.571,c=(.95,.96,.99)),lathe([(.20,.985),(.29,.99),(.30,1.035),(.21,1.05)],18,c=(.62,.68,.78)),[lathe([(0,-.03),(.075,-.03),(.075,.03),(0,.03)],10,(s*.365,1.30,.02),(1,1,1),(.86,.32,.22),'x') for s in (1,-1)],strut(np.array((.30,1.52,.06)),np.array((.34,1.78,.08)),.010,(.7,.75,.84)),ball(.030,(.34,1.80,.08),c=(1,.30,.25),n=6,m=4)))
def wrapb(k,t0,t1,lo,hi,n,c=(1,1,1),side=None): # a band around the head at eye height: lo and hi are heights over the angle
    T_=np.linspace(t0,t1,n+1); f=lambda t,y,q:np.array((HR*q*np.sin(t),HY+y,-HR*q*np.cos(t)*.97))
    for a_,b_ in zip(T_,T_[1:]):
        for (ya,yb,qa,qb,nn) in ((lo,hi,k,k,None),(hi,hi,k,1.0,(0,1,0)),(lo,lo,k,1.0,(0,-1,0))):
            P=[f(a_,ya(a_),qa),f(b_,ya(b_),qa),f(b_,yb(b_),qb),f(a_,yb(a_),qb)]; N_=[np.array(nn or (np.sin(t),.12,-np.cos(t)),float) for t in (a_,b_,b_,a_)]; g=np.cross(P[1]-P[0],P[2]-P[0]); o=(0,1,2,3) if np.dot(g,N_[0])>0 else (0,3,2,1)
            for t in ((0,1,2),(0,2,3)): tri([P[o[i]] for i in t],[N_[o[i]] for i in t],((0,0),)*3,c)
def vz_(t): return max(0,min(1,(1.25-abs(t))/.35))
def visorf(): # one piece from ear to ear, a deep front that gets narrow at the sides
    wrapb(1.115,-1.62,1.62,lambda t:-.026-.062*vz_(t),lambda t:.036+.052*vz_(t),22)
    for s in (1,-1): lathe([(0,.305),(.060,.305),(.060,.350),(.046,.366),(0,.366)],12,(0,HY+.005,-.012),(s,1,1),(1,1,1),'x'); lathe([(0,.366),(.030,.366),(.026,.374),(0,.374)],10,(0,HY+.005,-.012),(s,1,1),(.55,.55,.6),'x')
hat(15,visorf,lambda:wrapb(1.150,-1.04,1.04,lambda t:-.030+.008*abs(t),lambda t:.034-.006*abs(t),18)) # its glowing slit takes the color of the glasses
hat(16,E0,lambda:([petal(k*np.pi/2+.785,(.26,1.50),(.40,1.44),(.47,1.22),.13,YE,CRM) for k in range(4)],bend([(.29,1.455),(.275,1.53),(.215,1.68),(.13,1.84),(.055,1.97),(.045,2.04),(0,2.045)],6,lambda y:(0,-.55*max(0,y-1.5)**2),YE),bend([(.050,1.985),(.056,2.0),(.050,2.06),(0,2.065)],6,lambda y:(0,-.55*max(0,y-1.5)**2),BRN)))
def mirror():
    for i in range(8):
        for k in range(16):
            a0,a1=np.pi*i/8,np.pi*(i+1)/8; b0,b1=k*np.pi/8,(k+1)*np.pi/8; P=lambda a,b:np.array((.215*np.sin(a)*np.sin(b),1.80-.215*np.cos(a),.215*np.sin(a)*np.cos(b))); q=[P(a0,b0),P(a0,b1),P(a1,b1),P(a1,b0)]; n=(q[0]+q[2])/2-np.array((0,1.80,0)); n/=np.linalg.norm(n); v=.62+.38*((i*7+k*5)%4)/3; c=[(v,v,v*1.06),(v,.75*v,1.0*v),(.7*v,.92*v,1.05*v)][(i*3+k)%3]
            for t in ((0,1,2),(0,2,3)):
                t=[q[j] for j in t]
                if np.linalg.norm(np.cross(t[1]-t[0],t[2]-t[0]))>1e-7: t=t if np.dot(np.cross(t[1]-t[0],t[2]-t[0]),n)>0 else [t[0],t[2],t[1]]; tri(t,[n]*3,((0,0),)*3,c)
hat(17,E0,lambda:(lathe([(.322,1.385),(.338,1.39),(.334,1.455),(.312,1.465)],16,c=(.96,.40,.72)),lathe([(.10,1.60),(.13,1.605),(.06,1.63)],10,c=(.8,.82,.9)),lathe([(.05,1.55),(.05,1.63)],8,c=(.8,.82,.9)),mirror()))
hat(18,E0,lambda:(region(lambda t,a:a>.36 or (abs(t)>.80 and a>-.75),1.10,28,14,-1.0,1.571,c=STL),[box(s*.012-.012,1.10,-.352,s*.012+.012,1.44,-.335,STL) for s in (0,)],lathe([(.335,1.41),(.356,1.415),(.354,1.45),(.330,1.46)],18,c=(.56,.60,.70)),[ball(.085,(0,1.66+.10*np.sin(i*.52+.5),-.12+i*.085),(.55,1.1,1),(.86,.14,.20),7,5) for i in range(6)],lathe([(.02,1.60),(.02,1.68),(0,1.68)],6,(0,0,-.02),c=GOLD)))
def dogcap(): 
    [cap(.115,-.34,.34,0,0,BUN) for _ in ()]
    def lay(r,L_,x,y,c,sq=1,n=10):
        global cur; keep=cur; tmp=[]; cur=tmp; cap(r,-L_,L_,0,0,c,1,n); cur=keep
        for v in tmp: X,Y,Z=v[:3]; cur.append((x+X,y+Z*sq+.10*(Y/L_)**2,-Y,*v[3:]))
    lay(.125,.40,.125,1.665,BUN); lay(.125,.40,-.125,1.665,BUN); lay(.13,.34,0,1.60,BUN,.7); lay(.095,.49,0,1.755,SAU); P=[np.array((.05*(1 if i%2 else -1),1.858+.10*((-.33+i*.082)/.49)**2,-.33+i*.082)) for i in range(9)]; [(strut(a,b,.020,MUS),ball(.021,b,c=MUS,n=6,m=4)) for a,b in zip(P,P[1:])]
hat(19,E0,dogcap)
hat(20,E0,lambda:(region(lambda t,a:a>.40 or (abs(t)>.85 and a>-.62),1.10,28,14,-1.0,1.571,c=HZ),region(lambda t,a:abs(t)<.30 and a>.46 or abs(t)>2.75 and a>-.5,1.145,40,14,-1.0,1.571,c=BK),lathe([(.318,1.425),(.352,1.43),(.350,1.468),(.322,1.478)],20,c=BK),[(lathe([(0,-.035),(.088,-.035),(.082,.03),(0,.034)],12,(s*.352,1.27,.02),(1,1,1),BK,'x'),lathe([(0,-.045),(.050,-.045),(.046,.042),(0,.046)],10,(s*.356,1.27,.02),(1,1,1),HZ,'x')) for s in (1,-1)],box(-.05,1.50,-.330,.05,1.565,-.24,GR),ball(.032,(0,1.532,-.332),(1.1,.8,.5),LY,8,5)))
# an alien that sits over the eyes like a headset and holds on with four tendrils
def latcher():
    TN=(.84,.68,.47); TD=(.70,.53,.34); TL=(.93,.79,.58)
    C=np.array((0,1.350,-.275))
    # the body: a soft lump, flat against the face, with a shallow furrow along the back
    n,m=20,11; sx,sy,sz=.258,.160,.175
    def P(i,j):
        a=np.pi*i/m; b=2*np.pi*j/n; x,y,z=np.sin(a)*np.cos(b),np.sin(a)*np.sin(b),-np.cos(a) # z=-1 is the front
        k=1-.10*np.exp(-(x/.16)**2)*(z<0)*(-z)+.05*np.cos(3*b)*np.sin(a)**2
        return C+np.array((np.sign(x)*abs(x)**.88*sx*k,y*sy*k*(1.08 if y>0 else .92),z*sz*k-.055*x*x*0+.16*x*x))
    for i in range(m):
        for j in range(n):
            q=[P(i,j),P(i,j+1),P(i+1,j+1),P(i+1,j)]
            for t in ((0,1,2),(0,2,3)):
                t=[q[k] for k in t]; f=np.cross(t[1]-t[0],t[2]-t[0])
                if np.linalg.norm(f)<1e-8: continue
                N=[(v-C)/np.array((sx*sx,sy*sy,sz*sz)) for v in t]; N=[v/(np.linalg.norm(v)+1e-9) for v in N]
                if np.dot(f,sum(N))<0: t=t[::-1]; N=N[::-1]
                tri(t,N,((0,0),)*3,TL if i<2 else TN)
    [ball(r,(x,y-.045,z+.045),(1,.75,.55),TD,7,4) for r,x,y,z in ((.036,.105,1.475,-.452),(.028,-.125,1.455,-.450),(.024,-.055,1.505,-.425),(.022,.150,1.380,-.458),(.026,-.165,1.365,-.440))]
    def limb(P_,R,c,n=8):
        P_=[np.array(p,float) for p in P_]; pts=[]; rad=[] # a smooth curve through the points
        for i in range(len(P_)-1):
            p0=P_[max(0,i-1)]; p1=P_[i]; p2=P_[i+1]; p3=P_[min(len(P_)-1,i+2)]
            for k in range(4):
                t=k/4; pts.append(.5*(2*p1+(p2-p0)*t+(2*p0-5*p1+4*p2-p3)*t*t+(3*p1-p0-3*p2+p3)*t**3)); rad.append(R[i]*(1-t)+R[i+1]*t)
        pts.append(P_[-1]); rad.append(R[-1]); rings=[]
        for i,p in enumerate(pts):
            d=pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]; d/=np.linalg.norm(d); u=np.cross(d,(0,1.,0)); u/=np.linalg.norm(u); w=np.cross(d,u); rings.append([(p+rad[i]*(np.cos(2*np.pi*k/n)*u+np.sin(2*np.pi*k/n)*w),np.cos(2*np.pi*k/n)*u+np.sin(2*np.pi*k/n)*w) for k in range(n+1)])
        for A,B in zip(rings,rings[1:]):
            for k in range(n):
                for t in ((A[k],A[k+1],B[k+1]),(A[k],B[k+1],B[k])):
                    v=[x[0] for x in t]; N=[x[1] for x in t]; f=np.cross(v[1]-v[0],v[2]-v[0])
                    if np.linalg.norm(f)<1e-9: continue
                    if np.dot(f,sum(N))<0: v=v[::-1]; N=N[::-1]
                    tri(v,N,((0,0),)*3,c)
    for s in (1,-1):
        limb([(s*.15,1.420,-.30),(s*.275,1.462,-.205),(s*.338,1.462,-.060),(s*.330,1.440,.075)],(.056,.045,.034,.008),TN)
        limb([(s*.15,1.285,-.30),(s*.290,1.262,-.195),(s*.352,1.222,-.055),(s*.340,1.190,.060)],(.056,.045,.034,.008),TN)
hat(21,E0,latcher)
# overalls: a tinted part (bib, straps, trousers) and a white one (buttons, pockets), and a puffy cap with a letter on a white disk
def osurf(x,y,back=False,k=1.045):
    r=br_(min(y,1.0))*k; z=np.sqrt(max(0,r*r-x*x)); return np.array((x,y,z if back else -z))
def opanel(x0,x1,y0,y1,c,back=False,k=1.045,nx=8,ny=5,top=1.0):
    for i in range(nx):
        for j in range(ny):
            f=lambda u,v:osurf((x0+(x1-x0)*u)*(1+(top-1)*v),y0+(y1-y0)*v,back,k); p=[f(i/nx,j/ny),f((i+1)/nx,j/ny),f((i+1)/nx,(j+1)/ny),f(i/nx,(j+1)/ny)]
            nn=np.cross(p[1]-p[0],p[2]-p[0]); nn/=np.linalg.norm(nn)+1e-9
            if nn[2]*(1 if back else -1)<0: nn=-nn; p=p[::-1]
            tri(p[:3],[nn]*3,((0,0),)*3,c); tri([p[0],p[2],p[3]],[nn]*3,((0,0),)*3,c)
new('OVERALL'); OD=(.80,.80,.80); lathe([(br_(y)*1.05,y) for y in (.27,.32,.41,.50,.565)]+[(br_(.565)*1.0,.572)],18)
opanel(-.150,.150,.55,.815,(1,1,1),k=1.06,top=.84); opanel(-.150,.150,.55,.70,(1,1,1),True,k=1.06,top=.80)
lathe([(br_(.545)*1.055,.545),(br_(.55)*1.085,.55),(br_(.585)*1.085,.585),(br_(.59)*1.045,.592)],18,c=OD) # waistband
for s in (1,-1): # straps over the shoulders
    P=[osurf(s*.105,y,False,1.075) for y in (.775,.83,.89,.94)]+[np.array((s*.112,.985,-.045)),np.array((s*.110,.990,.03))]+[osurf(s*x,y,True,1.075) for x,y in ((.103,.93),(.095,.86),(.085,.78),(.075,.68))]
    for a,b in zip(P,P[1:]):
        w=np.array((.026,0,0)); o=np.array((0,(a+b)[1]/2-.75,(a+b)[2]/2)); d=b-a; nn=np.cross(w,d); nn/=np.linalg.norm(nn)
        if np.dot(nn,o)<0: nn=-nn
        h=nn*.012; q=[a-w+h,a+w+h,b+w+h,b-w+h]; 
        if np.dot(np.cross(q[1]-q[0],q[2]-q[0]),nn)<0: q=q[::-1]
        tri(q[:3],[nn]*3,((0,0),)*3,(.93,.93,.93)); tri([q[0],q[2],q[3]],[nn]*3,((0,0),)*3,(.93,.93,.93))
        for e in (-1,1):
            q=[a+w*e+h,b+w*e+h,b+w*e-h*.4,a+w*e-h*.4]; n2=np.array((e,0,0.)); q=q if np.dot(np.cross(q[1]-q[0],q[2]-q[0]),n2)>0 else q[::-1]; tri(q[:3],[n2]*3,((0,0),)*3,OD); tri([q[0],q[2],q[3]],[n2]*3,((0,0),)*3,OD)
opanel(-.070,.070,.640,.745,OD,k=1.085,nx=5,ny=2); opanel(-.062,.062,.648,.722,(.95,.95,.95),k=1.095,nx=5,ny=2) # the pocket on the bib
M.append(('HZMAIN',hzo)); M.append(('HZMARK',hzy))
new('SX11'); [ball(.027,tuple(osurf(s*.105,.790,False,1.10)),(1,1,.6),(1,.84,.24),9,5) for s in (1,-1)]; [ball(.016,(s*.262,.525,-.02),(.6,1,1),(1,.84,.24),7,4) for s in (1,-1)]
CP=[(.322,1.375),(.338,1.40),(.385,1.47),(.392,1.56),(.350,1.66),(.250,1.735),(.120,1.768),(0,1.772)]
def csurf(x,y,d): r=float(np.interp(y,[p[1] for p in CP],[p[0] for p in CP])); return np.array((x,y,-np.sqrt(max(1e-4,r*r-x*x))*1.02-d))
def letcap():
    lathe(CP,20,(0,0,0),(1,1,1.02)); lathe([(.326,1.36),(.345,1.365),(.347,1.415),(.330,1.425)],20,c=(.80,.80,.80))
    ball(.030,(0,1.775,0),(1,.6,1),(.86,.86,.86),8,4); K=14; A=np.linspace(-1.30,1.30,K+1)
    def pr(a,t,u): w=np.cos(a*1.12); r=.325+t*.235*max(0,w)**.75; return np.array((r*np.sin(a),1.394-.062*t*t*w-.018*(1-u),-r*np.cos(a)*1.02))
    for a,b in zip(A,A[1:]):
        for t0,t1 in ((0,.5),(.5,1)):
            for u,sg,cc in ((1,1,(1,1,1)),(0,-1,(.62,.62,.62))):
                q=[pr(a,t0,u),pr(b,t0,u),pr(b,t1,u),pr(a,t1,u)]; nn=np.cross(q[2]-q[0],q[1]-q[0]); nn/=np.linalg.norm(nn)+1e-9; nn=nn if nn[1]*sg>0 else -nn
                for t in ((0,1,2),(0,2,3)):
                    t=[q[k] for k in t]; f=np.cross(t[1]-t[0],t[2]-t[0])
                    if np.linalg.norm(f)>1e-9: tri(t if np.dot(f,nn)>0 else t[::-1],[nn]*3,((0,0),)*3,cc)
        q=[pr(a,1,0),pr(b,1,0),pr(b,1,1),pr(a,1,1)]; nn=np.array((np.sin((a+b)/2),0,-np.cos((a+b)/2))); f=np.cross(q[1]-q[0],q[2]-q[0]); q=q if np.dot(f,nn)>0 else q[::-1]; tri(q[:3],[nn]*3,((0,0),)*3,(.86,.86,.86)); tri([q[0],q[2],q[3]],[nn]*3,((0,0),)*3,(.86,.86,.86))
def letdisk():
    n=20; C_=1.560; o=csurf(0,C_,.010)
    for i in range(n):
        for r0,r1 in ((0,.055),(.055,.108)):
            a,b=2*np.pi*i/n,2*np.pi*(i+1)/n; f=lambda r,t:csurf(r*np.cos(t),C_+r*np.sin(t),.010); q=[f(r0,a),f(r0,b),f(r1,b),f(r1,a)]
            for t in ((0,1,2),(0,2,3)):
                t=[q[k] for k in t]; e=np.cross(t[1]-t[0],t[2]-t[0])
                if np.linalg.norm(e)>1e-9: tri(t if e[2]<0 else t[::-1],[np.array((0,.5,-.85))]*3,((0,0),)*3,(1.06,1.06,1.06))
hat(22,letcap,letdisk)
new('CAPLET') # where the letter goes: one cell of letters.tex
for i in range(4):
    for j in range(4):
        f=lambda u,v:csurf(.084-.168*u,1.560-.084+.168*v,.018); Q=[(i/4,j/4),((i+1)/4,j/4),((i+1)/4,(j+1)/4),(i/4,(j+1)/4)]; p=[f(*q) for q in Q]; uv=[(q[0]*.1,(1-q[1])*.25) for q in Q]
        for t in ((0,1,2),(0,2,3)):
            e=np.cross(p[t[1]]-p[t[0]],p[t[2]]-p[t[0]]); t=t if e[2]<0 else t[::-1]; tri([p[k] for k in t],[np.array((0,.5,-.85))]*3,[uv[k] for k in t],(1.1,)*3)
# ================================================= v0.2: more hair, outfits, hats and special equipment
HN_=53; new('TOP53') # bald on top, hair around the sides and the back
def fringe(t,a): hi=.20+.10*min(1,max(0,(abs(t)-1.0)/.6)); return abs(t)>.98 and -.72+.30*max(0,1.35-abs(t))/.37<a<hi
region(fringe,1.045,30,14,-1.0,.40)
for t_ in np.linspace(1.14,2*np.pi-1.14,14):
    for j_,(a_,r_) in enumerate(((-.34,.068),(.02,.066))):
        w_=t_+(.10 if j_==1 else 0); ball(r_,sph(w_,a_+(.10 if min(w_,2*np.pi-w_)<1.3 and j_==0 else 0),HR*1.02),(1,1.25,1),(.90+.10*((int(t_*7)+j_)%2),)*3,6,4)
FUR,FUR2,LEA,LEB,IRN=(.80,.72,.60),(.66,.57,.45),(.42,.26,.15),(.30,.18,.11),(.62,.66,.72)
def bodyband(prof,c,n=18): lathe(prof,n,c=c)
new('SX12') # viking: fur around the shoulders, a tunic with trim, a broad belt and a round clasp
for i in range(13):
    a=2*np.pi*i/13
    ball(.082,(.165*np.sin(a),.915,.165*np.cos(a)),(1.05,.72,1.05),FUR if i%2 else FUR2,7,5); ball(.070,(.205*np.sin(a+.24),.845,.205*np.cos(a+.24)),(1,.9,1),FUR2 if i%2 else FUR,7,5)
ringb(.285,.345,(.86,.70,.32),1.05); ringb(.300,.330,(.52,.16,.14),1.062); ringb(.44,.515,LEB,1.055); [onb((-.052,.052,.430),(-.052,.052,.525),GOLD,1.10,2,2),onb((-.026,.026,.455),(-.026,.026,.500),LEB,1.115,2,1)]
[onb((x-.014,x+.014,.46),(x-.014,x+.014,.492),GOLD,1.085,1,1) for x in (-.17,-.11,.11,.17)]; onb((.10,.165,.52),(-.150,-.095,.83),LEA,1.045,8,1); ball(.045,tuple(np.array((-.118,.835,-.222))),(1,1,.45),IRN,10,5); ball(.020,(-.118,.835,-.242),(1,1,.5),(.80,.20,.18),7,4); box(.235,.28,-.06,.262,.50,.0,LEA); box(.232,.49,-.045,.268,.56,-.015,(.75,.62,.40))
new('SX13') # cowboy: a leather vest, a bandana, a star, a belt with a big buckle and a holster
DEN,VST,VS2=(.24,.36,.60),(.50,.30,.17),(.38,.22,.12)
for s in (-1,1):
    onb(tuple(sorted((s*.050,s*.225)))+(.50,),tuple(sorted((s*.075,s*.185)))+(.885,),VST,1.035,7,4); onb(tuple(sorted((s*.044,s*.056)))+(.50,),tuple(sorted((s*.069,s*.081)))+(.885,),VS2,1.045,7,1)
    [onb((s*(.075+.026*i)-.005,s*(.075+.026*i)+.005,.505),(s*(.075+.026*i)-.005,s*(.075+.026*i)+.005,.470),VST,1.045,1,1) for i in range(5)]; box(min(s*.205,s*.232),.50,-.11,max(s*.205,s*.232),.86,.13,VST) if 0 else None
def backv(y0,y1,c,k):
    A=np.linspace(np.pi*.5-.35,np.pi*1.5+.35,15); ys=np.linspace(y0,y1,6)
    for a,b in zip(A,A[1:]):
        for u,v in zip(ys,ys[1:]):
            f=lambda t,y:np.array((br_(y)*k*np.sin(t),y,-br_(y)*k*np.cos(t))); q=[f(b,u),f(a,u),f(a,v),f(b,v)]; nn=np.array((np.sin((a+b)/2),.1,-np.cos((a+b)/2))); q=q if np.dot(np.cross(q[1]-q[0],q[2]-q[0]),nn)>0 else q[::-1]; tri(q[:3],[nn]*3,((0,0),)*3,c); tri([q[0],q[2],q[3]],[nn]*3,((0,0),)*3,c)
backv(.49,.89,VST,1.036)
ringb(.415,.470,VS2,1.055); ball(.044,(0,.443,-.268),(1.35,1,.30),GOLD,10,5); ball(.022,(0,.443,-.280),(1.3,1,.4),(.80,.58,.18),7,4)
lathe([(.115,.93),(.150,.935),(.140,.975),(.110,1.0)],14,c=(.84,.16,.18)); [tri(P_,[np.array((0,.2,-1.))]*3,((0,0),)*3,(.84,.16,.18)) for P_ in [[np.array(v) for v in ((-.115,.955,-.135),(.0,.800,-.216),(.115,.955,-.135))]]]; [ball(.009,(x,y,z),(1,1,.5),(1,1,1),4,3) for x,y,z in ((-.05,.925,-.165),(.05,.925,-.165),(0,.905,-.176),(-.022,.868,-.192),(.022,.868,-.192),(0,.835,-.206))]
for k in range(5): # a badge
    a=2*np.pi*k/5; o_=np.array((-.128,.745,bz(-.128,.745,1.075))); f=lambda r,t:o_+np.array((r*np.sin(t),r*np.cos(t),0)); [tri((o_,p_,q_),[np.array((0,.3,-1.))]*3,((0,0),)*3,c_) for p_,q_,c_ in ((f(.050,a),f(.021,a+np.pi/5),(1.05,.86,.30)),(f(.021,a-np.pi/5),f(.050,a),(.88,.66,.20)))]
box(.225,.24,-.055,.275,.42,.035,VS2); box(.232,.40,-.030,.268,.475,.010,(.70,.62,.50))
new('SX14') # pirate: a navy coat with gold trim over a striped shirt, a sash
CO,CO2=(.17,.21,.40),(.12,.15,.30)
[onb((-.075,.075,.50+i*.05),(-.075,.075,.525+i*.05),(.82,.18,.20),1.018,4,1) for i in range(7)]
backv(.275,.93,CO,1.055)
for s in (-1,1):
    onb(tuple(sorted((s*.082,s*.225)))+(.29,),tuple(sorted((s*.085,s*.150)))+(.93,),CO,1.055,10,4); onb(tuple(sorted((s*.066,s*.086)))+(.29,),tuple(sorted((s*.068,s*.088)))+(.93,),GOLD,1.070,9,1); [ball(.014,(s*.112,y,bz(s*.112,y,1.075)),(1,1,.6),GOLD,6,4) for y in (.56,.64,.72,.80)]
    ball(.062,(s*.205,.885,0),(1.15,.50,1.3),GOLD,9,5); [ball(.014,(s*(.205+.052*np.cos(a)),.855,.072*np.sin(a)),(1,2.0,1),(.88,.66,.20),4,3) for a in np.arange(7)*.9]
ringb(.415,.480,(.78,.16,.20),1.075); ext([(.25,.24),(.262,.24),(.275,.43),(.255,.43)],.030,(.70,.13,.17),.115); [ball(.050,(x,y,z),(1.1,.8,.6),(1,1,1),7,4) for x,y,z in ((0,.945,-.150),(-.028,.890,-.178),(.028,.890,-.178),(0,.845,-.198))]
new('SX15') # wizard: a long robe with stars, wide trim and a rope
RB,RB2=(.36,.24,.68),(.27,.17,.54); lathe([(.285,.135),(.300,.140),(.290,.24),(br_(.40)*1.09,.40),(br_(.62)*1.06,.62),(br_(.86)*1.06,.86),(br_(.95)*1.08,.95)],18,c=RB); lathe([(.302,.135),(.310,.140),(.306,.185),(.294,.190)],18,c=GOLD); lathe([(.10,.985),(.165,.93),(.178,.945),(.125,1.02)],16,c=RB2)
onb((-.026,.026,.40),(-.026,.026,.92),RB2,1.075,6,1); ringb(.43,.462,GOLD,1.10); [ext([(.284,y0),(.298,y0),(.292,.45),(.278,.45)],.009,GOLD,x) for x,y0 in ((.05,.25),(.085,.29))]
[ball(q,(x,y,bz(x,y,1.075)),(1,1,.35),(1,.88,.40),5,3) for x,y,q in ((-.13,.72,.024),(.12,.80,.018),(.15,.62,.022),(-.09,.56,.016),(-.17,.40,.020))]; [ball(q,(x,y,z),(1,1,.35),(1,.88,.40),5,3) for x,y,z,q in ((-.17,.26,-.235,.022),(.19,.23,-.225,.018),(.0,.70,.232,.026),(.10,.45,.268,.020),(-.11,.36,.262,.018))]
new('SX16') # ninja: wrapped cloth, a sash and a sword on the back
NK,NK2,NR=(.17,.19,.27),(.25,.28,.38),(.82,.18,.22)
onb((-.10,-.055,.53),(.075,.130,.93),NK2,1.040,8,1); onb((.055,.10,.53),(-.130,-.075,.93),NK2,1.028,8,1); ringb(.42,.505,NR,1.06); ball(.036,(.155,.46,-.225),(1,1,.7),NR,7,5); ext([(.226,.25),(.238,.25),(.255,.45),(.235,.45)],.022,NR,.175); ext([(.215,.29),(.227,.29),(.250,.45),(.230,.45)],.020,(.68,.14,.18),.135)
strut((-.22,.42,.285),(.17,.93,.215),.020,(.12,.12,.16)); strut((.17,.93,.215),(.265,1.055,.198),.017,(.75,.68,.55)); ball(.034,(.172,.932,.215),(1,1,.5),GOLD,8,4); onb((.12,.165,.55),(-.165,-.12,.86),(.12,.12,.16),1.050,7,1)
new('SX17') # chef: a double-breasted jacket, a red neckerchief and an apron
[ball(.015,(s*.062,y,bz(s*.062,y,1.03)),(1,1,.6),(.25,.26,.32),6,4) for s in (-1,1) for y in (.60,.67,.74,.81)]; onb((.004,.010,.55),(.090,.098,.92),(.78,.80,.84),1.03,6,1); lathe([(.115,.93),(.146,.935),(.140,.970),(.110,.995)],14,c=(.88,.20,.20)); ball(.024,(0,.925,-.172),(1.2,1,.8),(.88,.20,.20),7,4); [ext([(.175,.855),(.187,.85),(.182,.925),(.165,.925)],.014,(.80,.16,.17),x) for x in (-.022,.022)]
lathe([(br_(.285)*1.05,.285),(br_(.33)*1.05,.33),(br_(.50)*1.05,.50),(br_(.535)*1.04,.535)],18,c=(.94,.95,.98)); ringb(.505,.540,(.30,.50,.80),1.062); ringb(.300,.318,(.30,.50,.80),1.062); onb((-.105,-.02,.36),(-.105,-.02,.445),(.86,.88,.92),1.075,2,2); strut((-.075,.40,-.285),(-.080,.52,-.268),.009,(.70,.72,.78)); ball(.020,(-.081,.53,-.268),(1,1.3,.5),(.78,.80,.86),6,4)
# ---- hats 23 to 30
def tricorn():
    lathe([(.310,1.40),(.300,1.50),(.24,1.60),(.12,1.65),(0,1.655)],16)
    n=36; P=lambda r,a,u:np.array((r*np.sin(a),1.415+u,-r*np.cos(a)))
    for k in range(n):
        a,b=2*np.pi*k/n,2*np.pi*(k+1)/n; f=lambda t:(.40+.105*abs(np.cos(1.5*(t)))**1.5, .145*(1-abs(np.cos(1.5*(t)))**1.5)+.050)
        (ra,ua),(rb,ub)=f(a),f(b); q=[P(.30,a,0),P(.30,b,0),P(rb,b,ub),P(ra,a,ua)]; nn=np.cross(q[1]-q[0],q[2]-q[0]); nn/=np.linalg.norm(nn)+1e-9; nn=nn if nn[1]>0 else -nn
        for sg,cc in ((1,(1,1,1)),(-1,(.72,.72,.72))):
            for t in ((0,1,2),(0,2,3)): t=[q[i]+nn*.006*sg for i in t]; g=np.cross(t[1]-t[0],t[2]-t[0]); tri(t if np.dot(g,nn)*sg>0 else t[::-1],[nn*sg]*3,((0,0),)*3,cc)
def tricorn2():
    n=36; f=lambda t:(lambda q:np.array(((.40+.105*q)*np.sin(t),1.465+.145*(1-q),-(.40+.105*q)*np.cos(t))))(abs(np.cos(1.5*t))**1.5)
    [strut(f(2*np.pi*k/n),f(2*np.pi*(k+1)/n),.012,GOLD) for k in range(n)]
    B_=(.97,.97,.94); z=-.452; [strut((-.055,1.455,z),(.055,1.515,z),.009,B_),strut((.055,1.455,z),(-.055,1.515,z),.009,B_)] if 0 else None
    ball(.046,(0,1.555,-.335),(1,1,.5),B_,9,6); box(-.024,1.500,-.352,.024,1.530,-.328,B_); [ball(.013,(s*.018,1.558,-.357),(1,1.1,.5),(.09,.08,.11),6,4) for s in (1,-1)]; [ball(.045,(.20+.045*i,1.62+.05*i-.010*i*i,.06+.055*i),(.55,.9,1),(.94,.94,.98) if i%2 else (.86,.88,.94),6,4) for i in range(5)]
hat(23,tricorn,tricorn2)
def deer():
    lathe([(.325,1.375),(.330,1.42),(.300,1.53),(.20,1.63),(.09,1.665),(0,1.67)],16)
    for s in (0,np.pi):
        A=np.linspace(-.95,.95,9); pr=lambda a,t,u:(lambda w,r:np.array((r*np.sin(a+s),1.392-.045*t*w-.012*(1-u),-r*np.cos(a+s))))(np.cos(a*1.4),.32+t*.155*max(0,np.cos(a*1.5))**.7)
        for a,b in zip(A,A[1:]):
            for u,sg,cc in ((1,1,(1,1,1)),(0,-1,(.65,.65,.65))):
                q=[pr(a,0,u),pr(b,0,u),pr(b,1,u),pr(a,1,u)]; nn=np.array((0,1.*sg,0))
                for t in ((0,1,2),(0,2,3)):
                    t=[q[k] for k in t]; f=np.cross(t[1]-t[0],t[2]-t[0])
                    if np.linalg.norm(f)>1e-9: tri(t if f[1]*sg>0 else t[::-1],[nn]*3,((0,0),)*3,cc)
    for s in (1,-1): ball(.125,(s*.285,1.525,0),(.42,1.05,.95),(.90,.90,.90),10,6)
hat(24,deer,lambda:([lathe([(r*1.010,y),(r*1.018,y+.004),(r2*1.018,y+.016),(r2*1.010,y+.020)],16,c=(.36,.22,.14)) for r,y,r2 in ((.322,1.425,.318),(.302,1.505,.297),(.245,1.585,.235))],[strut((.330*np.sin(a),1.39,-.330*np.cos(a)),(.205*np.sin(a),1.632,-.205*np.cos(a)),.009,(.36,.22,.14)) for a in np.arange(8)*.785+.39],[ball(.050,(s*.055,1.690,0),(1.1,.55,.6),(.30,.18,.12),7,4) for s in (1,-1)],ball(.020,(0,1.690,0),c=(.36,.22,.14),n=6,m=4)))
def jester():
    C3=((.86,.18,.26),(.98,.80,.24),(.30,.36,.86)); lathe([(.318,1.375),(.336,1.38),(.336,1.435),(.318,1.44)],18,c=(.98,.80,.24))
    for q,(a,cc) in enumerate(((-1.25,C3[0]),(1.25,C3[2]),(np.pi,C3[1]))):
        D=np.array((np.sin(a),0,-np.cos(a))); P=[np.array((0,1.47,0))+D*.10,np.array((0,1.63,0))+D*.24,np.array((0,1.70,0))+D*.42,np.array((0,1.60,0))+D*.56,np.array((0,1.49,0))+D*.60]; rope(P,(.250,.195,.105,.055,.022),cc,10,3); ball(.040,tuple(P[-1]-np.array((0,.035,0))),c=(1,.84,.34),n=8,m=5)
    ball(.29,(0,1.44,0),(1.08,.62,1.08),C3[0],14,6)
hat(25,E0,jester)
hat(26,lambda:(region(lambda t,a:a>.34 or (abs(t)>.95 and a>-.50),1.10,28,14,-1.0,1.571),ext([(-.16,1.60),(.10,1.62),(-.10,1.90),(-.20,1.93)],.026),[ext([(-.10,1.30),(.05,1.30),(-.12,1.12),(-.20,1.10)],.020,(1,1,1),s*.360) for s in (1,-1)]),lambda:([ball(.030,(s*.175,1.575,-.245),(1,1,.6),(.08,.08,.10),8,5) for s in (1,-1)],[ball(.010,(s*.180-.008,1.585,-.265),(1,1,.6),(1,1,1),5,3) for s in (1,-1)],[ (lambda a:tri([np.array((.345*np.sin(a-.075),1.425,-.345*np.cos(a-.075)*.97)),np.array((.345*np.sin(a+.075),1.425,-.345*np.cos(a+.075)*.97)),np.array((.350*np.sin(a),1.355,-.350*np.cos(a)*.97))][::-1],[np.array((0,.6,-.8))]*3,((0,0),)*3,(1.05,1.05,1.05)))(a) for a in np.arange(-6,7)*.150]))
def ringt(R,r,y,c,n=24,m=6):
    for i in range(n):
        for j in range(m):
            f=lambda a,b:(np.array(((R+r*np.cos(b))*np.sin(a),y+r*np.sin(b),(R+r*np.cos(b))*np.cos(a))),np.array((np.cos(b)*np.sin(a),np.sin(b)+.4,np.cos(b)*np.cos(a)))); A=[f(2*np.pi*u/n,2*np.pi*v/m) for u,v in ((i,j),(i+1,j),(i+1,j+1),(i,j+1))]
            for t in ((0,1,2),(0,2,3)): v=[A[k][0] for k in t]; N=[A[k][1] for k in t]; g=np.cross(v[1]-v[0],v[2]-v[0]); v,N=(v,N) if np.dot(g,sum(N)-np.array((0,1.2,0)))>0 else (v[::-1],N[::-1]); tri(v,N,((0,0),)*3,c)
hat(27,E0,lambda:(ringt(.235,.026,1.80,(1.15,.95,.45)),strut((0,1.60,.20),(0,1.80,.235),.006,(.85,.86,.90))))
hat(28,lambda:(brim(.28,.55,1.425,.05,(1,1,1),24),lathe([(.305,1.41),(.300,1.52),(.265,1.60),(0,1.615)],16),[lathe([(r,y),(r+.006,y+.006),(r,y+.012)],16,c=(.84,.84,.84)) for r,y in ((.303,1.52),(.288,1.56))]),lambda:(lathe([(.307,1.43),(.312,1.435),(.306,1.485),(.300,1.49)],16,c=(.80,.20,.20)),[ (ball(.030,(.29+.012*np.cos(a),1.485+.030*np.sin(a),-.125+.030*np.cos(a)),(.5,1,1),(1,.95,.90),6,4)) for a in np.arange(5)*1.257],ball(.018,(.305,1.485,-.125),(.7,1,1),(1,.80,.2),6,4)))
def fishhat():
    ball(.17,(0,1.735,-.02),(.62,.78,1.95),(1,1,1),12,8); ext([(-.32,1.735),(-.50,1.86),(-.46,1.735),(-.50,1.61)],.018); ext([(.08,1.85),(-.16,1.85),(-.17,1.95),(-.04,1.94)],.014,(.85,.85,.85)); [ball(.075,(s*.115,1.69,-.02),(.16,.6,1.1),(.85,.85,.85),7,4) for s in (1,-1)]
hat(29,fishhat,lambda:([ball(.034,(s*.080,1.775,-.235),(.6,1,1),(1,1,1),8,5) for s in (1,-1)],[ball(.018,(s*.098,1.775,-.245),(.6,1,1),(.06,.06,.08),6,4) for s in (1,-1)],ball(.115,(0,1.690,-.03),(.68,.65,2.35),(.93,.95,.98),10,5),lathe([(.020,-.355),(.040,-.350),(.030,-.330)],8,(0,1.72,0),(1,.8,1),(.95,.55,.50),'z')))
hat(30,lambda:(region(lambda t,a:not(abs(t)<.82 and -.17<a<.22) and a>-1.1,1.055,34,20,-1.15,1.571),[ext([(-.31,1.40),(-.33,1.46),(-.56,1.42+.10*s),(-.55,1.34+.10*s)],.022,(.88,.88,.88),s*.035) for s in (1,-1)]),lambda:(lathe([(.332,1.415),(.342,1.42),(.340,1.470),(.328,1.478)],20,c=(.80,.18,.22)),box(-.072,1.418,-.352,.072,1.472,-.325,(.74,.78,.84)),ball(.016,(0,1.445,-.352),(1,1,.5),(.40,.44,.52),6,4)))
# ---- special equipment, one piece for every game that has any, held like the ordinary one, and a crowbar that is used for nearly everything
def rod(P,R,c,n=8): [strut(a,b,r,c) for a,b,r in zip(P,P[1:],R)]
new('SP0'); lathe([(0,-.07),(.017,-.07),(.015,.02),(.018,.13),(0,.135)],8,c=(.13,.13,.15)); box(-.012,.12,-.006,.012,.26,.006,(.55,.57,.62)); lathe([(0,-.018),(.132,-.018),(.150,.016),(.140,.016),(.124,-.006),(0,-.006)],20,(0,.385,0),(1,1.03,1),(.30,.31,.35),'z'); lathe([(0,.0),(.055,.002),(.062,.006),(0,.008)],12,(.012,.375,.0),(1,1,1),(1,1,1),'z'); ball(.024,(.012,.380,.008),(1,1,.5),(1.05,.76,.16),8,4) # frying pan with an egg
new('SP1'); BN=(.98,.94,.84); lathe([(0,-.09),(.018,-.088),(.016,.24)],9,c=BN); [ball(.026,(s*.017,-.088,0),c=BN,n=7,m=5) for s in (1,-1)] # drumstick
for i in range(8):
    for k in range(7): a=2*np.pi*(k+.5*(i%2))/7; h=.22+.062*i; r=float(np.interp(h,(.20,.30,.42,.55,.65,.71),(.022,.038,.066,.082,.070,.030))); q=((i*5+k*3)%4)/3; ball(.038+.007*q,(r*.86*np.sin(a),h,r*.86*np.cos(a)),(1,1.1,1),(.72+.18*q,.42+.16*q,.13+.08*q),5,3)
lathe([(.018,.19),(.034,.28),(.062,.42),(.078,.55),(.066,.66),(.03,.71),(0,.715)],10,c=(.70,.40,.13))
new('SP2') # pumpkin, a ball of size 1
for i in range(10): a=2*np.pi*i/10; ball(.62,(.40*np.sin(a),0,.40*np.cos(a)),(1,1.42,1),(1,.52,.10) if i%2 else (.94,.44,.07),8,8)
lathe([(.16,.80),(.10,.96),(.13,1.12),(0,1.13)],6,(.03,0,0),(1,1,1),(.36,.52,.20))
new('SP3'); lathe([(.012,.02),(.012,-.70),(0,-.72)],7,c=(.72,.74,.80)); rod([(0,.02,0),(0,.075,0),(0,.105,.022),(0,.105,.055),(0,.080,.075)],(.014,)*4,(.52,.30,.16)); lathe([(0,.03),(.017,.03),(.016,-.13),(0,-.13)],8,c=(.52,.30,.16)) # umbrella, closed
for i in range(8):
    a0,a1=2*np.pi*i/8,2*np.pi*(i+1)/8; am=(a0+a1)/2; cc=(.90,.24,.32) if i%2 else (1,1,1); T0=np.array((0,-.655,0)); f=lambda a,r,y:np.array((r*np.sin(a),y,r*np.cos(a)))
    for P_ in ((T0,f(a1,.058,-.22),f(am,.040,-.20)),(T0,f(am,.040,-.20),f(a0,.058,-.22)),(np.array((0,-.16,0)),f(am,.040,-.20),f(a1,.058,-.22)),(np.array((0,-.16,0)),f(a0,.058,-.22),f(am,.040,-.20))):
        nn=np.array((np.sin(am),-.1,np.cos(am))); g=np.cross(P_[1]-P_[0],P_[2]-P_[0]); tri(P_ if np.dot(g,nn)>0 else P_[::-1],[nn]*3,((0,0),)*3,cc)
box(-.02,-.715,-.10,.02,-.655,.03,(.86,.88,.92))
new('SP4'); LR,LR2=(.92,.22,.16),(.76,.14,.10); ball(.105,(0,.005,.0),(1,.90,1.0),LR,11,7); ball(.090,(.040,.020,-.115),(.80,.80,1.55),LR,10,7); ball(.055,(-.070,.020,-.115),(.75,.75,1.65),LR2,9,6); [ball(.014,(.004,.024,-.085-.034*i),(1,1,1),(1,.93,.85),5,3) for i in range(5)]; [ball(.016,(.075*np.cos(a),.085+.01*np.sin(a*3),-.02+.06*np.sin(a)),c=LR2,n=5,m=3) for a in np.arange(5)*1.25]; lathe([(0,-.185),(.070,-.185),(.088,-.165),(.080,-.115),(.076,-.09)],10,c=LR2,axis='z') # lobster claw
new('SP5') # watermelon, size 1
for i in range(20):
    a0,a1=2*np.pi*i/20,2*np.pi*(i+1)/20; cc=(.16,.44,.18) if i%4 in (0,1) else (.48,.76,.32)
    for j in range(9):
        P=lambda a,b:np.array((np.sin(b)*np.sin(a+.10*np.sin(b*9)*0),-np.cos(b),np.sin(b)*np.cos(a))); b0,b1=np.pi*j/9,np.pi*(j+1)/9; q=[P(a0,b0),P(a1,b0),P(a1,b1),P(a0,b1)]
        if j>0: tri(q[:3],q[:3],((0,0),)*3,cc)
        if j<8: tri((q[0],q[2],q[3]),(q[0],q[2],q[3]),((0,0),)*3,cc)
new('SP7'); lathe([(0,-.17),(.022,-.15),(.034,-.06),(.036,.30),(.033,.80),(.024,1.16),(.012,1.27),(0,1.295)],9,c=(.88,.62,.30)); [ball(.034,(.0,y,-.012),(.55,1.5,.85),(1,.86,.58),6,4) for y in np.arange(.10,1.05,.155)] # baguette
new('SP8'); lathe([(0,-.075),(.004,-.062)],6,c=(.15,.15,.17),axis='z'); lathe([(.004,-.062),(.0125,-.030)],6,c=(.96,.80,.58),axis='z'); lathe([(.0125,-.030),(.0125,.085)],6,c=(1,.80,.16),axis='z'); lathe([(.0135,.085),(.0135,.102)],8,c=(.75,.78,.84),axis='z'); lathe([(.013,.102),(.013,.120),(0,.124)],8,c=(.98,.50,.56),axis='z') # pencil
new('SP9'); lathe([(0,.006),(.026,.006),(.030,.0),(.034,.012),(.046,.060),(.050,.115)],14,c=(1,1,1)); lathe([(.0475,.066),(.0515,.070),(.0520,.092),(.0490,.096)],14,c=(.36,.58,.92)); lathe([(.050,.115),(.044,.110),(.036,.045),(0,.045)],14,c=(1.1,1.08,1.02)); lathe([(.042,.085),(0,.085)][::-1],14,c=(.62,.34,.14)); rod([(.047,.095,0),(.074,.090,0),(.078,.062,0),(.066,.042,0),(.043,.044,0)],(.007,)*4,(1,1,1)) # teacup
new('SP10'); lathe([(0,-.06),(.011,-.06),(.010,.07),(0,.07)],7,c=(.95,.30,.30)) # fly swatter
[strut((x,.048,0),(x,.205,0),.0045,(.98,.82,.26)) for x in np.linspace(-.066,.066,6)]; [strut((-.066,y,0),(.066,y,0),.0045,(.98,.82,.26)) for y in np.linspace(.052,.205,6)]; rod([(-.070,.048,0),(-.070,.208,0),(.070,.208,0),(.070,.048,0),(-.070,.048,0)],(.008,)*4,(.95,.62,.16))
new('SP11'); DY=(1,.82,.20); ball(.075,(0,.036,.0),(1.0,.50,1.12),DY,12,6); ball(.040,(0,.098,-.030),c=DY,n=10,m=7); ball(.018,(0,.090,-.070),(1.2,.45,1.0),(.98,.52,.14),7,4); [ball(.0075,(s*.018,.108,-.062),c=(.06,.06,.08),n=5,m=4) for s in (1,-1)]; [ball(.036,(s*.062,.050,.012),(.35,.62,1.15),(.94,.72,.14),7,4) for s in (1,-1)]; ball(.022,(0,.062,.080),(1,.6,1.1),DY,6,4) # rubber duck
# the Conqueror's metal fist: a bronze gauntlet with ridged fingers curled to the front (-z), purple lamps on the cuff
new('FIST'); BZ,BZ2,BK,PU=(.70,.55,.27),(.50,.39,.20),(.12,.11,.13),(.74,.60,1.12)
def plate(x0,x1,y0,y1,z0,z1,c,b=.010): # a box with a smaller front, the front is -z
    o=[np.array(p,float) for p in ((x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0+b,y0+b,z1),(x1-b,y0+b,z1),(x1-b,y1-b,z1),(x0+b,y1-b,z1))]; m=sum(o)/8
    for q in ((4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)):
        P=[o[i] for i in q]; g=np.cross(P[1]-P[0],P[2]-P[0]); g/=np.linalg.norm(g)+1e-9
        if np.dot(g,sum(P)/4-m)<0: P=P[::-1]; g=-g
        for t in ((0,1,2),(0,2,3)): tri([P[k] for k in t],[g]*3,((0,0),)*3,c)
ball(.128,(0,0,.020),(1.10,.98,1.0),BK,11,7); box(-.122,-.085,-.120,.122,.090,.02,BK)
for i in range(4):
    x=-.125+.0635*i; d=(.006,0,.002,.012)[i]; plate(x,x+.056,.022,.092,-.115,-.168+d,BZ,.012); plate(x,x+.056,-.048,.014,-.115,-.160+d,BZ2,.012)
    P0=np.array((x,.094,-.120+d)); [plate(x+.004,x+.052,.090,.112,.01-.045*j,-.030-.045*j,BZ if j else BZ2,.006) for j in (0,1,2)]
plate(-.135,.020,-.104,-.056,-.100,-.178,BZ,.014); plate(-.155,-.118,-.095,-.010,-.02,-.150,BZ2,.012) # the thumb across the fingers
[lathe([(0,-a),(r,-a),(r,-b),(0,-b)],11,(0,0,0),(1.08,1,1),c,'z') for a,b,r,c in ((.150,.085,.126,BZ2),(.205,.150,.106,BK),(.240,.200,.120,BZ))]
for s in (1,-1): box(s*.132-.022,-.034,.080,s*.132+.022,.034,.155,BK); ball(.022,(s*.154,0,.118),(.7,1,1),PU,7,5)
ball(.021,(0,.128,.118),(1,.7,1),PU,7,5)
new('CROWBAR'); CR0,CR1=(.66,.22,.18),(.56,.58,.62) # faded red bar, grey claws and a worn grip
def cbar(P,R,cs,fl):
    n=6; P=[np.array(p,float) for p in P]; rings=[]
    for i,p in enumerate(P):
        d=P[min(i+1,len(P)-1)]-P[max(i-1,0)]; d/=np.linalg.norm(d); u=np.array((1.,0,0)); w=np.cross(d,u); rings.append([(p+R[i]*(np.cos(2*np.pi*k/n)*u*fl[i][0]+np.sin(2*np.pi*k/n)*w*fl[i][1]),np.cos(2*np.pi*k/n)*u+np.sin(2*np.pi*k/n)*w) for k in range(n+1)])
    for i,(A,B) in enumerate(zip(rings,rings[1:])):
        for k in range(n):
            nn=(A[k][1]+A[k+1][1])/2
            for t in ((A[k][0],A[k+1][0],B[k+1][0]),(A[k][0],B[k+1][0],B[k][0])): g=np.cross(t[1]-t[0],t[2]-t[0]); tri(t if np.dot(g,nn)>0 else t[::-1],[nn]*3,((0,0),)*3,cs[i])
    for A,s in ((rings[0],-1),(rings[-1],1)):
        for k in range(1,n-1): t=(A[0][0],A[k][0],A[k+1][0]); [tri(q,[np.array((0,s*1.,0))]*3,((0,0),)*3,cs[0]) for q in (t,t[::-1])]
O1=(1,1); cbar([(0,-.10,.014),(0,-.06,.004),(0,-.02,0),(0,.10,0),(0,.11,0),(0,.30,0),(0,.50,0),(0,.575,-.006),(0,.625,-.034),(0,.640,-.074),(0,.620,-.112),(0,.575,-.140)],(.010,.016,.018,.018,.0175,.0165,.0165,.017,.018,.018,.017,.010),(CR1,CR1,CR0,CR1,CR0,(.72,.27,.22),CR0,CR0,CR0,CR1,CR1),((2.0,.45),(1.4,.8),O1,O1,O1,O1,O1,O1,O1,O1,(1.5,.8),(2.2,.40)))
# ---- things the PALs arrive with
new('PIPE'); GP,GP2=(.22,.70,.28),(.16,.56,.22); lathe([(.46,0),(.46,.78)],20,c=GP); lathe([(.44,.78),(.56,.78),(.57,.80),(.57,1.02),(.55,1.04),(.44,1.04)],20,c=GP); lathe([(.44,1.04),(.42,.60),(0,.60)],20,c=(.05,.16,.08)); [box(-.035+x,.05,-.475+abs(x)*.55,.035+x,.76,-.40,(.45,.88,.48)) for x in (-.18,)]
new('HELI'); HE,HE2,HG=(.36,.42,.28),(.27,.32,.21),(.42,.62,.76) # along z, nose at -z, the skids at y 0
ball(.80,(0,.95,-.25),(.82,.80,1.45),HE,14,9); ball(.62,(0,1.08,-.88),(.86,.76,.92),HG,12,7); lathe([(.36,.60),(.24,1.5),(.13,3.2),(0,3.2)],10,(0,1.15,0),(1,1,1),HE,'z'); ext([(-3.35,1.10),(-2.85,1.12),(-3.15,2.0),(-3.45,2.0)],.045,HE2); box(-.62,1.25,2.78,.62,1.30,3.02,HE2)
lathe([(0,1.55),(.30,1.55),(.20,1.78),(0,1.80)],10,c=HE2); lathe([(.05,1.78),(.05,1.98),(0,1.98)],8,c=(.3,.3,.34)); [ (strut((s*.62,.05,-1.15),(s*.62,.05,.95),.035,(.20,.21,.24)),strut((s*.62,.05,-.65),(s*.42,.45,-.55),.03,(.20,.21,.24)),strut((s*.62,.05,.55),(s*.42,.45,.45),.03,(.20,.21,.24)),strut((s*.62,.05,-1.15),(s*.62,.16,-1.32),.035,(.20,.21,.24)),box(s*.655-.012,.70,-.42,s*.655+.012,1.42,.34,(.10,.11,.13)),ball(.15,(s*.60,.96,.70),(.12,1,1),(1,1,1),8,5)) for s in (1,-1)]
new('ROTOR'); [box(min(0,q*2.5),-.012,-.10,max(0,q*2.5),.012,.10,(.20,.21,.24)) for q in (1,-1)]; [box(-.10,-.012,min(0,q*2.5),.10,.012,max(0,q*2.5),(.20,.21,.24)) for q in (1,-1)]; ball(.11,(0,0,0),(1,.6,1),(.4,.4,.45),7,4)
new('SHIP'); WO,WO2=(.52,.33,.19),(.40,.25,.14) # a longship along x, the dragon at +x
ST_=np.linspace(-2.6,2.6,15); hy=lambda x:.55+.115*abs(x)**2.1*.52; hw=lambda x:.72*max(0,1-(abs(x)/2.75)**2.4)**.6
for a,b in zip(ST_,ST_[1:]):
    for s in (1,-1):
        for (u0,u1,cc) in ((0,.45,WO2),(.45,.75,WO),(.75,1.0,(.62,.41,.24))):
            f=lambda x,u:np.array((x,(.05+.10*abs(x)*.5)+(hy(x)-.05-.05*abs(x))*u,s*hw(x)*(.35+.65*u**.6))); q=[f(a,u0),f(b,u0),f(b,u1),f(a,u1)]; nn=np.array((0,-.1,s*1.)); g=np.cross(q[1]-q[0],q[2]-q[0]); q=q if np.dot(g,nn)>0 else q[::-1]; tri(q[:3],[nn]*3,((0,0),)*3,cc); tri([q[0],q[2],q[3]],[nn]*3,((0,0),)*3,cc)
            tri(q[:3][::-1],[-nn]*3,((0,0),)*3,WO2); tri([q[0],q[2],q[3]][::-1],[-nn]*3,((0,0),)*3,WO2)
    q=[np.array(p) for p in ((a,.35,hw(a)*.8),(b,.35,hw(b)*.8),(b,.35,-hw(b)*.8),(a,.35,-hw(a)*.8))]; tri(q[:3],[np.array((0,1.,0))]*3,((0,0),)*3,WO); tri([q[0],q[2],q[3]],[np.array((0,1.,0))]*3,((0,0),)*3,WO)
rope([(2.45,.95,0),(2.75,1.45,0),(2.70,1.85,0),(2.95,2.05,0),(3.20,1.95,0)],(.10,.10,.09,.13,.06),(.62,.41,.24),8,3); [ball(.035,(2.98,2.12,s*.10),c=(1,.9,.3),n=6,m=4) for s in (1,-1)]; rope([(-2.45,.95,0),(-2.75,1.45,0),(-2.60,1.85,0),(-2.35,1.80,0)],(.10,.08,.06,.03),(.62,.41,.24),8,3)
strut((0,.35,0),(0,3.1,0),.05,WO2); strut((0,2.95,-1.05),(0,2.95,1.05),.035,WO2)
for i in range(6): z0,z1=-1.0+i/3,-1.0+(i+1)/3; [tri([P_[k] for k in t][::o],[np.array((o*1.,0,0))]*3,((0,0),)*3,(.86,.20,.20) if i%2 else (.96,.93,.86)) for P_ in [[np.array(v) for v in ((.05,2.93,z0),(.05,2.93,z1),(.34,1.95,z1),(.34,1.95,z0),(.10,1.25,z1),(.10,1.25,z0))]] for t in ((0,1,2),(0,2,3),(3,2,4),(3,4,5)) for o in (1,-1)]
[lathe([(0,-.03),(.20,-.03),(.20,.02),(.05,.05),(0,.05)],10,(x,.72,s*(hw(x)+.03)),(1,1,s),cc,'z') for s in (1,-1) for x,cc in ((-1.3,(.86,.70,.30)),(-.65,(.30,.45,.70)),(0,(.86,.24,.22)),(.65,(.86,.70,.30)),(1.3,(.30,.45,.70)))]
new('HORSE'); HO,HO2=(.62,.40,.24),(.26,.17,.12) # faces -z, the saddle at y .98
ball(.34,(0,.86,0),(.72,.76,1.45),HO,12,8); rope([(0,.98,-.38),(0,1.24,-.56),(0,1.42,-.66)],(.19,.145,.12),HO,9,3); ball(.15,(0,1.44,-.76),(.72,.80,1.45),HO,9,6); ball(.085,(0,1.37,-.94),(.95,.90,1),(.80,.62,.46),8,5); [ball(.028,(s*.10,1.50,-.76),c=(.06,.06,.08),n=6,m=4) for s in (1,-1)]; [ext([(.60,1.55),(.68,1.55),(.63,1.70)],.02,HO,s*.065) for s in (1,-1)]
[ball(.075,(0,1.16+.075*i,-.34-.055*i),(.45,1,1),HO2,6,4) for i in range(6)]; rope([(0,.98,.46),(0,.92,.62),(0,.66,.68),(0,.45,.66)],(.06,.07,.06,.02),HO2,7,3)
box(-.20,1.08,-.18,.20,1.15,.20,(.55,.20,.14)); box(-.12,1.13,.13,.12,1.24,.20,(.46,.16,.11)); box(-.035,1.13,-.20,.035,1.26,-.14,(.46,.16,.11)); [box(min(s*.24,s*.27),.72,-.05,max(s*.24,s*.27),1.10,.03,(.46,.16,.11)) for s in (1,-1)]; strut((-.09,1.42,-.86),(0,1.22,-.16),.010,HO2); strut((.09,1.42,-.86),(0,1.22,-.16),.010,HO2)
new('HLEG'); lathe([(.05,-.56),(.062,-.50),(.045,-.46)],8,c=HO2); lathe([(.045,-.46),(.050,-.25),(.080,0),(0,.03)],8,c=HO)
new('ROCKET'); lathe([(.30,.30),(.44,.75),(.46,1.35),(.38,2.0),(.27,2.4)],16,c=(.94,.95,.98)); lathe([(.275,2.39),(.16,2.75),(0,3.0)],16,c=(.90,.24,.24)); lathe([(0,.30),(.30,.30),(.24,.20),(.30,.05)][::-1],12,c=(.35,.37,.42)); lathe([(.462,1.02),(.470,1.03),(.470,1.10),(.462,1.11)],16,c=(.90,.24,.24)); ball(.17,(0,1.62,-.40),(1,1,.35),(.60,.64,.72),12,6); ball(.13,(0,1.62,-.435),(1,1,.3),(.40,.72,.95),12,6)
for i in range(3):
    a=i*2.0944+.52; c_,s_=np.cos(a),np.sin(a); P_=[np.array((r*s_,y,r*c_)) for r,y in ((.40,.95),(.78,.40),(.80,0),(.36,.40))]; nn=np.array((c_,0,-s_)); [tri([p+nn*.03*o for p in ([P_[k] for k in t])][::1],[nn*o]*3,((0,0),)*3,(.90,.24,.24)) for t in ((0,1,2),(0,2,3),(2,1,0),(3,2,0)) for o in (1,-1)]
new('CANNON'); IR_=(.24,.25,.30); lathe([(0,.55),(.24,.50),(.30,.30),(.26,-.20),(.22,-.75),(.27,-.80),(.27,-.92),(.17,-.92)],14,(0,.62,0),(1,1,1),IR_,'z'); lathe([(.17,-.92),(.15,-.60),(0,-.60)],14,(0,.62,0),(1,1,1),(.04,.04,.05),'z'); ball(.07,(0,.62,.58),c=IR_,n=7,m=5); box(-.24,.22,-.30,.24,.44,.55,(.50,.30,.17)); [(lathe([(0,-.05),(.33,-.05),(.33,.05),(0,.05)],14,(s*.33,.33,-.05),(1,1,1),(.40,.24,.14),'x'),lathe([(.0,.05*s),(.10,.05*s),(.08,.09*s),(0,.09*s)][::s],8,(s*.33,.33,-.05),(1,1,1),GOLD,'x')) for s in (1,-1)]
new('BUCKET'); K_=24
for k in range(K_):
    a,b=2*np.pi*k/K_,2*np.pi*(k+1)/K_; cc=(.86,.16,.19) if k%4<2 else (.98,.97,.95); f=lambda t,r,y:np.array((r*np.sin(t),y,r*np.cos(t))); q=[f(a,.50,0),f(b,.50,0),f(b,.68,1.25),f(a,.68,1.25)]; nn=np.array((np.sin((a+b)/2),-.12,np.cos((a+b)/2))); g=np.cross(q[1]-q[0],q[2]-q[0]); q=q if np.dot(g,nn)>0 else q[::-1]; tri(q[:3],[nn]*3,((0,0),)*3,cc); tri([q[0],q[2],q[3]],[nn]*3,((0,0),)*3,cc)
lathe([(.67,1.22),(.72,1.23),(.72,1.29),(.66,1.30)],24,c=(1,1,1)); lathe([(.66,1.30),(.62,1.0),(0,1.0)],24,c=(.42,.20,.12))
for i in range(12): a=i*.524; ball(.17,(.44*np.sin(a),1.17+.05*(i%2),.44*np.cos(a)),(1.1,.8,1),((.82,.50,.18),(.70,.40,.13))[i%2],6,4)
# ---- eyelids: a half circle over the top of each eye, with a dark edge. 1 light, 2 half, 3 sleepy, 4 stern, 5 sad
def lids(i,ch,tl):
    CX,CY,RX,RY=.39,-.004,.262,.238
    for nm in ('LID','LIDL'):
        new(f'{nm}{i}')
        for s in (1,-1):
            f=lambda u:max(-.98,min(.98,ch+tl*u)); U=np.linspace(-.995,.995,10)
            for a,b,w0 in [(a,b,w/3) for a,b in zip(U,U[1:]) for w in range(3 if nm=='LID' else 1)]:
                q=[]
                for u,top in ((a,0),(b,0),(b,1),(a,1)):
                    e=np.sqrt(max(0,1-u*u)); lo=min(f(u),e); y=lo+(max(e*1.30,lo)-lo)*(w0+top/3) if nm=='LID' else lo+(.115 if top else -.095); y=y if nm=='LID' else min(max(y,-e),e+.02); q.append(sph(s*(CX+RX*u),CY+RY*y,HR*(1.034 if nm=='LID' else 1.038)))
                q=q if s>0 else q[::-1]
                for t in ((0,1,2),(0,2,3)):
                    t=[q[k] for k in t]; g=np.cross(t[1]-t[0],t[2]-t[0])
                    if np.linalg.norm(g)>1e-9:
                        N=[(p-np.array((0,HY,0)))/HR for p in t]; tri(t if np.dot(g,N[0])>0 else t[::-1],N,((0,0),)*3,(1,1,1))
for i_,(c_,t_) in enumerate(((.42,0),(.14,0),(-.13,0),(.16,.42),(.16,-.42))): lids(i_+1,c_,t_)
# ---- a fancy dressing gown: ROBE1 takes the first color, ROBE2 (quilted lapels, sash, hem) the second, ROBE3 is gold, silk and shirt
G_=(1.0,.80,.32); G2_=(.84,.60,.20)
new('ROBE1'); lathe([(.262,.105),(.288,.105),(.292,.12),(.276,.24),(.264,.34),(.240,.345)],20); onb((-.010,.012,.29),(-.008,.010,.50),(.66,.66,.70),1.05,3,1)
new('ROBE2'); lathe([(.294,.150),(.299,.146),(.303,.098),(.296,.092),(.262,.092),(.262,.150)],20) # hem
lathe([(.105,.93),(.140,.915),(.168,.935),(.172,.985),(.150,1.022),(.128,1.015),(.118,.96)],18,(0,0,.018),(1,1,1.02)) # shawl collar round the neck
for s in (-1,1):
    N=6
    for i in range(N): # the lapel runs from the shoulder down to the sash, wide at the top; each quilt square is padded
        t0,t1=i/N,(i+1)/N; X0=lambda t:.094-.092*t; X1=lambda t:.166-.075*t-.055*t*t; Y=lambda t:.945-.375*t
        for j in range(2):
            u0,u1=j/2,(j+1)/2; f=lambda t,u:X0(t)+(X1(t)-X0(t))*u; c=(1.06,1.06,1.06) if (i+j)%2 else (.86,.86,.88)
            lo=sorted((s*f(t1,u0),s*f(t1,u1))); hi=sorted((s*f(t0,u0),s*f(t0,u1))); onb((lo[0],lo[1],Y(t1)),(hi[0],hi[1],Y(t0)),c,1.062,1,1)
ringb(.500,.572,(1,1,1),1.075); ringb(.530,.542,(.74,.74,.78),1.082) # sash
ball(.036,(-.085,.535,-.262),(1.1,1,.8),(1.05,1.05,1.05),8,5); strut((-.092,.52,-.268),(-.118,.33,-.292),.017,(.95,.95,.95)); strut((-.078,.52,-.270),(-.066,.36,-.296),.017,(.86,.86,.88))
new('ROBE3'); onb((-.004,.004,.60),(-.088,.088,.945),(1.0,.99,.96),1.040,6,3) # shirt
[ball(r,(x,y,z),(1.0,1.15,.42),c,8,5) for x,y,z,r,c in ((-.020,.800,-.214,.036,(.90,.90,.96)),(.018,.812,-.216,.036,(.97,.97,1.0)),(-.014,.865,-.200,.040,(.98,.98,1.0)),(.016,.872,-.202,.036,(.91,.91,.97)))]; ball(.040,(0,.930,-.180),(1.25,.72,.8),(1,1,1),8,5); ball(.014,(0,.915,-.216),(1,1,.7),(.92,.20,.26),7,4) # silk cravat with a ruby pin
lathe([(.306,.100),(.308,.096),(.306,.090),(.300,.090),(.300,.100)],20,c=G_)
for s in (-1,1):
    P=[(s*(.170-.075*t-.055*t*t),.945-.375*t) for t in np.linspace(0,1,8)]; P=[np.array((x,y,bz(x,y,1.066))) for x,y in P]; rod(P,[.0055]*7,G_)
    for k in range(3): # gold loops where a coat has its buttons
        y=.42-.062*k; onb((min(s*.02,s*.085),max(s*.02,s*.085),y),(min(s*.02,s*.085),max(s*.02,s*.085),y+.009),G_,1.072 if 0 else 1.058,1,2); ball(.012,(s*.024,y+.004,bz(s*.024,y,1.06)),(1,1,.7),G_,6,4)
for x,y in ((-.118,.32),(-.066,.35)): ball(.017,(x,y,-.297),(1,1,1),G_,7,4); lathe([(0,0),(.022,0),(.012,.045),(0,.048)],7,(x,y-.052,-.299),c=G2_)
ext([(.226,.742),(.232,.742),(.226,.786),(.220,.786)],.030,G_,-.098) if 0 else onb((-.150,-.092,.735),(-.150,-.092,.742),G_,1.078,1,2); [onb((-.146+.017*k,-.132+.017*k,.742),(-.141+.017*k,-.137+.017*k,.772+.010*(k==1)),(1,1,1),1.074,1,1) for k in range(3)] # pocket square
for i in range(26): # small gold diamonds woven into the cloth
    a=i*2.39996; y=.135+.70*((i*.618)%1)
    if abs(np.arctan2(np.sin(a),np.cos(a)))<.95 and y>.47: continue
    if .46<y<.60: continue
    r=(br_(y) if y>.32 else float(np.interp(y,[.105,.24,.33],[.291,.275,.268])))+.012*(y>.32)*1.2+.002; d=.013
    n=np.array((np.sin(a),0,-np.cos(a))); t=np.array((np.cos(a),0,np.sin(a))); C_=n*r+np.array((0,y,0)); q=[C_-t*d,C_+np.array((0,-d*1.5,0)),C_+t*d,C_+np.array((0,d*1.5,0))]
    for w in ((0,1,2),(0,2,3)):
        T_=[q[k] for k in w]; g=np.cross(T_[1]-T_[0],T_[2]-T_[0]); tri(T_ if np.dot(g,n)>0 else T_[::-1],[n]*3,((0,0),)*3,G_)
# ---- a monocle over one eye, with a fine chain
new('MONO'); ringz(-EX,1.292,.108,.017); ringz(-EX,1.292,.112,.006)
MP=[np.array(p) for p in ((-EX-.108,1.275,-GF-.004),(-EX-.128,1.21,-GF+.030),(-EX-.112,1.135,-GF+.058),(-EX-.070,1.075,-GF+.052),(-EX-.055,1.030,-GF+.070))]; [ball(.0085,tuple(a+(b-a)*t),(1,1,1),(1,1,1),5,3) for a,b in zip(MP,MP[1:]) for t in (0,.25,.5,.75)]
new('MONOGL'); ext([(GF+.004,1.255),(GF+.005,1.262),(GF+.005,1.345),(GF+.004,1.338)],.007,(1,1,1),-EX+.050); ext([(GF+.004,1.275),(GF+.005,1.28),(GF+.005,1.330),(GF+.004,1.325)],.004,(1,1,1),-EX+.032)
# ---- the vending machines: VEND takes the machine's color, VENDF is metal, buttons and the lit inside; VIN0-3 what is on show
_C=(.90,.92,.96); _D=(.22,.24,.32); _IN=(.98,.96,.90)
new('VEND'); box(-.48,0,-.36,-.42,1.92,.36); box(.42,0,-.36,.48,1.92,.36); box(-.42,1.74,-.36,.42,1.92,.36); box(-.42,0,-.36,.42,.62,.36); box(-.42,.62,.28,.42,1.74,.36); box(-.52,1.92,-.40,.52,1.98,.40,(.8,.8,.82)); box(.20,.62,-.36,.42,1.74,-.30)
new('VENDF'); box(-.42,.62,.24,.20,1.74,.28,_IN); [box(-.42,y,-.24,.20,y+.022,.24,(.72,.76,.86)) for y in (.62,.99,1.36)]; box(-.44,.60,-.375,.22,.64,-.35,_C); box(-.44,1.72,-.375,.22,1.76,-.35,_C); box(-.44,.60,-.375,-.40,1.76,-.35,_C); box(.18,.60,-.375,.22,1.76,-.35,_C)
box(-.26,.16,-.378,.20,.42,-.35,_D); box(-.24,.30,-.388,.18,.40,-.372,_C); box(-.50,0,-.385,.50,.06,-.35,_D); box(.24,1.44,-.375,.39,1.62,-.35,(.40,.95,.72)); [box(.245+.052*a,1.17+.062*b,-.378,.285+.052*a,1.215+.062*b,-.35,(.98,.98,1.0)) for a in range(3) for b in range(4)]; box(.27,.98,-.380,.37,1.10,-.35,(.98,.78,.28)); box(.315,1.005,-.386,.325,1.075,-.376,_D)
for k in range(8): ball(.026,(-.455+.13*k,1.95,-.41),(1,1,1),(1.0,.93,.60),6,4)
P6=[(.95,.30,.30),(.30,.62,.95),(.98,.82,.25),(.42,.82,.45),(.72,.45,.92),(.98,.55,.25),(.96,.96,.98),(.25,.28,.40),(.95,.55,.78)]
_S=[(-.31+.20*(k%3),(.645,1.015,1.385)[k//3],-.04,P6[(k*4)%9]) for k in range(9)]
new('VIN0')
for k,(x,y,z,c) in enumerate(_S):
    if k%3==0: lathe([(0,0),(.085,0),(.085,.012),(.052,.014),(.050,.10),(0,.10)],10,(x,y,z),c=c)
    elif k%3==1: lathe([(.078,0),(.004,.17)],10,(x,y,z),c=c); ball(.02,(x,y+.17,z),c=(1,1,1),n=6,m=4)
    else: lathe([(.074,0),(.070,.04),(.045,.08),(0,.095)],10,(x,y,z),c=c); box(x-.05,y,z-.13,x+.05,y+.012,z-.04,c)
new('VIN1')
for k,(x,y,z,c) in enumerate(_S): lathe([(.072,.02),(.074,.05),(.052,.16),(.022,.205),(0,.21)],10,(x,y,z),c=c); lathe([(.030,.20),(.034,.235),(.0,.26)],8,(x,y,z),c=(.75,.78,.86)); lathe([(.071,.075),(.0725,.09)],10,(x,y,z-.002),(1,1,1.03),(1,1,1))
new('VIN2')
for k,(x,y,z,c) in enumerate(_S):
    if k%3==0: ball(.075,(x,y+.075,z),c=c,n=9,m=6)
    elif k%3==1: lathe([(.012,0),(.014,.09),(.034,.17),(.034,.24),(0,.26)],8,(x,y,z),c=c)
    else: lathe([(.012,0),(.012,.10)],6,(x,y,z),c=(.3,.3,.36)); ball(.068,(x,y+.165,z),(1,1.12,.22),c,10,6)
new('VIN3')
for k,(x,y,z,c) in enumerate(_S):
    if k%3==0: lathe([(.055,0),(.055,.13),(.070,.13),(.070,.19),(.052,.19),(.052,.15),(0,.15)],10,(x,y,z),c=(.30,.78,.32) if k<6 else c)
    elif k%3==1: lathe([(.026,0),(.042,.05),(.040,.14),(0,.235)],8,(x,y,z),c=(.96,.96,.98)); [strut((x+.035*np.cos(a),y+.06,z+.035*np.sin(a)),(x+.075*np.cos(a),y,z+.075*np.sin(a)),.012,c) for a in (.5,2.6,4.7)]
    else: [tri([np.array((x,y+.11,z-.02)),np.array((x+r0*np.sin(a0),y+.11+r0*np.cos(a0),z)),np.array((x+r1*np.sin(a1),y+.11+r1*np.cos(a1),z))][::q],[(0,0,-1.)]*3,((0,0),)*3,c) for j in range(10) for a0,a1,r0,r1 in ((j*np.pi/5,(j+1)*np.pi/5,.105 if j%2==0 else .045,.045 if j%2==0 else .105),) for q in (1,-1)]
new('VGLASS'); box(-.40,.64,-.34,.18,1.72,-.335)
# hair under a hat: the same hair, but everything above the brim is pulled under the skull, so that it can't poke through
for nm in (2,4,8,9,10,11,12,13,14,16,40,41,42,43,44,45,46,47,48,49,50,51,52,53,54):
    src=dict(M)['TOP%d'%nm]; out=[]
    for v in src: # below the brim the hair keeps its shape; under the hat it lies on the skull and still covers it, so no gap shows
        x,y,z=v[:3]; c=np.array((0,HY,0)); d=np.array((x,y,z))-c; r=np.linalg.norm(d)+1e-9; side=max(0,min(1,(1.36-y)/.10)); r2=min(r,(.355+.12*side) if nm!=42 else .355+.24*side) if nm<46 or y>1.36 else r; k=float(np.clip((y-1.345)/.045,0,1)); k=k*k*(3-2*k); r2=r2*(1-k)+min(r2,.327)*k; q=c+d/r*r2; out.append((*q,*v[3:]))
    M.append(('UND%d'%nm,out))
# ---- coat suit and suit with tie. The parts that end in 1 take the color of the coat, 2 the shirt's, 3 the tie's; 4 has its own colors
def cskirt(prof,g0,g1,c=(1,1,1),n=22):
    """the lower part of a coat: (radius, height) from top to bottom, open in front by g0 (top) to g1 (bottom) radians"""
    P=[]
    for i,(r,y) in enumerate(prof):
        g=g0+(g1-g0)*(i/(len(prof)-1))**1.6; P.append([np.array((r*np.sin(a),y,-r*np.cos(a))) for a in np.linspace(g,2*np.pi-g,n+1)])
    for i in range(len(prof)-1):
        for k in range(n):
            q=[P[i][k],P[i][k+1],P[i+1][k+1],P[i+1][k]]; N=[np.array((p[0],.05,p[2]))/np.hypot(p[0],p[2]) for p in q]; g=np.cross(q[1]-q[0],q[2]-q[0])
            for w in ((0,1,2),(0,2,3)):
                w=w if np.dot(g,N[0])>0 else w[::-1]; tri([q[j] for j in w],[N[j] for j in w],((0,0),)*3,c)
def pads(r,x0,y0,h,drop): # shoulder pads: flat on top, square at the end, and a short sleeve below
    for s in (-1,1):
        n0=len(cur); lathe([(0,-.125),(r*.62,-.120),(r*.86,-.085),(r*.98,-.030),(r,.0),(r*.94,h*.55),(r*.76,h*.92),(r*.4,h*1.12),(0,h*1.16)],16,(s*x0,y0,0),(1.12,1,1.0))
        for i in range(n0,len(cur)): v=cur[i]; cur[i]=(v[0],v[1]-drop*max(0,abs(v[0])-.10),*v[2:])
def lapel(top,bot,wide,c,c2,k=1.066):
    """notched lapels: from the neck down to the button at height bot"""
    for s in (-1,1):
        X0=lambda t:.078-.076*t; X1=lambda t:.078+wide-(.076+wide-.012)*t**1.25; Y=lambda t:top-.075-(top-.075-bot)*t; N=6
        for i in range(N):
            lo=sorted((s*X0((i+1)/N),s*X1((i+1)/N))); hi=sorted((s*X0(i/N),s*X1(i/N))); onb((lo[0],lo[1],Y((i+1)/N)),(hi[0],hi[1],Y(i/N)),c,k,1,2)
        a=sorted((s*.072,s*(.078+wide*.62))); b=sorted((s*.094,s*(.098+wide*.18))); onb((a[0],a[1],top-.062),(b[0],b[1],top+.012),c2,k+.012,2,2) # the collar above the notch
def ccol(r=1): lathe([(.118,.925),(.150,.918),(.166,.940),(.150,.985),(.128,1.012),(.112,1.000)],18,(0,0,.016),(r,1,r)) # the collar behind the neck
def wing(): lathe([(.128,.93),(.150,.935),(.136,.985),(.110,1.012),(.098,1.0)],16); [ext([(.166,.905),(.196,.905),(.168,.972),(.136,.985)],.030,(1,1,1),x) for x in (-.052,.052)]
def cbut(y,x=0,k=1.07,r=.016): p=(x,y,bz(x,y,k)); ball(r,p,(1,1,.55),(.30,.24,.21),8,4); ball(r*.45,(p[0],p[1],p[2]-r*.42),(1,1,.4),(.62,.54,.46),5,3)
CD=(.80,.80,.83); CL=(1.10,1.10,1.12)
new('COAT1'); cskirt([(br_(.50)*1.03,.50),(.272,.40),(.284,.31),(.296,.20),(.304,.125),(.296,.120)],.02,.26); pads(.118,.140,.905,.046,.16); ccol(); lapel(.965,.585,.088,CL,CD)
onb((-.006,.004,.29),(-.004,.004,.585),(.56,.56,.62),1.058,5,1); [onb((s*.135-.046,s*.135+.046,.375),(s*.135-.046,s*.135+.046,.415),CD,1.085,1,2) for s in (-1,1)]; onb((-.150,-.088,.725),(-.146,-.090,.745),CD,1.05,1,2)
new('COAT2'); onb((-.004,.004,.585),(-.092,.092,.945),(1,1,1),1.040,6,3); wing(); onb((-.007,.007,.62),(-.007,.007,.915),(.88,.88,.91),1.052,4,1)
new('COAT4'); [cbut(y,.0,1.085,.018) for y in (.565,.475,.385)]; [ball(.007,(0,y,bz(0,y,1.056)),(1,1,.6),(.97,.97,.95),5,3) for y in (.67,.745,.82)]
new('TSUIT1'); cskirt([(br_(.50)*1.03,.50),(.270,.41),(.282,.32),(.288,.245),(.280,.240)],.02,.42); pads(.102,.128,.900,.036,.26); ccol(.98); lapel(.960,.555,.070,CL,CD)
onb((-.006,.004,.36),(-.004,.004,.555),(.56,.56,.62),1.058,4,1); [onb((s*.140-.042,s*.140+.042,.385),(s*.140-.042,s*.140+.042,.415),CD,1.085,1,2) for s in (-1,1)]; onb((-.150,-.088,.725),(-.146,-.090,.745),CD,1.05,1,2)
new('TSUIT2'); onb((-.004,.004,.555),(-.088,.088,.945),(1,1,1),1.040,6,3); wing()
new('TSUIT3'); onb((-.014,.014,.560),(-.036,.036,.660),(1,1,1),1.058,2,2); onb((-.036,.036,.660),(-.017,.017,.885),(1,1,1),1.062,4,2); [onb((-.030+.006*i,.030-.006*i,.690+.062*i),(-.028+.006*i,.028-.006*i,.706+.062*i),(.78,.78,.82),1.068,1,1) for i in range(3)]
ball(.030,(0,.908,-.186),(1.05,.95,.72),(1.06,1.06,1.06),9,6); [onb((-.143+.019*k,-.120+.019*k,.742),(-.136+.019*k,-.127+.019*k,.768+.012*(k==1)),(1,1,1),1.062,1,1) for k in range(3)] # knot and pocket square
new('TSUIT4'); [cbut(y,.0,1.085,.016) for y in (.535,.450)]
# ---- a short-sleeved white shirt with a silly wide striped tie: 1 what has the shirt's color, 2 and 3 the two colors of the tie, 4 pens, buttons, belt
new('NERD1'); onb((-.030,.030,.40),(-.034,.034,.935),(1.02,1.02,1.03),1.030,7,2); wing(); onb((.074,.150,.635),(.070,.140,.745),(.93,.93,.96),1.045,3,3); onb((.070,.153,.722),(.068,.146,.752),(.84,.84,.89),1.060,1,3)
def tie_(which):
    yt,yb=.885,.385; HW=lambda y:np.interp(y,[.385,.485,.62,.80,.885],[.002,.112,.094,.040,.026]); n=22; st=.030
    K_=lambda x,y:1.066+.09*max(0,(.60-y)/.215)**2 # it sticks out more and more towards its end
    P=lambda x,y:np.array((x,y,bz(x,min(max(y,.27),1),K_(x,y))))
    cols=8
    for j in range(cols):
        u0,u1=-1+2*j/cols,-1+2*(j+1)/cols
        for i in range(n):
            if i//2%2!=which: continue
            y0,y1=yt-(yt-yb)*(i+1)/n,yt-(yt-yb)*i/n; sl=lambda u,y:y+u*HW(y)*.62
            f=lambda u,y:P(u*HW(min(yt,max(yb,sl(u,y)))),min(yt,max(yb,sl(u,y))))
            q=[f(u1,y0),f(u0,y0),f(u0,y1),f(u1,y1)]; Nn=[(lambda a:a/np.linalg.norm(a))(np.array((k[0]*1.2,.10,k[2]))) for k in q]
            if np.linalg.norm(q[0]-q[3])+np.linalg.norm(q[1]-q[2])<1e-4: continue
            tri(q[:3],Nn[:3],((0,0),)*3,(1.04,1.04,1.04)); tri([q[0],q[2],q[3]],[Nn[0],Nn[2],Nn[3]],((0,0),)*3,(1.04,1.04,1.04))
new('NERD2'); tie_(0); ball(.034,(.004,.912,-.186),(1.15,.90,.72),(1.08,1.08,1.08),9,6)
new('NERD3'); tie_(1)
new('NERD4'); [(lathe([(0,.70),(.0075,.70),(.0075,.785),(.004,.800),(0,.802)],6,(x,0,bz(x,.745,1.075)),(1,1,1),c),onb((x-.003,x+.003,.715),(x-.003,x+.003,.768),(.92,.92,.95),1.10,1,1)) for x,c in ((.090,(.20,.36,.86)),(.108,(.86,.18,.20)),(.126,(.16,.17,.22)))]
ringb(.318,.352,(.30,.20,.14),1.055); onb((-.034,.034,.312),(-.034,.034,.358),(.90,.76,.36),1.085,1,2); onb((-.020,.020,.323),(-.020,.020,.347),(.34,.24,.18),1.095,1,2)
# ================================================= the Grape Escape visor: a raised front on the sun visor, and the logo on it
def gpt(t,y,o=0): r=.336-.10*max(0,y-1.43)+o; return np.array((-r*np.sin(t),y,-r*np.cos(t)))
new('GVIS')
for i in range(16):
    a,b=-1.30+2.6*i/16,-1.30+2.6*(i+1)/16; hi=lambda t:1.435+.125*max(0,np.cos(t/1.30*np.pi/2))**.55; P=[gpt(a,1.42),gpt(b,1.42),gpt(b,hi(b)),gpt(a,hi(a))]
    for q in ((0,1,2),(0,2,3)):
        e=np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]]); m=sum(P[j] for j in q)/3*np.array((1,0,1)); m/=np.linalg.norm(m)
        if np.linalg.norm(e)<1e-9: continue
        q=q if np.dot(e,m)>0 else q[::-1]; tri([P[j] for j in q],[m]*3,((0,0),)*3,(1,1,1)); tri([P[j]-m*.004 for j in q[::-1]],[-m]*3,((0,0),)*3,(.7,.7,.7))
new('GLOGO')
for i in range(10):
    a,b=-.80+1.6*i/10,-.80+1.6*(i+1)/10; P=[gpt(a,1.428,.004),gpt(b,1.428,.004),gpt(b,1.548,.004),gpt(a,1.548,.004)]; U=[(i/10,.375),((i+1)/10,.375),((i+1)/10,.25),(i/10,.25)]
    for q in ((0,1,2),(0,2,3)):
        e=np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]]); m=sum(P[j] for j in q)/3*np.array((1,0,1)); q=q if np.dot(e,m)>0 else q[::-1]; tri([P[j] for j in q],[np.array((0,.6,-.8))]*3,[U[j] for j in q],(1.1,)*3)
# the flaming headband: a broad front with the logo, and a flame that the game moves
new('DBAND')
def dpt(t,y,o=0): r=.352+o; return np.array((-r*np.sin(t),y,-r*np.cos(t)))
def face(P,m,U=((0,0),)*4,c=(1,1,1),back=False):
    for q in ((0,1,2),(0,2,3)):
        e=np.cross(P[q[1]]-P[q[0]],P[q[2]]-P[q[0]])
        if np.linalg.norm(e)<1e-9: continue
        q=q if np.dot(e,m)>0 else q[::-1]; tri([P[j] for j in q],[m]*3,[U[j] for j in q],c)
        if back: tri([P[j]-m*.004 for j in q[::-1]],[-m]*3,((0,0),)*3,(.7,.7,.7))
for i in range(14):
    a,b=-1.1+2.2*i/14,-1.1+2.2*(i+1)/14; hi=lambda t:1.46+.10*max(0,np.cos(t/1.1*np.pi/2))**.5; m=np.array((-np.sin((a+b)/2),0,-np.cos((a+b)/2))); face([dpt(a,1.39),dpt(b,1.39),dpt(b,hi(b)),dpt(a,hi(a))],m,back=True)
new('DLOGO')
for i in range(10):
    a,b=-.78+1.56*i/10,-.78+1.56*(i+1)/10; m=np.array((-np.sin((a+b)/2),0,-np.cos((a+b)/2))); face([dpt(a,1.405,.004),dpt(b,1.405,.004),dpt(b,1.525,.004),dpt(a,1.525,.004)],m,[(i/10,.5),((i+1)/10,.5),((i+1)/10,.375),(i/10,.375)],(1.1,)*3)
new('FLAME'); lathe([(0,-.03),(.050,-.015),(.078,.03),(.070,.075),(.040,.13),(.018,.18),(0,.215)],9,(0,0,0),(1,1,.55))
vb=b''; tab=b''; n=0
for name,v in M: tab+=struct.pack('<ii',n,len(v)); n+=len(v); vb+=b''.join(struct.pack('<5f4B',*x) for x in v)
open(sys.argv[1]+'/models.bin','wb').write(struct.pack('<ii',len(M),n)+tab+vb)
open(sys.argv[2],'w').write('// generated by tools/models.py\nenum{%s,M_COUNT};\n'%','.join('M_'+m[0] for m in M))
print([(m[0],len(m[1])//3) for m in M],n//3)
