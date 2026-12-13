#pragma once
// The proposal as a desk-sized calculating machine. All stamps, leads, gears,
// contact strips, prices and names live in the same space as the camera.
namespace edit {
const M ivory(0xfff4dc,0,.55,.025,2),ink(0x081f26),tang(0xff5822,.08,.25,.08),
  metal(0xf5b25d,.87,.2,0,3),shell(0x214349,.37,.3),bottom(0x09151a,.36,.68),
  teal(0x007e78,.24,.24,.04),silver(0x9bada9,.83,.25,0,3),amber(0xff9d3a,0,.26,.28),
  shine(0x78f5db,.13,.25,.28),snow(0xfff8e4,0,.45,.15),russet(0x8a391b,.68,.33);
const V X(1,0,0),Y(0,1,0),Z(0,0,1);
void label(string s,V p,double h,M m=ink){text(s,p+Z*.007,X,Y,h,m);}
void stage(size_t a,V d,double s=1,double angle=0,double pitch=0){
 auto dir=[&](V p){return rz(rx(p,pitch),angle);};
 for(;a<faces.size();a++){
  auto&f=faces[a];f.a=d+dir(f.a)*s;f.b=d+dir(f.b)*s;f.c=d+dir(f.c)*s;
  f.n=dir(f.n);f.l=dir(f.l);f.k=dir(f.k);
 }
}
void frame(V p,V size,double r,M m){
 double w=size.x*.5,h=size.y*.5;
 r=min({w*.6,h*.6,r});
 vector<V> pts;
 for(int i=0;i<4;i++)for(int k=0;k<=4;k++){
  double a=.5*PI*(i+k*.25);
  pts.push_back(V((i==0||i==3?1:-1)*(w-r)+r*cos(a),(i<2?1:-1)*(h-r)+r*sin(a),0));
 }
 for(int i=0;i<20;i++){
  V a=pts[i]+p,b=pts[(i+1)%20]+p,z=Z*(.5*size.z);
  tri(p+z,a+z,b+z,m);tri(p-z,a-z,b-z,m);quad(a+z,b+z,b-z,a-z,m);
 }
}
void washer(V p,double r,double a){
 cyl(p,p+Z*r*.26,r,metal,20);cyl(p+Z*r*.26,p+Z*r*.35,r*.78,silver);
 obox(p+Z*r*.36,rz(X*r*.68,a),rz(Y*r*.112,a),Z*.005,bottom);
}
void gear(V p,double r,double a){
 const M metal(0xbf8141,.82,.28,0,3);
 cyl(p-Z*.12,p,r,russet,36);
 for(int k=0;k<32;k++){
  double b=2*PI*k/32+a;
  obox(p+rz(X*r,b)-Z*.06,rz(X*r*.095,b),rz(Y*r*.05,b),Z*.068,metal);
 }
 cyl(p,p+Z*.02,r*.975,metal,36);cyl(p+Z*.02,p+Z*.043,r*.89,bottom,36);
 for(int k=0;k<7;k++){
  double b=a+k*PI*2/7;obox(p+rz(X*r*.52,b)+Z*.037,rz(X*r*.393,b),rz(Y*r*.07,b),Z*.029,metal);
 }
 washer(p+Z*.055,r*.24,a);
}
void bed(double t){
 box({0,0,-1.12},{38,38,.46},bottom);
 for(int s:{-1,1}){
  for(int i=0;i<5;i++) {
   double y=(4-i*2.1);
   gear({s*(5.2+i%2*.62),y,-.71},1,s*(i%2?-1.:1.)*t*.5);
   for(int k=0;k<5;k++){
    double j=(i*5+k)*.125;
    box({s*(6.5+j),.1,-.65},{.051,17,.05},k%3==1?silver:russet);
    box({0,s*(4+j),-.62},{10,.031,.05},k%3==1?silver:russet);
   }
  }
  for(int k=0;k<12;k++){
   double y=(k-5.5)*.59;
   cyl({-5,y,-.68},{5,y,-.68},.079,k%4?bottom:metal);
  }
  frame({0,s*3.9,-.34},{12,.4,.4},.1,ink);
  box({0,s*3.86,-.124},{11,.048,.04},metal);
  for(int i=-5;i<=5;i++)washer({i*1.,s*3.97,-.125},.061,1.7*i);
 }
}
void look(V p,double width,bool P,double incline=.24,double yaw=0,double focal=16){
 double h=P?width/.5625:width*.5625;
 double d=max(focal,h*.95);
 V v=rz(rx(Z*d,incline),yaw);
 camera(p+v,p,atan(h*.5/d)*360/PI);
}
void key(V p,int s,double t){
 bool buyer=s<0;
 frame(p-Z*.31,{3.35,3.94,.47},.16,ink);
 frame(p-Z*.078,{3.32,3.9,.14},.15,metal);
 frame(p,{3.24,3.82,.08},.134,buyer?ivory:tang);
 V c=p+Z*.04;
 M fg=buyer?ink:snow;
 label(buyer?"BUYER":"PROPOSED",c+Y*1.275,.265,fg);
 label(buyer?"B":"C",c-Y*.015,1.625,fg);
 label("P7   /   REV",c-Y*1.285,.177,fg);
 for(int k:{-1,1}){
  box(c+Y*k*.99,{2.75,.018,.005},fg);
  washer(c+X*s*1.362+Y*1.611*k,.056,.4*k);
 }
 for(int k=-5;k<=5;k++){
   V v=p-X*s*1.72+Y*k*.287-Z*.23;
   frame(v,{.33,.168,.222},.043,metal);box(v+Z*.12,{.22,.048,.018},russet);
 }
 for(int i=0;i<4;i++){
  box(p+X*s*3+Y*(i-1.5)*.82-Z*.45,{3,.22,.07},metal);
 }
}
void fracture(double t,bool P,bool alt){
 double in=smooth(0,alt?.58:1.23,t),snap=smooth(1.92,2.24,t),settle=smooth(2.25,2.58,t);
 bed(t*.28+snap*.9);
 for(int s:{-1,1}){
  double gap=mix(5.86,1.902,in)+snap*.68-.132*settle;
  size_t a=faces.size();key({},s,t);
  stage(a,{s*gap,.06*s*snap,.34*(1-in)+s*.18*snap},1,.06*s*snap,.09*s*snap);
  for(int j=0;j<8;j++)cyl({s*7.,(j-3.5)*.47,-.51},{s*1.9,(j-3.5)*.47,-.51},.095,silver);
 }
 for(int i=0;i<29;i++){
  double y=(i-14)*.243;
  box({0,y,-.415},{.12,.175,.073},abs(i-14)<snap*16?tang:bottom);
 }
 double w=(P?9.75:12.8)+(1-in)*(alt?-4.:2.)-1.*smooth(1,1.92,t)+1.02*snap-.7*smooth(2.25,4.2,t);
 look({0,0,-.05},w,P,.8-.52*in+.06*snap,(1-in)*(alt?-.25:.28)-.04*settle);
}
void plant(double t,V p,double k,double angle=0){
 #ifdef HAVE_FOUNDRY
 size_t a=faces.size();
 foundry::world(t);stage(a,p,k,angle);
 #endif
}
void price(double t,bool P,bool alt){
 double in=smooth(0,1.15,t),flip=smooth(2.03,2.52,t),track=smooth(3.6,5.55,t);
 bed(t*.4+flip*.75);
 for(int i:{-1,1,0}){
  double x=i*(5.02+in*6.85);
  V c={x,1.85-in*1.08,-.28+(i==0?in*.73:0)};
  frame(c-Z*.17,{4.98,3.36,.32},.19,i==0?metal:ink);
  if(i!=0){frame(c+Z*.03,{4.8,3.22,.09},.1,shell);
    for(int k=0;k<=(i<0?0:1);k++){
     V e=c+Y*(k*1.4-.69);
     box(e+Z*.29,{4.36,1.22,.47},silver);
     for(int j=0;j<15;j++)box(e+X*(j-7)*.28+Z*.55,{.16,1.13,.072},ink);
    }
  }else plant(t,c+Z*.093,.455);
  if(i!=0 && in>.49)continue;
  frame(c-Y*1.63+Z*.15,{3.87,.705,.153},.08,i==0?tang:ink);
  label(i<0?"SINGLE CREW":(i==0?"PARTNER":"STAGED"),c-Y*1.63+Z*.229,.271,snow);
 }
 V row={0,-2,.31};
 for(int s:{-1,1}){
   V p=row+X*s*3.022;
   frame(p,{1.22,1.48,.36},.114,metal);
   frame(p+Z*.177,{1.1,1.369,.063},.07,s<0?ivory:tang);
   label(s<0?"B":"C",p+Z*.21,.741,s<0?ink:snow);
   for(int j=-2;j<=2;j++)box(p-X*s*.635+Y*j*.237,{.22,.13,.12},metal);
   cyl(p-X*s*.713,row,.074,silver);
 }
 // A flipping quote plate. The two revision contacts never join.
 for(int k:{0,1}){
  double a=(flip-k)*PI;
  size_t ix=faces.size();
  frame({0,0,.048},{3.95,1.46,.115},.143,metal);
  frame({0,0,.107},{3.8,1.334,.025},.111,bottom);
  label(k?"710":"760",{0,0,.121},.964,snow);
  stage(ix,row,1,0,a);
 }
 double w=mix(P?17.65:19.5,P?8.98:14.75,in)-track*(P?.26:1.24);
 look({0,mix(.3,-.25,in),.41},w,P,.52-.29*in+.068*track,(alt?-.23:.31)*(1-in)-.04*track);
}
void fact(double t,bool P,bool alt){
 double nest=smooth(.01,.99,t),b=smooth(.96,1.95,t),c=smooth(1.93,2.94,t),
        a=smooth(3.75,4.47,t),end=smooth(4.56,6.97,t);
 bed(t*.26+c*.4);
 frame({0,0,-.48},{10.1,6.15,.425},.135,shell);
 for(int i:{-1,1}){
  for(int j:{-1,1})washer({i*4.73,j*2.737,-.25},.139,.34);
  for(int j=-14;j<=14;j++)box({i*4.725,j*.162,-.253},{.18,.033,.021},j%4?silver:metal);
 }
 for(int i=-1;i<=1;i++){
  double d=i<0?nest:i==0?b:c;
  V p={i*2.91,1.24+(1-d)*(i?8.5:9.38),-.074+(1-d)*(i?1.:2.75)};
  frame({i*2.91,1.24,-.239},{2.88,2.24,.046},.091,bottom);
  for(int u=-2;u<=2;u++){
   box({i*2.91+u*.42,0,-.187},{.11,1.82,.08},metal);
   box({i*2.91+u*.42,-.18,-.132},{.067,d*.416,.027},d==1?shine:ink);
  }
  frame(p,{2.778,2.066,.359},.115,metal);
  frame(p+Z*.17,{2.67,1.955,.049},.064,ivory);
  label(i<0?"ENTITY / CIK":i==0?"AS OF":"UNIT",p+Y*.51+Z*.2,.204,ink);
  label(i<0?"0001046179":i==0?"31 DEC 2025":"TWD",p-Y*.22+Z*.2,i==1?.55:.287,ink);
  box(p+Z*.2+Y*.211,{2.24,.038,.01},teal);
 }
 V p={0,-1.4,.16};
 for(int k:{0,1}){
  size_t ix=faces.size();
  frame({0,0,.137},{8.65,2.038,.259},.13,metal);
  frame({0,0,.267},{8.53,1.92,.038},.087,k?teal:ink);
  label(k?"0.01%   /   ASSUMPTION":"CONSOLIDATED ASSETS",{0,.494,.289},.227,ivory);
  label(k?"TWD 793,284,250":"7,932,842,500,000",{0,-.27,.289},.567,snow);
  stage(ix,p+Z*(1-c)*(-.38),1,0,(a-k)*PI);
 }
 look({0,-.06-end*.36,.15},(P?11.5:15.91)+.97*(1-c)-end*.68,P,.15+.48*(1-nest)+.11*end,mix(alt?.4:-.24,.03,b)-end*.06);
}
// Recorded alternatives occupy the three tracks under the actual landscape.
// Shaped end stops distinguish blocked from the open socket and closed circle.
void tracks(V c,string plan,string reason,int state,double slide=0,double lift=0,double travel=0){
 frame(c-Z*.296,{9.23,1.36,.332},.162,ink);
 for(int s:{-1,1}){
  box(c+Y*s*.567-Z*.115,{8.7,.045,.045},metal);
  cyl(c-X*.65+Y*s*.32-Z*.022,c+X*3.64+Y*s*.32-Z*.022,.052,metal);
 }
 V name=c-X*2.71;
 frame(name,{3.425,1.18,.258},.088,ivory);
 label(plan,name+Z*.132,min(.35,2.88/width(plan,1)),ink);
 V e=c+X*(1.16-.45*slide)+Z*lift+Y*travel;
 frame(e,{3.72,1.078,.278},.105,state>0?teal:state==0?shell:tang);
 label(reason,e+Z*.14,min(.353,3.27/width(reason,1)),snow);
 for(int i=-2;i<=2;i++)box(e+X*1.941+Y*i*.176,{.28,.09,.125},metal);
 V node=c+X*3.79;
 if(state<0){
  frame(node,{1.073,1.134,.49},.085,tang);
  for(int s:{1,-1})obox(node+Z*.259,rz(X*.454,.785*s),rz(Y*.071,.785*s),Z*.035,snow);
 }else{
  cyl(node-Z*.158,node+Z*.195,.569,metal,44);
  cyl(node+Z*.195,node+Z*.236,.505,state==0?bottom:teal,44);
  if(!state)label("?",node+Z*.24,.633,amber);
  else{
   vector<V> points={node+Z*.265-X*.31,node+Z*.265-X*.082-Y*.2,node+Z*.265+X*.302+Y*.255};
   tube(points,.077,shine,10);ball(points[1],.08,shine);
  }
 }
}
void gate(double t,bool P,bool alt){
 double reveal=smooth(.20,1.68,t),focus=smooth(2.29,3.36,t),out=smooth(3.81,4.41,t),
 enter=smooth(4.41,5.19,t),dock=smooth(5.14,5.36,t),select=smooth(5.72,7.31,t);
 bed(t*.31+reveal+select);
 for(int s:{-1,1}){
  for(int i:{-1,1}){
   V p=V(s*4.904,i*2.78,-.761);
   cyl(p,p+Z*(1.086+reveal*.69),.156,metal);
   washer(p+Z*(1.086+reveal*.69),.133,t);
  }
 }
 for(int i:{1,-1,0}){
  V p=Y*(i*1.82*(1+select*(P?5.42:1.94)))+X*(i*select*1.04)+Z*(i==0?.95*select:.016*select);
  if(i)tracks(p,i>0?"ONE CREW":"STAGED",i>0?"750 > 720 MIN":"16 FEB / LATE",-1);
  else {
   double high=out-enter;
   double flight=9*(enter>0?enter-1:out);
   tracks(p,"PARTNER",enter>0?"REV  C":"REV  B",dock>.85?1:0,1-dock,high*4.38,flight);

  }
 }
 if(reveal<1){
  double shift=reveal*(P?17.:11.);
  plant(t,{0,shift,.67+sin(reveal*PI)*1.68},1);
 }
 double w=P?12.69:16.05;
 look({0,.97*(1-reveal)-select*.134,.14},w-1.46*focus-(P?.19:3.41)*select,P,.21+.6*(1-reveal)+.48*select,.36*(1-reveal)*(alt?-1:1)-.096*select);
}
void history(double t,bool P,bool alt){
 double undo=smooth(.77,1.95,t),open=smooth(2.06,2.47,t),reveal=smooth(5.64,7.71,t),end=smooth(7.52,8.7,t);
 bed(t*.198+undo*.7);
 for(int i:{-1,0}){
  bool old=i<0,withdraw=!old&&open>.51;
  V p={0,old?2.36*reveal:-1.81*reveal,(old?-.46:.36)+reveal*(old?.58:.145)};
  size_t j=faces.size();
  frame({0,0,-.52},{9.908,4.08,.157},.21,metal);
  frame({0,0,-.41},{9.78,4.,.11},.195,old?ivory:shell);
  tracks({0,.99,0},"WATER",withdraw?"CHECK DATE":"10 FEB",withdraw?0:1,old?0:undo);
  tracks({0,-.59,0},"BUYER", "REV  C",1);
  for(int s:{-1,1})box({s*3.188,-1.62,-.27},{2.632,.042,.018},metal);
  label(old?"14 DEC   /   FILED":"20 DEC   /   REVIEW",{0,-1.63,-.28},.242,old?ink:ivory);
  stage(j,p,1,(old?.035:-.025)*reveal);
 }
 if(undo<1){
  V e={1.02+undo*14.8,1.+1.85*undo,.67+.78*undo};
  size_t i=faces.size();
  frame({0,0,0},{3.96,1.43,.128},.12,ivory);
  box({-1.749,0,.065},{.28,1.307,.044},tang);
  label("EXTENSION",{.108,.284,.069},.184,ink);
  label("10 FEB",{.108,-.195,.069},.4,ink);
  stage(i,e,1,-undo*.11,.246*undo);
 }
 double w=mix(P?11.38:12.91,P?11.91:21.16,reveal)-end*.4;
 look({0,.5*(1-open)+.3*reveal,.16},w,P,.51-.291*open+.16*reveal,(alt?.25:-.21)*(1-open)+.056*reveal);
}
void endmark(double t,bool P){
 // The three registration strokes of the proposal close into a folded W.
 double lock=smooth(.04,.91,t),d=smooth(.97,4.4,t);
 box({0,0,-.286},{36,33,.46},bottom);
 double k=P?.88:1.;
 for(int i=0;i<4;i++){
  double j=smooth(i*.081,i*.081+.58,t);
  V p={(i-1.5)*(.54+6*(1-j)),1.45/k+(1-j)*(i%2?1.:-1.),.112};
  V h={.27,(i%2?1:-1)*(.63-.27*(i==1||i==2)),0};
  if(i==1||i==2)p.y-=.27;
  obox(p,h,X*.156,Z*.094,i==1||i==3?metal:ivory);
 }
 look({0,0,0},P?6.64:10.95-d*.28,P,.138-.109*lock);
}
void shot(int id,double t,bool P,bool alt){
 switch(id){
  case 0:fracture(t,P,alt);break;
  case 1:price(t,P,alt);break;
  case 2:fact(t,P,alt);break;
  case 3:gate(t,P,alt);break;
  case 4:history(t,P,alt);break;
  case 5:endmark(t,P);break;
 }
}
}
