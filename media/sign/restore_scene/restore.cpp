// LINE-07. Retain the original withdrawal. A *new* dated record then seats
// in the water slot. The customer entry and old dated records stay in place.
#include "../../before/film.hpp"
#include "../../before/foundry/scene.hpp"
#define HAVE_FOUNDRY
namespace edit { void amount(int, bool, V, double); }
#define shot firstCut
#include "plates.hpp"
#undef shot
#include "quote.hpp"
#ifdef WSE_SIGNAL_CUT
#include "signal.hpp"
#endif

namespace edit {
// Keep the lens square to the type. During the entrance the plant can
// still be seen from the side. Once the machine opens, +Y is screen up.
void level(V center,double width,bool tall,double incline=0) {
    double h=width*(tall?16./9:9./16),d=max(16.,h*.95);
    camera(center+rx(Z*d,incline),center,atan(h*.5/d)*360/PI,rx(Y,incline));
}
struct Track { V target; double width; };
// At the traveling check's depth, frame width is its rightward offset
// divided by the requested fraction from center. These normalized marks
// drive the light reflection in media/sign/alarm.py at the same times.
Track lockOn(double x,double y,double row,double height,bool tall) {
    double w=3.79/(x-.5);
    return {{0,row+(y-.5)*w*(tall?16./9:9./16),height},w};
}
void comparison(int id,double t,bool tall) {
    // Preserve the source push, slide and focus changes. On the gate the
    // centerline follows the partner row while the other plans move away.
    V center=lens.target;
    double w=2*len(lens.e-center)*tan(lens.fov*PI/360)*(tall?9./16:16./9);
    if(id==3) {
        double reveal=smooth(.20,1.68,t),focus=smooth(2.29,3.36,t);
        double select=smooth(5.72,7.31,t);
        auto rail=lockOn(tall?.839+.011*select:.761+.086*select,
                         tall?.5-.054*select:.498-.169*select,
                         0,.265+.95*select,tall);
        level(mix(center,rail.target,focus),mix(w,rail.width,focus),tall,.76*(1-reveal));
    }else level(center,w,tall);
}

#include "riser.hpp"
void restored(double t, bool portrait, bool alt) {
    if(t < 4.7) {
        history(t,portrait,alt);
        level({0,.5*(1-smooth(2.06,2.47,t)),.625},portrait?11.38:12.91,portrait);
        return;
    }
    double spread=smooth(4.70,6.11,t);
    double arrival=smooth(5.47,6.34,t);
    double lower=smooth(6.755,7.16,t);
    double dock=smooth(6.76,7.08,t);
    double rest=smooth(7.07,8.60,t);
    // File the prior sheets below this one, leaving their issue tabs exposed.
    // New and prior dates are assessment dates. 10 FEB is the test deadline.
    bed(t*.198+.7+spread*.4);
    for(int i=0;i<3;i++){
        bool first=i==0, last=i==2, clear=last&&dock>.76;
        // The board on top starts as the original 20 Dec snapshot and
        // begins its next review only after a copy slides into the archive.
        V center(0,-(2-i)*.78*spread,last?.36+.11*spread:first?-.137:.106);
        size_t j=faces.size();
        frame({0,0,-.52},{9.908,4.08,.157},.21,metal);
        frame({0,0,-.41},{9.78,4.,.11},.195,last?shell:ivory);
        // Mechanical tracks stay on the active reader. Filed copies lie
        // flat below it with just their dated index strips exposed.
        if(last){
            tracks({0,.99,0},"WATER",clear?"10 FEB":"CHECK DATE",clear?1:0,1-dock);
            tracks({0,-.59,0},"BUYER","REV  C",1);
        }
        for(int s:{-1,1})box({s*3.188,-1.62,-.27},{2.632,.042,.018},metal);
        string date=first?"14 DEC   /   FILED":last&&t>=5.68?"21 DEC   /   REVIEW":"20 DEC   /   REVIEW";
        label(date,{0,-1.63,-.28},.242+.044*spread,last?ivory:ink);
        if(last&&arrival>0&&!clear){
            // Ivory evidence slips back from the right. Unlike the original
            // orange tab the replacement has a green index and a review label.
            V point(.71+(1-arrival)*9.4,.99+.24*(1-arrival),
                    .30+.40*(1-lower)+.30*(1-arrival));
            point.z-=.68*lower;
            size_t card=faces.size();
            frame({0,0,0},{3.96,1.43,.128},.12,ivory);
            box({-1.749,0,.065},{.28,1.307,.044},teal);
            label("REVIEWED",{.108,.284,.069},.184,ink);
            label("10 FEB",{.108,-.195,.069},.4,ink);
            stage(card,point);
        }
        stage(j,center);
    }
    auto water=lockOn((portrait?.826:.708)+.004*rest,
                      portrait?.411-.001*rest:.322-.002*rest,.99,.735,portrait);
    level(mix({0,0,.625},water.target,spread),
          mix(portrait?11.38:12.91,water.width,spread),portrait);
}
void shot(int id,double t,bool portrait,bool alt){
#ifdef WSE_SIGNAL_CUT
    if(id==1)return signal_cut::price(t,portrait,alt);
    if(id==2)return signal_cut::filing(t,portrait,alt);
#endif
    if(id==3 && t>8.3-.93) return liftReview(t-8.3,portrait,alt);
    if(id==4 && t<4.7) return liftReview(t,portrait,alt);
    if(id==4)restored(t,portrait,alt);
    else if(id==1)quotation(t,portrait,alt);
    else if(id==2){
        fact(t,portrait,alt);
        // The three original ivory keys lock in their established order.
        // Preserve the approach and the hold on the assumed amount.
        double c=smooth(1.93,2.94,t), end=smooth(4.56,6.97,t);
        double width=(portrait?11.14:16.12)+.77*(1-c)-end*.244;
        level({0,portrait?.158:.045,.15},width,portrait);
    }
    else if(id==3){
        firstCut(id,t,portrait,alt);
        comparison(id,t,portrait);
    }else throw runtime_error("This lens is for PRICE, FACT, GATE and REOPEN.");
}
}
#define NO_NIB
#define NO_TERRAIN
#define NO_FOUNDRY
#define NO_EDIT
#define HAVE_EDIT
#include "../../before/render.cpp"
