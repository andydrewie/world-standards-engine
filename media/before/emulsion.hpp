// Thin lens approximation with a small bloom, anisotropic falloff and fine edge finish.
// Keep depth in inverse camera distance so the plane of focus travels with the shot.
vector<unsigned char> printBuf;
int aperture=0;
void develop(){
 int size=min(H,W);
 printBuf.resize(pixels.size());
 int xo[9][16]={};
 for(int r=1;r<=8;r++)for(int j=0;j<16;j++){
  float radius=r*sqrtf((j+.5)/16.f);
  xo[r][j]=round(radius*cos(j*2.4))+W*round(radius*sin(j*2.4));
 }
 #pragma omp parallel for schedule(dynamic,12)
 for(int y=0;y<H;y++){
  for(int x=0;x<W;x++){
   int i=y*W+x;
   float sx=x*2.f/W-1,sy=y*2.f/H-1,dist=sx*sx+sy*sy;
   float dz=abs(float(focal)*viewBuf[i].z-1.f);
   float blur=clamp((dz- (aperture==2?.038f:.077f))*(aperture==2?20.f:12.f)+max(0.f,dist-.91f)*2,0.f,7.4f)*size/1080;
   if(aperture==3)blur=0;
   if(aperture==1)blur*=.48f;
   bool edge=y<9||x<9||y>=H-9||x>=W-9;
   float weight=(1-.149f*dist)*(1+.138f*max(0.f,-sx-.3f))+.047f;
   int r=edge?0:min(8,int(blur+.69f));
   int sum[3]={};
   if(r)for(int j=0;j<16;j++){
    auto n=&pixels[3*(i+xo[r][j])];
    sum[0]+=n[0];sum[1]+=n[1];sum[2]+=n[2];
   }
   float mix=min(.982f,blur*.795f);
   auto p=&pixels[i*3];float seed=grain(y+377,x-707);
   for(int c=0;c<3;c++){
    float colour=p[c];
    if(!edge){
     float avg=(p[c-3]+p[c+3]+p[c-W*3]+p[c+W*3])*.25f;
     colour+=.385f*(avg-colour);
     if(r)colour+=mix*(sum[c]*.0625f-colour);
    }
    // Print shoulder, muted jade lows and warm highlights.
    float v=colour*weight;
    float low=clamp((62-v)/57,0.f,1.f);
    float result=v*1.027f-6+(c==0?3:8)*low+seed*2.9f;
    if(result>232)result=232+23*(1-expf((232-result)/23));
    printBuf[i*3+c]=clamp(int(result+.5f),0,255);
   }
  }
 }
 pixels.swap(printBuf);
}
