# The achievement signs: simple white figures on blue, made from pictures of the game's own PALs (build/host icons -> build/icons.raw)
import numpy as np, struct, sys
from PIL import Image, ImageFilter
R=np.fromfile('build/icons.raw','u1'); n=57; S=int((len(R)/4/n)**.5); R=R.reshape(n,S,S,4)
sheet=np.zeros((512,512,4),float)
yy,xx=np.mgrid[0:S,0:S]/(S-1.)
def rr(k,r): # a rounded square, inset by k
    dx=np.maximum(0,np.abs(xx-.5)-(.5-k-r)); dy=np.maximum(0,np.abs(yy-.5)-(.5-k-r)); return np.clip((r-np.hypot(dx,dy))*S+.5,0,1)
from PIL import ImageDraw
W_,B_,D_=(255,255,255,255),(100,100,100,255),(40,40,40,255); K=S/480
class Dr: # shapes in a 480 x 480 space; white, pale (B_) and cut out (D_)
    def __init__(s,a): s.im=Image.fromarray(a); s.d=ImageDraw.Draw(s.im)
    def c(s,x,y,r,f=W_): s.d.ellipse([(x-r)*K,(y-r)*K,(x+r)*K,(y+r)*K],fill=f)
    def l(s,P,w,f=W_):
        s.d.line([(x*K,y*K) for x,y in P],fill=f,width=int(w*K),joint='curve')
        for x,y in (P[0],P[-1]): s.c(x,y,w/2,f)
    def p(s,P,f=W_): s.d.polygon([(x*K,y*K) for x,y in P],fill=f)
    def a(s,x,y,rx,ry,a0,a1,w,f): s.d.arc([(x-rx)*K,(y-ry)*K,(x+rx)*K,(y+ry)*K],a0,a1,fill=f,width=int(w*K))
    def star(s,x,y,r,f=W_,k=.42): s.p([(x+(r if i%2==0 else r*k)*np.sin(i*np.pi/5),y-(r if i%2==0 else r*k)*np.cos(i*np.pi/5)) for i in range(10)],f)
    def text(s,x,y,t,z,f=W_):
        from PIL import ImageFont; s.d.text((x*K,y*K),t,font=ImageFont.truetype('tools/Rubik.ttf',int(z*K)),fill=f,anchor='mm')
    def hoop(s,x,y,r):
        s.c(x,y,r); w=r*.075; s.l([(x-r*.97,y),(x+r*.97,y)],w,D_); s.l([(x,y-r*.97),(x,y+r*.97)],w,D_); s.a(x-r*1.25,y,r*.85,r*.95,-62,62,w,D_); s.a(x+r*1.25,y,r*.85,r*.95,118,242,w,D_)
    def base(s,x,y,r): s.c(x,y,r); w=r*.08; s.a(x-r*1.15,y,r*.9,r*.95,-60,60,w,D_); s.a(x+r*1.15,y,r*.9,r*.95,120,240,w,D_); [s.l([(x+q*r*(.25+.13)-q*r*.02*abs(j),y+j*r*.27),(x+q*r*.10,y+j*r*.27-r*.03)],w*.8,D_) for q in (-1,1) for j in (-1,0,1)]
    def tok(s,x,y,r): s.c(x,y,r); s.c(x,y,r*.84,D_); s.c(x,y,r*.76); s.star(x,y+r*.03,r*.56,D_)
    def medal(s,x,y,r,t): s.p([(x-r*.75,y-r*2.1),(x-r*.15,y-r*2.1),(x+r*.45,y-r*.6),(x-r*.15,y-r*.6)],B_); s.p([(x+r*.75,y-r*2.1),(x+r*.15,y-r*2.1),(x-r*.45,y-r*.6),(x+r*.15,y-r*.6)]); s.c(x,y,r*1.08,D_); s.c(x,y,r); s.c(x,y,r*.80,B_); s.text(x,y+r*.02,t,r*1.25,D_) if t else s.star(x,y,r*.62,D_)
