#pragma once
// Director's alternative. The same contract, four inscriptions and frame
// clock as the full-view edit. Follow the contacts inside a two-stage lock.
namespace edit {
namespace signal_cut {
const M enamel(0x073235,.18,.32), copper(0xd07f41,.77,.23,0,3),
        light(0x51fff0,.16,.38,.42);
void ring(V c, double r, double w, double z, M color, int n=128){
    for(int i=0;i<n;i++){
        V a=rz(X,i*2*PI/n), b=rz(X,(i+1)*2*PI/n);
        quad(c+a*(r-w),c+a*r,c+b*r,c+b*(r-w),color);
        quad(c+a*r,c-Z*z+a*r,c-Z*z+b*r,c+b*r,color);
        quad(c+a*(r-w),c+b*(r-w),c-Z*z+b*(r-w),c-Z*z+a*(r-w),color);
    }
}
void squareLens(V c,double span,bool P){
    double h=span*(P?16./9:9./16), d=30;
    camera(c+Z*d,c,atan(h*.5/d)*360/PI,Y);
}
void dial(V center, double r, double spin){
    // Ratchet teeth advance with the quote. The lock keeps its keyway.
    cyl(center-Z*.32,center,r,ink,144);
    ring(center+Z*.061,r,.132,.14,metal);
    ring(center+Z*.063,r-.195,.032,.07,copper);
    ring(center+Z*.059,r-.725,.049,.07,metal);
    ring(center+Z*.072,r-.825,.089,.13,silver);
    for(int k=0;k<120;k++){
        double a=k*PI/60+spin;
        V u=rz(X,a),v=rz(Y,a);
        bool index=k%5==0;
        obox(center+u*(r-.491)+Z*.063,u*(index?.191:.093),v*(index?.048:.017),Z*.043,index?metal:silver);
        obox(center+u*(r+.098)-Z*.119,u*.132,v*.078,Z*.091,copper);
        if(k%10==0)washer(center+u*(r-1.163)+Z*.045,.116,a);
    }
}
void price(double t, bool P, bool zh){
    double release=smooth(.045,.855,t), flip=smooth(2.03,2.52,t);
    double close=smooth(2.89,3.86,t),stop=smooth(3.86,4.09,t);
    double settle=smooth(4.06,5.48,t);
    bed(t*.125+flip*.56);
    V axis(0,P?.48:.09,-.16);
    for(int s:{-1,1}){
        for(int j:{-1,1})
            gear({s*(P?4.652:6.07),j*(P?5.56:2.01),-.183},P?1.648:1.348,
                 s*(.14*t+flip*PI*.25+close*.566));
    }
    dial(axis,P?5.97:4.917,-.036*t-flip*PI/6+close*PI/12);
    // Start tightly on the actual treatment basins before pulling back.
    V plantPos(0,P?2.04:1.019,.254);
    size_t a=faces.size();
    frame(-Z*.21,{10.375,7.14,.224},.317,metal);
    foundry::world(t);
    double size=P?.717:.531;
    stage(a,plantPos,size);
    // Cam and trunnions. The denomination belongs to each face.
    double span=P?9.074:9.116, height=P?2.082:1.894;
    V hub(0,P?-1.838:-1.995,.44+.891*sin(PI*flip));
    for(int s:{-1,1}){
        cyl(hub+X*(s*span*.49),hub+X*(s*6.29),.169,copper,24);
        for(int i=0;i<6;i++){
            V m=hub+X*(s*(span*.5+.21+i*.151));
            cyl(m,m+X*s*.071,.346,i%2?metal:ink,26);
        }
    }
    for(int k:{0,1}){
        size_t plate=faces.size();
        frame({0,0,.052},{span,height,.098},.15,metal);
        frame({0,0,.11},{span-.119,height-.138,.04},.116,copper);
        frame({0,0,.136},{span-.226,height-.226,.036},.085,ink);
        amount(k,zh,Z*.161-Y*.222,span-.92);
        stage(plate,hub,1,0,(flip-k)*PI);
    }
    // Opposing keys stop short. What changed was the price, never the
    // revision that was approved. Both buyer and proposal remain readable.
    double dist=(1-close)*9.86+.16*stop;
    if(t>2.91){
        double shutter=smooth(2.91,3.64,t);
        frame(plantPos+Z*1.496,{7.528*shutter,P?3.692:3.535,.131},.09,enamel);
    }
    for(int s:{-1,1}){
        V plate(s*(1.925+dist),plantPos.y,2.032);
        V pin=plate+X*s*1.474;
        for(int j:{-1,1}){
            V q=pin+Y*(.776*j);
            cyl(q,q+X*(s*6.59),.117,silver,22);
            for(int k=1;k<10;k++){
                V u=q+X*(s*(.317+.176*k));
                cyl(u,u+X*s*.082,.18,k==1?copper:metal,16);
            }
        }
        M color=s<0?ink:snow;
        frame(plate,{3.292,3.385,.37},.198,ink);
        frame(plate+Z*.21,{3.227,3.306,.092},.162,metal);
        frame(plate+Z*.267,{3.11,3.187,.068},.142,s<0?ivory:tang);
        V front=plate+Z*.302;
        label(s<0?"BUYER":"PARTNER",front+Y*1.179,.273,color);
        label(s<0?"B":"C",front,1.477,color);
        label(s<0?"APPROVED":"PROPOSED",front-Y*1.175,.232,color);
        for(int i=-3;i<=3;i++)
            box(plate-X*s*1.682+Y*i*.31,{.258,.161,.166},metal);
    }
    if(stop>0){
        V led(0,plantPos.y,2.243);
        cyl(led,led+Z*.16,.537*stop,ink,48);
        cyl(led+Z*.161,led+Z*.182,.476*stop,tang,48);
        for(int s:{-1,1})obox(led+Z*.199,rz(X*.323*stop,s*PI*.25),rz(Y*.069*stop,s*PI*.25),Z*.016,snow);
    }
    V detail=plantPos+V{3.125*size,.09,.72*size};
    double wide=P?10.23:14.09;
    V rest(0,P?.18:-.422,.606);
    squareLens(mix(detail,rest,release),mix(P?2.566:6.259,wide,release)+close*(P?.61:.672)-settle*.262,P);
}
void filing(double t,bool P, bool zh){
    double roll=smooth(3.75,4.47,t), settle=smooth(4.59,6.965,t);
    double registerTime[3]={.876,1.826,2.839};
    double signal=smooth(2.832,3.38,t);
    bed(t*.095+roll*.72);
    V rail(0,P?2.029:1.373,0);
    double cardH=P?2.99:2.311;
    double faceY=P?-2.14:-1.557;
    double faceH=P?2.398:2.161;
    // Three channels, each switched only by its own key. The moving strip
    // propagates to the drum, with the CIK, date and denomination pinned.
    for(int i=-1;i<=1;i++){
        double strike=registerTime[i+1];
        double seat=smooth(strike-.821,strike,t);
        double send=smooth(strike,strike+.44,t);
        double x=i*3.013;
        V slot=rail+X*x;
        double yTop=rail.y-.5*cardH+.339, yBot=faceY+.5*faceH-.167;
        for(int col=-2;col<=2;col++){
            V start(x+col*.362,yTop,-.264);
            double d=yTop-yBot;
            V end=start-Y*d;
            cyl(start,end,.104,ink,16);
            cyl(start+Z*.092,end+Z*.092,.065,copper,14);
            if(send>.0001){
                V h=start-Y*d*send+Z*.18;
                cyl(start+Z*.18,h,.055,teal,12);
                double head=min(.309,send*d);
                cyl(h,h+Y*head,.067,light,12);
            }
            for(int k=1;k<=4;k++){
                double y=yTop+.7+k*.846;
                V node(x+col*.361,y,-.45);
                cyl(node,node+Y*.84,.051,metal,10);
            }
        }
        frame(slot-Z*.228,{2.975,cardH+.135,.367},.162,metal);
        frame(slot-Z*.065,{2.906,cardH+.043,.184},.128,bottom);
        for(int j:{-1,1}){
            box(slot+X*(1.149*j),{.106,cardH*.762,.159},metal);
            washer(slot+X*(1.149*j)+Y*(.34*cardH)+Z*.084,.093,.55);
        }
        double stagger=t-strike,engaged=smooth(-.104,.024,stagger);
        V p=slot+Y*((1-seat)*(P?12.21:7.84))+Z*(.262+.52*(1-engaged));
        frame(p,{2.841,cardH,.348},.115,metal);
        frame(p+Z*.185,{2.718,cardH-.122,.047},.091,ivory);
        V front=p+Z*.21;
        label(i<0?"ENTITY / CIK":i==0?"AS OF":"UNIT",front+Y*(cardH*.243),.222,ink);
        label(i<0?"0001046179":i==0?"31 DEC 2025":"TWD",front-Y*(cardH*.101),i==1?.552:.287,ink);
        box(front+Y*(cardH*.097),{2.26,.038,.01},teal);
        frame(front-Y*(cardH*.334),{1.053,.112,.03},.041,stagger>=0?teal:copper);
    }
    // The screen turns once. All three keys stay put as the inscription
    // changes from the reported amount to the assumed limit.
    V hub(0,faceY,.207+1.057*sin(PI*roll));
    for(int s:{-1,1}){
        cyl(hub+X*(s*4.51),hub+X*(s*6.41),.138,copper,18);
        gear(hub+X*s*5.23,.612,s*(roll+t*.024));
    }
    for(int k:{0,1}){
        size_t plate=faces.size();
        frame({0,0,.082},{9.086,faceH,.161},.143,signal<.98?copper:metal);
        frame({0,0,.175},{8.918,faceH-.154,.046},.111,k?teal:ink);
        amount(k+2,zh,Z*.201-Y*.24,8.32);
        stage(plate,hub,1,0,(roll-k)*PI);
    }
    double end=P?10.39:13.68;
    double arrive=smooth(.01,2.912,t);
    // Follow the arriving contacts before the complete context fills the frame.
    V c(0,(P?0:-.145)+(1-arrive)*(P?.913:.145)-settle*(P?.93:.284),.268);
    squareLens(c,end+(1-arrive)*(P?.198:1.09)-settle*(P?.286:.508),P);
}
}
}
