// The one Batman used everywhere. Metres, feet at y=0, facing +z. Ids: 1 suit, 2 cape, 3 cowl, 4 skin, 5 eyes, 6 emblem, 7 belt, 8 stone
float ell(vec3 p,vec3 r){float a=length(p/r),b=length(p/(r*r));return a*(a-1.)/b;}
float cap(vec3 p,vec3 a,vec3 b,float ra,float rb){vec3 q=p-a,d=b-a;float h=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*h)-mix(ra,rb,h);}
float box(vec3 p,vec3 b,float r){vec3 q=abs(p)-b+r;return length(max(q,0.))+min(max(q.x,max(q.y,q.z)),0.)-r;}
vec2 U(vec2 a,vec2 b){return a.x<b.x?a:b;}

// head units: the skull is about 1 wide each side of the middle
vec2 sdHead(vec3 p){
  vec3 q=vec3(abs(p.x),p.yz);
  float skull=ell(q-vec3(0,.28,-.12),vec3(.77,.9,1.));
  skull=smin(skull,ell(q-vec3(.0,-.18,.2),vec3(.66,.72,.7)),.25);
  // face plate: brow, cheekbones, nose
  float cowl=skull-.045;
  cowl=smin(cowl,cap(q,vec3(.05,.13,.98),vec3(.6,.4,.5),.085,.03),.16);
  cowl=smin(cowl,cap(q,vec3(.56,-.16,.6),vec3(.3,-.3,.82),.12,.05),.2);
  cowl=smin(cowl,cap(q,vec3(0,.1,.92),vec3(0,-.26,1.02),.06,.085),.2);
  cowl=smax(cowl,-ell(q-vec3(.33,.05,1.),vec3(.25,.12,.24)),.08);       // eye sockets
  cowl=smax(cowl,dot(q-vec3(.60,-.1,.62),normalize(vec3(.8,-.12,.55))),.12);
  cowl=smax(cowl,dot(q-vec3(.42,.62,.72),normalize(vec3(.32,.5,.8))),.14);
  cowl=smin(cowl,cap(q,vec3(0,.2,.95),vec3(0,.95,.55),.05,.03),.12);
  // ears
  vec3 e=q-vec3(.55,.72,-.06);e.xy=rot(-.07)*e.xy;float t=clamp(e.y/1.35,-.4,1.);
  float er=mix(.28,.012,t)-.045*sin(3.1416*t);vec2 ez=vec2(e.x,e.z*.72+.1*t);
  float ear=smax(max(length(ez)-er,e.y-1.36),-e.y-.05,.3)*.75;
  ear=smax(ear,-(length(vec2(e.x+.02,e.z-.3+.2*t))-er*.55),.05);
  cowl=smin(cowl,ear,.3);
  // open jaw
  float open=max(q.x-(.42-.12*smoothstep(-.4,-.95,p.y)),p.y+.4+.18*q.x);open=max(open,-p.z+.25);
  cowl=smax(cowl,-open,.03);
  float jaw=ell(q-vec3(0,-.52,.22),vec3(.56,.52,.62));
  jaw=smin(jaw,ell(q-vec3(0,-.84,.62),vec3(.25,.16,.2)),.18);           // chin
  jaw=smin(jaw,cap(q,vec3(0,-.52,.84),vec3(.17,-.56,.74),.05,.03),.06);
  jaw=smax(jaw,-cap(q,vec3(0,-.585,.93),vec3(.24,-.63,.74),.014,.01),.03); // set mouth
  jaw=max(jaw,p.y+.25);
  float eye=ell(vec3(rot(.32)*(q.xy-vec2(.32,.075)),q.z-.79),vec3(.175,.038,.1));
  vec2 r=U(vec2(cowl,3),vec2(jaw,4));return U(r,vec2(eye,5));
}
const vec2 EMB[34]=vec2[34](vec2(0.000,0.171),vec2(0.023,0.171),vec2(0.049,0.315),vec2(0.080,0.144),vec2(0.108,0.128),vec2(0.137,0.122),vec2(0.165,0.124),vec2(0.192,0.134),vec2(0.217,0.151),vec2(0.249,0.184),vec2(0.270,0.226),vec2(0.280,0.276),vec2(0.277,0.331),vec2(0.263,0.391),vec2(0.431,0.368),vec2(0.596,0.308),vec2(0.750,0.208),vec2(0.887,0.067),vec2(1.000,-0.117),vec2(0.914,-0.076),vec2(0.828,-0.061),vec2(0.748,-0.075),vec2(0.676,-0.118),vec2(0.617,-0.192),vec2(0.556,-0.148),vec2(0.488,-0.130),vec2(0.419,-0.141),vec2(0.355,-0.179),vec2(0.303,-0.247),vec2(0.238,-0.231),vec2(0.172,-0.242),vec2(0.107,-0.283),vec2(0.048,-0.357),vec2(0.000,-0.466));
float emblem2(vec2 p){                                     // the bat from the old emblem, half width 1
  p.x=abs(p.x);float d=1e9,s=1.;int n=34;
  for(int i=0,j=n-1;i<n;j=i,i++){vec2 e=EMB[j]-EMB[i],w=p-EMB[i];if(!(i==0)){vec2 b=w-e*clamp(dot(w,e)/dot(e,e),0.,1.);d=min(d,dot(b,b));}
    bvec3 c=bvec3(p.y>=EMB[i].y,p.y<EMB[j].y,e.x*w.y>e.y*w.x);if(all(c)||all(not(c)))s=-s;}
  return s*sqrt(d);}