def over(i,d):
    if i==2: d.base(395,110,34); [d.l([(430+0,80-j*0),(452,62)],1) for j in ()]
    if i==3: [d.l([(60+j*22,400-j*4+j*30),(215+j*24,245+j*34)],16,W_ if j!=1 else B_) for j in range(3)]; d.base(310,170,118)
    if i==4: d.c(228,350,9,D_); d.c(258,350,9,D_); d.c(243,376,9,D_)
    if i==5: [d.l([(x-21*k,y),(x+21*k,y)],9*k,D_) for x,y,k in ((116,228,.9),(240,140,1.1),(364,228,.9))]; d.star(116,75,26); d.star(364,75,26)
    if i==8: [d.star(x,y,r) for x,y,r in ((235,110,36),(320,75,46),(405,115,36))]
    if i==9: d.p([(130,330),(350,330),(350,392),(130,392)]); d.c(240,361,52,D_); d.c(240,361,44); d.star(240,363,30,D_)
    if i==10: d.hoop(216,96,62)
    if i==11: d.hoop(240,240,160)
    if i==13: d.text(355,140,'$',150)
    if i==14: d.c(80,385,26); d.text(80,386,'8',34,D_)
    if i==15:
        d.c(215,255,165); d.c(215,255,146,D_); d.c(215,255,122); d.c(215,255,86,D_); d.c(215,255,60); d.c(215,255,26,D_); d.l([(222,248),(330,140)],24,D_); d.l([(222,248),(330,140)],12); d.l([(300,170),(350,120)],30); d.p([(335,110),(385,40),(395,85),(440,95),(370,145)])
    if i==20: d.tok(240,240,165)
    if i==21: [d.tok(x,y,72) for x,y in ((95,365),(240,365),(385,365),(167,240),(313,240),(240,115))]
    if i==23:
        d.c(240,250,165); d.p([(70,262),(410,262),(410,238),(70,238)],D_); d.d.pieslice([85*K,95*K,395*K,405*K],180,360,fill=W_); d.d.pieslice([(75)*K,(97)*K,(405)*K,(427)*K],0,180,fill=B_); d.star(240,170,48,D_); d.l([(60,250),(420,250)],14,D_); d.star(395,85,34); d.star(85,95,24)
    if i==24: d.tok(75,385,62); d.tok(405,385,62)
    if i==31: d.tok(240,410,90)
    if i==33: d.medal(240,310,115,'1')
    if i==34: d.medal(120,235,62,''); d.medal(360,235,62,''); d.medal(240,360,84,'6')
    if i==37:
        d.c(240,112,84); [d.a(240,112,rx,80,0,360,7,D_) for rx in (30,)]; d.l([(240,30),(240,194)],7,D_); d.l([(160,112),(320,112)],7,D_); d.a(240,30,90,46,25,155,7,D_); d.a(240,194,90,46,205,335,7,D_); [d.a(240,112,r,r,q,q+44,13,W_) for r in (112,142) for q in (-22,158)]
    if i==22: d.star(395,95,34); d.star(85,120,24)
    if i==30: d.star(85,95,32); d.star(395,235,26); d.star(400,85,22)
    if i==35: d.text(120,165,'z',90); d.text(82,95,'Z',110)
    if i==28: [(d.c(x-20,y,q),d.c(x+20,y,q),d.p([(x-20,y-q),(x+20,y-q),(x+20,y+q),(x-20,y+q)]),d.p([(x-8,y+q-4),(x+18,y+q-4),(x+(-22 if x<240 else 26),y+q+22)]),[d.c(x+j*22,y,7,D_) for j in (-1,0,1)]) for x,y,q in ((135,62,38),)]; [(d.c(x-20,y,q),d.c(x+20,y,q),d.p([(x-20,y-q),(x+20,y-q),(x+20,y+q),(x-20,y+q)]),d.p([(x-18,y+q-4),(x+8,y+q-4),(x+20,y+q+22)]),d.text(x,y+2,'!',72,D_)) for x,y,q in ((345,62,38),)]
    if i==27: [(d.c(x,y,20),d.l([(x+17,y),(x+17,y-70)],8),d.l([(x+17,y-70),(x+48,y-52)],14)) for x,y in ((70,170),(385,235))]
    if i==36: d.star(240,95,44)
    if i==43 or i==42 and 0:
        d.p([(240+s*x,y) for s,P in ((1,[(0,205),(60,165),(130,170),(190,225),(215,300),(150,305),(75,300),(0,275)]),) for x,y in P]+[(240-x,y) for x,y in [(0,275),(75,300),(150,305),(215,300),(190,225),(130,170),(60,165),(0,205)]]); [d.l([(240+s*(25+k*38),215-k*2),(240+s*(35+k*46),275+k*2)],9,B_) for s in (-1,1) for k in range(1,4)]
        d.p([(70,372),(330,372),(330,412),(70,412)],B_); d.p([(330,366),(425,366),(425,418),(330,418)]); d.c(330,392,10,D_)
    if i==45: d.p([(300,40),(450,40),(450,140),(385,140),(345,180),(350,140),(300,140)]); [d.c(335+j*40,90,12,D_) for j in range(3)]
    if i==50:
        d.p([(105,70),(375,70),(375,430),(105,430)]); d.p([(180,45),(300,45),(300,100),(180,100)],B_); [ (d.l([(135,y),(152,y+17),(182,y-18)],13,D_),d.l([(215,y),(345,y)],16,B_)) for y in (155,220,285,350)]; d.star(365,400,72,D_); d.star(365,400,56)
    if i==52:
        for a,c in ((-.42,B_),(.0,W_),(.42,W_)):
            ca,sa=np.cos(a),np.sin(a); f=lambda x,y,k=0: (240+(x)*ca-(y-430)*sa*1.0,430+(x)*sa+(y-430)*ca)
            d.p([f(-90,95),f(90,95),f(90,345),f(-90,345)],D_); d.p([f(-81,104),f(81,104),f(81,336),f(-81,336)],c)
            x,y=f(0,205); d.c(*f(-24,212),29,D_); d.c(*f(24,212),29,D_); d.p([f(-50,226),f(50,226),f(0,285)],D_) if a>0 else (d.p([f(-50,206),f(50,206),f(0,135)],D_),d.p([f(0,215),f(-24,275),f(24,275)],D_))
        d.tok(110,395,58); d.tok(370,395,58)
    if i==40: d.star(75,110,30); d.star(410,140,24)
    if i==54: # the Conqueror's outline: huge fist in front, one knee up, the other leg trailing
        d.d.rectangle([0,0,S,S],fill=(0,0,0,0)); d.c(262,118,78); [d.c(262+s*x,y,r) for s in (1,-1) for x,y,r in ((82,112,26),(84,148,24))]
        d.p([(222,185),(302,185),(306,205),(338,222),(330,290),(318,338),(206,338),(196,290),(188,222),(218,205)])
        d.p([(206,330),(262,330),(238,400),(216,440),(178,436),(186,392)]); d.c(197,434,24) # trailing leg
        d.p([(262,330),(320,322),(362,350),(366,404),(322,408),(316,378),(276,372)]); d.p([(318,396),(372,392),(384,424),(322,426)]) # knee up
        d.p([(236,336),(290,336),(294,376),(266,388),(246,376)]) # the cloth at the front
        d.p([(66,214),(160,206),(176,226),(176,296),(160,318),(72,322),(54,300),(52,232)]); d.p([(150,232),(204,240),(204,286),(150,296)]); [d.c(78+j*30,212,17) for j in range(4)]
        [d.l([(76+j*30,236),(76+j*30,300)],5,D_) for j in (0,1,2,3)][:0]; d.c(410,296,30)
    if i==55: # a can of soda that has just been opened: a fountain, bubbles and a bunch of grapes on the label
        d.d.rectangle([0,0,S,S],fill=(0,0,0,0)); f=lambda x,y:(240+(x-240)*.985+(y-300)*-.17,300+(x-240)*.17+(y-300)*.985)
        d.p([f(150,205),f(330,205),f(330,425),f(150,425)]); d.p([f(150,424),f(330,424),f(312,450),f(168,450)],B_); d.p([f(168,180),f(312,180),f(330,206),f(150,206)],B_); d.l([f(172,181),f(308,181)],14)
        for x,y in ((208,275),(240,275),(272,275),(224,303),(256,303),(240,331)): d.c(*f(x,y+18),19,D_); d.c(*f(x,y+18),0)
        d.l([f(240,275),f(252,244)],9,D_); d.p([f(254,248),f(292,232),f(286,262)],D_)
        d.l([(262,165),(250,110),(200,70)],26); d.l([(270,160),(285,95),(340,52)],26); d.l([(266,150),(268,60)],30)
        for x,y,r in ((150,72,22),(112,130,15),(392,70,20),(410,135,14),(268,26,16),(205,25,11),(338,120,12),(170,140,11)): d.c(x,y,r)
        d.star(80,250,24); d.star(415,235,28)
    if i==56: # a bottle of hot sauce that breathes fire
        d.d.rectangle([0,0,S,S],fill=(0,0,0,0)); d.p([(238,20),(300,110),(322,84),(338,150),(318,205),(262,226),(206,205),(182,150),(200,96),(222,122)]); d.p([(248,96),(282,150),(290,180),(260,206),(230,180),(236,146)],D_)
        d.p([(226,214),(296,214),(296,262),(340,306),(340,450),(182,450),(182,306),(226,262)]); d.p([(216,228),(306,228),(306,250),(216,250)],B_); d.p([(182,318),(340,318),(340,424),(182,424)],B_)
        d.p([(206,340),(236,352),(286,352),(316,340),(308,384),(281,412),(241,412),(214,384)],D_); d.c(243,374,9); d.c(279,374,9); d.l([(246,398),(276,398)],7) # the dragon on the label
        for x,y,r in ((110,300,18),(410,290,16),(130,240,11),(392,236,11)): d.c(x,y,r)
        d.star(95,390,26); d.star(425,390,24)
    if i==53: d.star(80,120,28); d.star(405,330,24); d.star(90,300,18)
    return np.array(d.im)
