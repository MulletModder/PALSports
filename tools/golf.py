# The nine golf holes: a height grid, a map of what the ground is, a painted picture of it, and trees. One unit is a meter.
# golfN.bin: int par,nway,ntree; float len,cupx,cupz; way[nway][2]; tree[ntree][4]; float height[GZ][GX]; u8 kind[512][128]
import numpy as np, struct, sys
from PIL import Image, ImageFilter
OUT=sys.argv[1]; W=120.; GX,GZ=31,105; TW,TH=512,2048 # drawn at 4 times the size of the map, then shrunk
ROUGH,FAIR,GREEN,SAND,WATER,DEEP=range(6)
def noise(R,nx,nz,k):
    g=R.rand(k[1]+2,k[0]+2); x=np.linspace(0,k[0],nx); z=np.linspace(0,k[1],nz); i=x.astype(int); j=z.astype(int); f=x-i; h=z-j; f=f*f*(3-2*f); h=h*h*(3-2*h)
    a=g[j][:,i]*(1-f)+g[j][:,i+1]*f; b=g[j+1][:,i]*(1-f)+g[j+1][:,i+1]*f; return a*(1-h)[:,None]+b*h[:,None]-.5
# par, length of the map, fairway line (x, distance), width, green radii, water and sand ellipses (x, distance, rx, rz), hills, trees
H=[(3,170,[(0,0),(4,118)],0,(13,12),[],[(-15,112,6,5),(20,121,5,7)],3,46),
 (4,310,[(0,0),(-6,120),(-10,200),(6,252)],17,(12,12),[],[(16,170,6,9),(-10,240,7,5),(22,254,5,8)],5,60),
 (3,190,[(0,0),(-6,136)],0,(12,13),[(24,92,22,52)],[(-22,134,5,8)],4,44),
 (4,330,[(0,0),(6,110),(2,170),(-30,268)],17,(12,12),[],[(26,168,8,8),(-14,258,6,6),(-46,262,5,8)],6,70),
 (3,200,[(0,0),(2,146)],0,(14,11),[(0,84,70,24)],[(-17,152,5,7),(20,140,5,5)],4,40),
 (5,450,[(0,0),(14,120),(20,190),(-18,290),(-6,392)],18,(12,13),[(-34,210,16,30)],[(38,196,7,10),(8,300,8,7),(9,386,6,7),(-21,396,5,8)],7,80),
 (4,350,[(0,0),(-14,120),(-14,180),(26,290)],16,(11,12),[(22,214,20,26)],[(-34,186,7,9),(12,296,5,7),(40,286,5,7)],6,70),
 (3,180,[(0,0),(0,126)],0,(13,12),[(0,120,52,36)],[(-10,113,4,4)],2,36),
 (5,460,[(0,0),(-10,130),(6,210),(8,290),(-10,402)],17,(12,12),[(0,250,70,13),(20,398,14,22)],[(-28,206,7,9),(-26,398,6,9)],7,80)]
