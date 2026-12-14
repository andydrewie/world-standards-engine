// Two original shift figures made for the LINE-07 insert. Each joint,
// molded costume part, expression and prop is built in this file.
#include "../../before/film.hpp"
namespace crew { void shift(double); }
#define shot warehouseShot
#include "station.hpp"
#undef shot

namespace crew {
using namespace foundry;
const V X{1,0,0}, Y{0,1,0}, Z{0,0,1};
const M
    dawn(0xf46926,.04,.36,.24), vest(0x05a29d,.05,.38,.15),
    enamel(0xfdf5dc,.04,.39,.23), lemon(0xffd571,.04,.48,.35),
    rubber(0x11252b,.045,.45,.07), cover(0x185262,.052,.42,.13),
    glove(0xeedec2,.075,.39,.21), eyes(0x211412,.01,.52),
    cocoa(0x452621,.05,.53,.15), ebony(0x212022,.03,.5,.08),
    porcelain(0xffb176,.025,.55,.40), sienna(0xe19058,.022,.57,.34),
    blush(0xf57551,.027,.54,.23);
template<typename F> void move(size_t n,V center,double scale,F ro){
  for(;n<faces.size();n++){
    auto& f=faces[n];
    for(V* q:{&f.a,&f.b,&f.c}) *q=center+ro(*q)*scale;
    for(V* q:{&f.n,&f.l,&f.k}) *q=ro(*q);
  }
}
// Roll the edges of the cast parts. Flat centers keep the square toy
// silhouette, rounded strips and corners catch continuous specular light.
void tile(V c,V size,double radius,M material,int n=2){
  radius=min({radius,size.x*.497,size.y*.497,size.z*.497});
  V p=size*.5-V(radius,radius,radius);
  V a=X,b=Y,d=Z;
  for(int axis=0;axis<3;axis++){
    for(int side:{-1,1}){
      auto vertex=[&](int i,int j){
        auto lane=[&](V v,int k){
          int s=k<=n?-1:1;
          V norm=v*((k-n-(s>0))*1./n);
          return pair<V,V>{v*(s*dot(p,v)),norm};
        };
        auto [u,un]=lane(a,i);auto [v,vn]=lane(b,j);
        V w=unit(un+vn+d*side);
        return pair<V,V>{c+u+v+d*(side*dot(p,d))+w*radius,w};
      };
      for(int i=0;i<=2*n;i++)for(int j=0;j<=2*n;j++){
        auto [A,N]=vertex(i,j);auto [B,O]=vertex(i+1,j);
        auto [C,P]=vertex(i+1,j+1);auto [D,Q]=vertex(i,j+1);
        triN(A,B,C,N,O,P,material);triN(A,C,D,N,P,Q,material);
      }
    }
    swap(a,b);swap(b,d);
  }
}
void bead(V c,V radii,M m){
  auto i=faces.size();
  ball({},1,m,16);
  for(;i<faces.size();i++){
    auto& f=faces[i];
    for(V* v:{&f.a,&f.b,&f.c})*v=c+V(v->x*radii.x,v->y*radii.y,v->z*radii.z);
    for(V* v:{&f.n,&f.l,&f.k})*v=unit({v->x/radii.x,v->y/radii.y,v->z/radii.z});
  }
}
void stroke(V a,V b,double r,M m){
  cyl(a,b,r,m,10);
  ball(a,r,m,10);ball(b,r,m,10);
}
void brick(V a,V b,double w,double d,double bevel,M m){
  V z=unit(b-a),x=unit(cross(z,abs(z.y)<.93?Y:X)),y=cross(z,x);
  auto i=faces.size(); tile({},{w,d,len(a-b)},bevel,m);
  move(i,(a+b)*.5,1,[&](V v){return x*v.x+y*v.y+z*v.z;});
}
void head(bool right,double t){
  M flesh=right?sienna:porcelain, hair=right?ebony:cocoa;
  M hat=right?enamel:dawn, band=right?dawn:enamel;
  tile({0,0,0},{3.87,2.97,3.04},.66,flesh,4);
  // Hair locks are separate from the head and safety equipment.
  tile({0,.90,.24},{4.04,1.61,right?2.54:3.27},.63,hair,3);
  if(!right){
    tile({-1.20,1.82,-.97},{1.49,1.94,1.72},.65,hair,3);
    ball({-1.55,2.17,-1.65},.79,hair);
  }
  for(int s:{-1,1}){
    tile({1.74*s,-.28,.55},{.47,1.88,1.69},.21,hair);
    if(!right) tile({1.80*s,.11,-.92},{.72,1.68,1.91},.32,hair,3);
    // Hearing protection and articulated headband.
    tile({s*1.99,-.04,.05},{.54,1.48,1.72},.24,rubber);
    tile({s*2.21,-.09,.03},{.47,1.29,1.48},.22,right?dawn:vest);
    tile({s*2.39,-.08,.69},{.16,.42,1.39},.07,rubber);
    cyl({s*2.4,-.09,.16},{s*2.53,-.09,.16},.214,brass,14);
    // Raised eyes, catchlights and tilted eyebrows.
    double x=.79*s;
    double nod=smooth(.32,.78,t)-smooth(.81,1.27,t);
    double glance=(right?-1:1)*(.014+.058*nod);
    x+=glance;
    bead({x,-1.489,.051-.117*nod},{.189,.082,.258},eyes);
    bead({x-.055,-1.564,.147-.117*nod},{.056,.017,.06},pearl);
    if(!right) stroke({x-.212,-1.465,.441+(.05*s)},{x+.181,-1.465,.45+(.105*s)},.058,hair);
    bead({s*1.081,-1.476,-.387},{.263,.034,.122},blush);
    if(!right) stroke({x+s*.108,-1.512,.183-.117*nod},{x+s*.238,-1.512,.258-.117*nod},.048,hair);
  }
  if(right){
    // Small round safety lenses with a nose bridge.
    for(int s:{-1,1}){
      vector<V> rim;
      for(int j=0;j<=32;j++){
        double a=j*(2*PI/32);
        rim.push_back({s*.794+.588*cos(a),-1.554,.025+.482*sin(a)});
      }
      tube(rim,.058,cover,8);
      stroke({1.39*s,-1.55,.11},{1.95*s,-.57,.11},.071,cover);
      stroke({.62*s,-1.559,.677},{1.03*s,-1.559,.692},.077,hair);
    }
    stroke({-.205,-1.558,.068},{.205,-1.558,.068},.061,cover);
  }
  // Arc mouth and a single molded dimple.
  V prev;
  for(int j=-5;j<=5;j++){
    double k=j*.2;
    V now(k*.43,-1.489,-.787+.179*k*k+(right?-.04:.022)*k);
    if(j>-5)stroke(prev,now,.061,eyes);
    prev=now;
  }
  if(!right)stroke({-.504,-1.49,-.58},{-.403,-1.49,-.598},.046,cocoa);
  // Ribbed impact helmet with a short brow, reflective band and vent slots.
  tile({0,.018,1.696},{4.19,3.55,1.98},.91,hat,4);
  tile({0,-.15,1.063},{4.59,4.02,.292},.138,hat,3);
  tile({0,-.018,1.94},{.62,3.63,1.75},.284,hat,3);
  tile({0,-1.746,1.62},{1.31,.257,.58},.12,band,3);
  for(int s:{-1,1}){
    tile({s*1.106,.056,2.148},{.21,2.754,1.127},.101,hat);
    for(int j=-1;j<=1;j++)tile({s*2.093,j*.39,1.616},{.063,.218,.138},.03,rubber,1);
  }
}
void bodice(bool right){
  M bib=right?dawn:vest, leg=right?cover:rubber;
  for(int s:{-1,1}){
    double h=s*(right?1:-1)*.269;
    size_t shoe=faces.size();
    tile({s*.855,h,1.693},{1.506,1.666,2.89},.226,leg);
    tile({s*.875,h,1.36},{1.536,1.718,.196},.073,enamel);
    tile({s*.83,h-.31,.54},{1.573,2.26,.893},.284,rubber);
    tile({s*.83,h-.31,.172},{1.637,2.34,.344},.131,cover);
    tile({s*.868,h-.638,.867},{1.251,1.376,.391},.169,leg);
    move(shoe,{.858*s,0,0},1,[&](V v){return rz(v-V(s*.858,0,0),.132*s);});
  }
  tile({0,0,4.456},{3.394,2.204,3.052},.399,bib,3);
  tile({0,0,3.077},{3.428,2.262,.426},.155,rubber);
  tile({0,-1.153,3.073},{.926,.21,.432},.085,brass);
  tile({0,-1.275,3.073},{.569,.075,.231},.03,rubber,1);
  tile({0,-1.084,3.893},{3.292,.151,.335},.074,enamel);
  tile({0,-1.167,4.58},{.115,.093,2.531},.036,rubber,1);
  for(int s:{-1,1}){
    tile({s*.944,-1.089,4.828},{.304,.104,2.159},.049,enamel);
    tile({s*.944,-1.15,4.828},{.107,.045,2.138},.021,lemon,1);
  }
  // A pocket and tab, inset collar and two-piece shoulder.
  tile({-.748,-1.167,4.755},{.863,.157,.702},.078,cover);
  tile({-.748,-1.231,4.97},{.784,.124,.178},.061,brass);
  tile({0,0,5.964},{1.995,1.89,.552},.27,rubber);
  cyl({0,0,5.99},{0,0,6.73},.741,right?sienna:porcelain,20);
}
void sleeve(V start,V hinge,V palm,bool right){
  M shell=right?cover:enamel;
  V e=unit(hinge-start),d=unit(palm-hinge);
  tile(start,{.883,1.384,1.166},.399,shell);
  brick(start-e*.25,hinge+e*.21,1.056,1.135,.237,shell);
  brick(mix(start,hinge,.33),mix(start,hinge,.608),1.112,1.18,.09,right?enamel:dawn);
  ball(hinge,.514,rubber);
  brick(hinge-d*.1,palm-d*.244,.994,1.01,.229,shell);
  brick(palm-d*.718,palm-d*.359,1.077,1.088,.10,rubber);
}
void hand(V p,bool pointing,int sign){
  tile(p,{.937,.941,.894},.257,glove);
  if(pointing){
    tile(p+V(.50,-.086,.247),{1.02,.487,.364},.17,glove);
    tile(p+V(-.167,-.11,.479),{.447,.588,.53},.201,glove);
    for(int i:{0,1})tile(p+V(.275-i*.326,-.285,-.14),{.323,.568,.651},.151,glove);
  }else{
    for(int i=-1;i<=1;i++)tile(p+V(.282*i,-.331,-.111),{.283,.451,.663},.136,glove);
    tile(p+V(-sign*.393,-.212,.204),{.446,.777,.468},.216,glove);
  }
}
void shift(double t){
  auto start=faces.size();
  double pin=smooth(.14,.812,t), lean=smooth(.55,.998,t)-smooth(1.006,1.39,t);
  for(int side:{-1,1}){
    bool right=side>0;
    V base(side*3.856,right?.121:0,0);
    auto i=faces.size();bodice(right);
    auto j=faces.size();
    head(right,t);
    double turn=(right?-.245:.203)+(right?-.332:.327)*smooth(.322,1.19,t);
    double nod=(right?.187:.211)*lean;
    move(j,{0,0,7.661+(right?.183:0)},1,[&](V p){return rz(rx(ry(p,-.042*side),nod-.121),turn);});
    V wrist(side*2.313,-.91-.122*pin,2.987+.183*pin);
    sleeve({side*1.758,0,5.356},{side*2.36,-.051,4.101},wrist,right);
    hand(wrist,false,side);
    move(i,base,1,[](V p){return p;});
  }
  // Lift the forearm outside the near edge of the card and rotate the
  // wrist only once its fingertips are in front of the printed surface.
  double lift=smooth(.07,.574,t), point=smooth(.481,.824,t);
  V wrist(-2.42+.536*point,-1.474-2.441*lift+.197*point,3.132+.498*lift+.747*point);
  sleeve({-2.094,0,5.393},{-1.924,-.661-1.052*lift,4.195-.634*lift},wrist,false);
  auto finger=faces.size();
  hand({},true,1);
  move(finger,wrist,1,[&](V q){return ry(q,1.533*(1-point));});
  V grip(1.795,-3.074,4.351+.162*pin);
  sleeve({2.065,.124,5.36},{1.52,-1.341,4.021},grip,true);
  hand(grip,false,-1);
  auto pad=faces.size();
  tile({},{3.441,.39,2.873},.18,rubber);
  tile({0,-.209,0},{3.12,.083,2.551},.04,ivory);
  tile({0,-.255,.765},{3.152,.07,1.008},.03,dawn);
  text("LINE-07",{0,-.311,.779},X,Z,.49,pearl);
  // A clock on the shift card links the crew to the later hours condition.
  cyl({-.83,-.253,-.458},{-.83,-.29,-.458},.636,cover,32);
  cyl({-.83,-.292,-.458},{-.83,-.31,-.458},.528,enamel,32);
  stroke({-.83,-.352,-.458},{-.83,-.352,-.106},.065,ink);
  stroke({-.83,-.352,-.458},{-.569,-.352,-.609},.065,ink);
  for(double z:{-.07,-.497,-.91}){
    tile({.723,-.262,z},{1.233,.052,.156},.026,cover,1);
  }
  move(pad,{0,-2.989,4.773+.162*pin},1,[&](V v){return ry(rx(v,-.24),.111*(1-pin));});
  // A clearly bounded inspection platform outside the machinery lane.
  tile({0,0,-.382},{26,6.16,.763},.18,rail);
  for(int s:{-1,1}){
    tile({0,s*2.804,.001},{25.87,.182,.042},.019,brass);
    for(int j=0;j<5;j++){
      tile({s*(7.94+j*1.03),0,0},{.515,5.189,.034},.012,steel,1);
    }
    for(int j=-4;j<=4;j++)tile({2.644*j,s*3.08,-.375},{1.32,.074,.403},.029,lemon,1);
  }
  move(start,{-3.393,-2.017,.105},.088,[](V v){return v;});
}
}
namespace foundry {
inline void shot(int id,double t,bool portrait,bool alt){
  if(id!=1)throw runtime_error("This insert contains only GRID.");
  double k=1-pow(1-sat(t/1.42),2.5);
  V eye=mix(V(-4.858,-5.277,2.26),V(-3.523,-4.155,1.046),k);
  V at=mix(V(-3.667,-1.238,.733),V(-3.391,-2.165,.578),k);
  double fov=mix(35.,33.54,k);
  if(portrait){
    eye=mix(V(-4.116,-5.533,2.482),V(-3.536,-4.18,1.183),k);
    at=mix(V(-3.61,-1.524,.956),V(-3.391,-2.121,.569),k);
    fov=mix(51.,56.,k);
  }
  camera(eye,at,fov);
  Shop{t,true}.landscape(false,1);
}
}
#define NO_NIB
#define NO_TERRAIN
#define NO_FOUNDRY
#define HAVE_FOUNDRY
#define NO_EDIT
#include "../../before/render.cpp"
