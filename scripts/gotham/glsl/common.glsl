#version 300 es
precision highp float;
uniform vec2 uR;      // pixels
uniform float uP;     // loop phase, 0..1
uniform float uL;     // loop length, seconds
out vec4 O;
const float TAU=6.2831853;
const vec3 RED=vec3(1.,.011,.034), BLOOD=vec3(.2,.002,.007), INK=vec3(.0035,.0035,.005);

float h11(float n){return fract(sin(n*127.1)*43758.5453);}
float h21(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float noise(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);
  return mix(mix(h21(i),h21(i+vec2(1,0)),f.x),mix(h21(i+vec2(0,1)),h21(i+1.),f.x),f.y);}
const mat2 ROT=mat2(.8,.6,-.6,.8);
float fbm(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*noise(p);p=ROT*p*2.03+7.1;a*=.5;}return s;}
// fbm drifting by v over one loop, crossfaded so the end meets the start
float driftFbm(vec2 p,vec2 v){float a=fbm(p-v*uP),b=fbm(p-v*(uP-1.));float n=mix(a,b,uP);
  return .5+(n-.5)/sqrt(uP*uP+(1.-uP)*(1.-uP));}
float smin(float a,float b,float k){float h=max(k-abs(a-b),0.)/k;return min(a,b)-h*h*k*.25;}
float smax(float a,float b,float k){return -smin(-a,-b,k);}
mat2 rot(float a){float c=cos(a),s=sin(a);return mat2(c,-s,s,c);}
float aa(float d,float px){return clamp(.5-d/px,0.,1.);}

float TWRAP=0.;                                             // towers repeat after this many cells, for scrolling rows
// one row of gothic towers. p in units of the picture height, base at y=0. returns mask, window light, height left above
vec3 towers(vec2 p,float seed,float cw,float lo,float hi,float lit){
  float px=1.4/uR.y,m=0.,win=0.,top=0.;
  for(int k=-1;k<=1;k++){
    float cell=floor(p.x/cw)+float(k),id=TWRAP>0.?mod(cell,TWRAP):cell,r=h11(id+seed*17.3),r2=h11(id*1.7+seed*5.1),r3=h11(id*2.3+seed*9.7);
    float w=cw*(.36+.3*r2),h=mix(lo,hi,r*r),x=p.x-(cell+.5+(r3-.5)*.4)*cw,ax=abs(x),d;
    d=max(ax-w,p.y-h);
    if(r2<.4){                                            // setbacks and a needle
      d=min(d,max(ax-w*.68,p.y-h-w*.55));d=min(d,max(ax-w*.36,p.y-h-w*1.05));
      d=min(d,max(ax-w*.05*(1.-(p.y-h)/(w*3.)),p.y-h-w*2.6));
    }else if(r2<.72){                                     // steep roof and corner pinnacles
      d=min(d,max(ax-w*.6,p.y-h-w*.5));float s=(p.y-h-w*.5)/(w*1.5);d=min(d,max(max(ax-w*.5*(1.-s),-(p.y-h-w*.4)),p.y-h-w*2.)*.8);
      float cx=abs(ax-w*.86);d=min(d,max(cx-w*.12*(1.-(p.y-h)/(w*.9)),p.y-h-w*.9));
    }else{                                                // cornice and battlements
      d=min(d,max(ax-w*1.07,abs(p.y-h+w*.1)-w*.07));
      d=min(d,max(max(ax-w,p.y-h-w*.14),.5*w*.3-abs(mod(x,w*.3)-w*.15)-w*.03));
    }
    float c=aa(d,px);m=max(m,c);if(d<0.)top=max(top,h);
    vec2 g=vec2(x/(w*.25),p.y/(w*.42)),gi=floor(g),gf=fract(g)-.5;
    float on=step(1.-lit,h21(gi+id*3.7+seed));
    float bl=h21(gi*1.3+id);if(bl>.93)on*=.45+.55*step(0.,sin(TAU*(uP*floor(1.+bl*40.-36.)+bl*31.)));
    float ww=on*aa(max(abs(gf.x)-.2,abs(gf.y)-.27)*w*.3,px)*step(p.y,h-w*.25)*step(ax,w*.8);
    win=max(win,ww*(.35+.65*h21(gi+9.+id)));
  }
  return vec3(m,win,top);
}
// falling streaks; every column falls a whole number of times per loop
float rain(vec2 p,float cols,float len,float slant,float n,float seed){
  p.x+=p.y*slant;float x=p.x*cols,id=floor(x),r=h11(id+seed);
  float y=p.y*len+r*13.+uP*floor(n+r*4.);float k=floor(y);
  float q=h21(vec2(id,mod(k,floor(n+r*4.)))+seed);
  float f=fract(y),X=abs(fract(x)-.3-.4*q);
  return step(.45,q)*smoothstep(.11,.0,X)*smoothstep(0.,.06,f)*smoothstep(.34,.06,f)*(.3+.7*q);
}
float bat2(vec2 p,float flap){                            // small bat silhouette, wings one unit each side
  p.x=abs(p.x);p.y-=flap*p.x*(1.15-.5*p.x);
  float up=.26*sin(min(p.x,1.)*2.6)+.05,lo=-.2*abs(sin(p.x*7.4))-.1+.26*p.x;
  float d=max(max(p.y-up,lo-p.y),p.x-1.);
  d=min(d,length(p-vec2(0,.02))-.15);d=min(d,max(abs(p.x-.08)-.05*(1.-(p.y-.1)/.2),abs(p.y-.2)-.12));return d;}
