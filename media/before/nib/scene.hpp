#pragma once
// LINE-07, a suspended signature. Dimensions are in desk-model units.
// All ornaments, lettering and materials serve the fictional proposal.
namespace nib {
inline const M brass(0xe9b46d,.87,.21,0,3), burnish(0x945928,.86,.27,0,3);
inline const M gold(0xffd087,.78,.21,0,3), rhodium(0xf1eff4,.88,.13,0,3);
inline const M petrol(0x103738,.44,.20), section(0x0b2527,.26,.20);
inline const M feed(0x121c20,.0,.52), charcoal(0x09171a,.08,.43);
inline const M walnut(0x67422d,.09,.30,0,1), edge(0xbda776,.2,.64);
inline const M ink(0x0b272a,.0,.69), paper(0xece2ca,.0,.76,0,2);
inline const M foil(0xaf612f,.48,.42,0,3), glaze(0xf05a25,.18,.29);
inline const V X{1,0,0}, Y{0,1,0}, Z{0,0,1};

inline void desk() {
    // The broad surface extends behind the lens in the macro. Keep triangles
    // compact near the clipping plane to preserve depth and paper contact.
    for(int x=-21;x<21;x+=2)for(int y=-21;y<21;y+=2) {
        V p{double(x),double(y),-.065};
        quad(p,p+X*2,p+(X+Y)*2,p+Y*2,walnut);
    }
    for (double y : {-6.2,-3.18,2.52,5.48})for(int x=-18;x<18;x+=2) {
        box({x+1.,y,-.064},{2,.009,.003},charcoal);
        box({x+1.,y+.012,-.064},{2,.012,.003},burnish);
    }
}

inline void strip(double x,double y,double w,double h,M m,double z=.002) {
    quad({x-w*.5,y-h*.5,z},{x+w*.5,y-h*.5,z},
         {x+w*.5,y+h*.5,z},{x-w*.5,y+h*.5,z},m);
}
inline void label(string s,double x,double y,double h,M m) {
    text(s,{x+width(s,h)*.5,y,.005},X,Y,h,m);
}
inline void sheet(bool printed=true) {
    // Cross section of the layered proposal. The contact plane is z = 0.
    box({0,0,-.049},{10,7,.032},edge);
    box({0,0,-.0165},{10,7,.033},paper);
    for (double side : {-1.,1.}) {
        strip(.0,3.23*side,9.45,.015,foil);
        strip(.0,3.17*side,9.45,.005,foil);
        strip(4.71*side,.0,.011,6.46,foil);
        for(double y:{-3.22,3.22}) {
            strip(4.70*side,y,.225,.019,foil);
            strip(4.70*side,y,.019,.225,foil);
        }
    }
    if(printed){
    // A piece of orange enamel in a rolled brass channel.
    box({-1.72,1.55,.006},{1.640,.467,.012},brass);
    box({-1.72,1.55,.012},{1.600,.425,.006},glaze);
    text("LINE-07",{-1.72,1.55,.018},X,Y,.219,ink);
    strip(.635,1.55,2.72,.021,foil);
    strip(.635,1.49,2.72,.005,foil);

    double a=-2.52;
    label("PACKAGING LINE",a,.929,.222,ink);
    string ask="APPROVE BUDGET?";
    label(ask,a,.322,4.52/width(ask,1),ink);
    strip(-.264,-.113,4.53,.013,foil);
    label("FIRST LOT",a,-.445,.183,ink);
    label("05 FEB 2027",-.512,-.445,.220,ink);
    strip(-.264,-1.32,4.53,.021,ink);
    label("SIGNATURE",a+.24,-1.547,.127,ink);
    }
    // Foil registration bars frame the die-cut that will open this proposal.
    for(int s=0;s<3;++s) {
        strip(-3.45+.100*s,.09,.032,4.42-.33*s,foil);
        strip(3.25+.100*s,.09,.032,4.42-.33*s,foil);
    }
    for(int i=0;i<=28;++i) {
        double w=(i%7==0)?.16:.055;
        double y=(i-14)*.12;
        strip(-3.17+w*.5,y,w,.009,foil);
        strip(3.17-w*.5,y,w,.009,foil);
    }
    for(int s : {-1,1}){
        strip(0,2.59*s,8.2,.011,foil);
        strip(0,2.59*s,.025,.20,foil);
        for(int i=-1;i<=1;i+=2)strip(i*4.11,2.59*s,.21,.042,foil);
    }
}

struct Pen {
    V point,axis,across,face;
    Pen(V p,double yaw,double incline,double roll): point(p) {
        // Local frame rotates with the instrument. The slit faces the viewer.
        axis=rz({cos(incline),0,sin(incline)},yaw);
        V side=rz(Y,yaw),norm=cross(axis,side);
        across=side*cos(roll)+norm*sin(roll);
        face=cross(axis,across);
    }
    V at(double x,double y=0,double z=0)const {
        return point+axis*x+across*y+face*z;
    }
    void turned(double a,double b,double r1,double r2,M m,int n=48)const {
        // Open profile sections drawn with a common seam. Unit vertex normals
        // keep specular streaks continuous as the barrel rotates.
        double slope=(r1-r2)/(b-a+1e-12);
        V last=across;
        V lastN=unit(last+axis*slope);
        for(int k=1;k<=n;++k){
            double d=k*(2*PI/n);
            V cur=across*cos(d)+face*sin(d),N=unit(cur+axis*slope);
            V aa=at(a)+last*r1,ab=at(b)+last*r2,ba=at(a)+cur*r1,bb=at(b)+cur*r2;
            triN(aa,ba,bb,lastN,N,N,m);
            triN(aa,bb,ab,lastN,N,lastN,m);
            last=cur;lastN=N;
        }
    }
    void barrel()const {
        // Ebonite collar and section, turned brass shoulder and lacquer body.
        cyl(at(1.032),at(1.077),.235,section,48);
        turned(1.032,1.060,.235,.260,gold);
        turned(1.060,1.127,.260,.267,brass);
        turned(1.127,1.150,.267,.244,burnish);
        turned(1.150,1.177,.244,.241,section);
        turned(1.177,1.190,.241,.246,brass);
        turned(1.190,1.470,.246,.212,section);
        turned(1.470,1.766,.212,.214,section);
        turned(1.766,2.100,.214,.248,section);
        turned(2.100,2.170,.248,.266,gold);
        turned(2.170,2.194,.266,.266,burnish);
        turned(2.194,2.220,.266,.277,brass);
        turned(2.220,2.251,.277,.281,brass);
        turned(2.251,2.425,.281,.291,petrol);
        turned(2.425,2.473,.291,.293,brass);
        turned(2.473,2.503,.293,.293,section);
        turned(2.503,2.532,.293,.293,gold);
        turned(2.532,3.830,.293,.299,petrol);
        turned(3.830,5.110,.299,.275,petrol);
        turned(5.110,5.350,.275,.248,section);
        turned(5.350,5.387,.248,.247,brass);
        turned(5.387,5.510,.247,.221,section);
        turned(5.510,5.570,.221,.176,section);
        turned(5.570,5.605,.176,.148,brass);
        cyl(at(5.605),at(5.616),.148,brass,40);
        cyl(at(5.616),at(5.626),.105,petrol,40);
        // Three flush, asymmetric inlays. Their rotation makes the roll legible.
        for(double q:{.25,.42,2.51}) {
            V dir=across*sin(q)+face*cos(q);
            tube({at(2.62)+dir*.294,at(3.830)+dir*.299,
                  at(4.99)+dir*.278},q==.25?.008:.004,brass,6);
        }
    }
    // A curved, pierced nib, modeled as two tapering tines with an open
    // breather hole and a small dark ink channel behind it.
    static double rim(double x) {
        if(x<.65)return .018+.212*pow(x/.65,1.18);
        if(x<.72)return .230+.007*sin((x-.65)*PI/.070);
        return .230-.042*smooth(.72,1.03,x);
    }
    static double slit(double x) {
        if(x>.582)return 0;
        return .0055+sqrt(max(0.,.045*.045-(x-.537)*(x-.537)));
    }
    V shell(double x,double y,double lift=0.)const {
        double q=y/(rim(x)+.001);
        return at(x,y,.17*x+.022*sin(x*PI)-.088*q*q*smooth(0,1,x*1.45)+lift);
    }
    V shellNormal(double x,double y)const {
        // Differentiate the crown rather than the mesh, so the specular
        // streak is tangent across both tines and the breather aperture.
        constexpr double h=.001;
        return unit(cross(shell(x+h,y)-shell(x-h,y),shell(x,y+h)-shell(x,y-h)));
    }
    void nib()const {
        cone(at(.063,0,-.003),at(1.054,0,-.019),.011,.157,feed,28);
        for(int k=0;k<17;++k){
            double x=.33+k*.039,r=.052+k*.00725;
            cyl(at(x,0,-.02),at(x+.019,0,-.02),r,section,24);
        }
        for(double sign:{-1.,1.}){
            constexpr int N=54;
            for(int i=0;i<N;++i){
                const double s=.012+1.031*i/N,e=.012+1.031*(i+1)/N;
                for(int j=0;j<8;++j){
                    auto y=[&](double x,int n){return sign*mix(slit(x),rim(x),n/8.);};
                    auto q=[&](double x,int n){return shell(x,y(x,n));};
                    auto u=[&](double x,int n){return shellNormal(x,y(x,n));};
                    M finish=j==7?brass:gold;
                    triN(q(s,j),q(e,j),q(e,j+1),u(s,j),u(e,j),u(e,j+1),finish);
                    triN(q(s,j),q(e,j+1),q(s,j+1),u(s,j),u(e,j+1),u(s,j+1),finish);
                }
                for(int side=0;side<=1;++side){
                    V a=shell(s,sign*(side?rim(s):slit(s)));
                    V b=shell(e,sign*(side?rim(e):slit(e)));
                    quad(a,b,b-face*.022,a-face*.022,side?burnish:charcoal);
                }
            }
            for(double off:{.0,.14}){
                vector<V> points;
                for(int k=0;k<22;++k){
                    double x=.186+.790*k/21.;
                    points.push_back(shell(x,sign*rim(x)*(.85-off),.0009));
                }
                tube(points,off==0?.004:.0065,burnish,5);
            }
            tube({shell(.61,0,.001),shell(.745,sign*.105,.001),
                  shell(.919,0,.001)},.0065,burnish,5);
        }
        for(int i=-1;i<=1;++i) {
            double y=i*.029;
            tube({shell(.729,y,.001),shell(.729+(i==0?.087:.051),y,.001)},.008,burnish,6);
        }
        vector<V> ring;
        for(int k=0;k<=22;++k){
            double a=k*PI*2/22;
            ring.push_back(shell(.537+.053*sin(a),.055*cos(a),.001));
        }
        tube(ring,.006,burnish,5);
        ball(at(.016),.026,rhodium,12);
    }
    void draw()const {barrel();nib();}
};

inline void shot(int id,double t,bool P,bool alt){
    desk();
    sheet();
    V stop{1.27,-1.297,.109};
    V eye0=P?V{-.34,-7.05,8.48}:V{-.41,-6.55,7.78};
    V target0=P?V{-.29,.02,.0}:V{-.36,-.24,.0};
    double lens=P?51.8:23.;
    V ending{0,-6.3,6.7};
    V match{0,-.15,0};
    double exit=P?57.:36.;
    if(id==0) {
        // Start with the business question, punch in as the nib approaches.
        double a=smooth(-.05,1.13,t), b=smooth(1.81,2.5,t);
        double fall=1.-smooth(0.,.85,t);
        double arrest=smooth(.79,.92,t)*(1.-smooth(.92,1.21,t));
        double retract=smooth(1.83,2.45,t);
        V p=stop+V{.68,.56,1.20}*fall+V{1.48,.69,4.97}*retract;
        p.z-=.025*arrest;
        p.x+=.012*sin(4.4*t);
        V e=eye0+V{.31,-.20,-.48}*a;
        V aim=target0+V{.042,-.037,.008}*a;
        if(alt) {
            // Alt opens on a macro of the machined tip and pulls to the text.
            double dissolve=smooth(.1,1.16,t);
            e=mix(V{.13,-3.55,1.41},e,dissolve);
            aim=mix(p+V{.23,0,.19},aim,dissolve);
        }
        camera(mix(e,ending,b),mix(aim,match,b),mix(lens-(P?1.6:1.1)*a,exit,b));
        if(t<2.48)Pen(p,.262-.029*a,.875-.063*a,.83-.23*a).draw();
    } else {
        double descent=smooth(.0,1.2,t);
        double lift=smooth(1.57,2.69,t), slide=smooth(1.62,3.76,t);
        double settle=smooth(3.1,4.18,t), out=smooth(3.23,6.65,t);
        double roll=t<4.18?0.:1.-exp(-3.2*(t-4.18))*(cos(4.62*(t-4.18))+.69*sin(4.62*(t-4.18)));
        double inclination=.817*(1.-smooth(1.86,3.91,t));
        V p=mix(V{2.15,-.45,3.67},stop,descent);
        p=p+V{-4.21,-.88,0}*slide;
        p.z+=1.03*lift;
        p.z=mix(p.z,.299,settle);
        p.y-=.15*roll;
        double phi=mix(.233,-.011,slide);
        double twist=.598+.498*roll;
        // The instrument is set aside on the lower margin. The signature
        // line stays intact and the register remains open for human judgment.
        Pen(p,phi,inclination,twist).draw();
        V eye=mix(eye0,ending+(P?V{.02,1.67,1.57}:V{.45,1.67,1.57}),out);
        V aim=mix(target0,match-V{P?.2:0,.0,.0},out);
        if(!P)aim.y-=.66*smooth(2.52,3.95,t)+.21*out;
        double f=mix(lens+1.,exit+(P?13.:1.2),out);
        if(alt)eye.x+=.6;
        camera(eye,aim,f);
    }
}
} // namespace nib
