"""A large picture of the 3D banner, three times as sharp as on the console. From the main folder, after FRESH=1 build/host banner:
     python3 tools/banner/big.py docs/banner-3d.png"""
import sys;DEST=sys.argv[1]
import re
s=open('tools/banner/make.py').read()
def R(a,b,n=1):
    global s
    assert s.count(a)>=1,a; s=s.replace(a,b)
R("P=72;SS=4","R=3;P=72*R;SS=3");R("TW,TH=512,256","TW,TH=512*R,256*R");R("lw=346;","lw=346*R;");R("hw,hh=160,round(160*lh/lw)","hw,hh=160*R,round(160*R*lh/lw)")
R("x=lw+4;","x=lw+4;")
R("np.mgrid[0:24,0:48];r=np.hypot((gx-23.5)/23,(gy-11.5)/11);sh=np.zeros((24,48,4)","np.mgrid[0:24*R,0:48*R];r=np.hypot((gx-23.5*R)/23/R,(gy-11.5*R)/11/R);sh=np.zeros((24*R,48*R,4)")
R("assert hh+26<lh+2;atlas[hh+3:hh+27,TW-60:TW-12]=sh;place['shade']=(TW-60,hh+3)","assert hh+3+24*R<lh+2;atlas[hh+3:hh+3+24*R,TW-60*R:TW-12*R]=sh;place['shade']=(TW-60*R,hh+3)")
R("place['shade'],48,24)","place['shade'],48*R,24*R)");R("G=6\n","G=6*R\n")
R("for q in(1,2,4)","for q in(R,2*R,4*R)")
s=s[:s.index("V=np.array(V,'<f4')")]+"np.savez('/tmp/big.npz',V=np.array(V,np.float32),I=np.array(I),A=np.clip(atlas,0,1))\n"
code=(s.replace("HERE=os.path.dirname(os.path.abspath(__file__))","HERE='tools/banner'"))
sys.argv=['make','build','-'];exec(code)
import numpy as np;from PIL import Image
z=np.load('/tmp/big.npz');v,ix,p=z['V'],z['I'],z['A'];h,wd=p.shape[:2]
src=open('tools/banner/check.py').read();a=src.index("T=v[ix]");e=src.index("Image.fromarray(")
sys.argv=['x'];exec(src[a:e].replace('S=3;','S=10;'))
im=Image.fromarray((np.clip(out,0,1)*255).astype('uint8'));k=10/3;im=im.crop(tuple(int(q*k) for q in(138,150,1058,610)));im.resize((1536,768),Image.LANCZOS).save(DEST,optimize=True)
