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

// Original cursive lettering for the fictional first name Morris. Times in seconds from the first contact.
// The same spline drives the pressed pen and the exact growing ink endpoint.
struct Curve { double end; V a,b,c; };
struct Mark {V start; double begin; vector<Curve> arcs;};
// The name is a single connected stroke. Its curve clock is fitted to the
// original writing interval, with the remaining gesture reserved for the dot.
const Mark morris={{-2.36,.528},0.,{
    // The entry curl folds back into the capital's first downstroke.
    {.100,{-2.49,.768},{-1.837,1.260},{-1.945,.902}},
    {.242,{-2.026,.605},{-2.151,.161},{-2.19,.018}},
    {.404,{-2.068,.251},{-1.516,1.276},{-1.55,.944}},
    {.534,{-1.596,.603},{-1.746,.151},{-1.735,.083}},
    {.705,{-1.609,.357},{-.906,1.357},{-1.037,.882}},
    {.868,{-1.257,.209},{-1.407,-.241},{-1.014,.147}},
    // A closed oval, then the two shoulders of the linked r pair.
    {.941,{-.932,.245},{-.902,.545},{-.663,.55}},
    {1.099,{-.943,.662},{-1.251,-.058},{-.894,.014}},
    {1.229,{-.672,.06},{-.541,.542},{-.663,.55}},
    {1.316,{-.766,.373},{-.440,.28},{-.295,.564}},
    {1.351,{-.276,.608},{-.333,.558},{-.356,.473}},
    {1.430,{-.282,.405},{-.076,.553},{-.138,.399}},
    {1.556,{-.384,-.136},{-.121,-.080},{.181,.534}},
    {1.595,{.223,.620},{.166,.566},{.136,.474}},
    {1.674,{.228,.429},{.411,.548},{.338,.376}},
    {1.802,{.080,-.175},{.369,-.033},{.690,.530}},
    // An unbroken i. The nib slows and bears down at its turn.
    {1.889,{.843,.777},{.735,.559},{.644,.332}},
    {2.040,{.436,-.213},{.739,-.026},{1.041,.254}},
    // Schoolhand s: narrow peak, round descending bowl, short exit.
    {2.160,{1.227,.426},{1.401,.637},{1.372,.592}},
    {2.263,{1.307,.456},{1.686,.032},{1.176,.028}},
    {2.340,{.984,.032},{.936,.214},{1.033,.139}},
    {2.47,{1.108,.033},{1.656,.027},{1.900,.344}}
}};
constexpr double nameEnd=1.93, dotTouch=2.355, liftAt=2.47;
const V dotCenter={.821,.804};
V point(V p){return {p.x,-1.202+p.y*.942,.0045};}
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
            double r=1.32*force*(.35+.65*smooth(m.begin,m.begin+.074,s))*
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

// Two original impressions on the paper after the pen has lifted.
// The marks refer to the simulated line and its fictional signatory.
void impression(double age, int slot, double x, double y, double span, double angle){
    if(age<0.)return;
    V center{x,y,.003};
    V w=rz(X,angle)*(span*1.2), h=rz(Y,angle)*span;
    V p=center-(w+h)*.5;
    // Fresh ink compresses briefly into the stock.
    M paint(age<.064?0x971709:0xb42814,0,.78,0,2);
    tri(p,p+w,p+w+h,paint);faces.back().glyph=slot;
    tri(p,p+w+h,p+h,paint);faces.back().glyph=-slot;
}
void shot(double t,bool P){
    desk(); sheet();
    // Use the outside margin in widescreen, clear of the subtitle track.
    impression(t-4.89,1,P?.585:2.635,P?-1.951:.462,.853,-.035);
    impression(t-5.13,2,P?1.433:2.605,P?-1.972:-.406,.62,.047);
    double s=t-1.6;
    V p=write(morris,s*morris.arcs.back().end/nameEnd);
    V dot=point(dotCenter);
    if(s>=dotTouch){
        // A quick press after the s. No connecting line on the return.
        double u=smooth(dotTouch,dotTouch+.067,s);
        p=dot+V{-.011,.010,0}*(1.-u);
        if(u>0.)pool(dot,.060*sqrt(u),tint(s-dotTouch));
    }else if(s>nameEnd){
        double u=(s-nameEnd)/(dotTouch-nameEnd);
        p=mix(p,dot+V{-.011,.010,0},ease(u))+V{.041,.046,.21}*sin(PI*u);
    }
    if(s<0){
        double d=1.-smooth(.07,1.60,t);
        p=p+V{2.22,.15,3.1}*d+V{-.056,.086,.165}*(1.-smooth(.81,1.60,t));
    }else if(s>=liftAt){
        double d=smooth(2.47,3.398,s);
        p=p+V{2.71,.185,3.56}*d+V{.086,.016,.28}*smooth(2.47,2.80,s);
    }
    // The pen follows the s, comes back over the i and lifts off on cue.
    double wrist=mix(morris.start.x,1.54,smooth(-.1,nameEnd,s))
                 -.72*smooth(nameEnd,dotTouch,s);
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
