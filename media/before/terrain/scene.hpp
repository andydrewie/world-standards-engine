#pragma once
// Integrated after film.hpp and, for the proposal hand-off, nib/scene.hpp.
namespace terrain {
const M gilt(0xe3ab62,.83,.24,.008,3), bronze(0xac643a,.8,.4,0,3),
        rim(0x496c6e,.45,.48), sea(0x113943,.26,.38,0,2),
        enamel(0xf05a25,.22,.32), chalk(0xf7ebce,0,.75,0,2),
        ink(0x0a242a,.13,.28), steel(0x9baeac,.75,.31,0,3),
        amber(0xffbb59,.09,.58,.47), pale(0xf6f7de,.12,.43,.5),
        aquamarine(0x3eb6bd,.47,.19,.15), glass(0x19575d,.55,.13);
constexpr double zx=.043, siteX=-.19, siteY=1.45, slab=.318, TW=4.91, TH=3.37;
struct Mesh {
 vector<V> xyz;
 vector<array<int,3>> idx;
 int shore;
 Mesh(){
    ifstream f("terrain/island.bin",ios::binary);
    int n=0,m=0;
    auto get=[&](auto& data){f.read((char*)&data,sizeof(data)); if(!f)throw runtime_error("Run python3 terrain/mesh.py terrain/island.bin");};
    get(n);get(m);get(shore);
    if(n<=0||m<=0||n>100000||m>200000||shore<400||shore>n)throw runtime_error("Island cache damaged");
    for(int i=0;i<n;i++){
       array<float,3> pt; get(pt); xyz.emplace_back(pt[0],pt[1],pt[2]);
    }
    idx.resize(m);
    for(auto& face:idx)get(face);
 }
};

// A bellows over the signature rule. Each mountain / valley crease pair
// conserves panel length as it opens. The alternate folds across the binding.
struct Pleat {
 struct Plane {
   double lo,hi;
   V start,end;
 };
 vector<Plane> fields;
 bool alt;
 double t,crossLimit,spine;
 V axis,lateral;
 Pleat(double T,bool A):alt(A),t(T){
    spine=alt?0:-1.32;
    axis=alt?V(1,0,0):V(0,1,0);
    lateral=alt?V(0,1,0):V(1,0,0);
    crossLimit=alt?TH:TW;
    for(int s:{-1,1}){
      int pairs=alt?4:s<0?2:4;
      double d=((alt?TW:TH)-s*spine)/(2*pairs);
      V origin=axis*spine+V(0,0,zx);
      for(int k=0;k<pairs;k++){
        double delay=.058*k + (alt&&s>0?.15:0);
        double angle=1.526*(1-smooth(.14+delay,1.18+delay,t));
        for(int p=0;p<2;p++){
          double a=spine+s*(k*2+p)*d;
          V end=origin+axis*(s*d*cos(angle))+V(0,0,(1-2*p)*d*sin(angle)*smooth(.02+delay,.29+delay,t));
          fields.push_back({a,a+s*d,origin,end});
          origin=end;
        }
      }
    }
 }
 V place(double x,double y) const {
    double u=alt?x:y;
    for(auto& p:fields){
       double a=(u-p.lo)/(p.hi-p.lo);
       if(a>=-1e-6&&a<=1.000001)return mix(p.start,p.end,sat(a))+lateral*(alt?y:x);
    }
    return {x,y,zx};
 }
 void draw()const{
    double reach=crossLimit*smooth(.01,.24,t);
    if(reach<.02)return;
    V across=lateral*reach;
    for(auto& p:fields){
       V a=p.start,b=p.end,along=b-a;
       M sheet=sea;
       int tint=int(9*(p.lo+TH)/(2*TH));
       sheet.rgb+=max(0,tint)*0x010101;
       // Brass and copper cartographic rules folded with the sea.
       quad(a-across,a+across,b+across,b-across,sheet);
       V n=unit(cross(lateral,along));
       if(n.z<0)n=-n;
       V lift=n*.0017;
       V half=unit(along)*.00255;
       V first=a+lift;
       quad(first-across,first+across,first+across+2*half,first-across+2*half,rim);
       for(int j=-14;j<=14;j++){
          double y=j*.4;
          if(abs(y)>=reach-.05)continue;
          V a0=a+lateral*y+lift,b0=b+lateral*y+lift,w=lateral*.00175;
          quad(a0-w,a0+w,b0+w,b0-w,rim);
       }
       for(int k:{-1,1}){
          V x=lateral*(reach-.064)*k+lift;
          V w=lateral*.006;
          quad(a+x-w,b+x-w,b+x+w,a+x+w,gilt);
          for(int j=1;j<=10;j++){
            V tip=mix(a,b,j/11.)+x;
            V l=lateral*(k*(j%5==0?.076:.043));
            quad(tip-half,tip+half,tip+half-l,tip-half-l,gilt);
          }
       }
    }
 }
};

void topography(const Pleat& fold,double t){
 static const Mesh data;
 if(t<.19)return;
 vector<V> top(data.xyz.size()),normals(data.xyz.size());
 vector<V> rimPts(data.shore);
 for(size_t i=0;i<data.xyz.size();i++){
    V v=data.xyz[i];
    // First printed on foil. As the sheet flattens the outside plies rise,
    // followed by the mountain spine and the final industrial punch-out.
    double delay=fold.alt?.23*(2.-v.x):.158*(v.y+2.85);
    double rise=smooth(.87+delay,1.86+delay,t);
    double peaks=smooth(1.07+delay,2.18+delay,t);
    V inkPos=t<1.42?fold.place(v.x,v.y):V(v.x,v.y,zx);
    if(int(i)<data.shore)rimPts[i]=inkPos;
    top[i]=inkPos+V(0,0,.009+(slab-.009-zx)*rise+v.z*.72*peaks);
 }
 // Preserve cusp edges where ridges catch the brass light.
 auto& a=top;
 for(auto ijk:data.idx){
    int i=ijk[0],j=ijk[1],k=ijk[2];
    V n=cross(a[j]-a[i],a[k]-a[i]);
    for(int p:{i,j,k})normals[p]+=n;
 }
 for(V &n:normals)n=unit(n);
 for(auto ijk:data.idx){
    int i=ijk[0],j=ijk[1],k=ijk[2];
    V n=unit(cross(a[j]-a[i],a[k]-a[i]));
    double h=(data.xyz[i].z+data.xyz[j].z+data.xyz[k].z)/3;
    M ivory(h<.045?0xdac89d:h<.18?0xe3d5b9:h<.37?0xeee1c2:0xf2e9d4,
              .06,.63,0,2);
    auto normal=[&](int p){return unit(mix(normals[p],n,.38));};
    triN(a[i],a[j],a[k],normal(i),normal(j),normal(k),ivory);
 }
 const M plies[]={ink,gilt,bronze,chalk,bronze,gilt,chalk,gilt,ink,chalk};
 constexpr double step[]={0,.16,.22,.34,.55,.64,.69,.82,.90,.93,1.};
 for(int i=0;i<data.shore;i++){
    int j=(i+1)%data.shore;
    for(int k=0;k<10;k++){
      double b=step[k],e=step[k+1];
      quad(mix(rimPts[i],a[i],b),mix(rimPts[j],a[j],b),
           mix(rimPts[j],a[j],e),mix(rimPts[i],a[i],e),plies[k]);
    }
 }
}

void stamp(const Pleat& fold,double t,bool portrait){
 // As the map opens, unfold the proposal tab with its supporting panel.
 const bool a=fold.alt;
 double f=smooth(a?.72:.54,a?1.18:.90,t);
 if(f<=.007)return;
 double e=smooth(.93,1.44,t);
 double scale=portrait?.68:1.;
 double tx=mix(-1.534,portrait?-1.28:-1.72,e);
 double ty=mix(1.318,1.55,e);
 V ex=unit(fold.place(tx+.008,ty)-fold.place(tx,ty));
 V ey=unit(fold.place(tx,ty+.008)-fold.place(tx,ty));
 V ez=unit(cross(ex,ey));
 double h=.009+.017*smooth(.63,1.85,t);
 V label=fold.place(tx,ty)+ez*(h+.002);
 V port(siteX-.20,siteY+.05,slab+.038);
 double u=smooth(1.45,2.76,t);
 if(u>0.){
    vector<V> lead;
    for(int i=0;i<=24;i++){
       double s=u*i/24.;
       V pt=mix(label+V(.795*scale,0,0),port,s);
       pt.z+=.004+4*s*(1.-s)*.147;
       lead.push_back(pt);
    }
    tube(lead,.009,gilt);
 }
 // One order. Its enamel tab transfers from the raised plan into the
 // physical site. The cable remains attached to the junction at its foot.
 double k=smooth(portrait?2.66:2.96,3.99,t);
 V center=mix(label, V(siteX-.65*.049,siteY-2.39*.049,slab+.0006+.79*.049), k);
 center.z+=4*k*(1.-k)*.525;
 center.y-=4*k*(1.-k)*.324;
 V start=label+V(.779*scale,0,0);
 if(t>1.44){
    box(start+V(0,0,-.012),{.055,.123,.037},bronze);
    box(start+V(.023,0,.006),{.025,.078,.047},gilt);
 }
 double w=mix(.8*scale,.049*1.60,k)*f;
 double ht=mix(.21*scale,.049*.445,k)*f;
 double th=mix(h,.049*.12,k);
 obox(center,ex*w,ey*ht,ez*th,enamel);
 text("LINE-07",center+ez*(th+.0005),ex,ey,mix(.209*scale,.416*.049,k)*f,chalk);
}

void tower(V p,double h){
 // A miniature utility crossing. Insulator pairs and copper conductors.
 V a=p+V(0,0,h);
 for(int s:{-1,1}){
    V root=p+V(.024*s,0,0),top=a+V(.009*s,0,0);
    cyl(root,top,.0038,steel,5);
    cyl(root,a+V(-.009*s,0,-h*.05),.002,steel,5);
 }
 box(a,{.11,.01,.008},steel);
 for(int k:{-1,0,1})box(a+V(.043*k,0,.009),{.009,.009,.009},ink);
}

void infrastructure(double t){
 if(t<1.6)return;
 // Printed traces lift into physical connections up the coastal plain.
 vector<V> bases={ {-.897,-1.72,slab},{-1.062,-1.23,slab},{-1.12,-.67,slab},
    {-1.09,-.12,slab},{-.974,.32,slab},{-.80,.68,slab},{-.666,.958,slab},
    {-.551,1.184,slab},{-.432,1.316,slab} };
 vector<V> road;
 for(size_t i=0;i<bases.size();i++){
   double trigger=1.62+i*.123;
   double up=smooth(trigger,trigger+.43,t);
   if(!up)break;
   V p=bases[i]; double h=.142*up;
   road.push_back(p+V(.055,0,.002));
   if(up>.01)tower(p,h);
   if(i){
     V r=bases[i-1]+V(0,0,.142*smooth(trigger-.123,trigger+.307,t));
     V q=p+V(0,0,h);
     for(int k=-1;k<=1;k++){
       vector<V> span;
       for(int j=0;j<=6;j++){
         double a=j/6.;
         span.push_back(mix(r,q,a)+V(.043*k,0,.012-.12*a*(1-a)*up));
       }
       tube(span,.0029,k==0?gilt:ink,5);
     }
   }
 }
 tube(road,.018,bronze,8);
 for(auto& point:road)point.z+=.008;
 tube(road,.013,gilt,8);
 // Dense edge buildings, derived from a common grid. These are paper tabs
 // and compound volumes, not surveyed structures or plotted coordinates.
 for(int j=0;j<24;j++){
   V origin=mix(bases[j/3],bases[j/3+1],(j%3)/3.);
   double e=smooth(1.67+j*.043,2.13+j*.043,t);
   if(e<.002||j>20)continue;
   V offset=unit(bases[j/3+1]-bases[j/3]);
   V right(offset.y,-offset.x,0);
   for(int k=0;k<4;k++){
      int n=7+733*(31*j+13*k)%83;
      double w=.022+.004*(n%6),d=.027+.004*(n%8),h=e*(.024+.011*(n%10));
      V p=origin+right*(k==0?-.071:.074+.048*k)+offset*(.004*(n%8));
      if(j>14&&k>1)continue;
      obox(p+V(0,0,h*.5),right*w*.5,offset*d*.5,{0,0,h*.5},n%3?chalk:ink);
      obox(p+V(0,0,h),right*w*.52,offset*d*.52,{0,0,.003},n%4?steel:bronze);
   }
 }
}

void plant(double t){
 double risen=smooth(2.51,3.26,t);
 if(risen<=.001)return;
 // Match foundry::world at 1:20. Use the same open-bay geometry, water
 // basins on the east side and switchgear along the west edge.
 double f=.049;
 V center(siteX,siteY,slab+.0006);
 auto point=[&](double x,double y,double z){return center+V(x,y,risen*z)*f;};
 auto cube=[&](double x,double y,double z,double w,double d,double h,M m){
   box(point(x,y,z),V(w,d,h*risen)*f,m);
 };
 auto drum=[&](double x,double y,double z,double r,double h,M m){
    cyl(point(x,y,z),point(x,y,z+h),r*f,m,20);
 };
 cube(0,0,.18,10.4,7.4,.36,ink);
 cube(0,0,.39,10.13,7.1,.1,gilt);
 cube(0,0,.51,10,7,.19,steel);
 cube(.2,-1,.62,8.9,3.94,.09,ink);
 cube(-1.,.65,.83,4.44,4.13,.36,bronze);
 cube(-1.,1.8,1.83,4.2,1.92,1.86,chalk);
 cube(-1.,1.8,2.74,4.3,2.03,.19,ink);
 for(int i=-3;i<=3;i++) {
   cube(-1+i*.55,1.8,2.91,.46,1.8,.17,steel);
   cube(-1+i*.55,.814,1.8,.45,.072,1.06,glass);
   cube(-1+i*.55,.773,2.18,.39,.038,.107,amber);
 }
 for(int j=0;j<2;j++){
    double y=.91-2.24*j;
    drum(3.14,y,.63,.96,1.14,chalk);
    drum(3.14,y,1.77,.92,.061,steel);
    drum(3.14,y,1.835,.81,.048,aquamarine);
    drum(3.14,y,1.885,.14,.08,bronze);
    V hub=point(3.14,y,1.985);
    double phi=t*.82;
    obox(hub,rz({.041,0,0},phi),rz({0,.0021,0},phi),{0,0,.002*risen},gilt);
    for(int i=0;i<9;i++) {
       double a=2*PI*i/9;
       drum(3.14+.943*cos(a),y+.943*sin(a),1.76,.025,.29,bronze);
    }
 }
 for(int i=0;i<5;i++){
   double y=.67*i-1.55;
   cube(-4.18,y,1.17,1.02,.55,1.11,ink);
   cube(-4.18,y,1.74,1.05,.56,.13,chalk);
   for(int j=0;j<4;j++)cube(-4.18,y-.162+j*.105,1.88,.78,.045,.17,steel);
   for(int j:{-1,1})drum(-4.18+j*.32,y+.1,1.94,.075,.29,gilt);
 }
 for(int j=0;j<4;j++){
    double x=1.1+j*.56;
    drum(x,2.26,.63,.19,.79,steel);
    drum(x,2.26,1.28,.24,.14,bronze);
    drum(x,2.26,1.42,.21,1.17+j*.184,chalk);
    drum(x,2.26,2.59+j*.184,.22,.14,steel);
 }
 for(int i:{-1,1}){
   cube(-.65+i*1.59,-.56,1.72,.31,2.7,1.57,chalk);
   cube(-.65+i*1.59,-.56,2.53,.4,2.86,.154,bronze);
   cube(-.65+i*1.59,-1.86,2.11,.14,.13,.43,amber);
   cube(-.65+i*1.21,-.91,1.56,.21,1.86,.31,steel);
 }
 drum(-.65,-.47,1.01,1.14,.4,steel);
 drum(-.65,-.47,1.41,.953,.156,ink);
 drum(-.65,-.47,1.57,.921,.04,gilt);
 drum(-.65,-.47,1.61,.881,.038,glass);
 for(int j=-3;j<=3;j++){
   double at=j*.21,span=2*sqrt(.862*.862-at*at);
   cube(-.65+at,-.47,1.66,.021,span,.01,steel);
   cube(-.65,-.47+at,1.66,span,.021,.01,steel);
 }
 // The gantry and pickup shoe serve as the next shot's match point.
 cube(-.65,-2.39,.682,3.41,1.02,.052,gilt);
 for(int j=0;j<2;j++){
    double y=.33-j*.31;
    cube(-.50,y,2.96,3.24,.16,.24,ink);
    cube(-.50,y,3.09,3.25,.12,.035,steel);
    cube(-.50,y-.08,2.93,3.2,.025,.064,gilt);
    for(int k:{-1,1}){
       cube(-.65+k*1.64,y,2.73,.23,.21,.27,steel);
    }
 }
 double arm=.49;
 cube(arm,-.114,3.217,.545,1.44,.182,chalk);
 cube(arm-.287,-.112,3.22,.054,1.33,.135,enamel);
 cube(arm+.287,-.112,3.22,.054,1.33,.135,enamel);
 cube(arm,.23,3.23,.59,.37,.25,steel);
 for(int j=0;j<5;j++)cube(arm,.12+.04*j,3.36,.38,.023,.021,ink);
 drum(arm,-.683,3.202,.237,.213,ink);
 drum(arm,-.683,3.415,.244,.06,gilt);
 drum(arm,-.683,3.475,.212,.067,steel);
 drum(arm,-.683,2.81,.181,.392,chalk);
 drum(arm,-.683,2.76,.209,.05,enamel);
 drum(arm,-.683,2.53,.155,.23,steel);
 drum(arm,-.683,2.37,.098,.16,bronze);
 drum(arm,-.683,2.29,.043,.08,ink);
 tube({point(arm,-.683,3.542),point(arm,-.683,3.74),
       point(arm,-.514,3.83),point(arm,.23,3.81),point(arm,.33,3.56),
       point(arm,.33,3.36)},.0019,ink);

 for(int i=0;i<3;i++){
   cube(4.45-i*.17,-.45,1.03,.07,4.95,.09,bronze);
   cube(4.45-i*.17,2.02,.9,.07,.08,.24,bronze);
 }
}

void move(double t,bool P,bool alt){
 const V start(0,-6.3,6.7), focus(0,-.15,0);
 const double opening=P?57:36;
 const double reveal=smooth(.01,2.98,t);
 V hero=alt?V(1.8,-5.6,8.1):V(-.32,-3.08,9.69);
 V target=mix(focus,V(0,.05,.21),reveal);
 V eye=mix(start,hero,reveal);
 // A shallow parallax arc leads the emerging crests. Retain negative
 // space on the west coast for the proposal tab and the territory title.
 eye.x+=(alt?1:-1)*1.14*sin(reveal*PI);
 double fov=mix(opening,P?43.:37.4,reveal);
 if(t>2.55){
    double step=sat((t-2.55)/(5.19-2.55));
    double a=step*step*(2.-step);
    V dst(siteX-.65*.049,siteY-.47*.049,slab+.068);
    double distance=exp(mix(log(len(eye-target)),log(.444),a));
    V direction=unit(mix(unit(eye-target),unit(V(-.85,-1.72,1.63)),a));
    target=mix(target,dst,1.-pow(1.-a,2.55));
    // Clear the caption baseline at the final close-up. Keep the match
    // angle fixed while shifting the camera and focus together.
    if(!P)target+=V(-.013,-.054,0)*smooth(4.05,5.08,t);
    eye=target+direction*distance;
    fov=mix(fov,P?55.:34.,a);
 }
 camera(eye,target,fov);
}

void shot(int id,double t,bool P,bool alt){
 move(t,P,alt);
 #ifdef HAVE_NIB
 nib::desk();
 nib::sheet();
 #else
 box({0,0,-.14},{18,15,.15},M(0x44261e,.01,.55,0,1));
 box({0,0,-.028},{10,7,.056},chalk);
 #endif
 if(t<.015)return;
 Pleat fold(t,alt);
 fold.draw();
 topography(fold,t);
 stamp(fold,t,P);
 infrastructure(t);
 plant(t);
}
}
