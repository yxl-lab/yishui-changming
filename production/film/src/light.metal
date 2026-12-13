#include <metal_stdlib>
using namespace metal;
struct V{packed_float3 p,n;uchar4 color;float rough;};
struct Item{uint start,count,era,rig;float4 center,ext;float4x4 matrix;};
struct Camera{float4 eye,right,up,front,sun,field,color,boat,ship;};
struct Frame{Camera c;float4 sx,sy,params;};
struct PV{float4 clip[[position]];float3 p;half3 n;half3 col;half rough;uint type[[flat]];};
struct FS{float4 pos[[position]];float2 uv;};
constexpr sampler linearS(coord::normalized,address::clamp_to_edge,filter::linear);
constexpr sampler depthS(coord::normalized,address::clamp_to_edge,filter::nearest);
constexpr sampler pcf(coord::normalized,address::clamp_to_edge,filter::linear,compare_func::less_equal);
float hash(float2 p){float3 q=fract(p.xyx*.1031);q+=dot(q,q.yzx+33.33);return fract((q.x+q.y)*q.z);}
float noise(float2 p){
 float2 i=floor(p),v=fract(p);v=v*v*(3.-2.*v);
 return mix(mix(hash(i),hash(i+float2(1,0)),v.x),mix(hash(i+float2(0,1)),hash(i+1),v.x),v.y);
}
float layers(float2 p){return .56*noise(p)+.285*noise(p*2.21)+.155*noise(p*4.48);}
float3 smap(float3 p,constant Frame&f){
 float3 d=p-f.c.field.xyz;
 return float3(dot(d,f.sx.xyz)/f.c.field.w,dot(d,f.sy.xyz)/f.c.field.w,.5-dot(d,f.c.sun.xyz)/1100.);
}
vertex float4 shadeV(uint id[[vertex_id]],uint idx[[instance_id]],device const V*v[[buffer(0)]],device const Item*objs[[buffer(1)]],constant Frame&f[[buffer(2)]]){
 float3 p=(objs[idx].matrix*float4(float3(v[id].p),1)).xyz;
 float3 z=smap(p,f);
 return float4(z.xy*2,z.z,1);
}
float occlusion(float3 p,float3 n,constant Frame&f,depth2d<float> map){
 float pitch=f.c.field.w/f.params.z;
 float3 a=smap(p+pitch*(n*1.62+f.c.sun.xyz*.82),f);
 float2 coord=float2(.5+a.x,.5-a.y);
 float edge=max(abs(a.x),abs(a.y));
 if(edge>.5)return .77;
 float s=0;
 for(int i=0;i<5;i++){
    float k=2.4*i;
    float2 off=float2(cos(k),sin(k))*sqrt(float(i))*.79;
    s+=map.sample_compare(pcf,coord+off/f.params.z,a.z-.000002);
 }
 return mix(s*.2,.77,smoothstep(.437,.49,edge));
}
vertex PV worldV(uint id[[vertex_id]],uint idx[[instance_id]],device const V*v[[buffer(0)]],device const Item*objs[[buffer(1)]],constant Frame&f[[buffer(2)]]){
 V a=v[id];Item b=objs[idx];float t=f.c.front.w;
 float3 p=(b.matrix*float4(float3(a.p),1)).xyz;
 float3 n=(b.matrix*float4(float3(a.n),0)).xyz;
 if(b.rig>0){
   p.z+=p.y*.016*sin(t*2+b.rig)-p.x*.008*cos(t*1.333+b.rig);
   p+=b.rig==1?f.c.boat.xyz:f.c.ship.xyz;
 }else if(b.center.w==3)p.z+=.038*sin(t*1.46+p.x*.41);
 uint type=a.color.a;
 if(type==8){
   float thin=clamp((p.z-b.center.z+1.6)/3.,.12,1.);
   p.x+=thin*(.13*sin(t*1.73+p.y*.33+p.x*.22)+.03*cos(t*3+p.z*1.77));
   p.y+=thin*.068*cos(.36*p.x+1.54*t);
 }
 if(type==10)p.z+=.022*sin(p.y*2.-t*2.+p.x);
 if(type==3)p.xy+=float2(.012*sin(t*10.7+4*p.z),.016*sin(t*7+p.y*4));
 float3 d=p-f.c.eye.xyz;float r=f.c.eye.w/18.;
 float4 h=float4(dot(d,f.c.right.xyz)*r,dot(d,f.c.up.xyz)*r*(16./9.),.045,dot(d,f.c.front.xyz));
 half3 albedo=half3(a.color.rgb)/255.h;
 return {h,p,half3(normalize(n)),albedo*albedo,half(a.rough),type};
}
float3 sky(float3 d,constant Frame&f){
 float4 tm=f.c.color;float t=f.c.front.w;
 float horizon=saturate(d.z*2.0),glow=pow(saturate(dot(d,f.c.sun.xyz)),30.);
 float3 zenith=mix(float3(.115,.34,.485),float3(.115,.208,.38),tm.x+tm.y*.58);
 float3 low=mix(float3(1.28,1.35,1.29),float3(1.53,.83,.46),tm.x*.65+tm.y*.78);
 float3 cc=mix(low,zenith,sqrt(horizon));
 float2 proj=d.xy/max(.07,d.z+.065);
 float cloud=layers(proj*float2(.87,.75)+float2(t*.008,0));
 cc+=smoothstep(.42,.74,cloud)*float3(.97,.89,.85)*(.28+horizon*.33);
 cc+=glow*float3(1.18,.85,.48);
 cc=mix(cc,mix(float3(.22,.32,.47),float3(.009,.023,.084),sqrt(horizon)),tm.z);
 if(t>=98&&t<108)cc=mix(float3(.98,.98,.919),float3(.24,.33,.4),horizon)+.25*cloud;
 return cc;
}
float3 mist(float3 lit,float3 p,float z,constant Frame&f){
 float4 tm=f.c.color;float t=f.c.front.w;
 float air=mix(.0013,.0031,tm.x)+.0011*tm.y;
 if(t>=98&&t<108)air=.0065;
 float haze=1-exp(-max(0.,z-13)*air);
 float3 color=mix(float3(.69,.86,.89),float3(1.18,.84,.55),tm.x*.68+tm.y*.67);
 if(t>=98&&t<108)color=float3(.59,.65,.69);
 color=mix(color,float3(.067,.128,.189),tm.z);
 return mix(lit,color,haze);
}
float3 light(PV v,constant Frame&f,depth2d<float> shadow,bool mirror){
 float3 p=v.p;
 float4 tm=f.c.color;float t=f.c.front.w;
 float3 N=normalize(float3(v.n)),V=normalize(f.c.eye.xyz-p),L=f.c.sun.xyz;
 float z=length(p-f.c.eye.xyz);
 if(dot(N,V)<0)N=-N;
 int kind=v.type;
 float3 c=float3(v.col);
 if(kind==14){
   float3 fog=mix(c*.52,float3(.65,.78,.81),smoothstep(58.,365.,z));
   fog=mix(fog,float3(.99,.72,.46),.28*tm.x+.38*tm.y);
   fog*=.92+.13*dot(N,L)+.115*noise(p.xy*.062);
   if(t>=98.&&t<108.)fog=mix(fog,float3(.71,.77,.81),.76);
   else fog=mix(fog,float3(.58,.67,.69),smoothstep(120.,550.,z)*.19);
   return mix(fog,float3(.038,.085,.134),tm.z);
 }
 float2 uv=p.xy+float2(.643*p.z,p.z*.913);
 float a=dot(N,L);
 float soft=occlusion(p,N,f,shadow);
 float nh=saturate(dot(N,normalize(L+V)));
 float power=10.+(1-v.rough)*(1-v.rough)*280.;
 float shiny=pow(nh,power)*(.46-.454*float(v.rough))*(kind==7?3.2:1.);
 if(!mirror){
    if(kind==12||kind==6||kind==5||kind==7){
       float mottled=layers(uv*1.83);
       float grit=noise(uv*22.);
       c*=.80+.31*mottled+.084*grit;
       if(kind==12){
          float streak=layers(float2((p.x+p.y)*1.38,p.z*.43));
          c*=.7+.47*streak+.09*grit;
          if(t>=98)c*=.67+.53*smoothstep(.2,.8,mottled+.22*grit);
          c*=.64+.36*smoothstep(.05,.9,p.z);
       }
       if(kind==6)c*=.77+.37*noise(float2((p.x+p.y)*27.,p.z*1.19));
    }
    if(kind==9)c*=.49+.67*layers(uv*.366)+.21*noise(uv*9.);
 }
 if(kind==8){a=a*.76+.22;c*=.74+.28*noise(p.xy*.32);}
 float golden=tm.x*.46+tm.y*.85;
 float3 lambert=mix(float3(1.57,1.31,.95),float3(1.84,.92,.36),golden);
 float3 ambient=mix(float3(.22,.308,.40),float3(.31,.266,.3),golden);
 float shade=.69+.25*N.z;
 float3 col=(c*ambient*shade+float3(.031,.021,.011)*saturate(-N.z))+lambert*soft*(saturate(a)*c+shiny);
 if(kind==8||kind==10)col+=c*lambert*soft*.24*pow(saturate(dot(-V,L)),3.);
 if(kind==7)col+=float3(.15,.073,.021)*pow(1.-saturate(dot(V,N)),2.);
 if(kind==3){
    float jet=pow(.5+.5*cos(25.*p.z-17.*t+12.*p.x),3.);
    col=mix(col,float3(.47,.82,.91),.42)+float3(1.18,1.15,1.07)*(.17+.84*jet+shiny);
 }
 if(t>=98&&t<108){col=c*(float3(.31,.345,.39)*shade+float3(.73,.65,.52)*soft*(.14+saturate(a)));col=mix(col,float3(dot(col,float3(.27,.62,.11))),.44);}
 if(t>=87&&t<98){
    float fade=tm.z;
    col=mix(col,c*float3(.083,.16,.322)*(.67+saturate(a)*soft)+.047*shiny,fade);
    float glow=smoothstep(88.5,94.1,t-noise(floor(p.xy*.41))*1.5);
    if(kind==4){col+=glow*float3(3.8,1.25,.23)*(.61+.39*c.r);}
    if(kind==6||kind==7||kind==5){
      float line=smoothstep(.77,1.,.5+.5*cos(p.z*1.27+.15));
      col+=glow*(.28+.70*line)*c*float3(.94,.38,.104);
    }
    if(kind==12)col+=glow*float3(.13,.054,.017)*c.r;
 }
 return mist(col,p,z,f);
}
fragment half4 mirrorF(PV v[[stage_in]],constant Frame&f[[buffer(0)]],depth2d<float> sh[[texture(0)]]){
 if(v.type==1||v.type==2||v.type==11||v.p.z<f.params.w-1.01)discard_fragment();
 return half4(half3(light(v,f,sh,true)),1);
}
float2 wave(float2 p,float t,float scale){
    float2 d=float2(.83,.54),n=0;
    float k=.72,amp=.043;
    for(int i=0;i<12;i++){
       float r=dot(d,p)*k+t*sqrt(6.89*k)+i*14.39;
       n+=d*(sin(r)*amp*(1-smoothstep(.84,3.45,k*scale)));
       d=float2(-.682*d.x-.7314*d.y,.7314*d.x-.682*d.y);
       k*=1.53;amp*=.91;
    }
    float2 u=float2(p.x*.37,p.y*1.05);
    n+=.052*(1-smoothstep(.07,.64,scale))*(float2(noise(u*3.6+t*.72),noise(u.yx*4.8-t*.9))-.5);
    return n;
}
float ripple(float2 p,float2 o,float t,float freq){
 float r=length(p-o);
 return sin(r*freq-t*5.3)*smoothstep(.08,.51,r)*exp(-r*.67);
}
float3 surface(PV v,constant Frame&f,depth2d<float>sh,texture2d<half> mirror){
 float3 p=v.p; float2 uv=v.clip.xy/f.params.xy;
 float3 V=normalize(f.c.eye.xyz-p);
 float t=f.c.front.w;float4 tm=f.c.color;
 bool pool=v.type==2;
 float2 w=wave(p.xy+noise(p.xy*.094)*.44,t,max(length(dfdx(p)),length(dfdy(p))));
 float gust=smoothstep(17.1,19.6,t)*(1.-smoothstep(19.65,23.9,t));
 float amp=(t<17?.28:t<24?.3+1.97*gust:.63);
 if(pool)amp=.57;
 float2 n=w*amp*(.68+.58*noise(p.xy*.156+t*.09));
 float wake=0;
 float ring=0.;
 if(t<8.){
   float2 d=p.xy-float2(29.52,18.47);
   float r=length(d);
   float drop=r-(t-.83)*1.03;
   ring=cos(14.*drop)*smoothstep(.05,.28,r)*exp(-2.75*drop*drop-.33*r)*smoothstep(.82,1.13,t);
   n+=.17*ring*d/max(.0001,r);
 }
 if(t>23&&t<34.2){
    float2 q=p.xy-f.c.boat.xy;float a=q.x-.087*q.y;
    float dst=abs(a)+q.y*.355;
    wake=cos(dst*11.+sin(q.y*2.)*.22)*exp(-abs(dst)*.97)*smoothstep(-12.,-2.,q.y)*(1-smoothstep(-1.,1.9,q.y));
    n+=.175*wake*float2(sign(a),.46);
 }
 if(pool)n+=.1*ripple(p.xy,float2(139,101.65),t,18.);
 float3 N=normalize(float3(n,1)),R=reflect(-V,N);
 float2 st=.5+.87*(uv-.5)+n*float2(.085,.155);
 half4 r=mirror.sample(linearS,st);
 float3 skyCol=sky(R,f);
 float3 reflectCol=float3(r.rgb)+(1-r.a)*skyCol;
 float shadow=occlusion(p,float3(0,0,1),f,sh);
 float mottled=noise(p.xy*.087+t*.035);
 float3 deep=mix(float3(.014,.101,.116),float3(.031,.238,.222),mottled);
 deep*=.46+.54*shadow;
 if(pool)deep=float3(.076,.324,.304)*(.5+.5*shadow);
 deep=mix(deep,float3(.009,.025,.053),tm.z);
 float fres=.32+.56*pow(1-saturate(V.z),2.);
 if(t<24)fres=.83;
 if(pool)fres=.24+.25*(1-V.z);
 float3 col=mix(deep,reflectCol,fres);
 float d=saturate(dot(R,f.c.sun.xyz));
 if(t>=108.){
    float2 cap=n+float2(.053,.032)*(noise(p.xy*float2(1.12,5.3)+t*.36)-.5);
    float3 dir=reflect(-V,normalize(float3(cap,1.)));
    d=saturate(dot(dir,f.c.sun.xyz));
 }
 float glint=pow(d,1450.)*6.2+pow(d,95.)*.3;
 if(t>=108.)glint=pow(d,3250.)*9.+pow(d,176.)*.35;
 col+=shadow*float3(1.78,.97,.39)*glint*(1-tm.z);
 col+=smoothstep(.62,.99,wake)*float3(.19,.4,.46);
 col+=float3(1.0,.86,.57)*(.6*ring*ring+.28*ring);
 col+=.075*pow(saturate(n.y*6.+.21),3.)*(1.-tm.z);
 return mix(col,mist(col,p,length(f.c.eye.xyz-p),f),.45);
}
fragment half4 worldF(PV v[[stage_in]],constant Frame&f[[buffer(0)]],depth2d<float>sh[[texture(0)]],texture2d<half> mirror[[texture(1)]]){
 if(v.type==11)discard_fragment();
 float3 col;
 if(v.type==1||v.type==2)col=surface(v,f,sh,mirror);
 else col=light(v,f,sh,false);
 return half4(half3(col),1);
}
vertex FS screenV(uint id[[vertex_id]]){
 float2 p=float2((id<<1)&2,id&2);
 return {float4(p*2-1,0,1),float2(p.x,1-p.y)};
}
float3 curve(float3 a){return saturate((a*(2.37*a+.061))/(a*(2.21*a+.61)+.18));}
fragment half4 screenF(FS s[[stage_in]],constant Frame&f[[buffer(0)]],texture2d<half> col[[texture(0)]],depth2d<float> depth[[texture(1)]]){
 float2 uv=s.uv;float2 du=1/f.params.xy;
 float z=.045/max(.00001,depth.sample(depthS,uv));
 float3 ray=normalize(f.c.front.xyz+((uv.x-.5)*f.c.right.xyz+(.5-uv.y)*.5625*f.c.up.xyz)*(36/f.c.eye.w));
 half4 ac=col.sample(linearS,uv);
 float3 pix=float3(ac.rgb);
 float focus=f.c.right.w;
 float coc=clamp(f.c.up.w*abs(1.-focus/z)*.010,.0,.009);
 float ao=0.;
 if(ac.a>.001){
    float3 sum=0;float wt=0;
    for(int i=0;i<9;i++){
        float2 d=float2(cos(i*2.39996),sin(i*2.39996))*sqrt((i+.47)/9.);
        float2 h=uv+d*float2(1,1.7778)*(.00038+coc);
        float3 sample=float3(col.sample(linearS,h).rgb);
        float dz=(z-.045/max(.00001,depth.sample(depthS,uv+.008*float2(1,1.7778)*d)));
        ao+=smoothstep(.06,.34,dz)*(1.-smoothstep(.59,2.6,dz))*.046;
        sum+=sample;
        wt++;
    }
    pix=mix(pix,sum/wt,.16+.82*smoothstep(.00006,.0018,coc));
    pix*=1.-ao*.79;
 }
 if(ac.a<.999)pix+=(1-ac.a)*sky(ray,f);
 float t=f.c.front.w;float4 m=f.c.color;
 if(t>87&&t<98){
    float3 glow=0;
    for(int i=0;i<12;i++){
      float2 d=float2(cos(i*2.4),1.778*sin(i*2.4))*((i+.4)*.001);
      glow+=max(float3(0),float3(col.sample(linearS,uv+d).rgb)-.55);
    }
    pix+=glow*.066*m.z;
 }
 float opening=smoothstep(0.,8.,t);
 if(t>=108.)pix+=float3(1.,.57,.19)*(.11*pow(saturate(dot(ray,f.c.sun.xyz)),35.)+.16*pow(saturate(dot(ray,f.c.sun.xyz)),218.));
 if(t>=98.&&t<108.)pix=mix(pix,float3(dot(pix,float3(.3,.61,.09))),.33);
 if(t>40.&&t<98.)pix*=mix(float3(1),float3(1.043,1.003,.937),1.-m.z);
 float expo=.89+.05*m.x;
 if(t<8)expo*=.165+.835*smoothstep(5.2,8.,t);
 if(t<8)pix=mix(float3(.002,.094,.175),pix,.35+.65*opening);
 float2 edge=uv-.5;
 pix*=expo*(1-.53*dot(edge,edge));
 pix=curve(pix);
 pix*=float3(.978,1.002,1.026)+float3(.035,.00,-.03)*smoothstep(.18,.83,pix.g);
 pix=mix(float3(dot(pix,float3(.25,.66,.09))),pix,.926);
 pix=pow(max(float3(0),pix),float3(.478,.478,.47));
 pix=pix*.978+float3(.013,.017,.022);
 pix+=.006*(hash(s.pos.xy)-.5);
 return half4(half3(pix*m.w),1);
}
