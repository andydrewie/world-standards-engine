// WSE | Adhesive, study for a decision (2026) — original procedural 3D photography
// Millimetres, +Z up, perspective-correct software scan conversion. Build and operate via box.py.
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdlib>
#include <cstdio>
#include <iostream>
#include <vector>
using namespace std;
namespace box {
constexpr float PI = 3.14159265359f;
float sat(float x) {return clamp(x, 0.f, 1.f);}
float sm(float a,float b,float x) { x=sat((x-a)/(b-a)); return x*x*(3-2*x); }
float smoother(float a,float b,float x) { x=sat((x-a)/(b-a)); return x*x*x*(10+x*(6*x-15)); }
float sq(float x) { return x*x; }
float expfall(float x) {x=1+max(0.f,x)*(1.f/8);x*=x;x*=x;return 1.f/(x*x);}
struct V {
 float x=0,y=0,z=0;
 V operator+(V b) const {return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b) const {return {x-b.x,y-b.y,z-b.z};}
 V operator-() const {return {-x,-y,-z};}
 V operator*(V b) const {return {x*b.x,y*b.y,z*b.z};}
 V operator*(float k) const {return {x*k,y*k,z*k};}
 V operator/(float k) const {return *this*(1/k);}
};
float dot(V a,V b) {return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b) {return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
V norm(V a) {return a/sqrtf(dot(a,a)+1e-13f);}
V R(V a,float theta){float c=cosf(theta),s=sinf(theta);return {a.x*c-a.y*s,a.x*s+a.y*c,a.z};}
V tauV(V p,float theta){float c=cosf(theta),s=sinf(theta);return {p.x,p.y*c-p.z*s,p.y*s+p.z*c};}
template<class T> T mix(T a,T b,float k) {return a+(b-a)*k;}
float rect(V p,float w,float h,float r) {
 float x=fabsf(p.x)-(w-r), y=fabsf(p.y)-(h-r);
 return min(max(x,y),0.f)+sqrtf(sq(max(0.f,x))+sq(max(0.f,y)))-r;
}
float hash(int x,int y){
 unsigned k=unsigned(x)*317214877u+unsigned(y)*1976576891u;
 k=(k^(k>>16))*0x45d9f3bu;
 return ((k^(k>>16))&65535)*1.5259022e-5f-.5f;
}
float grain(float x,float y) {
 int i=floorf(x), j=floorf(y);
 float k=x-i, l=y-j;
 return mix(mix(hash(i,j),hash(i+1,j),k),mix(hash(i,j+1),hash(i+1,j+1),k),l);
}
enum Mat {EMPTY=0,STONE,BOARD,TRAY,EDGE,INSIDE,LID,PAPER,BORDER,TEAL,INSET,STEEL,SCREEN,GLASS,EYE,TAG,
 CARD_A,CARD_B,GLUE,SIDE,CUP,PIPE,DARK,PAINT,THREAD};
struct Vertex {V p,n,q;};
struct Projected {float x,y,z; V n,q;};
struct Surface {float z;V n,q; Mat mat;};
vector<Surface> gbuffer;
vector<unsigned char> out;
V camera,F,H,U;
int W,B,detail;
float ox,oy,invf;
bool portrait,variant;
Projected project(Vertex vertex){
 V v=vertex.p-camera;
 float z=1/dot(v,F);
 return {ox+dot(v,H)*z/invf,oy-dot(v,U)*z/invf,z,vertex.n*z,vertex.q*z};
}
// Perspective interpolation, all meshes in the frustum except side-plane clips.
void triangle(Projected a,Projected b,Projected c,Mat m){
 float u=b.x-a.x,v=b.y-a.y,x=c.x-a.x,y=c.y-a.y;
 float d=u*y-v*x;
 if(fabsf(d)<.0001f || a.z<=0||b.z<=0||c.z<=0)return;
 int x0=max(0,(int)ceilf(min({a.x,b.x,c.x}))),x1=min(W-1,(int)floorf(max({a.x,b.x,c.x})));
 int y0=max(0,(int)ceilf(min({a.y,b.y,c.y}))),y1=min(B-1,(int)floorf(max({a.y,b.y,c.y})));
 float gy=y/d,gx=x/d,gu=u/d,gv=v/d;
 for(int j=y0;j<=y1;j++){
  float b0=-(j-a.y)*gx,c0=(j-a.y)*gu;
  for(int i=x0;i<=x1;i++){
   float k=b0+(i-a.x)*gy,l=c0-(i-a.x)*gv;
   if(min({k,l,1-k-l})<-.000001f)continue;
   float h=1-k-l,z=h*a.z+k*b.z+l*c.z;
   auto& g=gbuffer[j*W+i];
   if(z>g.z) g={z,a.n*h+b.n*k+c.n*l,a.q*h+b.q*k+c.q*l,m};
  }
 }
}
struct Pose {
 V p; float yaw=0,roll=0;
 V rot(V q) const {return R(tauV(q,roll),yaw);}
 V at(V q) const {return p+rot(q);}
 Pose child(V q,float twist=0) const {return {at(q),yaw+twist,roll};}
 Projected point(V q,V n) const {return project({at(q),rot(n),q});}
};
using Ring=vector<Projected>;
void connect(const Ring& l,const Ring& r,Mat mat){
 for(unsigned i=0;i<l.size();i++){
  unsigned j=(i+1)%l.size();
  triangle(l[i],l[j],r[i],mat);triangle(r[i],l[j],r[j],mat);
 }
}
// Extruded rounded rectangle with independent corner radii and toroidal edge rolloffs.
void slab(Pose pos,float w,float h,float z,float r,float bevel,Mat m,int count=12){
 auto ring=[&](float inset,float height,float out,float up) {
  Ring rr;
  for(int j=0;j<4;j++){
   V c={(j==0||j==3?1:-1)*(w*.5f-r),(j<2?1:-1)*(h*.5f-r),height};
   for(int i=0;i<=count;i++){
    float t=PI*.5f*(j+i/(float)count);V radial={cosf(t),sinf(t),0};
    rr.push_back(pos.point(c+radial*(r-inset),radial*out+V{0,0,up}));
   }
  }
  return rr;
 };
 Ring last;
 int edges=bevel>0?5:1;
 for(int j=0;j<2;j++){
  for(int i=0;i<=edges;i++){
   float t=.5f*PI*(i/(float)edges+j-1),u=cosf(t),v=sinf(t);
   Ring rr=ring(bevel*(1-u),(j?z-bevel:bevel)+v*bevel,u,v);
   if(!last.empty())connect(last,rr,m);
   if((j==0&&i==0)||(j==1&&i==edges)){
    auto c=pos.point({0,0,j?z:0},{0,0,j?1.f:-1.f});
    for(unsigned n=0;n<rr.size();n++)triangle(c,rr[n],rr[(n+1)%rr.size()],m);
   }
   last=rr;
  }
 }
}
void lathe(Pose pos,float r1,float r2,float z,Mat mat,int count=48){
 Ring low,high;
 for(int i=0;i<count;i++){
  float t=2*PI*i/count;V v={cosf(t),sinf(t),0};V n=norm(v+V{0,0,(r1-r2)/z});
  low.push_back(pos.point(v*r1,n));high.push_back(pos.point(v*r2+V{0,0,z},n));
 }
 connect(low,high,mat);
 for(int i=0;i<count;i++){
  triangle(low[i],low[(i+1)%count],pos.point({0,0,0},{0,0,-1}),mat);
  triangle(high[i],high[(i+1)%count],pos.point({0,0,z},{0,0,1}),mat);
 }
}
struct Shadow {
 V p;float w,h,r,z,ca,sa;
 float f(V a,float offset) const {
  V q=a-p+V{-.94f,.56f,0}*offset;
  return rect({q.x*ca+q.y*sa,q.y*ca-q.x*sa,0},w,h,r);
 }
 float visibility(V q)const{
  float dz=p.z+z-q.z;
  if(dz<0)return 1;
  float lift=max(0.f,p.z-q.z);
  float dist=f(q,lift*.9f);
  float contact=expfall((max(0.f,dist)+lift)*(z<3.f?.95f:.40f))*.40f;
  float shade=sm(.85f*dz,-.85f*dz-.01f,f(q,dz));
  return (1-contact)*(1-.236f*shade)*(1-.10f*expfall((max(dist,0.f)+lift)*(z<3.f?.14f:.053f)));
 }
};
vector<Shadow> shadows;
void shade(Pose p,float w,float h,float r,float z){shadows.push_back({p.p,w*.5f,h*.5f,r,z,cosf(p.yaw),sinf(p.yaw)});}

bool macro;
void placeCamera(float yaw,float pitch,V look,float distance,float frame,float x,float y){
 V eye=norm({sinf(yaw)*cosf(pitch),-cosf(yaw)*cosf(pitch),sinf(pitch)});
 F=-eye; H=norm(cross(F,{0,0,1}));U=cross(H,F);
 camera=look+eye*distance;
 ox=x*W-.5f;oy=y*B-.5f;invf=frame/(min(W,B)*distance);
}
void handset(float t){
 float reveal=smoother(.3f,3.4f,t), lift=sm(.13f,1.45f,t), down=sm(2.1f,3.66f,t);
 float a=sm(-.75f,4.75f,t);
 float angle=portrait?.2f:.65f;
 if(variant)angle+=portrait?.23f:.41f;
 placeCamera(angle+mix(.18f,-.03f,a),mix(.72f,1.14f,a)+(portrait?mix(.25f,.13f,a):0),
             {0,0,14},520,portrait?mix(217.f,186.f,a):mix(287.f,232.f,a),
             portrait?.52f:.687f,portrait?.505f:.483f);
 Pose body{{0,0,0}};
 slab(body,89,179,21,5,1.15,BOARD);
 slab(body.child({0,0,20.45f}),85,175,3,4,.76,EDGE);
 slab(body.child({0,0,23}),81,171,.65,3,.22,TRAY);
 shade(body,89,179,5,21);
 // handset, buttons, polished rim, glass and recessed speaker
 Pose phone=body.child({0,0,23.14f});
 slab(phone,75.8,157.6,5.46,11.6,1.6,STEEL,20);
 slab(phone.child({0,0,5.04f}),74.94,156.6,1.26,11.13,.62,BORDER,20);
 slab(phone.child({0,0,5.83f}),73.88,155.64,.79,10.61,.39,GLASS,20);
 slab(phone.child({0,0,6.56f}),70.08,151.84,.081,8.7,.03,SCREEN,20);
 slab(phone.child({0,77.f,6.24f}),11,.56,.44,.27,.18,BORDER);
 slab(phone.child({0,70.f,6.60f}),3.21,3.21,.06,1.60,.02,EYE,24);
 for(float y:{34.f,13.f})slab(phone.child({-38.f,y,2.24f}),.81,15,1.82,.4,.34,STEEL);
 slab(phone.child({38.f,21,2.24f}),.81,18,1.82,.4,.34,STEEL);
 slab(body.child({0,-81.8f,23.65f}),18,7.1,.3,1.8,.1,TAG);
 // Matching profile cover; clear the tray before moving it sideways.
 Pose cover{{(portrait?-125.f:-108.f)*reveal,(portrait?-51.f:42.f)*reveal,21.17f+38*lift-59.05f*down},-.082f*reveal};
 slab(cover,89,179,13.75,5,1.09,LID);
 shade(cover,89,179,5,13.75f);
}
V key=norm({-.74f,.25f,.94f});
V amber{209,95,40},teal{16,61,55},ivory{247,243,229};
float glassShine(V n,V v) {
 V r=n*(2*dot(n,v))-v;
 float tilt=r.x+.28f*r.y;
 return sm(-.07f,-.05f,tilt)*sm(.3f,.03f,tilt)*.33f+sm(-.46f,-.4f,tilt)*sm(-.04f,-.31f,tilt)*.45f
        +sm(.35f,.54f,tilt)*sm(.95f,.71f,tilt)*.6f;
}
V screen(V p,V n,V v){
 // The handset has a bespoke wallpaper. Diffuse glass reflects the overhead light strips.
 V c{9,35,34};
 for(int i=0;i<4;i++){
  float dx=p.x-(-18+10*i),dy=p.y-(-79+6*i);
  float d=sqrtf(sq(dx*.98f-.57f*dy)+sq(dy))-142+31*i;
  V light=i==3?V{208,223,177}:i==2?V{61,157,139}:V{36,117,109};
  V dark=i==3?V{39,110,96}:V{8,41,44};
  V tint=mix(light,dark,sm(2.f,-42.f,d));
  c=mix(c,tint,sm(.12f,-.12f,d));
 }
 float reflection=glassShine(n,v);
 float skylight=sm(69,67,p.y-.87f*p.x)*sm(6,88,p.y-.87f*p.x);
 return (c+V{40,52,59}*reflection+V{37,44,41}*skylight);
}
V lidPrint(V q){
 V col=ivory;
 // Dry teal ink, spot-colour concentric curves and an inset hairline frame.
 float k=rect(q,33.5,74.0,9);
 float u=sqrtf(sq((q.x+10)*.92f-.5f*(q.y+49))+sq(q.y+49));
 float s=fabsf((u-21)-roundf((u-21)/5.7f)*5.7f);
 col=mix(col,teal,sm(.52f,.24f,fabsf(k+.135f)));
 if(k<-.52f && u<175) {
  float ink=sat(sm(1.24f,.75f,s)*sm(16,21,u)*sm(-.52f,-.94f,k));
  V print=mix(V{52,111,102},teal,sm(17.f,148.f,u));
  col=mix(col,print,ink);
 }
 return col;
}
V metal(V n,V v){
 V r=n*(2*dot(n,v))-v;
 float side=dot(r,norm({.21f,.41f,.82f}));
 float l=.36f+.4f*side+.43f*sm(.48f,.52f,side)+.36f*expfall(180*sq(side-.15f))+.84f*expfall(43*sq(side+.74f));
 return V{34,47,46}+V{159,166,164}*l;
}
V boardLight(V albedo,V n,V world,V q, float paper){
 float l=dot(n,key),fill=.5f+.5f*n.z;
 float value=.712f+fill*.096f+.234f*sm(-.56f,1,l);
 float rim=expfall(19*sq(l-.93f))*(1-fabsf(n.z));
 float b=world.x+.35f*world.y;
 float illum=.863f+.153f*sm(210,-99,b);
 float noise=paper*(grain(q.x*1.55f+q.z*1.2f,q.y*4.6f+q.z*3.98f)*14
                +grain(q.x*6.1f+q.z*8.7f,q.y*7.7f+q.z*7)*8
                +grain(q.x*.45f,q.y*.45f+q.z*.45f)*3);
 return albedo*(value*illum)+V{1,.995f,.91f}*(noise+rim*42);
}
V floorTone(V p,float x,float y) {
 float band=p.x-p.y*.76f;
 float window=sm(-168,-25,band)*sm(206,87,band);
 float grad=sat(.78f-x*.7f+y*.27f);
 float noise=grain(p.x*1.52f,p.y*1.86f)*6+grain(p.x*.3f,p.y*.43f)*2;
 V color=mix(V{201,194,178},V{241,235,219},grad)+V{1,.98f,.91f}*(window*16+noise);
 float stripe=p.x*.66f-p.y*.82f;
 float k=macro?2.4f:1.f;
 float light=sm(-84,-51,stripe*k)*sm(-12,-37,stripe*k)+.72f*sm(-6.7f,8.f,stripe*k)*sm(77,45,stripe*k);
 color=color+V{14,13,11}*light;
 float shadow=1;
 for(auto& s:shadows)shadow*=s.visibility(p);
 return color*shadow+V{9,12,14}*(1-shadow);
}
V heroSurface(V p,V n,V v,V q,Mat m){
 if(m==SCREEN)return screen(q,n,v)*(.38f+.62f*shadows[1].visibility(p));
 if(m==GLASS||m==BORDER||m==EYE) return V{8,11,14}+V{83,92,96}*(.6f*glassShine(n,v)+.35f*(1-dot(n,v)));
 if(m==STEEL)return metal(n,v);
 float light=1;
 if(m!=LID)light=shadows[1].visibility(p);
 V pigment=ivory;
 if(m==TAG)pigment=teal;
 if(m==BOARD){
  float dw=fabsf(q.z-20.85f);
  light*=1-.47f*expfall(.62f*dw)*expfall((shadows[1].p.z-21)*.3f);
  if(q.z>16.3f&&q.z<16.95f)pigment=teal;
 }
 if(m==EDGE||m==TRAY) {
  float r=rect(q,38.f,78.9f,11.6f);
  light*=1-.52f*expfall(max(r,0.f)*.5f);
  if(m==EDGE)pigment=V{223,217,194};
 }
 if(m==LID&&n.z>.98f)pigment=lidPrint(q);
 return boardLight(pigment,n,p,q,1)*light;
}
// Coupon fronts are typeset with three hand-drawn parametric glyphs; no font files.
float glyphA(float x,float y){
 // 1.0 cap height from baseline
 x=fabsf(x);
 float side=.467f-.352f*y;
 return max(max(-y,y-1),max(x-side,min(side-.210f-x,fabsf(y-.329f)-.090f)));
}
float glyph1(float x,float y){
 x+=.155f;
 return min(max(max(-y,y-1),fabsf(x-.156f)-.106f),
   max(max(-x-.23f,x-.16f),max(max(.637f+.59f*x-y,y-.9705f-.59f*x),y-1)));
}
float glyph2(float x,float y){
 float k=sqrtf(sq(x)+sq(y-.692f));
 float bowl=max(fabsf(k-.208f)-.100f,min(.692f-y,.686f-y-x));
 float floor=-.308f;
 float lower=max(max(floor-x,x-.318f),max(-y,y-.190f));
 float bar=max(max(.088f-y,y+x-.699f),max(floor-x,fabsf(y-x-.39785f)*.7071f-.100f));
 return min(min(bowl,bar),lower);
}
float lettering(V p,bool two){
 float size=15.65f,y=(p.y-1.1f)/size,x=p.x/size;
 if(two)return min(glyphA(x+.386f,y),glyph2(x-.555f,y));
 return min(glyphA(x+.269f,y),glyph1(x-.555f,y));
}
void bead(Pose plane,float left,float right,float r,float h){
 Ring last;
 // A flattened wet arch with hemispherical menisci, very slight flow variation.
 constexpr int steps=120;
 for(int j=-14;j<=steps+14;j++){
  int end=j<0?-1:j>steps?1:0;
  float t=clamp(float(j)/steps,0.f,1.f);
  float angle=.5f*PI*(end<0?j:end>0?j-steps:0)/14;
  float x=mix(left,right,t)+sinf(angle)*r;
  float s=cosf(angle)*(1.f+.064f*cosf(x*.61f)*sinf(x*.244f)+.125f*(sq(1-t)+sq(t)));
  float dy=.102f*sinf(x*.418f)+.044f*cosf(x*.61f);
  Ring row;
  for(int k=0;k<40;k++){
   float a=2*PI*k/40;
   float cy=cosf(a),sz=sinf(a);
   V p={x,dy+r*cy*s,h*sz*s};
   V n=norm({sinf(angle),cosf(angle)*cy,cosf(angle)*sz*r/h});
   row.push_back(plane.point(p,n));
  }
  if(!last.empty())connect(last,row,GLUE);
  last=row;
 }
}
Pose nozzle;
float give, slide;
void adhesive(float t){
 float pull=smoother(1.57f,4.30f,t),dolly=sm(-.3f,9.95f,t);
 give=smoother(-.24f,1.84f,t);
 slide=smoother(1.75f,2.93f,t);
 float x=13.f+26.f*give;
 float frame=portrait?mix(variant?63.f:44.f,118.f,pull):mix(variant?51.f:31.f,111.f,pull);
 float yaw0=variant?-.425f:.44f;
 float yaw=yaw0*(1-pull)+mix(-.132f,.032f,dolly);
 float tilt=mix(variant?.91f:.650f,1.239f,pull)+.11f*dolly;
 placeCamera(yaw,tilt,mix(V{x*.62f+10.f,-10.f,5.f},V{.8f,0,0},pull),mix(119.f,284.f,pull),
     frame,portrait?.5f:mix(.626f,.688f,pull),portrait?.485f:mix(.562f,.477f,pull));
 for(bool two:{false,true}){
  Pose c{{two?26.f:-26.f,two?-1.f:1.f,0},two?-.043f:.032f};
  // Layered paperboard coupon with a slit exposing the bonding flap.
  slab(c,46.5f,66,2.82f,3.03f,.42f,two?CARD_B:CARD_A);
  shade(c,46.5f,66,3,2.82f);
  Pose strip=c.child({0,-14.6f,2.76f});
  slab(strip,39.5f,16.5f,.84f,.88f,.24f,SIDE);
  float frac=two?give:1;
  float right=-14.9f+29.8f*frac;
  Pose pl=strip.child({0,.25f,1.05f});
  bead(pl,-14.9f,right,2.02f,1.37f);
  if(!two)continue;
  V contact=pl.at({right,0,1.09f});
  float rise=slide*95;
  nozzle=Pose{contact+V{rise*.52f,rise*.12f,rise},1.41f,-.309f};
  if(slide<.93f){
   lathe(nozzle,.83f,1.76f,4.6f,PIPE);
   lathe(nozzle.child({0,0,4.55f}),1.76f,5.21f,7.5f,PIPE);
   lathe(nozzle.child({0,0,12.05f}),5.21f,5.56f,.3f,CUP);
   lathe(nozzle.child({0,0,12.35f}),5.56f,5.56f,2.1f,CUP);
   lathe(nozzle.child({0,0,14.45f}),5.4f,5.4f,.5f,DARK);
   lathe(nozzle.child({0,0,14.95f}),6.4f,6.4f,6.5f,THREAD,90);
   lathe(nozzle.child({0,0,21.45f}),6.4f,7.7f,1.3f,DARK);
   for (int band=0;band<4;band++)lathe(nozzle.child({0,0,22.75f+20*band}),9,9,20,PAINT,64);
   lathe(nozzle.child({0,0,24.95f}),9.04f,9.04f,1.14f,CUP,64);
  }
 }
}
V liquid(V p,V n,V v,V q){
 V r=n*(2*dot(n,v))-v;
 float f=1-sat(dot(n,v));
 float fresnel=f*f*f;
 float d=dot(n,norm(V{-.31f,.72f,1}));
 float sheen=expfall(85*sq(r.y-.235f))*sm(-.9f,-.4f,r.z)
    +.6f*expfall(131*sq(r.y+.76f))*sm(-.2f,.2f,r.z)
    +.55f*expfall(68*sq(r.x+.62f))*sm(-.1f,.6f,r.z);
 float streak=expfall(280*sq(r.z-.65f))*sm(.1f,.55f,r.y);
 float glow=expfall(11*sq(d-.70f));
 V color=mix(V{163,135,78},V{246,226,187},sat(n.z*.7f+glow*.4f));
 color=mix(color,V{126,107,62},expfall(115*sq(n.z-.045f))*.4f);
 color=mix(color,V{125,123,94},expfall(14*sq(r.z-.34f))*.53f);
 color=mix(color,V{254,254,252},sat(sheen*1.2f+streak*.72f));
 color=mix(color,V{147,133,107},fresnel*.81f);
 return color;
}
V sampleSurface(V p,V n,V v,V q,Mat m){
 if(m==CUP||m==PIPE||m==THREAD){
  V r=n*(2*dot(n,v))-v;
  float stripe=sm(-.72f,-.57f,r.x)*sm(-.01f,-.28f,r.x);
  float strip2=sm(.16f,.21f,r.x)*sm(.72f,.42f,r.x);
  float rim=sm(-.67f,-.93f,r.x);
  float frame=sm(-.4f,.42f,r.z);
  V c=V{32,43,42}+V{143,146,133}*(.22f+frame*.84f+.65f*rim-.16f*strip2)+
        V{89,78,56}*(.63f*stripe+.52f*rim+.51f*strip2);
  c=c+V{117,124,120}*(.96f*expfall(42*sq(r.x+.41f))+.60f*expfall(114*sq(r.x-.54f)));
  if(m==THREAD)c=c*(.88f+.16f*cosf(62*atan2f(q.y,q.x)));
  if(m==CUP)c=c*V{1.09f,.76f,.51f};
  if(m==PIPE)c=c*V{1.06f,.97f,.86f}+V{1,1,1}*(5*grain(q.x*4,q.z*26));
  return c;
 }
 if(m==DARK||m==PAINT)return boardLight(m==DARK?V{15,19,22}:teal,n,p,q,.43f)+V{37,36,34}*glassShine(n,v);
 float dist=sqrtf(sq(p.x-nozzle.p.x-.58f*(nozzle.p.z-3.8f))+sq(p.y-nozzle.p.y+.16f*(nozzle.p.z-3.8f)));
 float shade=1-.44f*expfall(dist/(2.6f+.14f*nozzle.p.z))*expfall((nozzle.p.z-4)/8);
 float armX=nozzle.p.x+18.f+.5f*(nozzle.p.z-4.f);
 float armY=nozzle.p.y-.17f*(nozzle.p.z+12.f);
 float arm=sqrtf(sq((p.x-armX)*.76f)+sq(p.y-armY));
 shade*=1-.35f*sm(23.f,0.f,arm)*expfall((nozzle.p.z-4.f)/13.f);
 if(m==GLUE)return liquid(p,n,v,q)*shade;
 if(m==SIDE){
  float end=p.x<0?14.9f:mix(-14.9f,14.9f,give);
  float gap=abs(q.y-.27f);
  float d=sqrtf(sq(gap)+sq(q.x-clamp(q.x,-14.9f,end)));
  float above=expfall(max(0.f,d-1.96f)*1.65f);
  shade*=(1-.49f*above);
  if(n.z<.2f)shade*=.79f;
  V base=V{232,222,196};
  if(abs(q.y)>6.f)base=base*max(.85f,1-.14f*expfall(abs(abs(q.y)-6.16f)*9.f));
  return boardLight(base,n,p,q,1.00f)*shade;
 }
 bool two=m==CARD_B;
 V pigment=ivory, accent=two?amber:teal;
 float strip=rect(q+V{0,14.6f,0},19.75f,8.25f,.8f);
 shade*=1-.4f*expfall(max(strip,0.f)*2.1f);
 if(n.z>.8f){
  float field=rect(q,23.25f,33.f,3.03f);
  if(field<-.04f&&q.y>25.6f)pigment=accent;
  if(field<-.7f&&q.y<24.9f){
   float edge=lettering(q,two);
   pigment=mix(pigment,accent,sm(.004f,-.004f,edge));
   if(fabsf(q.x)<19.6f)pigment=mix(pigment,accent,sm(.30f,.13f,fabsf(q.y+27.f)));
  }
 }else{
  float side=.86f+.025f*sinf(q.z*7);
  if(q.z>2.29f)side=1;
  pigment=pigment*side;
 }
 return boardLight(pigment,n,p,q,1.15f)*shade;
}
V render(int i,int j){
 auto& g=gbuffer[j*W+i];V d=F+(H*(i-ox)-U*(j-oy))*invf;
 if(g.mat==EMPTY){
  V p=camera+d*(-camera.z/d.z);
  return floorTone(p,(i+.5f)/W,(j+.5f)/B);
 }
 V p=camera+d/g.z,v=-norm(d),q=g.q/g.z,n=norm(g.n);
 return macro?sampleSurface(p,n,v,q,g.mat):heroSurface(p,n,v,q,g.mat);
}
void frame(float t,int shot){
 // Full shot with a direct match cut, or an editorial pick with a second of handles.
 macro=shot==2||(shot==0&&t>=4);
 fill(gbuffer.begin(),gbuffer.end(),Surface{});shadows.clear();
 if(!macro)handset(t);else adhesive(t-4);
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<B;y+=detail){
  for(int x=0;x<W;x+=detail){
   V col{};
   if(detail==2 && gbuffer[y*W+x].mat==EMPTY && gbuffer[y*W+x+1].mat==EMPTY &&
                 gbuffer[(y+1)*W+x].mat==EMPTY && gbuffer[(y+1)*W+x+1].mat==EMPTY){
    // The studio is continuous. Supersample only around objects.
    V d=F+(H*(x+.5f-ox)-U*(y+.5f-oy))*invf;
    col=floorTone(camera+d*(-camera.z/d.z),(x+1.f)/W,(y+1.f)/B);
   }else{
    for(int j=y;j<y+detail;j++)for(int i=x;i<x+detail;i++)col=col+render(i,j);
    col=col/(detail*detail);
   }
   float dither=hash(x*3,y*5);
   int k=((y/detail)*(W/detail)+(x/detail))*3;
   out[k]=clamp(col.x+.5f+dither,0.f,255.f);out[k+1]=clamp(col.y+.5f+dither,0.f,255.f);
   out[k+2]=clamp(col.z+.5f+dither,0.f,255.f);
  }
 }
 fwrite(out.data(),1,out.size(),stdout);
}
}
int main(int argc,char**argv){
 if(argc!=8)return 2;
 using namespace box;
 detail=atoi(argv[3]); W=atoi(argv[1])*detail;B=atoi(argv[2])*detail;
 portrait=B>W;variant=atoi(argv[4]);int first=atoi(argv[5]),last=atoi(argv[6]);
 gbuffer.resize(W*B); out.resize((W/detail)*(B/detail)*3);
 for(int f=first;f<=last;f++) frame(f/30.f,atoi(argv[7]));
 return 0;
}
