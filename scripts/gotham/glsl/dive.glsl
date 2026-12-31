const float C=3.,K=7.;
float bld(vec3 p,out vec3 w){                              // both sides of the street; w: building seed, local coords
  float s=p.x<0.?-1.:1.,id=floor(p.z/C),r=h11(mod(id,K)*3.1+s*20.+5.),r2=h11(mod(id,K)*7.7+s*9.);
  vec3 q=vec3(p.x*s-3.7-.5*r2,p.y,p.z-(id+.5)*C);float h=1.2+4.6*r;
  float d=box(q-vec3(0,h*.5-6.,0),vec3(1.9,h*.5+6.,C*.5-.16),.03);
  d=min(d,box(q-vec3(.25,h+.7,0),vec3(1.4,.9,C*.5-.5),.03));
  d=min(d,box(q-vec3(0,h-.08,0),vec3(2.02,.09,C*.5-.06),.02));
  float yy=clamp((q.y-h-1.5)/2.6,0.,1.);d=min(d,max(max(abs(q.x-.2),abs(q.z))-.62*(1.-yy),abs(q.y-h-2.7)-1.3)*.7);
  float rib=max(abs(abs(q.z)-C*.5+.42)-.07,abs(q.x+1.92)-.09);d=min(d,max(rib,q.y-h));
  w=vec3(mod(id,K)+s*50.,q.xy);return d;}
vec2 glider(vec3 p){
  float x=abs(p.x),w=TAU*uP;vec3 q=vec3(x,p.yz);
  float b=cap(q,vec3(0,0,.3),vec3(0,-.02,-.6),.17,.1);b=smin(b,cap(q,vec3(.07,-.03,-.55),vec3(.1,-.03,-1.2),.085,.045),.05);
  b=smin(b,ell(q-vec3(.12,.02,.28),vec3(.16,.1,.14)),.08);
  vec3 hp=(p-vec3(0,.07,.52))/.135;float hb=length(hp)-2.6;vec2 h=hb>.5?vec2(hb,3):sdHead(hp);h.x*=.135;
  float zl=.44-.2*x-.16*x*x,zt=-1.02+.52*x+.17*abs(sin(x*5.6));
  float o=max(max(p.z-zl,zt-p.z),x-1.62);
  float y=.09-.13*x*x+.05*sin(3.*w+x*4.-p.z*3.)*x+.035*abs(sin(x*5.6))*smoothstep(.4,-.8,p.z);
  float wing=max(o*.7,abs(p.y-y)-.013)*.6;
  return U(h,U(vec2(b,1),vec2(wing,2)));}
