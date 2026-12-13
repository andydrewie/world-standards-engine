// Sculpted-paper relief. Render from the scene geometry, independently per frame.
// Perspective depth buffer, projected sunlight baked into the model and world sea,
// bent copper filaments and a depth-dependent soft-focus pass. No external libraries.
#include <algorithm>
#include <array>
#include <chrono>
#include <cmath>
#include <cstdio>
#include <cstdlib>
#include <fstream>
#include <iostream>
#include <vector>
#include <string>
#include <stdexcept>

using namespace std;
using Clock = chrono::steady_clock;
constexpr float DEG = 3.14159265f / 180.f;
float sq(float x) { return x*x; }
float sat(float x) { return min(1.f,max(0.f,x)); }
float smooth(float t) { t=sat(t);return t*t*(3-2*t); }
float mix(float a,float b,float t) { return a+(b-a)*t; }
struct V {
    float x,y,z;
    V operator+(V b)const{return {x+b.x,y+b.y,z+b.z};}
    V operator-(V b)const{return {x-b.x,y-b.y,z-b.z};}
    V operator*(float k)const{return {x*k,y*k,z*k};}
    V times(V k)const{return {x*k.x,y*k.y,z*k.z};}
    float dot(V k)const{return x*k.x+y*k.y+z*k.z;}
};
V mix(V a,V b,float t) { return a+(b-a)*t; }
struct Sample {float h;V albedo;};
struct Pixel {unsigned char r,g,b;V v()const{return {float(r),float(g),float(b)};}};
Pixel pack(V c){
    return {static_cast<unsigned char>(clamp(c.x+.5f,0.f,255.f)),
            static_cast<unsigned char>(clamp(c.y+.5f,0.f,255.f)),
            static_cast<unsigned char>(clamp(c.z+.5f,0.f,255.f))};
}
struct Point {V p;V color;};
constexpr int TW=801, TH=1441, SW=2921, SH=2681;
struct Model {
    vector<Sample> mesh;
    vector<Pixel> water;
    Model(const string& path):mesh(TW*TH),water(SW*SH){
        if(!ifstream(path+"/terrain.bin",ios::binary).read(reinterpret_cast<char*>(mesh.data()),mesh.size()*sizeof(Sample))
        || !ifstream(path+"/sea.bin",ios::binary).read(reinterpret_cast<char*>(water.data()),water.size()*sizeof(Pixel)))
            throw runtime_error("Prepare the relief cache first");
    }
    V sea(V pos)const {
        float x=clamp((pos.x+730)*2,0.f,float(SW-1.001));
        float y=clamp((pos.y+580)*2,0.f,float(SH-1.001));
        int a=int(x), b=int(y); x-=a; y-=b;
        auto z=&water[a+b*SW];
        return mix(mix(z[0].v(),z[1].v(),x),mix(z[SW].v(),z[SW+1].v(),x),y);
    }
};

