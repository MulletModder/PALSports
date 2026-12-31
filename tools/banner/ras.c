// draws the PALs that host mode "banner" wrote down, one layer each: colour and distance, seen from the HOME Menu's place
#include <stdio.h>
#include <stdlib.h>
#include <math.h>
#include <string.h>
typedef struct{float x,y,z,u,v,c[4];int t,fl;}V;static struct{int w,h;unsigned char*p;}tx[256];
int main(int c,char**a){ // cap tex out W H S(px per unit at z=0) camY camD cy
  FILE*f=fopen(a[2],"rb");int n=0,h[2];while(n<256&&fread(h,4,2,f)==2){tx[n].w=h[0];tx[n].h=h[1];tx[n].p=malloc(h[0]*h[1]*4+4);if(fread(tx[n].p,1,h[0]*h[1]*4,f)!=(size_t)h[0]*h[1]*4)return 1;n++;}fclose(f);
  int W=atoi(a[4]),H=atoi(a[5]);float S=atof(a[6]),CY=atof(a[7]),D=atof(a[8]);f=fopen(a[1],"rb");FILE*o=fopen(a[3],"wb");float*rgb=0,*z=0,*al=0;V t[3];int got=0,have=0;
  for(;;){V v;int e=fread(&v,44,1,f)!=1;if(e||v.t==-1){if(have){fwrite(rgb,4,W*H*3,o);fwrite(al,4,W*H,o);fwrite(z,4,W*H,o);}if(e)break;have=1;got=0;rgb=realloc(rgb,W*H*12);z=realloc(z,W*H*4);al=realloc(al,W*H*4);memset(rgb,0,W*H*12);memset(al,0,W*H*4);for(int i=0;i<W*H;i++)z[i]=-1e9;continue;}
    t[got++]=v;if(got<3)continue;got=0;float X[3],Y[3],I[3];for(int k=0;k<3;k++){float w=(D-t[k].z)/D;X[k]=W/2.f+t[k].x*S/w;Y[k]=H/2.f-(t[k].y-CY)*S/w;I[k]=1/w;}
    float A=(X[1]-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(Y[1]-Y[0]);if(fabsf(A)<1e-6f)continue;int fl=t[0].fl;if((fl&16)&&A>0)continue;
    int x0=floorf(fminf(X[0],fminf(X[1],X[2]))),x1=ceilf(fmaxf(X[0],fmaxf(X[1],X[2]))),y0=floorf(fminf(Y[0],fminf(Y[1],Y[2]))),y1=ceilf(fmaxf(Y[0],fmaxf(Y[1],Y[2])));if(x0<0)x0=0;if(y0<0)y0=0;if(x1>W-1)x1=W-1;if(y1>H-1)y1=H-1;
    for(int y=y0;y<=y1;y++)for(int x=x0;x<=x1;x++){float px=x+.5f,py=y+.5f,b1=((px-X[0])*(Y[2]-Y[0])-(X[2]-X[0])*(py-Y[0]))/A,b2=((X[1]-X[0])*(py-Y[0])-(px-X[0])*(Y[1]-Y[0]))/A,b0=1-b1-b2;if(b0<0||b1<0||b2<0)continue;
      float iw=b0*I[0]+b1*I[1]+b2*I[2];int k=y*W+x;float zz=D-D/iw;if(!(fl&4)&&zz<z[k]-1e-4f)continue;b0*=I[0]/iw;b1*=I[1]/iw;b2*=I[2]/iw;float u=b0*t[0].u+b1*t[1].u+b2*t[2].u,vv=b0*t[0].v+b1*t[1].v+b2*t[2].v;
      if(v.t<0||v.t>=n)continue;int tw=tx[v.t].w,th=tx[v.t].h;u=u*tw-.5f;vv=vv*th-.5f;int iu=floorf(u),iv=floorf(vv);float fu=u-iu,fv=vv-iv,q[4];
      for(int j=0;j<4;j++){float s=0;for(int m=0;m<4;m++){int xx=((iu+(m&1))%tw+tw)%tw,yy=((iv+(m>>1))%th+th)%th;s+=((m&1)?fu:1-fu)*((m>>1)?fv:1-fv)*tx[v.t].p[(yy*tw+xx)*4+j];}q[j]=s/255*(b0*t[0].c[j]+b1*t[1].c[j]+b2*t[2].c[j]);}
      float aa=(fl&1)?fmaxf(0,fminf(1,q[3])):1;if(aa<.01f)continue;for(int j=0;j<3;j++){float s=fminf(1,q[j]);rgb[k*3+j]=(fl&8)?fminf(1,rgb[k*3+j]+s*aa):rgb[k*3+j]*(1-aa)+s*aa;}if(!(fl&8))al[k]=al[k]+(1-al[k])*aa;if(!(fl&2))z[k]=zz;}}
  fclose(o);return 0;}