for q,(par,L,way,fw,gr,wat,sand,hill,nt) in enumerate(H):
    R=np.random.RandomState(77+q*5); z0=15.; pts=np.array(way,float); cup=pts[-1].copy()
    xs=np.linspace(-W/2,W/2,TW,endpoint=False)+W/TW/2; ds=(np.arange(TH)+.5)/TH*L-z0; X,Dd=np.meshgrid(xs,ds) # Dd: distance from the tee
    def curve(d): return np.interp(d,pts[:,1],pts[:,0]) if len(pts)<3 else sum(np.interp(d+o,pts[:,1],pts[:,0]) for o in np.linspace(-28,28,9))/9
    cx=np.vectorize(float)(curve(ds)); n1=noise(R,TW,TH,(8,int(L/14)))
    kind=np.full((TH,TW),ROUGH,'u1'); kind[np.abs(X)>50+n1*8]=DEEP; kind[Dd>cup[1]+30+n1*8]=DEEP
    if fw: kind[(np.abs(X-cx[:,None])<fw+n1*9)&(Dd>38)&(Dd<cup[1]-4)]=FAIR
    else: kind[(np.hypot((X-cup[0])/1.0,(Dd-cup[1]+12)/1.25)<17)&(Dd<cup[1]+4)]=FAIR
    E=lambda e,k=1.:np.hypot((X-e[0])/(e[2]*k),(Dd-e[1])/(e[3]*k))+n1*.22
    g=np.hypot((X-cup[0])/gr[0],(Dd-cup[1])/gr[1])+n1*.10; isl=q==7
    for e in wat: m=E(e)<1; m&=(g>1.28); m&=np.hypot(X,Dd)>14; kind[m]=WATER
    kind[(g<1.22)&(kind!=WATER)]=FAIR
    for e in sand: kind[(E(e)<1)&(g>1.06)&(kind!=WATER)]=SAND
    kind[g<1]=GREEN; kind[(np.abs(X)<3.2)&(np.abs(Dd)<3.5)]=FAIR
    # heights
    gx=np.linspace(-W/2,W/2,GX); gd=np.linspace(0,L,GZ)-z0; h=noise(R,GX,GZ,(3,max(3,int(L/45))))*hill*1.6+noise(R,GX,GZ,(6,max(5,int(L/22))))*hill*.35; Gx,Gd=np.meshgrid(gx,gd)
    s=lambda t:np.clip(t,0,1)**2*(3-2*np.clip(t,0,1)); at=lambda x,d:h[np.argmin(abs(gd-d)),np.argmin(abs(gx-x))]
    k=s(1.6-np.hypot(Gx,Gd)/9); h=h*(1-k)+at(0,0)*k
    k=s(2.0-np.hypot((Gx-cup[0])/(gr[0]+3),(Gd-cup[1])/(gr[1]+3))); a=R.uniform(0,6.28); tilt=.020; h=h*(1-k)+(at(*cup)+tilt*(np.cos(a)*(Gx-cup[0])+np.sin(a)*(Gd-cup[1]))+.12*np.sin(Gx*.35+q)*np.cos(Gd*.30))*k
    km=np.array(Image.fromarray(((kind==WATER)*255).astype('u1')).filter(ImageFilter.MaxFilter(5)).resize((GX,GZ),Image.BILINEAR)).astype(float)/255
    if wat: lv=min(at(*cup)-1.0,np.percentile(h[km>.3],15) if (km>.3).any() else 9); k=s(km*1.7); h=h*(1-k)+lv*k
    for e in sand: k=s(1.2-np.hypot((Gx-e[0])/e[2],(Gd-e[1])/e[3])); h-=k*.55
    h-=at(0,0)
    # the picture
    c=np.zeros((TH,TW,3)); st=((Dd//6).astype(int)%2)[...,None]*.045; ck=((((X-cx[:,None])//5).astype(int)+(Dd//5).astype(int))%2)[...,None]*.05
    base={ROUGH:(74,150,62),FAIR:(112,196,82),GREEN:(142,224,104),SAND:(244,224,170),WATER:(64,150,226),DEEP:(48,112,52)}
    for t,b in base.items(): c[kind==t]=b
    c*=1+np.where((kind==FAIR)[...,None],ck,0)+np.where((kind==GREEN)[...,None],st,0); R2=np.random.RandomState(900+q); big=noise(R2,TW,TH,(14,int(L/9)))+.6*noise(R2,TW,TH,(40,int(L/3))); c*=1+big[...,None]*np.select([kind==ROUGH,kind==DEEP,kind==SAND,kind==WATER],[.20,.24,.10,.10],.07)[...,None]
    grow=lambda K,n:(np.array(Image.fromarray((kind==K).astype('u1')*255).filter(ImageFilter.MaxFilter(n)))>0)&(kind!=K)
    edge=grow(WATER,7); c[edge]=c[edge]*.35+np.array((214,202,154))*.65; edge=grow(WATER,3); c[edge]=(240,246,240); sh=(~grow(WATER,1))&(kind==WATER); deep=np.array(Image.fromarray((kind==WATER).astype('u1')*255).filter(ImageFilter.GaussianBlur(9))).astype(float)[...,None]/255; c=np.where((kind==WATER)[...,None],c*(1.28-.38*deep),c); edge=grow(SAND,5)&(kind!=WATER); c[edge]*=.80; edge=grow(GREEN,7)&(kind==FAIR); c[edge]*=1.07
    c[(np.abs(X)<3.2)&(np.abs(Dd)<3.5)]=(126,206,92); [c.__setitem__((np.abs(np.abs(X)-2.4)<.5)&(np.abs(Dd+2.6)<.5),(255,255,255))]
    im=Image.fromarray(np.clip(c,0,255).astype('u1')).resize((256,1024),Image.BOX).convert('RGBA'); open(f'{OUT}/golf{q}.tex','wb').write(struct.pack('<HH',256,1024)+im.tobytes()); im.save(f'build/golf{q}.png')
    # trees keep off the fairway, the water and the way to the green
    T=[]; tries=0
    while len(T)<nt and tries<9000:
        tries+=1; x,d=R.uniform(-57,57),R.uniform(4,L-z0-3); i,j=int((d+z0)/L*TH),int((x+60)/120*TW)
        if kind[i,j] not in (ROUGH,DEEP) or (kind[i,j]==ROUGH and R.rand()>.22) or abs(x-np.interp(d,ds,cx))<fw+7 or np.hypot(x-cup[0],d-cup[1])<21 or any(np.hypot(x-t[0],d+t[1])<4.5 for t in T): continue
        T.append((x,-d,R.uniform(6,11),float(R.randint(2))))
    b=struct.pack('<3i3f',par,len(way),len(T),L,cup[0],-cup[1])+b''.join(struct.pack('<2f',x,-d) for x,d in way)+b''.join(struct.pack('<4f',*t) for t in T)+h.astype('<f4').tobytes()+kind[2::4,2::4].tobytes(); open(f'{OUT}/golf{q}.bin','wb').write(b)
    print(q+1,par,'len',round(np.hypot(*cup)),'h',round(h.min(),1),round(h.max(),1),'trees',len(T))
o=Image.new('RGB',(9*132,512)); [o.paste(Image.open(f'build/golf{i}.png').convert('RGB').resize((128,512)),(i*132,0)) for i in range(9)]; o.save('build/golf.png')