struct Frame {
    int w,h;
    vector<V> rgb;
    vector<float> z;
    vector<Pixel> out;
    vector<V> lens;
    V eye,right,up,front;
    float dist, f, fstop, flare,arcLevel, accent, center, aspect;
    Frame(int W,int H):w(W),h(H),rgb(w*h),z(w*h),out(w*h),lens(w*h),aspect(float(w)/float(h)){}
    void camera(float sec,int take){
        float t=clamp(sec/5.f,-.25f,1.25f);
        // Pull up from the west, then ease into a gently moving high oblique.
        float q=1-powf(max(0.f,1.04f-t),2.1f);
        float s=.84f*q+.16f*t;
        bool portrait=w<h;
        float az=mix(-8,0,s),elev=mix(28,70,s);
        float H=mix(portrait?342:245,portrait?496:463,s);
        V aim=mix(V{-24,-63,17},V{0,-33,10},s);
        if (take==2) {
            az=mix(18,0,s);
            elev=mix(54,74,s);
            H=mix(portrait?406:338,portrait?517:483,s);
            aim=mix(V{6,6,10},V{0,-32,10},s);
        }
        float a=az*DEG,e=elev*DEG;
        right=V{cosf(a),sinf(a),0};
        up=V{-sinf(a)*sinf(e),cosf(a)*sinf(e),cosf(e)};
        front=V{-sinf(a)*cosf(e),cosf(a)*cosf(e),-sinf(e)};
        f=h*(portrait?1.62f:1.95f);
        dist=H*f/h;
        eye=aim-front*dist;
        center=dist;
        fstop=mix(.039f,.011f,s)*h/1080.f;
        flare=mix(.56f,.19f,s);
        arcLevel=.9f*smooth((t+.025f)/.46f);
        accent=smooth((t-.12f)/.52f);
    }
    V project(V p)const{
        auto d=p-eye;
        float depth=front.dot(d),sc=f/depth;
        return {w*.5f+right.dot(d)*sc,h*.5f-up.dot(d)*sc,depth};
    }
    void ocean(const Model& scene){
        #pragma omp parallel for schedule(static)
        for(int j=0;j<h;++j){
            V ray=front+up*((h*.5f-j-.5f)/f)+right*((.5f-w*.5f)/f);
            float dep=-eye.z/ray.z;
            auto origin=eye+ray*dep;
            auto step=right*(dep/f);
            for(int i=0;i<w;++i){
                int id=i+j*w;
                V wp=origin+step*float(i);
                rgb[id]=scene.sea(wp);
                z[id]=dep;
            }
        }
    }
    void triangle(const Point& a,const Point& b,const Point& c){
        float minx=min({a.p.x,b.p.x,c.p.x}),maxx=max({a.p.x,b.p.x,c.p.x});
        float miny=min({a.p.y,b.p.y,c.p.y}),maxy=max({a.p.y,b.p.y,c.p.y});
        int x0=max(0,int(ceilf(minx-.5f))), x1=min(w-1,int(maxx-.5f));
        int y0=max(0,int(ceilf(miny-.5f))), y1=min(h-1,int(maxy-.5f));
        if (x0>x1 || y0>y1) return;
        auto d=b.p-a.p,e=c.p-a.p;
        float area=d.x*e.y-d.y*e.x;
        if(fabsf(area)<.00001f)return;
        float inv=1/area;
        for(int j=y0;j<=y1;++j)
        for(int i=x0;i<=x1;++i){
            float tx=i+.5f-a.p.x,ty=j+.5f-a.p.y;
            float u=(tx*e.y-ty*e.x)*inv, v=(ty*d.x-tx*d.y)*inv;
            if(u<-.00001f||v<-.00001f||u+v>1.00001f)continue;
            int id=j*w+i;
            float depth=a.p.z+u*d.z+v*e.z;
            if(depth>=z[id])continue;
            z[id]=depth;
            rgb[id]=a.color+(b.color-a.color)*u+(c.color-a.color)*v;
        }
    }
    void paper(const Model& model){
        array<Point,TW> previous, row;
        for(int j=0;j<TH;++j){
            int start=TW,end=0;
            for(int i=0;i<TW;++i){
                Sample t=model.mesh[j*TW+i];
                if(t.h>.00001f){
                    row[i]={project({-100+i*.25f,-180+j*.25f,t.h}),t.albedo};
                    start=min(start,i);
                    end=i;
                } else row[i].p.z=-1;
            }
            if(j>0)for(int i=max(1,start);i<=end;++i){
                const auto &a=previous[i-1], &b=previous[i], &c=row[i], &d=row[i-1];
                if(min(a.p.z,c.p.z)<=0)continue;
                if(b.p.z>0)triangle(a,b,c);
                if(d.p.z>0)triangle(c,d,a);
            }
            swap(previous,row);
        }
    }
    // Stationary filaments. No marker, endpoints or measured transportation path.
    void wire(V a,V b,V c,V d,float width,float energy){
        V start=project(a);
        const int parts=400;
        for(int k=1;k<=parts;++k){
            float t=float(k)/parts, s=1-t;
            V end=project(a*(s*s*s)+b*(3*s*s*t)+c*(3*s*t*t)+d*(t*t*t));
            float ux=end.x-start.x,uy=end.y-start.y;
            float usq=ux*ux+uy*uy;
            if(usq<.001f){ start=end;continue; }
            float r=width*min(w,h)/1080.f;
            float padding=3.f*r+1.f;
            float gain=energy*arcLevel*(.55f+.45f*accent)*smooth(t/.08f)*smooth((1-t)/.16f);
            int left=max(0,int(min(start.x,end.x)-padding)),right=min(w-1,int(max(start.x,end.x)+padding));
            int top=max(0,int(min(start.y,end.y)-padding)),bottom=min(h-1,int(max(start.y,end.y)+padding));
            for(int j=top;j<=bottom;++j)
            for(int i=left;i<=right;++i){
                float dx=i+.5f-start.x,dy=j+.5f-start.y;
                float alpha=(dx*ux+dy*uy)/usq;
                if(alpha<0||alpha>=1)continue;
                int id=i+w*j;
                if(z[id]<mix(start.z,end.z,alpha)-.1f)continue;
                float distance=fabsf(dx*uy-dy*ux)/sqrtf(usq);
                float line=(sat(r+.53f-distance)*.92f+.16f*expf(-sq(distance/r*.60f)))*gain;
                rgb[id]=mix(rgb[id],V{255,198,120},line);
                // Focus follows the sea, keeping the filaments softly integrated.
            }
            start=end;
        }
    }
    void filaments(){
        wire({-49,35,2},{-159,70,83},{-334,77,99},{-568,12,9},1.7f,.91f);
        wire({-40,66,2},{-227,204,117},{-335,88,5},{-449,4,7},1.16f,.62f);
        wire({49,92,1},{196,84,135},{377,42,72},{540,-25,5},1.6f,.93f);
        wire({46,27,3},{200,-48,121},{303,-98,13},{498,-104,5},1.15f,.65f);
        wire({29,-6,3},{153,-114,131},{321,-119,28},{609,-218,4},1.1f,.45f);
    }
    void finish(){
        // Two separable soft lens passes. Far glints bloom slightly in the key.
        for(int pass=0;pass<2;++pass){
            #pragma omp parallel for schedule(static)
            for(int j=0;j<h;++j)
            for(int i=0;i<w;++i){
                int id=i+w*j;
                float R=min(float(min(w,h))*.018f, fabsf(z[id]-center)*fstop);
                int rad=int(R);
                int step=pass?w:1;
                int neg=pass?j:i, pos=pass?h-1-j:w-1-i;
                auto& src=pass?lens:rgb;
                V c=src[id];
                float sum=1;
                if(R>.01f){
                    int stride=rad>=14?2:1;
                    for(int k=stride;k<=rad+1;k+=stride){
                        float v=1-sq(k/(R+1)); v=max(v,0.f);
                        c=c+(src[id-min(k,neg)*step]+src[id+min(k,pos)*step])*v;
                        sum+=2*v;
                    }
                    c=c*(1/sum);
                }
                if(!pass){lens[id]=c;continue;}
                float u=float(i)/w,v=float(j)/h;
                float veil=flare*expf(-1.6f*(sq((u-.23f)*1.5f)+sq((v+.03f)*2.6f)));
                float atten=1-.26f*(sq(2*u-1)+sq(2*v-1));
                c=c*atten;
                c=mix(c,V{255,206,136},veil*.45f);
                out[id]=pack(c);
            }
        }
    }
    void render(const Model& model,float time,int take){
        camera(time,take);
        ocean(model);
        paper(model);
        filaments();
        finish();
    }
};
int main(int argc,char** argv){
    if(argc!=7){
        cerr<<"Usage: shore CACHE WIDTH HEIGHT FIRST-FRAME FRAME-COUNT TAKE > sea.rgb\n";
        return 2;
    }
    auto begin=Clock::now();
    int w=stoi(argv[2]),h=stoi(argv[3]),first=stoi(argv[4]),count=stoi(argv[5]),take=stoi(argv[6]);
    if(w<16||h<16||w>8192||h>8192||count<1||first< -12||take<1||take>2) return 2;
    Model model(argv[1]);
    Frame frame(w,h);
    for(int i=0;i<count;++i){
        frame.render(model,(first+i+.5f)/30.f,take);
        if(fwrite(frame.out.data(),sizeof(Pixel),w*h,stdout)!=size_t(w*h))return 3;
    }
    double sec=chrono::duration<double>(Clock::now()-begin).count();
    cerr << w << " x " << h << " / " << count << " frames in " << sec << "s, " << sec/count << "s/frame\n";
}
