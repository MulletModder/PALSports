#!/usr/bin/env python3
"""The 3D HOME Menu banner. Run from the main folder, after building the PC version:
     FRESH=1 build/host banner && python3 tools/banner/make.py build cia/banner.cgfx
   Six PALs doing sports, each a relief (real distances) with its own piece of the picture, and the logo with thick letters above.
   template.cgfx is the file bannertool itself makes: only its corners, its order of corners, its picture and the numbers that describe them change."""
import sys,os,struct,subprocess
import numpy as np
from PIL import Image
B,OUT=sys.argv[1:3];HERE=os.path.dirname(os.path.abspath(__file__))
P=72;SS=4;S=P*SS;W,H=int(6.4*S)//4*4,int(3.0*S)//4*4;CY=1.15;D=12.2
SC=4.4;FLOOR=-7.35;ORDER=(4,3,5,1,2,0);TW,TH=512,256
subprocess.check_call(['gcc','-O3','-ffast-math','-o',B+'/ras',HERE+'/ras.c','-lm']);subprocess.check_call([B+'/ras',B+'/banner.cap',B+'/banner.tex',B+'/lay.bin',str(W),str(H),str(S),str(CY),str(D)])
raw=np.memmap(B+'/lay.bin',np.float32,'r')
atlas=np.zeros((TH,TW,4),np.float32);shelf=[0,0,0]
def put(img):
    h,w=img.shape[:2]
    if shelf[0]+w+2>TW: shelf[1]+=shelf[2];shelf[0]=shelf[2]=0
    x,y=shelf[0]+1,shelf[1]+1;assert y+h+1<=TH,('atlas full',x,y,w,h);atlas[y:y+h,x:x+w]=img;shelf[0]+=w+2;shelf[2]=max(shelf[2],h+2);return x,y
def spread(img,n=8):   # colour runs on under the clear edge, so the edge never turns dark
    c=img[...,:3]*img[...,3:];a=img[...,3].copy();known=a>.02;o=np.where(known[...,None],c/np.maximum(a,.02)[...,None],0)
    for _ in range(n):
        s=np.zeros_like(o);k=np.zeros(a.shape)
        for dy,dx in((0,1),(0,-1),(1,0),(-1,0)): 
            m=np.roll(known,(dy,dx),(0,1));s+=np.roll(o,(dy,dx),(0,1))*m[...,None];k+=m
        new=~known&(k>0);o[new]=s[new]/k[new][...,None];known|=new
    return np.dstack([o,a])
V=[];I=[]
def mesh(pos,uv,cells):
    b=len(V);V.extend([*p,*t] for p,t in zip(pos,uv))
    for a,c,d,e in cells: I.extend((b+a,b+c,b+d,b+c,b+e,b+d))   # anticlockwise from the front, like the template
imgs={}
for i in range(6):
    o=i*W*H*5;rgb=np.array(raw[o:o+W*H*3]).reshape(H,W,3);a=np.array(raw[o+W*H*3:o+W*H*4]).reshape(H,W);z=np.array(raw[o+W*H*4:o+W*H*5]).reshape(H,W)
    ys,xs=np.where(a>.02);x0,x1,y0,y1=xs.min()//SS,xs.max()//SS+1,ys.min()//SS,ys.max()//SS+1
    assert x0>0 and y0>0 and x1<W//SS and y1<H//SS,('cut off',i,x0,x1,y0,y1)
    f=lambda q:q[y0*SS:y1*SS,x0*SS:x1*SS]
    w,h=x1-x0,y1-y0;bx=lambda q:q.reshape(h,SS,w,SS,-1).mean((1,3))
    A=bx(f(a));C=bx(f(rgb)*f(a)[...,None])/np.maximum(A,1e-4);imgs[i]=(x0,y0,w,h,spread(np.dstack([C,A[...,0]])),f(a),f(z))
small=imgs.copy();place={}
logo=Image.open(HERE+'/../../'+'tools/banner/logo.png').convert('RGBA');lw=346;lh=round(lw*logo.size[1]/logo.size[0]);L=np.asarray(logo.resize((lw,lh),Image.LANCZOS),np.float32)/255
place['logo']=put(spread(L));hw,hh=160,round(160*lh/lw);K=np.asarray(logo.resize((hw,hh),Image.LANCZOS),np.float32)/255
back=np.zeros((hh,hw,4),np.float32);back[...,:3]=(.05,.20,.42);back[...,3]=np.clip(K[...,3]*1.15,0,1);place['back']=None
x=lw+4;yy=1;atlas[yy:yy+hh,TW-hw-1:TW-1]=back;place['back']=(TW-hw-1,yy)
gy,gx=np.mgrid[0:24,0:48];r=np.hypot((gx-23.5)/23,(gy-11.5)/11);sh=np.zeros((24,48,4),np.float32);sh[...,3]=np.clip((1-r)*1.6,0,1)*.42;assert hh+26<lh+2;atlas[hh+3:hh+27,TW-60:TW-12]=sh;place['shade']=(TW-60,hh+3)
shelf[:]=[0,lh+2,0]
uvof=lambda x,y:(x/TW,1-y/TH)
def quad(cx,y,z,w,d,pl,pw,ph):   # a shadow on the floor
    x,yy=pl;mesh([(cx-w,y,z+d),(cx+w,y,z+d),(cx-w,y,z-d),(cx+w,y,z-d)],[uvof(x,yy+ph),uvof(x+pw,yy+ph),uvof(x,yy),uvof(x+pw,yy)],[(0,1,2,3)])