uniform float uWind;
vec2 sdCape(vec3 p){
  float v=clamp((1.56-p.y)/1.5,0.,1.2),w=TAU*uP;
  float gust=.5+.5*sin(w)*.5+.12*sin(2.*w+1.);
  float ripple=sin(p.x*7.-3.*w+v*2.)*.5+sin(p.x*12.+v*4.-4.*w)*.22;
  float xl=-.3-.34*v-.05*v*sin(w*2.+v*3.);
  float xr=.27+uWind*(1.45+.2*gust)*pow(v,1.15)+.1*v+.06*v*sin(2.*w-v*5.);
  float u=(p.x-xl)/(xr-xl);
  float hem=.02+uWind*(.62+.14*sin(w-1.5))*pow(clamp(u,0.,1.),1.6)+.03*sin(2.*w-u*6.)*u;
  hem+=.1*pow(abs(sin(u*TAU*.5*5.)),.7);
  float o=max(max(xl-p.x,p.x-xr),max(hem-p.y,p.y-1.56));
  float z=-.13-.16*v-.075*v*ripple-.25*uWind*v*max(u-.3,0.);
  float d=max(o,abs(p.z-z)-.012);return vec2(d*.5,2);
}
vec2 sdBatman(vec3 p){
  vec3 q=vec3(abs(p.x),p.yz);vec2 r;
  vec3 hp=(p-vec3(0,1.705,.045))/.118;float hb=length(hp-vec3(0,.4,0))-2.3;
  if(hb>.6)r=vec2(hb*.118,3);else{r=sdHead(hp);r.x*=.118;}
  float b=ell(q-vec3(0,1.36,0),vec3(.235,.22,.15));
  b=smin(b,ell(q-vec3(.1,1.4,.075),vec3(.13,.1,.085)),.04);
  b=smin(b,ell(q-vec3(0,1.1,0),vec3(.165,.2,.12)),.09);
  b=smin(b,ell(q-vec3(0,.96,0),vec3(.17,.12,.125)),.06);
  b=smin(b,length(q-vec3(.27,1.45,-.01))-.092,.06);
  b=smin(b,cap(q,vec3(.29,1.43,-.01),vec3(.37,1.17,-.03),.08,.064),.03);
  float fore=cap(q,vec3(.37,1.17,-.03),vec3(.33,.93,.03),.07,.055);
  b=smin(b,fore,.02);b=min(b,length(q-vec3(.325,.88,.045))-.052);
  for(int i=0;i<3;i++){float f=float(i);b=min(b,cap(q,vec3(.405,1.1-f*.06,-.03+f*.02),vec3(.475,1.15-f*.06,-.09+f*.02),.016,.002));}
  b=smin(b,cap(q,vec3(.1,.93,0),vec3(.2,.5,.04),.118,.08),.04);
  b=smin(b,cap(q,vec3(.2,.5,.04),vec3(.27,.09,-.01),.082,.062),.02);
  b=smin(b,cap(q,vec3(.27,.05,-.02),vec3(.32,.03,.13),.06,.05),.03);
  r=U(r,vec2(b*.9,1));
  float belt=max(ell(q-vec3(0,1.,0),vec3(.19,.3,.145)),abs(p.y-1.)-.028);
  belt=min(belt,box(vec3(mod(q.x,.075)-.0375,p.y-1.,p.z-.13+q.x*q.x*1.6),vec3(.026,.034,.025),.008)+step(.17,q.x));
  r=U(r,vec2(belt*.8,7));
  float mant=ell(q-vec3(0,1.52,-.03),vec3(.35,.1,.17));mant=smin(mant,cap(q,vec3(0,1.53,-.02),vec3(0,1.62,.0),.14,.1),.12);
  mant=smin(mant,ell(q-vec3(.29,1.43,-.02),vec3(.155,.17,.155)),.08);mant+=.007*sin(atan(p.x,p.z+.06)*15.+p.y*9.)*smoothstep(1.63,1.5,p.y)*smoothstep(.06,.16,length(p.xz));
  {vec3 a=q-vec3(.3,1.44,-.04);float v=clamp(-a.y/1.15,0.,1.);a.x-=.13*v+(p.x>0.?uWind*.12*v*v:0.);a.z-=.02*v;  // cape falling over the arms
   float th=atan(a.z,a.x),R=mix(.12,.2,pow(v,.7))*(1.+(.02+.13*v)*sin(th*7.+v*2.+sin(TAU*uP+v*3.)*.5));
   float side=(length(vec2(a.x,a.z*1.05))-R)*.75;side=max(side,-a.y-1.1-.05*sin(th*4.));side=smax(side,a.y-.06,.16);
   side=max(side,(.0-.0)-a.x-.10-.05*v);mant=smin(mant,side,.09);}
  mant=smax(mant,-ell(p-vec3(0,1.3,.24),vec3(.2,.2,.17)),.03);
  r=U(r,vec2(mant*.85,2));
  return U(r,sdCape(p));
}
