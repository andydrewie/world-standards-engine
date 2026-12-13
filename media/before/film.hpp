#pragma once
#include <bits/stdc++.h>
using namespace std;
constexpr double PI=3.141592653589793;
struct V {
 double x,y,z;
 V(double a=0,double b=0,double c=0):x(a),y(b),z(c){}
 V operator-()const{return {-x,-y,-z};}
 V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
 V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
 V operator*(double t)const{return {x*t,y*t,z*t};}
 V operator/(double t)const{return *this*(1/t);}
 V& operator+=(V b){return *this=*this+b;}
 V& operator-=(V b){return *this=*this-b;}
};
V operator*(double a,V v){return v*a;}
double dot(V a,V b){return a.x*b.x+a.y*b.y+a.z*b.z;}
V cross(V a,V b){return {a.y*b.z-a.z*b.y,a.z*b.x-a.x*b.z,a.x*b.y-a.y*b.x};}
double len(V v){return sqrt(dot(v,v));}
V unit(V v){return v/max(1e-14,len(v));}
V rx(V v,double t){return {v.x,v.y*cos(t)-v.z*sin(t),v.z*cos(t)+v.y*sin(t)};}
V ry(V v,double t){return {v.x*cos(t)+v.z*sin(t),v.y,v.z*cos(t)-v.x*sin(t)};}
V rz(V v,double t){return {v.x*cos(t)-v.y*sin(t),v.y*cos(t)+v.x*sin(t),v.z};}
double sat(double x){return clamp(x,0.,1.);}
double ease(double t){t=sat(t);return t*t*(3-2*t);}
double smooth(double a,double b,double t){return ease((t-a)/(b-a));}
double mix(double a,double b,double t){return a+(b-a)*t;}
V mix(V a,V b,double t){return a+(b-a)*t;}
struct M{
 int rgb;float metal,rough,glow;int texture;
 M(int c=0xefe4ce,double m=0,double r=.5,double g=0,int tex=0):rgb(c),metal(m),rough(r),glow(g),texture(tex){}
};
struct Lens{V e,d,r,u,target;double fov,aperture=.0;};
Lens lens;
void camera(V eye,V at,double fov,V up={0,0,1}){
 V d=unit(at-eye),r=unit(cross(d,up));lens={eye,d,r,cross(r,d),at,fov};
}
struct Face{V a,b,c,n,l,k;M m;int glyph=0;};
vector<Face> faces;
void triN(V a,V b,V c,V n,V l,V k,M m){faces.push_back({a,b,c,n,l,k,m});}
void tri(V a,V b,V c,M m){V n=unit(cross(b-a,c-a));triN(a,b,c,n,n,n,m);}
void quad(V a,V b,V c,V d,M m){tri(a,b,c,m);tri(a,c,d,m);}
void obox(V p,V A,V B,V C,M m){
 for(int i=0;i<3;i++){
  for(int s:{1,-1}){V u=p+C*s;quad(u-A-B,u+A-B,u+A+B,u-A+B,m);}
  swap(A,B);swap(B,C);
 }
}
void box(V c,V s,M m){obox(c,{s.x*.5,0,0},{0,s.y*.5,0},{0,0,s.z*.5},m);}
void cone(V a,V b,double ra,double rb,M m,int n=20){
 V z=unit(b-a),u=unit(cross(z,abs(z.z)<.88?V(0,0,1):V(0,1,0))),v=cross(z,u);
 V old=u,normal=unit(u*len(b-a)+z*(ra-rb));
 for(int i=1;i<=n;i++){
  double angle=2*PI*i/n;V now=u*cos(angle)+v*sin(angle),other=unit(now*len(b-a)+z*(ra-rb));
  V A=a+old*ra,B=a+now*ra,C=b+now*rb,D=b+old*rb;
  if(ra>1e-9){tri(a,B,A,m);triN(A,B,C,normal,other,other,m);}
  if(rb>1e-9){tri(b,D,C,m);triN(A,C,D,normal,other,normal,m);}
  old=now;normal=other;
 }
}
void cyl(V a,V b,double r,M m,int n=16){cone(a,b,r,r,m,n);}
void tube(const vector<V>&points,double r,M m,int n=8){for(size_t i=1;i<points.size();i++)cyl(points[i-1],points[i],r,m,n);}
void ball(V p,double r,M m,int n=14){
 int lat=max(4,n/2);
 for(int j=0;j<lat;j++){
  V a,b;
  for(int i=0;i<=n;i++){
   auto node=[&](int row){double e=PI*(row*1./lat-.5),h=i*2.*PI/n;return V(cos(h)*cos(e),sin(h)*cos(e),sin(e));};
   V c=node(j),d=node(j+1);
   if(i){triN(p+a*r,p+b*r,p+c*r,a,b,c,m);triN(p+c*r,p+b*r,p+d*r,c,b,d,m);}
   a=c;b=d;
  }
 }
}
double advances[256]{};
unsigned char atlas[128][160][192];
void fontInit(){
 ifstream data("fonts/atlas.bin",ios::binary);
 data.read((char*)advances,sizeof(advances));data.read((char*)atlas,sizeof(atlas));
 if(!data)throw runtime_error("Run python3 edit/atlas.py from studio");
}
double width(string s,double h){double d=0;for(unsigned char c:s)d+=advances[toupper(c)]*h;return d;}
void text(string s,V center,V right,V up,double h,M m){
 V q=center-right*(width(s,h)*.5)-up*(.5*h);
 for(unsigned char ch:s){
  int c=toupper(ch);
  if(c>32&&c<127){
   V p=q-right*(.1*h)-up*(.32*h),w=right*(1.92*h),u=up*(1.6*h);
   tri(p,p+w,p+w+u,m);faces.back().glyph=c;
   tri(p,p+w+u,p+u,m);faces.back().glyph=-c;
  }
  q+=right*(advances[c]*h);
 }
}