feet={0:(0,1.35,.42),1:(-1.12,.55,.36),2:(1.36,.45,.34),3:(-2.08,-.75,.33),4:(2.28,-.70,.33),5:(-.54,-1.25,.33)}
for i in ORDER: quad(feet[i][0]*SC,FLOOR,feet[i][1]*SC,feet[i][2]*SC,feet[i][2]*SC*.75,place['shade'],48,24)
G=6
for i in ORDER:
    x0,y0,w,h,img,a,z=imgs[i];px,py=put(img);nx,ny=-(-w//G),-(-h//G);zz=np.full((ny+1,nx+1),np.nan);cov=a>.5
    for r in range(ny+1):
        for c in range(nx+1):
            for q in(1,2,4):
                ya,yb=max(0,(r*G-q)*SS),(r*G+q)*SS;xa,xb=max(0,(c*G-q)*SS),(c*G+q)*SS;m=cov[ya:yb,xa:xb]
                if m.any(): zz[r,c]=np.median(z[ya:yb,xa:xb][m]);break
    ok=~np.isnan(zz);g=np.where(ok,zz,0)
    for _ in range(nx+ny):
        if ok.all():break
        p=np.pad(g,1);k=np.pad(ok,1);s=sum(np.roll(p*k,d,(0,1)) for d in((0,1),(0,-1),(1,0),(-1,0)))[1:-1,1:-1];n=sum(np.roll(k.astype(int),d,(0,1)) for d in((0,1),(0,-1),(1,0),(-1,0)))[1:-1,1:-1];new=~ok&(n>0);g[new]=s[new]/n[new];ok|=new
    pos=[];uv=[]
    for r in range(ny+1):
        for c in range(nx+1):
            tx,ty=min(c*G,w),min(r*G,h);q=(D-g[r,c])/D;X=((x0+tx)*SS-W/2)/S*q;Y=CY+(H/2-(y0+ty)*SS)/S*q;pos.append((X*SC,Y*SC+FLOOR,g[r,c]*SC));uv.append(uvof(px+tx,py+ty))
    A=img[...,3];mesh(pos,uv,[(r*(nx+1)+nx+1+c,r*(nx+1)+nx+2+c,r*(nx+1)+c,r*(nx+1)+c+1) for r in range(ny) for c in range(nx) if A[r*G:(r+1)*G,c*G:(c+1)*G].max()>.02])
LW,LH=22.6,22.6*lh/lw;LY=3.75
def sheet(z,pl,pw,ph):
    n=16;pos=[];uv=[]
    for r in(1,0):
        for c in range(n+1): t=c/n*2-1;pos.append((t*LW/2,LY+(.5-r)*LH-.55*t*t,z-1.5*t*t+(.5-r)*-.5));uv.append(uvof(pl[0]+pw*c/n,pl[1]+ph*r))
    mesh(pos,uv,[(c,c+1,n+1+c,n+2+c) for c in range(n)])
for k in range(7): sheet(3.0+k*.17,place['back'],hw,hh)
sheet(3.0+7*.17,place['logo'],lw,lh)
V=np.array(V,'<f4');I=np.array(I,'<u2');assert len(V)<65536 and np.isfinite(V).all();n=V.shape[0]
# the picture: 4 bits a colour, with a fine dot pattern against stripes; 8x8 blocks in the chip's order, bottom row last as in the template
bay=np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16+1/32;dz=np.tile(bay,(TH//4,TW//4))[...,None]
q=np.clip(np.floor(np.clip(atlas,0,1)*15+dz),0,15).astype(np.uint16);q[...,3]=np.round(np.clip(atlas[...,3],0,1)*15);px=(q[...,0]<<12|q[...,1]<<8|q[...,2]<<4|q[...,3])
m=np.zeros(64,int)
for k in range(64): m[k]=sum(((k>>(2*b)&1)<<b)+((k>>(2*b+1)&1)<<b)*8 for b in range(3))
t=px.reshape(TH//8,8,TW//8,8).transpose(0,2,1,3).reshape(-1,64)[:,m].astype('<u2').tobytes()
d=bytearray(open(HERE+'/template.cgfx','rb').read());g=lambda o:struct.unpack_from('<I',d,o)[0]
def s(o,v): struct.pack_into('<I',d,o,v)
IM=0x14f8;assert g(0xd94)==0x80000000 and g(0x1024)==128 and g(0x1048)==128 and d[IM:IM+4]==b'IMAG' and g(0xe00+8)==0x1401 and g(0xe10)==6 and g(0xe48)==0x50 and g(0x1050)==0x10000
d=d[:IM+8];ib=I.tobytes();al=lambda k:d.extend(bytes(-len(d)%k))
io=len(d);d+=ib;al(16);vo=len(d);d+=V.tobytes();al(128);to=len(d);d+=t;al(16)
s(0x0c,len(d));s(IM+4,len(d)-IM);s(0xe08,0x1403);s(0xe10,len(ib));s(0xe14,io-0xe14);s(0xe48,V.nbytes);s(0xe4c,vo-0xe4c)
for o in(0x1024,0x1048): s(o,TH);s(o+4,TW)
s(0x1050,len(t));s(0x1054,to-0x1054)
lo,hi=V[:,:3].min(0),V[:,:3].max(0);print('corners',n,'triangles',len(I)//3,'from',lo,'to',hi,'bytes',len(d));assert len(d)<=0x80000
struct.pack_into('<3f',d,0xd98,*((lo+hi)/2));struct.pack_into('<3f',d,0xdc8,*(hi-lo));open(OUT,'wb').write(d)
Image.fromarray((np.clip(atlas,0,1)*255).astype('uint8'),'RGBA').save(B+'/banner_atlas.png')
