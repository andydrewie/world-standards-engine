// Studio. Perspective CPU raster, separate key depth, soft shadows and textured light.
#include "film.hpp"
#include <omp.h>
#if __has_include("nib/scene.hpp") && !defined(NO_NIB)
#include "nib/scene.hpp"
#define HAVE_NIB
#endif
#if __has_include("terrain/scene.hpp") && !defined(NO_TERRAIN)
#include "terrain/scene.hpp"
#define HAVE_TERRAIN
#endif
#if __has_include("foundry/scene.hpp") && !defined(NO_FOUNDRY)
#include "foundry/scene.hpp"
#define HAVE_FOUNDRY
#endif
#if __has_include("edit/scene.hpp") && !defined(NO_EDIT)
#include "edit/scene.hpp"
#define HAVE_EDIT
#endif
#ifdef POSTER
#include "edit/cover.hpp"
#endif
struct Point{double x,y,z;};
struct alignas(16) Hit{float z,u,v;int id;};
int W,H,S;
vector<Hit> viewBuf;
vector<float> lightBuf;
vector<unsigned char> pixels;
V L=unit({-4.,1.,7.}),LR=unit(cross(L,{0,0,1})),LU=cross(LR,L);
double pitch,zoom,focal;
inline Point project(V v,bool light){
 if(light){V t=v-lens.target;return {float(S*.5+dot(t,LR)*pitch),float(S*.5+dot(t,LU)*pitch),float(40+dot(t,L))};}
 V t=v-lens.e;double z=dot(t,lens.d);
 return {float(W*.5+zoom*dot(t,lens.r)/z),float(H*.5-zoom*dot(t,lens.u)/z),float(1/z)};
}
template<bool light>
inline void raster(int id,Point a,Point b,Point c){
 double x=b.x-a.x,y=b.y-a.y,X=c.x-a.x,Y=c.y-a.y,sub=x*Y-X*y;
 if(abs(sub)<.0001f)return;
 int w=light?S:W,h=light?S:H;
 int x0=max(0,int(ceil(min({a.x,b.x,c.x})-.5f))),x1=min(w-1,int(floor(max({a.x,b.x,c.x})-.5f)));
 int y0=max(0,int(ceil(min({a.y,b.y,c.y})-.5f))),y1=min(h-1,int(floor(max({a.y,b.y,c.y})-.5f)));
 if(x0>x1||y0>y1)return;
 int glyph=faces[id].glyph;
 x/=sub;y/=sub;X/=sub;Y/=sub;
 // Long projected edges and near-plane clips often span almost the image.
 // Intersect the three half-spaces per row first to avoid testing empty pixels.
 double rinv=Y?1./Y:0,ginv=y?-1./y:0,binv=y!=Y?1./(y-Y):0;
 double dzx=(b.z-a.z)*Y-(c.z-a.z)*y;
 double dzy=(c.z-a.z)*x-(b.z-a.z)*X;
 for(int j=y0;j<=y1;j++){
  double dy=j+.5f-a.y;
  int lo=x0,hi=x1;
  if(x1-x0>16){
   double bot=x0,top=x1;
   auto cut=[&](double reciprocal,double intercept){
    double edge=a.x-.5+(-.0000011-intercept)*reciprocal;
    if(reciprocal>0)bot=max(bot,edge);
    else if(reciprocal<0)top=min(top,edge);
   };
   cut(rinv,-dy*X);cut(ginv,dy*x);cut(binv,1+dy*(X-x));
   if(bot>top)continue;
   lo=int(bot);hi=int(ceil(top));
  }
  if(hi-lo>12 && !glyph){
   // Since barycentrics are affine, all pixels between two valid endpoints
   // lie inside the triangle as well. Keep depth calculations in double.
   auto inside=[&](int i){
     double dx=i+.5-a.x,u=dx*Y-dy*X,v=dy*x-dx*y;
     return u>=-.000001f && v>=-.000001f && u+v<=1.000001f;
   };
   if(!inside(lo))lo++;
   if(!inside(hi))hi--;
   if(inside(lo)&&inside(hi)){
    double rowZ=a.z+dy*dzy+(.5-a.x)*dzx;
    if constexpr(light){
     float* row=&lightBuf[j*w];
     #pragma omp simd
     for(int i=lo;i<=hi;i++){
       float z=rowZ+dzx*i;
       row[i]=max(row[i],z);
     }
    }else{
     Hit* row=&viewBuf[j*w];
     for(int i=lo;i<=hi;i++){
       float z=rowZ+dzx*i;
       if(z>row[i].z){
         double dx=i+.5-a.x,u=dx*Y-dy*X,v=dy*x-dx*y;
         row[i]={z,float(u*b.z),float(v*c.z),id};
       }
     }
    }
    continue;
   }
  }
  for(int i=lo;i<=hi;i++){
   double dx=i+.5f-a.x;
   double u=dx*Y-dy*X,v=dy*x-dx*y;
   if(u<-.000001f||v<-.000001f||u+v>1.000001f)continue;
   float z=(1-u-v)*a.z+u*b.z+v*c.z;
   int q=j*w+i;
   if constexpr(light){if(lightBuf[q]<z)lightBuf[q]=z;}
   else if(z>viewBuf[q].z){
     if(glyph){
      float gu=u*b.z/z,gv=v*c.z/z;
      int s=clamp(int(192*(glyph>0?gu+gv:gu)),0,191);
      int t=clamp(int(160*(1-(glyph>0?gv:gu+gv))),0,159);
      if(atlas[abs(glyph)][t][s]<105)continue;
     }
     viewBuf[q]={z,float(u*b.z),float(v*c.z),id};
   }
  }
 }
}
void drawFace(int i){
 auto &f=faces[i];
 if(!f.glyph)raster<true>(i,project(f.a,1),project(f.b,1),project(f.c,1));
 double d0=dot(f.a-lens.e,lens.d),d1=dot(f.b-lens.e,lens.d),d2=dot(f.c-lens.e,lens.d);
 if(min({d0,d1,d2})>.12)raster<false>(i,project(f.a,0),project(f.b,0),project(f.c,0));
 else if(max({d0,d1,d2})>.12 && !f.glyph){
  V p[]={f.a,f.b,f.c};double r[]={d0,d1,d2};Point a[5];int n=0;
  for(int k=0;k<3;k++){
    int j=(k+1)%3;
    if(r[k]>.12)a[n++]=project(p[k],0);
    if((r[k]>.12)!=(r[j]>.12))a[n++]=project(mix(p[k],p[j],(.12-r[k])/(r[j]-r[k])),0);
  }
  for(int k=2;k<n;k++)raster<false>(i,a[0],a[k-1],a[k]);
 }
}
uint32_t hash32(uint32_t i){i=(i^(i>>16))*0x7feb352dU;i=(i^(i>>15))*0x846ca68bU;return i^(i>>16);}
float grain(int x,int y){return ((hash32(uint32_t(x)*55103U+uint32_t(y)*111227U)&65535)/65535.f-.5f);}
float noise(float x,float y){
 int X=floor(x),Y=floor(y);x-=X;y-=Y;
 return (1-y)*((1-x)*grain(X,Y)+x*grain(X+1,Y))+y*((1-x)*grain(X,Y+1)+x*grain(X+1,Y+1));
}
constexpr int N=12;
float fx[N],fy[N];
struct OcclusionTap {
 int dx,dy,index;
 float radius;
};
OcclusionTap taps[N];
void shade(int x,int y){
 int k=y*W+x;auto &hit=viewBuf[k];unsigned char* px=&pixels[k*3];
 double nx=(x+.5-W*.5)/H,ny=(y+.5-H*.5)/H;
 float vignette=max(.6,1-.19*(nx*nx+ny*ny));
 float g=grain(x,y);
 if(!hit.z){
  float d=clamp(float(.60-.36*ny-.14*nx),0.f,1.f);
  px[0]=6+d*12+g*2;px[1]=10+d*23+g*2;px[2]=15+d*23+g*2;return;
 }
 const Face&f=faces[hit.id];M m=f.m;
 double inv=1./hit.z;
 V w=unit(f.n+(f.l-f.n)*(hit.u*inv)+(f.k-f.n)*(hit.v*inv));
 V ray=lens.d+lens.r*(nx*H/zoom)-lens.u*(ny*H/zoom);
 V pos=lens.e+ray*inv,E=-unit(ray);
 if(dot(E,w)<0)w=-w;
 float dv=dot(w,E),ndl=max(dot(w,L),0.);
 float light=1;
 if(ndl>.01){
  Point a=project(pos,true);
  float bias=(.70f+1.05f*sqrt(max(0.f,1.f-ndl*ndl))/max(.095f,ndl))/pitch;
  if(a.x>7&&a.y>7&&a.x<S-7&&a.y<S-7){
    int ix=int(a.x),iy=int(a.y);
    float dz=lightBuf[iy*S+ix]-a.z;
    float rad=clamp(float(.7+max(0.f,dz-bias)*pitch*.14),.8f,5.65f);
    float lit=0;
    double tx=dot(w,LR)/(max(ndl,.08f)*pitch);
    double ty=dot(w,LU)/(max(ndl,.08f)*pitch);
    for(int j=0;j<N;j++){
      int xx=int(a.x+fx[j]*rad),yy=int(a.y+fy[j]*rad);
      float alt=tx*(xx+.5-a.x)+ty*(yy+.5-a.y);
      lit+=lightBuf[yy*S+xx]+alt<a.z+bias;
    }
    light=lit/N;
  }
 }
 float ao=0;
 float sp=inv/zoom;
 double aoz=dot(w,E)/max(.6,dot(lens.d,-E));
 double aox=sp*dot(w,lens.r),aoy=sp*dot(w,lens.u);
 float scale=1.f/(sp*H*.13f);
 for(int i=0;i<N;i++){
  int dx=taps[i].dx,dy=taps[i].dy;
  if(unsigned(x+dx)>=unsigned(W)||unsigned(y+dy)>=unsigned(H))continue;
  float d=viewBuf[k+taps[i].index].z;
  if(!d)continue;
  float z=inv-1./d;
  float rise=z*aoz+dx*aox-dy*aoy;
  float r=sp*taps[i].radius;
  if(rise>r*.085f)ao+=min(1.f,rise/(r+.001f))*max(0.f,1-abs(z)*scale);
 }
 ao=max(.46f,1-ao*.077f);
 float tex=1;float u=pos.x,v=pos.y+pos.z;
 if(m.texture==1){
  float bend=noise(u*.56f,v*1.5f)*.035f+noise(.55f*u,v*.29f)*.15f;
  tex+=.21f*noise(u*.8f,(v+bend)*78)+.15f*noise(u*.7f,v*13)+.07f*noise(u*25,v*245);
 }else if(m.texture==2)tex+=.04f*noise(u*118,v*135)+.04f*noise(u*6,v*4);
 else if(m.texture==3)tex+=.12f*noise(u*17,v*290);
 else if(m.texture==4)tex+=.18f*noise(u*26,v*26)+.10f*noise(u*5,v*5);
 V R=w*(2*dv)-E;
 float soft=m.rough,met=m.metal;
 float edge=1-dv;edge*=edge;edge*=edge;
 float spec=max(0.,dot(R,L));
 float hot=light*expf((spec-1)*12/(.028+soft*soft));
 float sky=.52f+.35f*w.z+.15f*w.x;
 float key=sqrtf(light*ndl);
 float strip=expf(-powf((R.x+.6f)/(.068f+.25f*soft),2.f))*max(0.,R.z+.31);
 float bounce=expf(-abs(R.z-.27)*14.f)*max(0.,R.x+.22);
 float env=.27+.31*R.z+.34*sky+.78*strip+.93*bounce+.22*noise(R.x*1.7,R.y*2.);
 float luster=(hot*1.1f+env*(1.3f-.27f*soft))*met;
 float glow=((.07f+.36f*edge)*(.96f-soft*.58f)*(strip+bounce)+(.32f+.57f*met)*hot*(1-.7f*soft)+edge*.073f)*210;
 float diff=tex*ao*((1-.82*met)*(.28+.34*sky+.45*key)+luster);
 float fog=clamp(float((inv-focal)*.010),0.f,.2f);
 float warm=.046f*key-.075f*(1-key);
 for(int c=0;c<3;c++){
   float s=float((m.rgb>>(16-8*c))&255);
   float color=((diff*(1+warm*(1-c))+m.glow)*s+glow+(c==0?0:4)*(1-key))*vignette;
   if(color>214)color=214+41*(1-expf((214-color)/41));
   px[c]=clamp(int((1-fog)*color+fog*(11+c*11)+g*3.3+0.5),0,255);
 }
}
// Only shading is interpolated. Silhouettes, text and geometry are rasterized
// at full resolution. Re-shade at discontinuities, preserving contact detail.
inline void midpoint(int x,int y,int offset){
 int k=y*W+x;
 int id=viewBuf[k].id;
 if(!viewBuf[k].z||!x||!y||x+1==W||y+1==H||
    id!=viewBuf[k-1].id||id!=viewBuf[k+1].id||
    id!=viewBuf[k-W].id||id!=viewBuf[k+W].id) {
  shade(x,y);return;
 }
 auto d=&pixels[3*k],a=d-3*offset,b=d+3*offset;
 if(abs(a[1]-b[1])>15||abs(a[0]-b[0])>18||abs(a[2]-b[2])>18) {
  shade(x,y);return;
 }
 int grainFix=int(grain(x,y)*3.3f);
 for(int c=0;c<3;c++)d[c]=clamp(((a[c]+b[c]+1)>>1)+grainFix,0,255);
}
void shadeImage(){
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=0;y<H;y+=2){
  for(int x=0;x<W;x+=2)shade(x,y);
  if(!(W&1))shade(W-1,y);
  for(int x=1;x<W-1;x+=2)midpoint(x,y,1);
 }
 #pragma omp parallel for schedule(dynamic,8)
 for(int y=1;y<H-1;y+=2)for(int x=0;x<W;x++)midpoint(x,y,W);
 if(!(H&1))for(int x=0;x<W;x++)shade(x,H-1);
}
#include "emulsion.hpp"
void render(){
 viewBuf.assign(W*H,{});lightBuf.assign(S*S,0);
 zoom=(H*.5)/tan(lens.fov*PI/360);focal=len(lens.e-lens.target);
 pitch=S/max(4.,(focal*max(W,H)/zoom*1.12));
 for(int i=0;i<int(faces.size());i++)drawFace(i);
 shadeImage();
 develop();
 fwrite(pixels.data(),1,pixels.size(),stdout);
}
int main(int argc,char **v){
 if(argc<9){cerr<<"usage: renderer group id first count width height alt step >file.rgb\n";return 1;}
 string group=v[1];int id=atoi(v[2]),first=atoi(v[3]),n=atoi(v[4]);W=atoi(v[5]);H=atoi(v[6]);
 bool P=H>W,alt=atoi(v[7]);int step=atoi(v[8]);S=max(630,int(min(W,H)*1.61));pixels.resize(W*H*3);
 for(int i=0;i<N;i++){fx[i]=sqrt((i+1.)/N)*cos(i*2.4);fy[i]=sqrt((i+1.)/N)*sin(i*2.4);}
 for(int i=0;i<N;i++){
   int dx=round(fx[i]*(i%2?H*.031f:H*.009f)),dy=round(fy[i]*(i%2?H*.031f:H*.009f));
   taps[i]={dx,dy,dy*W+dx,sqrtf(dx*dx+dy*dy)};
 }
 fontInit();faces.reserve(125000);
 for(int j=0;j<n;j++){
   faces.clear();double t=(first+j*step)/30.;
   #ifdef HAVE_NIB
   if(group=="nib")nib::shot(id,t,P,alt);
   #endif
   #ifdef HAVE_TERRAIN
   if(group=="terrain")terrain::shot(id,t,P,alt);
   #endif
   #ifdef HAVE_FOUNDRY
   if(group=="foundry")foundry::shot(id,t,P,alt);
   #endif
   #ifdef HAVE_EDIT
   if(group=="edit")edit::shot(id,t,P,alt);
   #endif
   aperture=group=="nib"?1:(group=="foundry"?2:(group=="edit"&&id==5?3:0));
   #ifdef POSTER
   if(group=="cover")cover::shot(P,alt);
   #endif
   if(faces.empty())throw runtime_error("Unknown or empty scene");
   if(!j)cerr<<group<<" "<<id<<" ("<<faces.size()<<" faces)\n";
   render();
 }
}