for i in range(n):
    f=over(i,Dr(R[i].copy())).astype(float); a=(f[...,3]>0); L=f[...,:3].max(-1)/255 if i!=54 else np.ones(a.shape); m=np.array(Image.fromarray((a*255).astype('u1')).filter(ImageFilter.GaussianBlur(S/420)))/255.; m=np.clip((m-.5)*6+.5,0,1)
    Lb=np.array(Image.fromarray((np.where(a,L,1)*255).astype('u1')).filter(ImageFilter.GaussianBlur(S/300)))/255.
    top=np.array((66,148,226.)); bot=np.array((18,66,140.)); g=(yy**1.1)[...,None]; ray=1+.07*(np.sin(np.arctan2(yy-1.1,xx-.5)*22)>0)[...,None]*(1-g); bg=(top*(1-g)+bot*g)*ray
    white=np.array((250,253,255.)); mid=np.array((176,212,244.)); dark=np.array((34,92,168.))
    c1=np.clip((Lb-.50)/.05,0,1)[...,None]; c2=np.clip((Lb-.27)/.05,0,1)[...,None]; fig=dark*(1-c2)+(mid*(1-c1)+white*c1)*c2
    sh=np.roll(np.roll(m,int(S*.022),0),int(S*.012),1)[...,None]*.35; o=bg*(1-sh); o=o*(1-m[...,None])+fig*m[...,None]
    inn=rr(.045,.10)[...,None]; o=o*inn+np.array((206,230,250.))*(1-inn); al=rr(.01,.12)*255
    im=Image.fromarray(np.dstack((o,al)).clip(0,255).astype('u1')).resize((62,62),Image.LANCZOS); x,y=(i%8)*64+1,(i//8)*64+1; sheet[y:y+62,x:x+62]=np.array(im)
im=Image.fromarray(sheet.astype('u1')); im.save('build/ach.png'); open(sys.argv[1]+'/ach.tex','wb').write(struct.pack('<HH',512,512)+im.tobytes())
