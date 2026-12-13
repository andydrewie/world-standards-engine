// LINE-07. Retain the original withdrawal. A *new* dated record then seats
// in the water slot. The customer entry and old dated records stay in place.
#include "../../before/film.hpp"
#define shot firstCut
#include "../../before/edit/scene.hpp"
#undef shot

namespace edit {
void restored(double t, bool portrait, bool alt) {
    if(t < 4.7) {
        history(t,portrait,alt);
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
            stage(card,point,1,-.09*(1-arrival),.175*(1-arrival));
        }
        stage(j,center);
    }
    double w=portrait?11.38+.26*spread-.16*rest:12.91+5.35*spread-.32*rest;
    look({0,-.76*spread,.16},w,portrait,.219+.052*spread);
}
void shot(int id,double t,bool portrait,bool alt){
    if(id==4)restored(t,portrait,alt);
    else firstCut(id,t,portrait,alt);
}
}
#define NO_NIB
#define NO_TERRAIN
#define NO_FOUNDRY
#include "../../before/render.cpp"
