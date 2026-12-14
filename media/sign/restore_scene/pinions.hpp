// Twin Pinions, LINE-07. Time is local to GATE. The two racks pull
// rejected rows inward while the accepted option stays in the reader.
double cycle(double x) { x=sat(x);return x*x*x*(10+x*(-15+6*x)); }
double ramp(double a,double b,double t){return cycle((t-a)/(b-a));}
const M gilt(0xffce76,.77,.20,.03,3), rose(0xca6036,.79,.23,.01,3),
 ruby(0x981232,.37,.15,.12), gem(0xff3b62,.22,.14,.31), slate(0x092328,.3,.35);
void jewel(V q, double r) {
 cyl(q,q+Z*.045,r,gilt,24);
 cyl(q+Z*.045,q+Z*.057,r*.79,bottom,24);
 cone(q+Z*.057,q+Z*.082,r*.67,r*.49,ruby,14);
 cyl(q+Z*.082,q+Z*.087,r*.43,gem,16);
 ball(q+V(-.17*r,.22*r,.089),r*.118,snow,8);
}
void hoop(V p,double r,double w,double h,M m,int n=52){
 for(int k=0;k<n;k++){
   double a=2*PI*(k+.5)/n;
   obox(p+rz(X*r,a),rz(X*w*.5,a),rz(Y*((r+w*.5)*tan(PI/n)),a),Z*(h*.5),m);
 }
}
void pinion(V q,double dir,double travel,double ready){
 // Brass pinion. One rack travels up while the other travels down.
 const double rp=.472, pitch=2*PI*rp/18;
 double angle=dir*travel/rp;
 // The two pinions stay on the selected bridge when the racks disengage.
 V root=V(dir*4.4,0,q.z-.15);
 box((root+q)/2-Z*.09,{.75,.285,.106},rose);
 box((root+q)/2-Z*.05,{.737,.163,.068},gilt);
 cyl(q-Z*.091,q-Z*.032,.655,slate,40);
 hoop(q-Z*.023,.629,.035,.042,rose);
 for (int k=0;k<18;k++){
   double a=k*PI/9+angle;
   obox(q+rz(X*rp,a),rz(X*.039,a),rz(Y*.032,a),Z*.038,gilt);
 }
 hoop(q,.422,.063,.086,gilt);
 for(int j=0;j<5;j++){
   double a=angle+2*PI*j/5;
   obox(q+rz(X*.255,a),rz(X*.172,a),rz(Y*.033,a),Z*.036,gilt);
 }
 V dot=q+rz(X*.292,angle);
 cyl(dot,dot+Z*.062,.062,rose,16);
 cyl(q,q+Z*.055,.168,rose,22);
 jewel(q+Z*.058,.142);
 if(ready<=0)return;
 size_t rack=faces.size();
 for(int row: {1,-1}) {
    double initial=1.82, axle=row*(initial-travel);
    double x=-dir*row;
    V base=q+X*(x*(rp+.08))+Y*axle;
    double longY=1.99;
    box(base-Y*(row*.995),{.082,longY,.067},metal);
    for(int j=0;j<12;j++){
       double n=1.82-(j+.5)*pitch;
       box(base-X*(x*.071)-Y*(row*n),{.083,.066,.057},gilt);
    }
    V lug={dir*4.486,axle,q.z+.103};
    box((base+lug)/2+Z*.057,{abs(lug.x-base.x)+.135,.118,.052},metal);
    cyl(base+Z*.034,base+Z*.106,.102,rose,14);
    washer(base+Z*.107,.079,angle);
    washer(lug,.09,angle);
 }
 stage(rack,{0,0,-1.45*(1-ready)});
}
void archiveRows(double t,double select) {
 if(t<=5.72) {
   for(int s:{-1,1})pinion({s*5.023,0,.211},s,0,1);
   for(int s:{1,-1})tracks(Y*(s*1.82),s>0?"ONE CREW":"STAGED",s>0?"750 > 720 MIN":"16 FEB / LATE",-1);
   return;
 }
 double ready=1-ramp(7.02,7.33,t);
 double close=ramp(6.06,7.00,t);
 // Eight small increments softened for the 30 fps camera.
 double ticks=close*8.0;
 double phase=ticks-floor(ticks);
 double step=(floor(ticks)+mix(phase,cycle(phase),.34))*.125;
 double travel=1.416*step;
 for(int row:{1,-1}) {
   double turn=ramp(5.94,6.60,t);
   double y=1.82-travel;
   double z=-.092-.04*turn-1.67*ramp(7.02,7.33,t);
   double angle=row*turn*.5*PI;
   if(t<7.34) {
      size_t start=faces.size();
      tracks(Z*.092,row>0?"ONE CREW":"STAGED",row>0?"750 > 720 MIN":"16 FEB / LATE",-1);
      for(int sign:{-1,1}){
        V spindle=X*(sign*4.50);
        cyl(spindle,spindle+X*(sign*.31),.117,gilt,16);
        cyl(spindle+X*(sign*.15),spindle+X*(sign*.213),.163,silver,18);
      }
      // The brass hinge on the long edge becomes visible as the face rotates.
      double back=row;
      cyl({-4.42,back*.639,-.198},{4.42,back*.639,-.198},.063,metal,14);
      for(int k:{-1,1})for(int j=0;j<3;j++){
        double x=k*(3.12+j*.356);
        cyl({x-.115,back*.639,-.198},{x+.115,back*.639,-.198},.080,gilt,16);
      }
      stage(start,{0,row*y,z},1,0,angle);
   }
 }
 for(int s:{-1,1})pinion({s*5.023,0,.211+.281*select},s,travel,ready);
}
