// The pictures of the achievements, made from the game's own PALs and models. tools/ach.py turns them into blue and white signs.
static void IPal(float x,float y,float s,float turn,Look*l,Pose*q){Pose p=*q;p.pos=v3(x,y,0);p.yaw=PI+turn;p.scale=s;pal(l,&p);}
static void IMod(int id,float x,float y,float z,float s,float yaw,float tilt){M4 m=mm(mt(x,y,z),mm(rx(.25f),mm(rz(tilt),mm(ry(yaw),ms(s,s,s)))));part(id,&m,WHT,1,tex[TX_WHITE],0,0,0);}
static void icon(int i){static Look l;memset(&l,0,sizeof l);l.skin=0;l.brow=7;l.msize=2;l.my=3;l.mx=2;l.nose=5;l.nsize=2;l.ny=3;l.nx=2;l.height=3;l.build=1;l.haircol=7;l.hair=3;l.name[NM_FLAGS]=1;for(int k=0;k<O_N;k++)l.out[k]=(Outfit){4,12,12,13,12,0};Pose p=pose0(v3(0,0,0),0,O_CLUB);
  #define H_(a,b,c) p.hr=v3(a,b,c)
  #define G_(a,b,c) p.hl=v3(a,b,c)
  const float Y=-.22f,Z=1.42f;Look m=l;
  switch(i){
    case 0:p.item=IT_RACKET;p.outfit=O_TENNIS;H_(.55f,.95f,-.25f);p.iz=-.75f;p.twist=.35f;p.lean=.15f;IPal(-.25f,Y,Z,.45f,&l,&p);IMod(M_BALL,-1.10f,1.75f,.2f,.17f,0,0);break;
    case 1:p.item=IT_RACKET;H_(.40f,1.50f,.0f);G_(-.35f,1.35f,-.2f);p.iz=-.35f;p.hpitch=.4f;p.air=.15f;IPal(.15f,Y-.12f,1.25f,-.4f,&l,&p);IMod(M_BALL,-1.0f,2.12f,.2f,.15f,0,0);break;
    case 2:p.item=IT_BAT;H_(.50f,1.02f,-.28f);G_(.34f,.90f,-.34f);p.iz=-.70f;p.twist=.3f;p.lean=.1f;IPal(.05f,Y,Z,.45f,&l,&p);break;
    case 3:break;
    case 4:IMod(M_PIN,-.55f,.15f,-.2f,2.6f,0,.5f);IMod(M_PIN,.0f,.55f,-.4f,2.6f,0,-.05f);IMod(M_PIN,.65f,.2f,-.2f,2.6f,0,-.6f);IMod(M_BALL,0,.22f,.5f,.50f,0,0);break;
    case 5:for(int k=0;k<3;k++)IMod(M_PIN,-.75f+k*.75f,k==1?.25f:-.05f,k==1?-.2f:.1f,k==1?5.0f:4.0f,0,0);break;
    case 6:p.item=IT_CLUB;H_(.46f,1.10f,-.25f);G_(.32f,1.0f,-.32f);p.iz=2.35f;p.twist=.35f;IPal(.30f,Y,1.3f,.35f,&l,&p);IMod(M_BALL,-1.05f,.0f,.3f,.13f,0,0);break;
    case 7:p.item=IT_GLOVES;p.outfit=O_BOXING;H_(.52f,1.42f,-.05f);G_(-.52f,1.42f,-.05f);IPal(0,Y-.1f,1.38f,0,&l,&p);break;
    case 8:p.item=IT_GLOVES;p.outfit=O_BOXING;p.asleep=true;{Pose q=p;q.pos=v3(-.75f,.50f,0);q.yaw=PI*.5f;q.scale=1.15f;q.lean=-1.5f;q.hr=v3(.40f,.5f,-.3f);q.hl=v3(-.40f,.6f,-.3f);pal(&l,&q);}break;
    case 9:p.item=IT_GLOVES;p.outfit=O_BOXING;l.top=21;l.topcol=12;H_(.42f,.62f,-.15f);G_(-.42f,.62f,-.15f);IPal(0,Y-.05f,Z,0,&l,&p);break;
    case 10:p.item=0;p.outfit=O_BASKET;H_(.34f,1.55f,-.25f);G_(-.22f,1.50f,-.25f);p.hpitch=.35f;IPal(.05f,Y-.25f,1.2f,.4f,&l,&p);IMod(M_BBALL,-.18f,2.0f,.45f,.34f,.4f,.3f);break;
    case 11:break;
    case 12:p.item=IT_CARDS;H_(.22f,.80f,-.42f);G_(-.22f,.74f,-.40f);l.glass=3;l.top=25;l.topcol=12;IPal(0,Y,Z,0,&l,&p);break;
    case 13:for(int s=0;s<3;s++)for(int k=0;k<(s==1?9:s?4:6);k++)IMod(M_CHIP,-.72f+s*.72f,.0f+k*.17f,s==1?-.3f:0,7.5f,k*.3f,0);break;
    case 14:p.item=IT_CUE;H_(.30f,.92f,-.05f);G_(-.1f,.80f,-.55f);p.iz=-1.15f;p.ix=-.2f;p.lean=.3f;IPal(.25f,Y,Z,.5f,&l,&p);IMod(M_BALL,-.98f,.05f,.3f,.24f,0,0);break;
    case 15:break;
    case 16:IMod(M_CUP,0,.05f,0,12,0,.0f);IMod(M_BALL,.35f,2.05f,0,.22f,0,0);break;
    case 17:p.item=IT_PADDLE;H_(.60f,1.02f,-.30f);p.ix=-.35f;p.iz=-.6f;p.twist=.2f;p.lean=.12f;IPal(.20f,Y,Z,.35f,&l,&p);IMod(M_BALL,-1.05f,1.95f,.2f,.13f,0,0);break;
    case 18:IMod(M_MALLET,-.2f,.55f,0,9.5f,0,0);IMod(M_PUCK,.75f,.15f,.5f,8,0,0);break;
    case 19:IMod(M_CH_K,0,-.25f,0,14.5f,0,0);break;
    case 20:break;
    case 21:break;
    case 22:{M4 g=mm(mt(0,-.25f,0),mm(ry(PI),ms(1.35f,1.35f,1.35f)));part(M_GACHA,&g,WHT,1.6f,tex[TX_WHITE],0,0,0);part(M_KNOB,&g,WHT,1,tex[TX_WHITE],0,0,0);}break;
    case 23:break;
    case 24:p.wear=0;pose_cheer(&p,.9f);l.top=21;l.topcol=12;IPal(0,Y,1.0f,0,&l,&p);IMod(M_CTOKEN,-1.0f,.2f,.2f,3.6f,0,0);IMod(M_CTOKEN,1.0f,.2f,.2f,3.6f,0,0);IMod(M_BBALL,-1.0f,1.9f,0,.24f,0,0);IMod(M_GEM,1.0f,1.95f,0,.26f,0,0);break;
    case 25:l.top=20;l.topcol=12;IPal(0,-.75f,1.35f,0,&l,&p);IMod(M_HAT4,0,-.45f,.0f,1.35f,0,0);break;
    case 26:l.top=33;l.out[O_CLUB].style=NPLAIN+2;l.eyes=0;IPal(0,Y,Z,0,&l,&p);break;
    case 27:l.glass=3;H_(.12f,.98f,-.30f);G_(-.55f,1.30f,-.1f);p.mouth=15;p.side=.1f;IPal(.05f,Y,Z,0,&l,&p);{M4 k=mm(mt(-.10f,Y-.02f,.55f),ms(1.38f,1.38f,1.38f));part(M_MICSTAND,&k,WHT,1.8f,tex[TX_WHITE],0,0,0);}break;
    case 28:p.mouth=15;H_(.45f,.95f,-.2f);IPal(-.62f,Y,1.15f,-.7f,&l,&p);m.hair=4;p.mouth=0;H_(.31f,.62f,-.08f);IPal(.62f,Y,1.15f,.7f,&m,&p);break;
    case 29:{M4 c=mm(mt(0,1.35f,0),mm(ry(.9f),ms(2.1f,2.1f,2.1f)));part(M_CAMBODY,&c,WHT,2.6f,tex[TX_WHITE],0,0,0);M4 t=mm(mt(0,-.25f,0),ms(1.25f,1.25f,1.25f));part(M_TRIPOD,&t,WHT,2.6f,tex[TX_WHITE],0,0,0);}break;
    case 30:pose_cheer(&p,.5f);H_(.45f,1.45f,-.1f);G_(-.38f,.75f,-.2f);IPal(0,Y,Z,.2f,&l,&p);break;
    case 31:l.top=21;l.topcol=12;H_(.50f,1.45f,-.1f);G_(-.50f,1.45f,-.1f);p.air=.1f;IPal(0,.10f,1.12f,0,&l,&p);IMod(M_CTOKEN,0,.0f,0,5,0,PI/2);break;
    case 32:H_(.45f,1.0f,-.3f);G_(-.45f,1.0f,-.3f);p.hpitch=.3f;IPal(0,Y-.1f,1.2f,0,&l,&p);IMod(M_BALL,-.80f,1.55f,0,.17f,0,0);IMod(M_BBALL,-.35f,2.12f,0,.22f,.4f,0);IMod(M_BALL,.35f,2.15f,0,.13f,0,0);IMod(M_PUCK,.85f,1.6f,0,2.6f,0,.4f);break;
    case 33:break;
    case 34:break;
    case 35:p.asleep=true;p.eyes=1;p.lean=.15f;p.hpitch=-.3f;H_(.2f,.60f,-.3f);G_(-.2f,.60f,-.3f);l.top=1;l.topcol=12;IPal(0,Y,Z,.35f,&l,&p);break;
    case 36:H_(.40f,1.45f,-.25f);IPal(-.70f,Y,1.15f,-.75f,&l,&p);m.hair=17;H_(.31f,.62f,-.08f);G_(-.40f,1.45f,-.25f);IPal(.70f,Y,1.15f,.75f,&m,&p);break;
    case 37:H_(.30f,1.52f,-.16f);G_(-.30f,1.52f,-.16f);IPal(0,Y-.35f,1.15f,0,&l,&p);break;
    case 38:for(int k=0;k<3;k++){Look n=l;n.hair=k==0?17:k==1?3:8;n.top=0;IPal(k==1?0:k?.78f:-.78f,k==1?-.35f:-.05f,k==1?1.15f:.95f,0,&n,&p);if(!k)gfx_2d(),app_depth=0;setcam(v3(0,1,4.2f),0,0,38*PI/180);}break;
    case 39:l.top=40;H_(.45f,1.25f,-.25f);G_(-.45f,1.25f,-.25f);IPal(0,Y,Z,.15f,&l,&p);break;
    #define HAT_(t,x,y,s,a) {M4 h=mm(mt(x,(y)-1.55f*(s),0),mm(rx(.12f),mm(ry(PI+(a)),ms(s,s,s))));hat_show(t,&h);}
    #define SUIT_(L,k,t) {L.out[O_CLUB]=(Outfit){NPLAIN+(k),12,13,12,12,0};L.top=t;L.topcol=12;}
    case 40:HAT_(15,0,.92f,2.1f,1.05f);break;
    case 41:SUIT_(l,8,0);l.hair=3;l.beard=0;l.glass=1;l.glasscol=15;H_(.42f,1.05f,-.30f);IPal(-.05f,Y,Z,.15f,&l,&p);IMod(M_CROWBAR,.62f,.55f,.7f,2.0f,PI/2,-.35f);break;
    case 42:SUIT_(l,10,0);l.beard=9;l.beardcol=0;l.brow=3;crossed(&p,0,1);IPal(0,Y+.1f,1.25f,0,&l,&p);break;
    case 43:break;
    case 44:SUIT_(l,11,41);strcpy(l.name,"P");l.beard=1;l.beardcol=0;p.wear=0;H_(.42f,1.35f,-.1f);G_(-.42f,1.35f,-.1f);IPal(0,.42f,1.05f,0,&l,&p);IMod(M_PIPE,0,-.30f,.55f,1.0f,0,0);break;
    case 45:SUIT_(l,8,0);l.hair=17;IPal(-.15f,Y-.1f,1.3f,.1f,&l,&p);break;
    case 46:HAT_(40,0,1.3f,1.9f,PI);break;
    case 47:SUIT_(l,9,7);H_(.27f,1.42f,-.22f);p.wear=0;IPal(0,Y,Z,.15f,&l,&p);break;
    case 48:case 49:{static const uint8_t HT[5]={25,42,22,24,21};int N=i==48?3:5;for(int k=N-1;k>=0;k--){Look n=l;n.top=HT[k];n.topcol=12;bool bk=N==5&&k>2;float x=N==3?(k==0?0:k==1?-.78f:.78f):(k==0?0:k==1?-.62f:k==2?.62f:k==3?-1.0f:1.0f);IPal(x,N==3?(k?.10f:-.35f):(bk?.75f:k?.12f:-.45f),N==3?(k?.88f:1.12f):(bk?.66f:k?.78f:1.0f),0,&n,&p);gfx_2d();app_depth=0;setcam(v3(0,1,4.2f),0,0,38*PI/180);}}break;
    case 50:break;
    case 51:for(int s=0;s<3;s++)for(int k=0;k<(s==1?5:3);k++)IMod(M_CHIP,-.74f+s*.74f,-.02f+k*.17f,s==1?-.1f:.1f,7.5f,k*.3f,0);HAT_(20,0,1.0f,1.9f,.2f);break;
    case 52:break;
    case 54:SUIT_(l,10,0);l.eyes=4;l.mouth=21;l.beard=9;l.beardcol=7;l.hair=24;l.haircol=7;conquer(&p,0);p.air=0;p.hr=v3(.40f,.92f,-.30f);p.yaw=PI-.30f;IPal(0,-.02f,.98f,-.30f,&l,&p);break;
    case 53:IMod(M_ROCKET,-.25f,-.15f,0,.66f,0,-.35f);break;}}
