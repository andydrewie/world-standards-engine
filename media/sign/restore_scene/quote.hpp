#pragma once
#include "prices.hpp"

namespace edit {
void inscribe(const string &s, V p, double h){
    // Slots above 32 contain the Noto Sans Latin face. The lower
    // slots hold the extra symbols inserted by amounts.py.
    double start=-width(s,h)*.5;
    for(unsigned char ch:s){
        double w=advances[ch]*h;
        V c=p+X*(start+w*.5);
        if(ch>32)label(string(1,ch),c,h,snow);
        else if(ch<32){
            V d=X*w*1.2,v=Y*w;
            V q=c-(d+v)*.5+Z*.007;
            tri(q,q+d,q+d+v,snow);faces.back().glyph=ch;
            tri(q,q+d+v,q+v,snow);faces.back().glyph=-ch;
        }
        start+=w;
    }
}

// The drum has a single unit-bearing inscription. Its three parts share the
// same face, reflection and axle as the rest of the physical instrument.
void amount(int i, bool zh, V p, double size) {
    auto a=prices[i][zh];
    double left=zh?1.91:1.77,right=zh?1.18:2.13;
    double gap=.24, center=size-left-right-2*gap;
    double digitHeight=min(.848,center/width(a.digits,1));
    double shift=(left-right)*.5;
    M lit(i==3?0xfff4da:0xffab60,.09,.39,.14);
    label(a.digits,p+X*shift,digitHeight,lit);
    double letter=i<2?.41:.44;
    inscribe(a.prefix,p+X*((left-size)*.5),min(letter,left/width(a.prefix,1)));
    inscribe(a.unit,p+X*((size-right)*.5),min(letter,right/width(a.unit,1)));
    double gapAbove=i>=2?.847:.756;
    inscribe(a.legend,p+Y*gapAbove,zh?.335:.296);
}

void quotation(double t, bool tall, bool zh) {
    double enter=smooth(.03,1.04,t),turn=smooth(2.03,2.52,t);
    double w=tall?11.68:16.92, h=w*(tall?16./9:9./16);
    bed(.4*t+.75*turn);
    double d=52.;
    // In portrait the plant, quote and open contact are stacked. Wide
    // uses the extra space to flank the plant with the two revisions.
    V rack(0,tall?.0:.032,-.16);
    double rw=tall?10.96:14.61, rh=tall?12.43:6.64;
    frame(rack-Z*.12,{rw,rh,.25},.28,metal);
    frame(rack,{rw-.14,rh-.155,.14},.24,shell);
    for(int s:{-1,1}){
        for(int j:{-1,1})washer(rack+V{s*(rw*.5-.28),j*(rh*.5-.32),.08},.108,.34*j);
        if(tall)for(int j=-16;j<=16;++j)
            box(rack+V{s*5.22,j*.33,.069},{.127,.042,.043},j%4?silver:metal);
    }
    V c(0,tall?2.811:.933,.445);
    size_t factory=faces.size();
    frame(-Z*.22,{10.24,7.03,.23},.17,metal);
    foundry::world(t);
    stage(factory,c,tall?.924:.636);
    V row(0,tall?-4.251:.948,.308);
    for(int s:{-1,1}){
        V p=row+X*s*((tall?3.222:5.272)+.178*(1-enter)-.136*sin(PI*turn));
        double height=tall?2.636:4.11, span=tall?3.51:3.034;
        for(int j=-2;j<=2;j++){
            V mount=p-X*s*(span*.5+.12)+Y*j*.33;
            if(tall)cyl(row+Y*j*.25,mount,.055,silver);
            box(mount,{.405,.154,.185},metal);
        }
        frame(p,{span,height,.358},.157,metal);
        frame(p+Z*.179,{span-.155,height-.147,.066},.109,s<0?ivory:tang);
        M m=s<0?ink:snow;
        label(s<0?"BUYER":"PARTNER",p+Z*.215+Y*height*.305,.309,m);
        label(s<0?"B":"C",p+Z*.215-Y*height*(tall?.105:.033),height*(tall?.49:.397),m);
        if(!tall){
            box(p+Z*.215-Y*1.102,{2.35,.032,.01},m);
            label(s<0?"APPROVED":"PROPOSED",p+Z*.215-Y*1.479,.232,m);
        }
    }
    if(tall){
        gear(row+Z*.085,1.034,t*.09+turn*PI*.5);
        cyl(row+Z*.176,row+Z*.309,.809,russet,48);
        cyl(row+Z*.31,row+Z*.343,.722,tang,48);
        for(int s:{-1,1})obox(row+Z*.36,rz(X*.513,s*PI*.25),rz(Y*.103,s*PI*.25),Z*.033,snow);
    }
    double span=tall?9.645:8.963, height=tall?2.013:1.802;
    V hub={0,tall?-1.616:-2.229,.24+.815*sin(PI*turn)};
    for(int s:{-1,1}){
        cyl(hub,hub+X*(s*(span*.5+.235)),.126,metal,18);
        if(!tall){
            V a={s*5.532,-2.212,.097};
            gear(a,.847,s*(turn*PI*.5+t*.27));
            for(int j=0;j<=2;++j)box(a+X*(s*1.08)+Y*(j-1)*.26,{.55,.056,.062},metal);
        }
    }
    for(int k:{0,1}){
        size_t plate=faces.size();
        frame({0,0,.071},{span,height,.14},.146,metal);
        frame({0,0,.144},{span-.168,height-.151,.027},.118,ink);
        amount(k,zh,Z*.16-Y*.225,span-.72);
        stage(plate,hub,1,0,(turn-k)*PI);
    }
    V target{0,0,.51};
    double view=h*(1.+.048*(1-enter)-.008*smooth(3.6,5.5,t));
    camera(target+Z*d,target,atan(view*.5/d)*360/PI,Y);
}
}
