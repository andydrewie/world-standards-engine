#pragma once
// LINE-07 — modular scale model in X-east Y-north Z-up stage coordinates.
// All shapes and movement are constructed for these shots. No imported models.
// See README.md for the photographic and interpretation boundary.
namespace foundry {
using P=V;
inline const M
  ink(0x09272d,.48,.28), rail(0x365055,.68,.31,0,3),
  steel(0x93a5a0,.68,.34,0,3), slate(0x234049,.45,.32),
  stone(0x6c7770,.03,.52,0,4), chalk(0xddd7c0,.09,.58,0,2),
  cream(0xf6ebd3,.23,.38), ivory(0xeee4c5,.12,.43,0,2),
  copper(0xe59a51,.75,.24,0,3), brass(0xffc77b,.6,.27,0,3),
  oxide(0xb44c2c,.55,.38), red(0xf45c22,.14,.23), carbon(0x142329,.5,.28),
  glass(0x20616b,.84,.18), lagoon(0x14888a,.63,.18),
  teal(0x095567,.68,.20), glint(0x97ede2,.34,.23,.16),
  lit(0xffce7d,.1,.36,.7), pearl(0xfffbeb,.08,.39,.22),
  silicon(0x293650,.88,.19), amber(0xff7c29,.08,.21,.36);
inline void cube(double x,double y,double z,double w,double d,double h,M m){
  box({x,y,z},{w,d,h},m);
}
inline void rod(P a,P b,double r,M m,int s=8){cyl(a,b,r,m,s);}
inline void drum(double x,double y,double z,double r,double h,M m,int s=16){
  cyl({x,y,z-h*.5},{x,y,z+h*.5},r,m,s);
}
inline void ring(double x,double y,double z,double r,double bore,M m,int n) {
  vector<V> path;
  for(int i=0;i<=n;i++)path.push_back({x+r*cos(2*PI*i/n),y+r*sin(2*PI*i/n),z});
  tube(path,bore,m,5);
}
inline void stripe(P p,double w,double h,bool flat=false) {
  // A single traveling code for the dossier. An editorial prop, not a shipment ID.
  box(p, flat ? P(w,h,.014) : P(w,.014,h),red);
  V up=flat?V(0,1,0):V(0,0,1);
  text("LINE-07",p+(flat?P(0,0,.01):P(0,-.01,0)),{1,0,0},up,
       min(h*.58,w*.84/width("LINE-07",1)),pearl);
}
struct Shop {
  double time;
  bool fine;
  // Two-tone chip reference and carrier. The outer metal and machine shoe
  // move independently so the change from feed to pickup reads in a short cut.
  void die(double x,double y, double z,double r,double turn,bool macro){
    P p{x,y,z};
    int seg=macro?80:24;
    auto level=[&](double dz,double d,double h,M mat){
      drum(x,y,z+dz,d*r,h,mat,seg);
    };
    level(-.033,1.09,.05,ink);
    level(-.011,1.045,.013,copper);
    level(.001,1,.014,silicon);
    level(.009,.956,.004,brass);
    const int n=macro?5:4;
    const double size=r*.933/(n+.43);
    auto pos=[&](double u,double v,double dz){return p+rz({u,v,dz},turn);};
    auto decal=[&](P p,double s,double t,double u,double v,M m){
      V a=rz({size,0,0},turn),b=rz({0,size,0},turn);
      obox(p+a*s+b*t,a*(u*.5),b*(v*.5),{0,0,.00075},m);
    };
    for(int i=-n;i<=n;i++)for(int j=-n;j<=n;j++){
      if(hypot(abs(i)+.5,abs(j)+.5)*size>r*.955)continue;
      P q=pos(i*size,j*size,.012);
      if (macro && i==0 && j==0 && time>=.925) continue;
      int seed=abs(43*i+19*j);
      decal(q,0,0,.947,.947,seed%4==1?teal:seed%4==2?glass:silicon);
      if(!macro)continue;
      q=q+P(0,0,.0016);
      decal(q,-.11,-.06,.45,.45,seed%3==0?steel:ink);
      decal(q,.223,.24,.28,.113,copper);
      decal(q,.233,-.127,.14,.38,seed%2?rail:copper);
      decal(q,-.196,.265,.31,.08,brass);
      // Fine etched borders, contacts and routing.
      auto trace=[&](double ax,double ay,double bx,double by,M m){
        P a=pos((i+ax)*size,(j+ay)*size,.01465);
        P b=pos((i+bx)*size,(j+by)*size,.01465);
        V u=unit(b-a),d=cross({0,0,1},u)*.00085;
        quad(a+d,b+d,b-d,a-d,m);
      };
      trace(-.395,.391,.411,.391,copper);
      trace(.411,.391,.411,-.41,brass);
      trace(-.397,-.363,.24,-.363,brass);
      for(int l=0;l<5;l++){
        const double x0=-.30+l*.089;
        trace(x0,-.417,x0,-.342,copper);
        trace(-.42,x0,-.351,x0,steel);
        trace(x0,-.226,x0,-.115,seed%2?steel:oxide);
      }
    }
    if(macro){
      for(int j=0;j<60;j++){
        double phi=turn+2*PI*j/60;
        P a=p+rz({1.08*r,0,-.007},phi);
        P b=p+rz({1.04*r,0,-.007},phi);
        rod(a,b,j%5?.001:.002,copper,4);
      }
    }
  }
  void picker(bool macro){
    double a=smooth(.03,.51,time)-smooth(1.26,1.84,time);
    double b=smooth(.46,.897,time)-smooth(.93,1.22,time);
    double x=.263-.813*a, y=-.18, tip=.735-.169*b;
    if(macro && time>=.925){
      const double angle=.79-.79*smooth(1.13,1.62,time);
      V ax=rz({1,0,0},angle),ay=rz({0,1,0},angle);
      // A single tile lifts clear. A bare gold pad is left on the carrier.
      obox({x,y,tip-.004},ax*.033,ay*.033,{0,0,.004},silicon);
      obox({x,y,tip-.009},ax*.033,ay*.033,{0,0,.003},brass);
      obox({x,y,tip-.013},ax*.031,ay*.031,{0,0,.002},teal);
    }
    // Rotor settles before the tool contacts the die.
    cube(-.55,-.18,.308,1.03,.9,.37,chalk);
    cube(-.55,-.18,.479,1.07,.91,.026,steel);
    cube(-.55,-.65,.317,1.02,.029,.208,ink);
    stripe({-.55,-.678,.317},.62,.125);
    for(int i:{-1,1}){
      cube(-.55+i*.427,-.668,.32,.109,.021,.161,slate);
      for(int j=0;j<3;j++)cube(-.55+i*.427,-.684,.28+.039*j,.064,.013,.014,steel);
    }
    die(-.55,-.18,.546,.39,.19+.60*smooth(-.28,.48,time),macro);
    for(int j=0;j<2;j++){
      cube(-.205,.439+j*.208,1.191,2.10,.105,.122,rail);
      cube(-.205,.433+j*.208,1.257,2.10,.076,.019,steel);
      rod({-1.25,.373+j*.208,1.20},{.837,.373+j*.208,1.20},.026,copper,10);
    }
    // Cantilever dolly with suspended guide assembly.
    cube(x,.202,1.308,.236,1.02,.102,cream);
    cube(x-.124,.188,1.316,.019,.967,.041,red);
    cube(x+.124,.188,1.316,.019,.967,.041,red);
    cube(x,.171,1.377,.117,.777,.031,rail);
    cube(x,.63,1.401,.27,.235,.106,slate);
    for(int j=0;j<5;j++){
      cube(x,.56+.03*j,1.465,.217,.018,.034,steel);
    }
    int n=macro?40:12;
    drum(x,y,1.318,.154,.182,ink,n);
    drum(x,y,1.39,.158,.032,brass,n);
    drum(x,y,1.425,.13,.033,steel,n);
    drum(x,y,1.182,.122,.223,cream,n);
    drum(x,y,1.122,.126,.056,red,n);
    drum(x,y,1.064,.115,.064,ink,n);
    drum(x,y,1.025,.121,.024,copper,n);
    drum(x,y,.999,.107,.032,rail,n);
    cyl({x,y,.985},{x,y,tip+.187},.078,steel,n);
    drum(x,y,tip+.223,.092,.08,ink,n);
    drum(x,y,tip+.192,.096,.016,brass,n);
    cone({x,y,tip+.072},{x,y,tip+.185},.032,.085,copper,n);
    drum(x,y,tip+.052,.028,.07,ink,n);
    cube(x,y,tip+.013,.042,.042,.022,rail);
    for(int j=0;j<3;j++){
      drum(x,y,tip+.13+j*.022,.066+j*.012,.008,oxide,n);
    }
    tube({{x,y,1.43},{x,y,1.52},{x,.13,1.63},{x,.45,1.62},{x,.63,1.54},{x,.63,1.46}},.026,carbon,9);
    tube({{x-.08,y,1.425},{x-.08,y,1.492},{x-.08,.13,1.61},{x-.08,.45,1.60},{x-.08,.63,1.516},{x-.08,.63,1.45}},.016,steel,8);
  }
  // Operators stand on the dry side of the guard rails. Helmet + two bands.
  void operatorModel(P anchor,double turn,double scale,int gesture){
    auto at=[&](double x,double y,double z){return anchor+rz({x*scale,y*scale,z*scale},turn);};
    auto bar=[&](P p,double u,double v,double w,M m){
      obox(p,rz({u*scale*.5,0,0},turn),rz({0,v*scale*.5,0},turn),{0,0,w*scale*.5},m);};
    auto limb=[&](P p,P q,double ra,double rb,M m){cone(p,q,ra*scale,rb*scale,m,7);};
    M suit=gesture==2?rail:ivory;
    M vest=gesture==1?red:gesture==2?copper:cream;
    for(int s:{-1,1}){
      V ankle=at(s*.074,s*.05,.078),knee=at(s*.070,s*.03-.026,.288),hip=at(s*.063,0,.498);
      bar(at(s*.074,s*.05-.023,.046),.096,.164,.09,carbon);
      limb(ankle,knee,.046,.059,suit);
      limb(knee,hip,.060,.073,suit);
      limb(mix(knee,ankle,.68),mix(knee,ankle,.80),.055,.054,vest);
    }
    limb(at(0,0,.46),at(0,0,.69),.105,.131,vest);
    limb(at(0,0,.69),at(0,0,.765),.132,.087,vest);
    for(double v:{.53,.61})limb(at(0,0,v),at(0,0,v+.025),.121,.124,pearl);
    limb(at(0,0,.46),at(0,0,.51),.106,.115,ink);
    limb(at(0,0,.73),at(0,0,.815),.05,.06,suit);
    ball(at(0,-.008,.862),.089*scale,cream,9);
    bar(at(0,-.078,.856),.143,.057,.074,ink);
    limb(at(0,-.012,.889),at(0,-.012,.92),.116,.105,vest);
    limb(at(0,-.007,.917),at(0,-.007,.978),.108,.083,vest);
    bar(at(0,-.006,.978),.045,.153,.016,vest);
    for(int s:{-1,1}){
      double k=gesture&&s==1?smooth(.16,1.05,time)*.163:0;
      P u=at(s*.125,0,.693),v=at(s*.166,-.064-k*.29,.56+k*.67);
      P wrist=at(s*.099,-.177-k*.3,.597+k);
      limb(u,v,.054,.042,suit);
      limb(v,wrist,.044,.041,suit);
      ball(wrist,.045*scale,carbon,7);
    }
    bar(at(0,-.194,.593),.237,.03,.14,rail);
    bar(at(0,-.211,.594),.198,.01,.106,steel);
  }
  void switchgear(double x,double y){
    cube(x,y,.16,.63,.87,.166,slate);
    cube(x,y,.452,.552,.76,.53,ink);
    for(int s:{-1,1}){
      for(int n=0;n<11;n++)cube(x+s*.271,y-.307+n*.0614,.468,.066,.024,.422,steel);
      for(int n=0;n<9;n++)cube(x-.222+n*.0555,y+s*.38,.468,.022,.047,.431,rail);
    }
    cube(x,y,.739,.602,.821,.068,steel);
    for(int i:{-1,0,1}){
      double a=i*.213+y;
      drum(x,a,.856,.046,.173,copper,6);
      for(int j=0;j<3;j++) drum(x,a,.83+j*.038,.076-j*.01,.022,ivory,8);
      rod({x,a,.931},{x-.24,a,.981},.012,brass,6);
    }
  }
  void tower(double x,double y){
    const int bands=5;
    for(int i=0;i<4;i++){
      double phi=PI/4+i*PI/2,theta=phi+PI/2;
      auto node=[&](double p,int step){
        double a=step*1./bands;
        return P(x,y,.14+a*2.15)+rz({.426-.291*a,0,0},p);
      };
      P foot=node(phi,0);
      cube(foot.x,foot.y,.122,.193,.193,.228,chalk);
      rod(foot,node(phi,bands),.025,rail,6);
      for(int j=0;j<bands;j++){
        rod(node(phi,j),node(theta,j),.016,steel,4);
        rod(node(phi,j),node(theta,j+1),.013,rail,4);
        rod(node(phi,j+1),node(theta,j),.013,rail,4);
      }
      rod(node(phi,bands),{x,y,2.593},.021,steel,5);
    }
    for(int i=0;i<2;i++){
      const double h=1.632+i*.497, half=.669-i*.183;
      cube(x,y,h,half*2,.093,.075,i==0?rail:red);
      for(int s:{-1,1}){
        rod({x+s*half,y,h},{x,y,h+.375},.018,steel,5);
        double X=x+(half-.066)*s;
        drum(X,y,h-.13,.023,.266,copper,6);
        for(int n=0;n<4;n++) drum(X,y,h-.054-n*.049,.046,.024,cream,7);
      }
    }
  }
  void utility(){
    cube(-3.667,.211,.041,2.148,3.91,.073,stone);
    tower(-3.926,-1.07);
    tower(-3.926,1.701);
    for(int i=0;i<2;i++)for(int s:{-1,1}){
      double h=1.632+i*.497-.247,x=-3.926+(.603-i*.183)*s;
      vector<V> arc;
      for(int j=0;j<=10;j++){
        double u=j*.1;
        arc.push_back({x,-1.07+u*2.771,h-.113*4*u*(1-u)});
      }
      tube(arc,.013,oxide,5);
    }
    switchgear(-3.067,-.400);
    switchgear(-3.067,.646);
    for(int j=0;j<3;j++){
      // Incoming feeders, looping down into the switchgear.
      double y=-.612+j*.213;
      tube({{-3.323,y,1.283},{-3.353,y,1.116},{-3.307,y,.981}},.011,oxide,6);
    }
    for(double z:{.27,.324,.378})
      tube({{-2.787,-.329,z},{-2.609,-.329,z},{-2.609,-.329,.091},{-2.506,-.329,.091}},.019,copper,6);
    // Outer service panel and field review.
    cube(-3.066,-1.418,.406,.55,.32,.708,ivory);
    cube(-3.066,-1.581,.489,.464,.047,.39,ink);
    stripe({-3.066,-1.621,.758},.491,.111);
    for(int i=0;i<4;i++){
      cube(-3.211+i*.096,-1.612,.537,.063,.024,.13,steel);
      cube(-3.211+i*.096,-1.628,.42,.052,.01,.028,i==3?amber:glint);
    }
    rod({-3.31,-1.32,.59},{-3.31,-.831,.59},.032,copper);
    for(int i=0;i<=9;i++)cube(-4.65+.147*i,-1.984,.059,.109,.037,.031,brass);
    for(int i=0;i<=7;i++)cube(-4.583+.422*i,-2.45,.055,.214,.034,.015,ivory);
    operatorModel({-3.128,-1.866,.034},3.62,.55,2);
    operatorModel({-3.655,-1.823,.034},1.994,.524,1);
  }
  void fan(double x,double y,double h){
    drum(x,y,h-.044,.332,.135,ink,20);
    drum(x,y,h+.006,.292,.043,steel,20);
    drum(x,y,h+.03,.263,.022,carbon,18);
    for(int j=0;j<6;j++){
      double a=PI*j/3+time*3.3;
      P p{x,y,h+.063};
      obox(p+rz({.149,0,0},a),rz({.091,0,0},a),rz({0,.024,.009},a),rz({0,-.002,.006},a),copper);
    }
    drum(x,y,h+.074,.073,.059,cream,10);
    for(int i=-2;i<=2;i++){
      const double yoff=.092*i,span=sqrt(.277*.277-yoff*yoff);
      rod({x-span,y+yoff,h+.12},{x+span,y+yoff,h+.12},.008,rail,5);
    }
  }
  void factory(bool closeup){
    // Raised clean room, lit service corridor and suspended carriers.
    cube(-.30,.051,.072,4.46,2.952,.119,rail);
    cube(-.30,.051,.156,4.362,2.89,.065,chalk);
    for(int i=0;i<=16;i++)cube(-2.42+i*.262,.07,.189,.006,2.758,.004,steel);
    for(int i=0;i<=10;i++)cube(-.32,-1.342+.266*i,.189,4.264,.006,.004,steel);
    for(int i=0;i<2;i++)cube(-.396,-.884+.08*i,.194,3.906,.026,.005,i?ink:red);
    cube(-.30,1.291,.839,4.39,.324,1.383,slate);
    for(int i=0;i<12;i++){
      const double x=-2.28+i*.36;
      cube(x,1.103,.923,.33,.054,.543,glass);
      cube(x,1.072,1.156,.29,.026,.041,i%3==0?pearl:lit);
      cube(x,1.096,.48,.328,.059,.318,cream);
      cube(x,1.105,1.36,.331,.07,.213,chalk);
    }
    cube(-.307,1.003,1.451,4.293,.154,.065,copper);
    cube(-.307,1.067,.628,4.304,.057,.044,copper);
    for(double x:{-2.369,-1.303,.947,1.78}){
      cube(x,.93,.946,.083,.076,1.571,cream);
      cube(x,.924,.266,.166,.146,.142,rail);
      cube(x,.969,1.539,.191,.164,.086,copper);
    }
    cube(-.306,.929,1.728,4.326,.132,.137,ivory);
    for(int n=0;n<2;n++){
      double y=.948-.203*n,z=1.861+n*.089;
      rod({-2.405,y,z},{1.782,y,z},.047,n?rail:copper);
      for(int j=0;j<9;j++){
        double x=-2.385+.51*j;
        rod({x,y,z},{x+.044,y,z},.056,steel,7);
      }
    }
    // Projection rails stop behind the pick-and-place line.
    for(int side:{0,1}){
      double x=side?1.69:-2.233;
      cube(x,.18,1.597,.098,1.53,.081,rail);
      cube(x,-.503,.94,.068,.084,1.423,ivory);
      rod({x,-.52,1.331},{x,-.143,1.596},.032,copper,6);
    }
    // Three-bay inline transport. Each pocket rides its own pallet.
    cube(.71,-.149,.338,1.389,.446,.241,slate);
    for(double y:{-.378,.085})cube(.71,y,.488,1.415,.048,.106,cream);
    cube(.133,-.155,.462,.26,.355,.014,ink);
    for(int i=4;i<21;i++){
      const double x=.0666*i+.04;
      rod({x,-.355,.484},{x,.061,.484},.0289,steel,8);
    }
    for(int j=0;j<3;j++){
      // The new pallet rises through the feed slot while the tile is lifting.
      double travel=-.26+fmod(.627*j+.352*time+.414,1.881);
      if(travel>1.475||travel<.001)continue;
      const double x=max(travel,.119), lift=.164*(smooth(.001,.119,travel)-1.);
      cube(x,-.155,.541+lift,.293,.335,.059,copper);
      cube(x,-.155,.58+lift,.221,.259,.03,silicon);
      for(int i=0;i<3;i++)cube(x,-.237+.081*i,.598+lift,.182,.043,.009,teal);
    }
    for(double x:{-1.952,-1.491,1.482}){
      cube(x,.014,.671,.384,.899,.931,ivory);
      cube(x,-.429,.768,.354,.056,.331,rail);
      cube(x,-.459,.789,.292,.026,.216,glass);
      cube(x,-.47,.884,.251,.017,.017,lit);
      for(int i=0;i<4;i++)cube(x,-.451,.334+.039*i,.284,.053,.019,slate);
      for(int i=0;i<5;i++)cube(x,-.204+i*.132,1.152,.316,.068,.032,steel);
      cube(x,.512,1.277,.216,.264,.312,stone);
      drum(x-.116,-.236,1.205,.029,.137,rail,7);
      drum(x-.116,-.236,1.288,.036,.061,amber,7);
    }
    picker(closeup);
    if(closeup)return;
    for(int s:{0,1}){
      operatorModel({s?1.261:-1.602,-.998,.19},s?3.886:2.68,.455,1-s);
    }
    for(double x:{-2.369,1.824})cube(x,-1.101,.445,.089,.089,.52,ivory);
    cube(-.275,-1.381,.366,4.28,.043,.385,ink);
    cube(-.275,-1.381,.584,4.32,.064,.053,copper);
    stripe({-.28,-1.409,.366},1.14,.208);
    for(double x:{-1.591,1.039}){
      cube(x,-1.402,.364,1.38,.023,.264,rail);
      for(int n=0;n<10;n++)cube(x-.588+n*.131,-1.43,.364,.023,.089,.19,steel);
    }
  }
// Circular clarifiers. The gilt truss and surface comb form a rotating bridge.
void basin(float x, float y, float a) {
  const int side=fine ? 56:28;
  drum(x,y,.206,.83,.348,slate,side);
  drum(x,y,.382,.824,.154,chalk,side);
  drum(x,y,.467,.848,.084,cream,side);
  drum(x,y,.516,.786,.035,ink,side);
  drum(x,y,.536,.746,.022,lagoon,side);
  drum(x,y,.549,.710,.009,teal,side);
  drum(x,y,.553,.693,.009,lagoon,side);
  if(fine){
    // Faceted water surface. Highlights trail the rotating bridge.
    for(int j=0;j<26;j++){
      double start=2.41*j+.39*a, ext=.18+.05*sin(4.*j), r=.242+.36*(.5+.5*sin(2.71*j));
      auto point=[&](double u,double v){return P(x+v*cos(u),y+v*sin(u),.56);};
      for(int k=0;k<5;k++){
        double u0=start+ext*k/5, u1=u0+.2*ext;
        quad(point(u0,r),point(u1,r),point(u1,r+.009),point(u0,r+.009),j%5?teal:glint);
      }
    }
  }
  drum(x,y,.563,.115,.212,steel,side/2);
  drum(x,y,.684,.179,.034,copper,side/2);
  drum(x,y,.736,.116,.078,cream,side/2);
  auto pt=[&](float s,float h,float o=0)->P{
    return {x+s*cosf(a)-o*sinf(a),y+s*sinf(a)+o*cosf(a),h};
  };
  for(int s : {-1,1}){
    float dy=.059*s;
    rod(pt(-.81,.63,dy),pt(.81,.63,dy),.014,rail,5);
    rod(pt(-.81,.705,dy),pt(.81,.705,dy),.008,copper,5);
    for(int i=-3;i<=3;i++)
      rod(pt(i*.252,.63,dy),pt(i*.252,.705,dy),.007,copper,4);
    rod(pt(s*.72,.571,0),pt(s*.14,.571,0),.017,cream,6);
    rod(pt(s*.68,.571,0),pt(s*.68,.63,0),.02,rail,5);
  }
  for (int i=0;i<(fine?19:8);i++){
    float t=i*6.283185f/(fine?19:8);
    float ax=x+.818*cosf(t),ay=y+.818*sinf(t);
    rod({ax,ay,.489},{ax,ay,.585},.008,copper,4);
  }
  ring(x,y,.583,.818,.008,copper,side);
  if(fine){
    for(int i=0;i<18;i++){
      float phi=i*2.29f+.11*a,r=.305+.225*sinf(i*3.42f);
      if (r<.192)continue;
      P p={x+r*cosf(phi),y+r*sinf(phi),.57};
      rod(p,p+P{-.044f*sinf(phi),.044f*cosf(phi),0},.0045,glint,4);
    }
  }
}
void treatment(){
  cube(3.33,0,.053,2.88,3.84,.101,stone);
  for(int i:{-1,1}) basin(3.12f,.934f*i,i*time*.55f+.31f);
  for(int n=0;n<5;n++){
    float y=(n-2)*.64f;
    drum(4.437,y,.525,.225,.92,steel,16);
    drum(4.437,y,.64,.235,.62,cream,16);
    drum(4.437,y,.97,.242,.068,ink,16);
    drum(4.437,y,1.02,.204,.063,ivory,16);
    rod({4.437,y,1.03},{4.437,y,1.181},.055,copper,8);
    for(float h:{.376f,.884f})
      drum(4.437,y,h,.239,.038,copper,16);
    rod({4.437,y,.183},{4.07,y,.183},.046,rail,8);
  }
  rod({4.437,-1.3,1.175},{4.437,1.3,1.175},.049,copper,10);
  rod({4.065,-1.54,.183},{4.065,1.54,.183},.052,rail,8);
  for(float y:{-1.28f,1.28f})
    rod({4.065,y,.183},{3.75,y,.183},.05,copper,8);
  // Feed and return pass under the extraction gallery.
  for(int i=0;i<2;i++){
    float y=-.155+i*.201;
    rod({1.50f,y,.366},{2.24f,y,.366},.064,copper,10);
    for(int n=0;n<4;n++){
      float x=1.65f+n*.17f;
      rod({x,y,.366},{x+.032f,y,.366},.077,rail,8);
    }
    cube(2.14,y,.29,.17,.12,.30,ivory);
    tube({{2.24,y,.366},{2.311,y,.366},{2.816,.52*(i?1:-1),.366}},.063,rail,8);
    rod({2.233,y,.366},{2.282,y,.366},.076,copper,8);
  }
}
  void reservoir(){
    // Rear technical terrace and chimney-free heat exchangers.
    for(int i=0;i<6;i++){
      const double x=-2.221+i*.85;
      double h=1.15+(i%3)*.176;
      cube(x,2.293,.5*h,.814,1.263,h,ivory);
      cube(x,2.293,h+.016,.853,1.301,.078,slate);
      fan(x,2.367,h+.1);
      for(int j=0;j<4;j++)cube(x,1.901+.655*(j/2),h+.052+(j%2)*.048,.78,.021,.035,steel);
      for(int n=0;n<5;n++)cube(x,1.657,h-.248+n*.046,.707,.032,.02,rail);
    }
    for(int i=0;i<3;i++){
      double x=2.8+i*.718;
      drum(x,2.654,.58,.314,1.082,cream,17);
      drum(x,2.654,.97,.323,.109,red,16);
      drum(x,2.654,1.094,.341,.071,rail,16);
      drum(x,2.654,1.148,.185,.064,steel,12);
    }
  }
  void tug(double x,double y,double lift=0){
    auto cube=[&](double x,double y,double z,double w,double d,double h,M m){
      foundry::cube(x,y,z+lift,w,d,h,m);};
    auto rod=[&](P a,P b,double r,M m){V h{0,0,lift};foundry::rod(a+h,b+h,r,m);};
    cube(x,y,.181,.94,.381,.099,slate);
    cube(x+.341,y,.316,.26,.37,.241,red);
    cube(x+.354,y,.379,.271,.386,.092,glass);
    cube(x+.327,y,.446,.277,.374,.052,cream);
    cube(x+.488,y,.234,.052,.38,.074,cream);
    cube(x-.163,y,.337,.56,.354,.246,copper);
    for(int s:{-1,1}){
      for(double dx:{-.372,-.204,.27}){
        rod({x+dx,y+.16*s,.16},{x+dx,y+.205*s,.16},.081,ink);
        rod({x+dx,y+.164*s,.16},{x+dx,y+.219*s,.16},.038,steel);
      }
    }
    for(int i=0;i<6;i++){
      cube(x-.4+i*.091,y,.353,.029,.364,.207,cream);
    }
  }
  void landscape(bool closeup,int focus){
    cube(0,0,-.09,9.96,6.76,.19,slate);
    cube(0,0,-.175,9.97,6.773,.049,copper);
    cube(0,0,-.214,10,6.79,.06,ink);
    if(focus==0){factory(closeup);return;}
    cube(0,.57,.020,9.75,5.321,.028,stone);
    for(int j=0;j<2;j++){
      double y=-3.193+j*1.106;
      cube(0,y,.045,9.816,.022,.03,brass);
      cube(0,y-.032,.042,9.816,.017,.03,pearl);
    }
    for(int i=0;i<32;i++)cube(-4.744+.304*i,-2.655,.046,.171,.024,.018,ivory);
    double x=mix(-4.16,4.186,smooth(.02,9.91,time));
    tug(x,-2.937,-.073);
    if(focus==3||focus==4) treatment();
    if(focus!=3)utility();
    factory(false);
    reservoir();
  }
  void freight(P p,M m,double angle=0,bool rib=true){
    auto b=[&](V q,V s,M c){
      obox(p+rz(q,angle),rz({s.x*.5,0,0},angle),rz({0,s.y*.5,0},angle),{0,0,s.z*.5},c);
    };
    b({0,0,.134},{.594,.246,.254},m);
    if(!rib)return;
    for(int j=0;j<8;j++)b({-.263+.075*j,0,.137},{.026,.262,.225},m);
    b({.291,0,.135},{.03,.25,.247},steel);
    for(double y:{-.116,.116})b({0,y,.259},{.596,.028,.014},m);
  }
  void gantry(double x,double shift,bool far){
    double y=1.658;
    M paint=far?steel:red;
    for(int i:{-1,1}){
      double a=x+i*.376;
      for(int j:{-1,1}){
        double b=y+j*.611;
        cube(a,b,.497,.186,.368,.16,rail);
        cube(a,b,1.322,.106,.122,1.56,paint);
        rod({a,b,.684},{a,y+j*.102,2.092},.036,ivory,6);
      }
      cube(a,y,.716,.123,1.39,.09,paint);
      cube(a,-.15,2.226,.086,5.532,.168,paint);
      cube(a,-.15,2.349,.073,5.508,.086,steel);
      rod({a,y-1.488,2.324},{a,y,3.564},.021,rail,6);
      rod({a,y+1.032,2.324},{a,y,3.564},.021,rail,6);
      rod({a,y-4.33,2.324},{a,y,3.564},.018,rail,6);
      rod({a,y-.528,2.264},{a,y,3.589},.063,ivory,6);
      rod({a,y+.528,2.264},{a,y,3.589},.063,ivory,6);
    }
    cube(x,y,3.604,.96,.128,.132,paint);
    cube(x,y,2.234,.913,.138,.188,paint);
    cube(x,2.309,2.581,.696,.701,.413,ivory);
    cube(x,2.309,2.789,.73,.715,.066,slate);
    cube(x,1.96,2.599,.636,.018,.083,glass);
    cube(x,-2.899,2.239,.894,.105,.165,paint);
    double carriage=mix(.966,-.178,smooth(.04,1.62,time+shift));
    cube(x,carriage,2.118,.865,.417,.161,ink);
    double h=1.633-smooth(.21,1.86,time+shift)*.628;
    for(int k:{-1,1})for(int j:{-1,1}) {
      rod({x+.282*k,carriage-.12*j,2.139},{x+.269*k,carriage-.108*j,h},.013,rail,4);
    }
    cube(x,carriage,h,.632,.326,.117,copper);
    freight({x,carriage,h-.322},far?ink:ivory);
  }
  void port(){
    cube(0,-3.51,-.172,24,10,.284,teal);
    for(int i=0;i<195;i++){
      double x=7.8*sin(i*48.7214)+time*.21,y=-.284-6.22*(.5+.5*sin(i*348.3812));
      double dx=.14+abs(.22*sin(i*9.7));
      P p{x,y,-.026};
      tri(p+P(-dx,.086,0),p+P(0,-.012,.012),p+P(dx,-.081,0),
          i%3==0?lagoon:glass);
    }
    cube(0,4.282,.156,19,7.766,.371,stone);
    cube(0,.435,.363,19,.144,.089,cream);
    for(int j=0;j<27;j++){
      double x=-8.94+.671*j;
      cube(x,.364,.158,.226,.089,.323,ink);
      cube(x,.473,.414,.226,.144,.023,red);
    }
    for(double y:{1.049,2.239})cube(0,y,.386,18.8,.093,.08,steel);
    gantry(-.119,0,false);
    gantry(-4.356,.904,true);
    gantry(3.858,-.633,true);
    const M c[6]={ink,red,slate,copper,ivory,oxide};
    for(int i=-10;i<=10;i++){
      for(int k=0;k<2;k++){
        int count=abs((i*11+k*7)%3)+1;
        for(int n=0;n<count;n++)
          freight({i*.683,2.989+.284*k,.347+.273*n},c[abs((7*i+k+n*11)%6)],0,false);
      }
    }
    for(int i=-5;i<6;i++){
      double h=.86+.36*sin(i);
      cube(i*1.67,4.72,.348+.5*h,1.579,1.737,h,ivory);
      cube(i*1.67,4.72,.384+h,1.646,1.80,.096,slate);
      cube(i*1.67,3.848,.183+h,1.507,.018,.147,glass);
    }
    for(int i=0;i<4;i++){
      // Quayside bollards and a compact yard vehicle.
      double x=-2.32+i*1.596;
      drum(x,.52,.476,.09,.137,ink,7);
    }
    tug(.859+time*.819,1.548,.31);
    // Ship moves clear of the loading lane. The cranes work the inside berth.
    P start{mix(-1.09,1.026,sat(time/1.60)),-2.414,0};
    double turn=-.105;
    auto q=[&](double x,double y,double z){return start+rz({x,y,z},turn);};
    auto b=[&](double x,double y,double z,double u,double v,double w,M m){
      obox(q(x,y,z),rz({.5*u,0,0},turn),rz({0,.5*v,0},turn),{0,0,.5*w},m);
    };
    // Build tapered bow, knuckle, boot stripe, exposed freeboard and deck.
    vector<pair<double,double>> ribs={{-3.364,.397},{-3.13,.628},{-2.59,.681},
      {1.763,.681},{2.316,.628},{2.811,.491},{3.171,.313},{3.462,.078}};
    for(int n=0;n<7;n++){
      auto [x1,y1]=ribs[n]; auto [x2,y2]=ribs[n+1];
      auto r=[&](double x,double y,int side,int layer){
        double h[5]={-.062,.073,.472,.523,.602};
        double d[5]={.73,.84,.96,.986,1.};
        return q(x+max(0.,x-2.)*(d[layer]-1)*1.14,side*d[layer]*y,h[layer]+.118*max(0.,x-2.));
      };
      for(int k=0;k<4;k++)for(int s:{-1,1}){
        quad(r(x1,y1,s,k),r(x2,y2,s,k),r(x2,y2,s,k+1),r(x1,y1,s,k+1),k==0?oxide:k==1?ink:k==2?ivory:slate);
      }
      quad(r(x1,y1,-1,4),r(x1,y1,1,4),r(x2,y2,1,4),r(x2,y2,-1,4),rail);
      if(n==0 || n==6){
        double x=(n==0?x1:x2),y=(n==0?y1:y2);
        quad(r(x,y,1,0),r(x,y,-1,0),r(x,y,-1,4),r(x,y,1,4),ink);
      }
    }
    // Match the order plates carried by the factory miniature.
    b(.076,-.668,.297,1.295,.061,.25,red);
    text("LINE-07",q(.076,-.703,.297),rz({1,0,0},turn),{0,0,1},.169,pearl);
    for(int n=0;n<4;n++)b(2.113+.122*n,0,.712+.017*n,.06,.367,.062,steel);
    for(int k:{-1,1}){
      for(int n=0;n<5;n++){
        double h=.704+.024*n, y=(.514-.058*n)*k;
        rod(q(2.515+.164*n,y,h),q(2.515+.164*n,y,h+.125),.012,steel,5);
        if(n>0)rod(q(2.351+.164*n,y+.058*k,h+.101),q(2.515+.164*n,y,h+.125),.013,cream,5);
      }
    }
    b(-2.422,0,1.017,.51,1.08,.831,cream);
    for(int i=0;i<4;i++)b(-2.422,0,.777+i*.164,.545,1.1,.038,rail);
    b(-2.363,0,1.429,.721,1.38,.228,ivory);
    b(-2.355,0,1.483,.753,1.42,.092,glass);
    for(int i=-2;i<=2;i++)b(-2.35+.127*i,0,1.483,.019,1.438,.116,ivory);
    rod(q(-2.342,0,1.55),q(-2.342,0,1.92),.018,copper,6);
    b(-2.342,0,1.847,.047,.376,.033,ivory);
    b(-2.982,0,1.034,.297,.544,.834,red);
    b(-2.959,0,1.453,.301,.566,.102,ink);
    for(int n=0;n<7;n++)for(int i=0;i<4;i++){
      int count=(n==6?1:n==2?3:n==1?2:3);
      for(int j=0;j<count;j++)
        freight(q(-1.708+n*.627,-.403+i*.268,.605+j*.275),c[abs(7*n+3*i+13*j)%6],turn,i==0||j==count-1);
    }
    // Reflected wake radiates from the moving hull.
    for(int s:{-1,1})for(int i=0;i<20;i++){
      double u=fmod(i*.643+time*.96,4.591);
      double x=2.866-u*1.71,y=.507+.31*sqrt(u)+.01*sin(i*4.2);
      if(y<.67)y=.68;
      tri(q(x,y*s,.004),q(x-.422,(y+.034)*s,.021),q(x-.309,(y+.095)*s,.007),i%4?lagoon:glint);
    }
  }
};
inline void world(double t) {Shop{t,false}.landscape(false,4);}
inline void shot(int id,double t,bool portrait,bool alt){
  Shop s{t,true};
  // Setup duration is local, with the approach and lift separately retimed.
  if(id==0){
    double k=sat(t/1.65);
    V eye=alt?mix({.06,-1.48,1.371},{-.28,-1.411,1.45},k):
              mix({-1.4,-1.9,2.18},{-.639,-1.231,1.24},smooth(0,1.63,t));
    double track=smooth(1.126,1.719,t);
    V look={-.52+.134*track,-.192,.585+.024*track};
    if(portrait && !alt){
      eye=mix({-1.037,-1.833,2.423},{-.562,-1.414,1.393},smooth(0,1.65,t));
      look=mix({-.437,-.193,.688},{-.536,-.212,.607},k)+V(.083*track,0,.018*track);
    }
    camera(eye,look,portrait?49:30.25);
    s.landscape(true,0);
  }else if(id==1){
    double k=sat(t/1.36);
    V eye=alt?mix({-5.82,-3.4,1.536},{-4.1,-3.74,2.322},k):
              mix({-5.96,-5.21,2.944},{-3.944,-3.755,1.602},k);
    V at=mix({-3.554,-.863,1.155},{-3.226,-1.456,.507},k);
    if(portrait && !alt){
      eye=mix({-4.285,-5.763,2.862},{-3.994,-3.73,1.649},k);
      at=mix({-3.824,-1.001,1.225},{-3.358,-1.672,.53},k);
    }else{
      at=at+V(-.13*k,-.119*k,-.075-.069*k);
    }
    camera(eye,at,portrait?43:32.1);
    s.landscape(false,1);
  }else if(id==2){
    double k=sat(t/1.60);
    V eye=alt?mix({-4.3,-10.32,3.141},{-.66,-8.385,2.833},k):
              mix({4.236,-10.141,5.234},{2.392,-9.446,4.816},k);
    V at=mix({-.298,-1.414,.953},{.563,-1.588,.911},k);
    if(portrait && !alt){
      // Position over the bow for a diagonal passage along the tall frame.
      eye=mix({6.69,-6.947,7.015},{8.06,-5.262,6.608},k);
      at=mix({-1.153,-1.765,.822},{.828,-1.657,.936},k);
    }else if(!alt){
      eye=eye+V(.468*k,-.328*k,.075);
      at=at+V(.165*k,-.021,.021);
    }
    camera(eye,at,portrait?51.6:29.8);
    s.port();
  }else if(id==3){
    double k=sat(t/2.65);
    V eye=alt?mix({1.336,-2.884,2.263},{2.02,-2.64,2.29},k):
              mix({5.477,-4.688,4.902},{3.646,-3.911,3.736},k);
    V at=mix({3.013,-.014,.394},{3.131,-.767,.502},k);
    if(portrait && !alt){
      eye=mix({4.978,-3.861,5.41},{3.284,-3.23,4.613},k);
      at=mix({3.085,-.052,.493},{3.117,-.622,.567},k);
    }
    camera(eye,at,portrait?45:34);
    s.landscape(false,3);
  }else{
    double k=sat(t*.1);
    V eye=alt?mix({-5.518,-9.14,6.172},{1.023,-8.52,6.676},k):
              mix({3.966,-9.764,6.764},{-.94,-8.664,7.274},k);
    if (portrait&& !alt)
      eye=mix({9.945,-6.575,10.45},{9.475,-4.943,9.943},k);
    camera(eye,{-.18,.007,.699},portrait?64:32.9);
    world(t);
  }
}
} // namespace foundry
