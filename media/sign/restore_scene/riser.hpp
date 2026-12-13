// Up is +Y. The actuator ends at the latch. A preloaded spring and a
// viscous damper couple the illustrated load to it. At rest the spring
// carries the weight. Recompute from rest so arbitrary frame seeks agree.
struct LiftSample { double ram,load; };
LiftSample carriage(double t){
    constexpr double dt=1./1200, omega=17.5, damping=.64;
    constexpr double g=9.81/.15; // rig scale: 15 cm per scene unit
    constexpr double low=-4.68, high=1.34, travel=high-low;
    constexpr double start=-13./30, duration=.185-start;
    double v=0,y=low,drive=low;
    for(int i=-520;i<lround(min(1.,t)/dt);i++){
        double x=sat((i*dt-start)/duration);
        drive=low+travel*x*x*x*(10+x*(-15+6*x));
        double speed=travel*30*x*x*(1-x)*(1-x)/duration;
        double suspension=omega*omega*(drive-y+g/(omega*omega));
        double dashpot=2*damping*omega*(speed-v);
        v+=(suspension+dashpot-g)*dt;
        y+=v*dt;
    }
    if(y+2.04>=3.70) throw runtime_error("upper rail interference");
    return {drive,y};
}

void jacks(LiftSample pos,double floor,double lower) {
    // The carrier plate is attached to the load. Its polished inner
    // posts can move a little farther than the driven outer sleeves.
    double contact=pos.load-2.04-lower;
    for(int s:{-1,1}){
        V base{s*3.49,floor,.1};
        double piston=contact-floor-.13;
        if(piston>.02){
            double sleeve=clamp((pos.ram-2.04-lower-floor)*.58,.025,piston+.01);
            cyl(base,base+Y*sleeve,.16,metal,20);
            cyl(base,base+Y*piston,.107,silver,20);
            if(sleeve>.15){
                cyl(base+Y*(sleeve-.102),base+Y*sleeve,.21,ink,20);
                cyl(base+Y*(sleeve-.056),base+Y*sleeve,.213,metal,20);
            }
            if(piston>.205) {
                cyl(base+Y*(piston-.108),base+Y*piston,.225,metal,20);
                box({s*3.49,contact-.162,.10},{.74,.135,.34},ink);
            }
        }
    }
    if(contact>floor-.01){
        frame({0,contact-.115,.088},{9.54,.234,.26},.088,metal);
        frame({0,contact-.115,.232},{9.16,.099,.047},.041,ink);
        for(int i:{-1,1})for(int k=0;k<3;k++)
            box({i*(3.86+k*.22),contact-.115,.263},{.133,.053,.025},amber);
    }
}
// One continuous rig for the end of GATE and start of REOPEN.
// Local time zero is the title change at 39.800 s. Positive Y is screen up.
void liftReview(double t,bool tall,bool alt) {
    double lift=smooth(-.93,-.105,t), retract=smooth(-.525,-.08,t);
    double reveal=smooth(-.575,-.052,t), ready=smooth(-.93,-.568,t);
    double view=smooth(-.865,-.034,t), returnRails=smooth(3.79,4.62,t);
    double filing=smooth(2.18,4.47,t);
    double clock=mix((8.3+t)*.31+2,.198*t+.7*smooth(.77,1.95,t),smooth(-.90,.305,t));
    bed(clock);
    const double ledge=-2.39;
    // Raise the selected contact into the upper roller. The other tracks
    // have cleared the frame. The paired side studs retreat as it turns.
    for(int s:{-1,1})for(int k:{-1,1}) {
        V p(s*4.904,k*2.78,-.761);
        double h=1.776*(1-smooth(-.86,-.21,t));
        if(h>.002){cyl(p,p+Z*h,.156,metal);washer(p+Z*h,.133,t+8.3);}
    }
    if(retract<1) {
        size_t bar=faces.size();
        tracks({0,0,0},"PARTNER","REV  C",1);
        stage(bar,{0,3.875*lift,.95-2.74*retract},1,0,-1.45*retract);
    }

    // The lower shutter separates at the brass seam. A pair of telescoping
    // guides with captive shoes is exposed behind it.
    double aperture=ready*(1-returnRails);
    double gap=4.93*reveal;
    for (int s:{-1,1}) {
        double x=4.36*s;
        if(aperture>.001){
            double y=mix(-1.77,2.89,ready);
            double h=(y-ledge)*aperture;
            frame({x,ledge+h*.5,-.30},{.24,h,.18},.045,ink);
            box({x,ledge+h*.5,-.17},{.072,h,.06},metal);
            for(int k=0;k<20;k++) {
                double j=.136+k*.276;
                if(j<h)box({x+.097*s,ledge+j,-.16},{.16,.05,.088},metal);
            }
        }
        // The shutters unroll from the existing brass seam. Their centre
        // edges part on rack guides. Fins disappear into the side pockets.
        if(ready>0 && reveal<1) {
            double width=4.93-gap;
            double depth=2.78*ready, bottomY=-1.77-.57*ready;
            double cy=bottomY+depth*.5, cx=s*(gap+width*.5);
            frame({cx,cy,.07},{width,depth,.124},.041,shell);
            for(int k:{-1,1})
                box({cx,cy+k*.466*depth,.144},{width,.043,.026},metal);
            for(int k=0;k<16;k++) {
                double rail=.312+k*.303;
                if(rail<width-.07) box({s*(gap+rail),cy,.137},{.108,.79*depth,.031},ink);
            }
            if(width>.018){
                double xMid=s*(gap+min(.066,width*.5));
                box({xMid,cy,.188},{min(.094,width*.81),depth,.099},metal);
                if (width>.47 && depth>.5)
                    for(int k:{-1,1})washer({s*(gap+.266),cy+k*depth*.330,.172},.093,clock);
            }
        }
    }

    // The brass front lip physically conceals the incoming carrier.
    // Draw the same dated sheets and orange extension slip as the
    // following shot so a title change never swaps the mechanism.
    if(t>=-13./30) {
        LiftSample pos=carriage(t);
        double lower=1.34*filing;
        double extend=smooth(-.41,.024,t);
        // Transfer to the archive bed before the guide rails retract.
        // Pull the empty crosshead down behind the apron.
        if(t<4.44) {
            size_t base=faces.size();
            jacks(pos,ledge,lower);
            stage(base,{0,-1.48*smooth(3.78,4.44,t),0});
        }
        size_t start=faces.size();
        history(max(0.,t),tall,alt,false);
        stage(start,{0,pos.load-lower,-.31*(1-extend)},1,0,-.12*(1-extend));
    }
    if(t>-.93&&returnRails<1){
        double travel=smooth(-.93,-.44,t)*(1-returnRails);
        size_t apron=faces.size();
        frame({0,-2.306,0},{10.25,4.60,.185},.095,bottom);
        frame({0,-.208,.122},{10.31,.418,.115},.07,ink);
        box({0,-.047,.216},{10.21,.067,.067},metal);
        for(int s:{-1,1}) {
            frame({s*4.803,-.219,.215},{.685,.421,.125},.055,metal);
            washer({s*4.803,-.212,.29},.145,clock);
        }
        for(int k=-8;k<=8;k++)washer({k*.528,-.243,.202},.064,k);
        for(int k=0;k<24;k++)
            box({0,-.632-k*.141,.106},{10.17,k==5?.071:.021,.024},k==5?metal:k%4?ink:russet);
        // The front guide rides out of the lower bed, maintaining
        // contact with its mounting line throughout the move.
        for(size_t i=apron;i<faces.size();i++){
            auto &f=faces[i];
            for(V* v:{&f.a,&f.b,&f.c})v->y*=travel;
        }
        stage(apron,{0,mix(-3.86,ledge,travel),mix(-.39,.901,travel)},1,0,0);
    }
    Track from=lockOn(tall?.85:.847,tall?.446:.329,0,1.215,tall);
    double aim=mix(tall?-.065:1.47,0.,filing);
    level(mix(from.target,{0,aim,.625},view),
          mix(from.width,tall?11.38:mix(13.38,12.91,filing),view),tall);
}