void main(){
  vec2 uv=(gl_FragCoord.xy-.5*uR)/uR.y;float w=TAU*uP;vec2 v=rot(.13*sin(w)+.05*sin(2.*w))*uv;
  vec3 ro=vec3(.35*sin(w+.7),1.35+.3*sin(w*2.),uP*C*K),rd=normalize(vec3(v.x,v.y-.13,.85));rd.xz=rot(.05*cos(w))*rd.xz;
  vec3 md=normalize(vec3(.0,.13,1.));float ma=acos(clamp(dot(rd,md),-1.,1.));
  vec3 sky=mix(vec3(.05,.003,.007),vec3(.004,.002,.004),smoothstep(-.1,.6,rd.y));
  sky+=RED*(.5*exp(-ma*5.));float cr=fbm(rd.xy*9.+3.);
  sky=mix(sky,mix(vec3(1.25,.05,.065),vec3(.45,.007,.016),smoothstep(.4,.65,cr)),smoothstep(.232,.226,ma));
  float cl=smoothstep(.45,.75,driftFbm(rd.xy*vec2(4.,12.),vec2(1.,0)));sky=mix(sky,vec3(.03,.002,.005)+RED*.12*exp(-ma*3.),cl*.8);
  vec3 c=sky,ww;float t=.05;bool hit=false;
  for(int i=0;i<130;i++){vec3 p=ro+rd*t;float d=min(bld(p,ww),p.y+5.);if(d<.0015*t){hit=true;break;}t+=d*.62;if(t>46.)break;}
  if(hit){vec3 p=ro+rd*t,j;vec2 e=vec2(.004,0);
    vec3 n=normalize(vec3(bld(p+e.xyy,j)-bld(p-e.xyy,j),bld(p+e.yxy,j)-bld(p-e.yxy,j),bld(p+e.yyx,j)-bld(p-e.yyx,j)));
    vec3 k=vec3(.006,.003,.004);
    if(p.y<-4.95){float lane=abs(abs(p.x)-.7);float z=fract((p.z+ (p.x>0.?-1.:1.)*uP*C*K*1.)/ (C*K/12.));
      k+=vec3(1.,.05,.08)*smoothstep(.16,.02,abs(lane-.18))*smoothstep(.75,.95,z)*2.5;k+=RED*.03;}
    else{bld(p,ww);vec2 g=vec2(abs(n.x)>.5?p.z:p.x,p.y)*vec2(3.2,2.5);vec2 gi=floor(g),gf=abs(fract(g)-.5);
      float mz=mod(gi.x,floor(C*K*3.2+.5));float h=h21(vec2(abs(n.x)>.5?mz:gi.x,gi.y)+ww.x);
      float win=smoothstep(.31,.25,gf.x)*smoothstep(.38,.32,gf.y)*step(abs(n.y),.5);
      k+=vec3(.0035)*win;k+=mix(RED,vec3(1.,.11,.10),step(.93,h))*win*step(.74,h)*(.12+.75*fract(h*37.));
      k+=RED*.10*pow(max(dot(reflect(rd,n),md),0.),5.);k+=RED*.045*max(n.z*-.2+n.y,0.);
      k*=.45+.55*smoothstep(-5.,1.,p.y);}
    float fog=1.-exp(-t*t*.0032);vec3 fc=vec3(.075,.0035,.009)+RED*.38*exp(-ma*4.2);c=mix(k,fc,fog);}
  // Batman ahead of the camera, nose down, banking with it
  {vec3 o=vec3(.16*sin(w-.5),-.10+.05*sin(2.*w-.6),3.05);vec3 q0=vec3(0),d=normalize(vec3(v.x,v.y-.0,1.25));float bank=.28*sin(w-.9);
   mat2 R1=rot(bank),R2=rot(-.5);float tt=1.4;
   for(int i=0;i<110;i++){vec3 p=d*tt-o;p.xy=R1*p.xy;p.yz=R2*p.yz;vec2 h=glider(p);
     if(h.x<.0012){vec2 e=vec2(.002,0);vec3 n=normalize(vec3(glider(p+e.xyy).x-glider(p-e.xyy).x,glider(p+e.yxy).x-glider(p-e.yxy).x,glider(p+e.yyx).x-glider(p-e.yyx).x));
       vec3 L=vec3(.1,.5,.85),V=-d;L.yz=R2*L.yz;V.xy=R1*V.xy;V.yz=R2*V.yz;L=normalize(L);
       float fr=pow(1.-max(dot(n,V),0.),2.2);c=vec3(.005,.0035,.0045)*(1.+n.y)+RED*(h.y>1.5&&h.y<2.5?.32*fr*fr*fr:1.1*fr)*max(dot(n,L)+.35,0.)+RED*.009*max(dot(n,L),0.);
       if(h.y<2.5&&h.y>1.5)c+=RED*.03*smoothstep(.35,0.,abs(sin(abs(p.x)*5.6)))*(1.-fr);break;}
     tt+=h.x*.8;if(tt>5.5)break;}}
  // rain rushing at us
  {float a=atan(v.y+.1,v.x)*26.,id=floor(a),r=h11(mod(id,163.));float z=fract(r*7.+uP*floor(5.+r*4.));float l=length(v+vec2(0,.1));
   c+=vec3(1.,.4,.45)*smoothstep(.12,.0,abs(fract(a)-.5))*smoothstep(.09,0.,abs(l-z*1.7))*z*.16*step(.4,h11(id+3.));}
  O=vec4(c,1);
}
