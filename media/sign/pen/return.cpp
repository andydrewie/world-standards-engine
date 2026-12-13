// Reuse the original approach and unfolding with a shared initial heading.
// render.sh substitutes a call to opening() on a private copy of the plate.
#include "../../before/film.hpp"
namespace nib { void opening(double x); }
#define shot suspended
#include "nib/scene.hpp"
#undef shot

namespace nib {
void opening(double x){
    label("HOLD BUDGET",x,.322,4.52/width("HOLD BUDGET",1.),ink);
}
namespace decision {
void sheet(){
    nib::sheet(false);
    // The fictional signatory approves the partner budget only.
    box({-1.69,1.27,.006},{1.640,.467,.012},brass);
    box({-1.69,1.27,.012},{1.600,.425,.006},glaze);
    text("LINE-07",{-1.69,1.27,.018},X,Y,.219,ink);
    strip(-.34,1.27,.78,.020,foil);
    strip(-.34,1.21,.78,.008,foil);
    label("DECISION",.24,1.256,.196,ink);
    label("BUDGET APPROVED",-2.50,.654,4.53/width("BUDGET APPROVED",1.),ink);
    label("PARTNER LINE  REV C",-2.49,.146,4.52/width("PARTNER LINE  REV C",1.),ink);
    strip(-.24,-.097,4.50,.014,foil);
    strip(-.24,-1.407,4.50,.016,ink);
    label("SIGNATURE",-2.46,-1.62,.127,ink);
}

// An original gestural monogram. Times in seconds from the first contact.
// The same spline drives the pressed pen and the exact growing ink endpoint.
struct Curve { double end; V a,b,c; };
struct Mark {V start; double begin; vector<Curve> arcs;};
const Mark initials={{-2.08,.49},0.,{
    {.165,{-2.02,.10},{-1.39,.60},{-1.22,.90}},
    {.261,{-1.12,1.12},{-1.34,1.05},{-1.48,.76}},
    {.423,{-1.64,.42},{-1.79,-.04},{-2.02,-.04}},
    {.49, {-2.22,-.04},{-1.91,.14},{-1.66,.09}},
    {.558,{-1.26,.01},{-1.26,.00},{-1.05,.34}},
    {.655,{-.884,.56},{-1.33,-.16},{-1.007,.085}},
    {.761,{-.86,.22},{-.62,.52},{-.80,.20}},
    {.838,{-.944,-.026},{-.71,.156},{-.48,.45}},
    {.996,{-.25,.80},{.256,1.201},{.067,.92}},
    {1.153,{-.10,.677},{-.276,.117},{-.406,.016}},
    {1.293,{-.22,.433},{.046,.848},{.362,.814}},
    {1.373,{.694,.760},{.344,.450},{-.076,.408}},
    {1.493,{.149,.395},{.288,-.137},{.553,.135}},
    {1.567,{.709,.292},{.73,.435},{.587,.184}},
    {1.633,{.46,-.01},{.722,.20},{.872,.286}},
    {1.694,{1.004,.352},{.74,.017},{.924,.138}},
    {1.766,{1.076,.22},{1.13,.35},{1.15,.234}},
    {1.93,{1.18,.064},{1.65,.215},{1.933,.593}},
}};
const Mark flourish={{1.451,.189},2.10,{
    {2.284,{.911,.016},{-1.03,-.244},{-.972,-.167}},
    {2.47,{-.911,-.064},{1.65,.056},{2.029,.092}}
}};
V point(V p){return {p.x,-1.115+p.y*.874,.0045};}
V cubic(V p,const Curve &q,double u){
    double v=1.-u;
    return p*(v*v*v)+q.a*(3*v*v*u)+q.b*(3*v*u*u)+q.c*(u*u*u);
}
M tint(double age){
    // Fade fresh ink to deep blue as it sinks into the paper.
    double wet=1.-smooth(.0,.102,age);
    int color=0x042853+(int(27*wet)<<8)+int(46*wet);
    return M(color,.035*wet,.38-.14*wet);
}
void pool(V center,double radius,M paint){
    // Round turns where the split tines briefly slow down.
    V last=center+X*radius;
    for(int i=1;i<=18;i++){
        V cur=center+rz(X,i*PI/9)*radius;
        tri(center,last,cur,paint);
        last=cur;
    }
}
V write(const Mark &m,double t){
    double t0=m.begin;
    V start=m.start,p=point(start);
    if(t<=t0)return p;
    V prior;
    bool fresh=true;
    for(auto &arc:m.arcs){
        double span=arc.end-t0;
        constexpr int steps=34;
        for(int j=1;j<=steps;j++){
            double s=min(t,t0+span*j/steps), u=sat((s-t0)/span);
            V q=point(cubic(start,arc,u));
            V tangent=unit(q-p);
            double force=(.56+.44*sin(3.43*s+.57))*.004+
                         .008+.0125*max(.0,-tangent.y)+.004*abs(tangent.x);
            double r=force*(.35+.65*smooth(m.begin,m.begin+.074,s))*
                     (1-.68*smooth(m.arcs.back().end-.12,m.arcs.back().end,s));
            V normal=cross(Z,tangent)*r;
            M paint=tint(t-s);
            if(fresh)prior=normal;
            if(fresh||dot(prior,normal)<.84*r*len(prior))
                pool(p,max(r,len(prior)),paint);
            quad(p-prior,q-normal,q+normal,p+prior,paint);
            prior=normal;fresh=false;p=q;
            if(s>=t)return p;
        }
        t0=arc.end;start=arc.c;
    }
    return p;
}

void cameraMove(double t,bool P){
    double enter=smooth(.44,1.625,t),exit=smooth(3.81,4.93,t);
    double dolly=enter*(1.-exit),run=smooth(1.61,3.510,t);
    double hold=smooth(4.9,6.84,t);
    V look{-.232,.084-.176*exit,0},offset{.32-.52*exit,-6.74,8.046};
    double f=P?51.1:24.15;
    if(P){
        look=mix(look,V{-.26,-.346,.012},dolly);
        offset=mix(offset,V{-.16,-4.34,6.958},dolly);
        f=mix(f,57.5,dolly);
    }else{
        // Move with the downstrokes, then make room for the backstroke.
        double sweep=smooth(3.333,3.934,t);
        look=mix(look,V{mix(-1.342,.802,run)-.391*sweep,-.756-.04*sweep,.046},dolly);
        offset=mix(offset,V{mix(-.71,-.16,run),-3.526,3.36}*(1.+.305*sweep),dolly);
        f=mix(f,17.7,dolly);
    }
    camera(look+offset*(1.-.051*hold),look,f);
}

void shot(double t,bool P){
    desk(); sheet();
    double s=t-1.6;
    V p=write(initials,s);
    if(s<0){
        double d=1.-smooth(.07,1.60,t);
        p=p+V{2.22,.15,3.1}*d+V{-.056,.086,.165}*(1.-smooth(.81,1.60,t));
    }else if(s>1.93&&s<2.10){
        double q=(s-1.93)/.17;
        p=mix(p,point(flourish.start),smooth(0.,1.,q))+Z*(.112*sin(PI*q));
    }else if(s>=2.10){
        p=write(flourish,s);
        double d=smooth(2.47,3.398,s);
        p=p+V{2.71,.185,3.56}*d+V{.086,.016,.28}*smooth(2.47,2.80,s);
    }
    // Wrist rotation follows the whole gesture, letting the point move
    // independently on the fast backstroke.
    double wrist=mix(initials.start.x,1.33,smooth(-.1,1.932,s))
                 -.6*smooth(2.03,2.29,s)+.94*smooth(2.29,2.64,s);
    double yaw=.145-.035*wrist+.042*sin(s*3.25);
    double lift=.80-.065*wrist+.053*sin(s*5.61+.4);
    double twist=.654+.071*cos(s*7.);
    if(s<3.4){
        Pen pen(p+Z*.026,yaw,lift,twist);
        pen.point=pen.point-pen.axis*.016; // sphere contact patch at spline endpoint
        pen.draw();
    }
    cameraMove(t,P);
}
} // namespace decision

void shot(int id,double t,bool portrait,bool alt){
    if(id==1)decision::shot(t,portrait);
    else suspended(id,t,portrait,alt);
}
} // namespace nib

#define NO_FOUNDRY
#define NO_EDIT
#include "render.cpp"
