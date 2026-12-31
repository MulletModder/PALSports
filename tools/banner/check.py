#!/usr/bin/env python3
"""Reads a banner back on its own (nothing shared with make.py), checks every number and draws it: check.py FILE.cgfx OUT.png [eye shift]"""
import sys,struct
import numpy as np
from PIL import Image
d=open(sys.argv[1],'rb').read();u=lambda o:struct.unpack_from('<I',d,o)[0]
assert d[:4]==b'CGFX' and u(12)==len(d)<=0x80000
i=d.index(b'IMAG');assert i+u(i+4)==len(d)
rel=lambda o:o+u(o)
ib,isz=rel(0xe14),u(0xe10);w={0x1401:1,0x1403:2}[u(0xe08)];ix=np.frombuffer(d,{1:'u1',2:'<u2'}[w],isz//w,ib).astype(int)
vb,vsz=rel(0xe4c),u(0xe48);v=np.frombuffer(d,'<f4',vsz//4,vb).reshape(-1,5)
tex=[o for o in range(0,i,4) if d[o:o+4]==b'TXOB' and u(o+8-4+4*4)in(128,256)][0]
h,wd=u(tex+0x14),u(tex+0x18);tb,ts=rel(tex+0x44),u(tex+0x40);assert ts==h*wd*2 and (tb%128,vb%4,ib%4)==(0,0,0) and tb+ts<=len(d) and vb+vsz<=tb and ib+isz<=vb
assert ix.max()<len(v) and len(ix)%3==0 and np.isfinite(v).all() and v[:,3:].min()>=0 and v[:,3:].max()<=1
t=np.frombuffer(d,'<u2',h*wd,tb);p=np.zeros((h,wd,4),np.float32);n=0
for by in range(0,h,8):
    for bx in range(0,wd,8):
        for k in range(64):
            x=(k&1)|(k>>1&2)|(k>>2&4);y=(k>>1&1)|(k>>2&2)|(k>>3&4);c=int(t[n]);n+=1;p[by+y,bx+x]=[(c>>12)/15,(c>>8&15)/15,(c>>4&15)/15,(c&15)/15]
T=v[ix].reshape(-1,3,5);a=T[:,1]-T[:,0];b=T[:,2]-T[:,0];area=a[:,0]*b[:,1]-a[:,1]*b[:,0]
S=3;W,H=400*S,240*S;D=45.;ex=float(sys.argv[3]) if len(sys.argv)>3 else 0;K=10*S
out=np.zeros((H,W,3));yy=np.linspace(0,1,H)[:,None];out[:]=np.dstack([.93-.10*yy+0*np.zeros((H,W)),.95-.06*yy+np.zeros((H,W)),.98+np.zeros((H,W))])
q=(D-T[...,2])/D;X=W/2+(ex+(T[...,0]-ex)/q-0)*K-ex*K*0;X=W/2+((T[...,0]-ex)/q+ex)*K;Y=H/2-(T[...,1]+.5)/q*K
dr=0
for j in range(len(T)):
    x,y,z=X[j],Y[j],1/q[j];A=(x[1]-x[0])*(y[2]-y[0])-(x[2]-x[0])*(y[1]-y[0])
    if A>=0: continue      # seen from behind
    dr+=1;x0,x1,y0,y1=int(max(0,x.min())),int(min(W-1,x.max()+1)),int(max(0,y.min())),int(min(H-1,y.max()+1))
    gx,gy=np.meshgrid(np.arange(x0,x1+1)+.5,np.arange(y0,y1+1)+.5);b1=((gx-x[0])*(y[2]-y[0])-(x[2]-x[0])*(gy-y[0]))/A;b2=((x[1]-x[0])*(gy-y[0])-(gx-x[0])*(y[1]-y[0]))/A;b0=1-b1-b2;m=(b0>=0)&(b1>=0)&(b2>0)
    if not m.any(): continue
    i_=b0*z[0]+b1*z[1]+b2*z[2];U=[(b0*z[0]*T[j,0,k]+b1*z[1]*T[j,1,k]+b2*z[2]*T[j,2,k])/i_ for k in(3,4)];tx=U[0][m]*wd-.5;ty=(1-U[1][m])*h-.5;xi=np.floor(tx).astype(int);yi=np.floor(ty).astype(int);fx=(tx-xi)[:,None];fy=(ty-yi)[:,None];g=lambda a,b:p[np.clip(b,0,h-1),np.clip(a,0,wd-1)]
    c=(g(xi,yi)*(1-fx)+g(xi+1,yi)*fx)*(1-fy)+(g(xi,yi+1)*(1-fx)+g(xi+1,yi+1)*fx)*fy;r=out[y0:y1+1,x0:x1+1];r[m]=r[m]*(1-c[:,3:])+c[:,:3]*c[:,3:]
Image.fromarray((np.clip(out,0,1)*255).astype('uint8')).save(sys.argv[2]);print('ok: corners',len(v),'triangles',len(T),'drawn',dr,'picture',wd,h,'bytes',len(d))
