float topAt(float x){return .2+.12*smoothstep(1.75,1.2,x)+.2*smoothstep(1.35,.1,x)-.03*smoothstep(-.6,-1.4,x);}
vec2 car(vec3 p){                                            // 3.4 m long, nose at +x
  float z=abs(p.z),wd=.56-.2*smoothstep(.9,1.8,p.x)-.07*smoothstep(-.1,.5,p.x)*smoothstep(1.4,.8,p.x);
  float b=smax(smax(p.y-topAt(p.x)-.05*smoothstep(.3,.5,z)*smoothstep(1.6,.8,p.x),.13-p.y,.04),smax(z-wd,abs(p.x-.05)-1.72,.1),.06)*.7;
  b=smax(b,-(length(vec2(p.x-1.02,p.y-.27))-.33+.6*step(z,.34)),.02);b=smax(b,-(length(vec2(p.x+1.02,p.y-.3))-.38+.6*step(z,.34)),.02);
  float hood=ell(vec3(abs(p.z)-.3,p.y-.4,p.x-.95).zyx,vec3(.62,.13,.17));b=smin(b,hood,.1);
  float can=ell(p-vec3(-.12,.5,0),vec3(.66,.26,.3));
  float fx=p.x+.55,ft=.5+.0*fx+.62*smoothstep(0.,-1.25,fx);float bot=.42;             // rear fins
  float fin=max(max(p.y-ft,bot-p.y),max(fx,-fx-1.32+.22*abs(sin((p.y-.4)*8.))));fin=max(fin*.6,abs(z-.44-.08*(p.y-.4))-.022);
  vec2 r=U(vec2(b,1),vec2(can,2));r=U(r,vec2(fin,1));
  for(int i=0;i<2;i++){float fr=i==0?1.:-1.,R=i==0?.27:.32;vec3 q=vec3(p.x-1.02*fr,p.y-R,z-.45);
    float l=length(q.xy);r=U(r,vec2(max(l-R,abs(q.z)-.1)-.012,3));r=U(r,vec2(max(max(l-R*.62,R*.5-l),abs(q.z-.105)-.012),4));}
  r=U(r,vec2(max(length(p.yz-vec2(.36,0))-.17,abs(p.x+1.72)-.12),5));
  r=U(r,vec2(box(vec3(p.x-1.66,p.y-.27,z-.24),vec3(.06,.016,.09),.008),6));r=U(r,vec2(box(vec3(p.x+1.69,p.y-.33,z-.38),vec3(.04,.035,.1),.01),7));
  return r;}
vec4 drawCar(vec2 fp){
  if(abs(fp.x)>2.3||fp.y<-.4||fp.y>1.6)return vec4(0);float w=TAU*uP;fp.y-=.008*sin(w*9.)+.005*sin(w*14.);
  vec3 ro=vec3(fp,4.),rd=vec3(0,0,-1);mat2 P=rot(.13),Y=rot(-.36);ro.yz=P*ro.yz;rd.yz=P*rd.yz;ro.xz=Y*ro.xz;rd.xz=Y*rd.xz;
  float t=0.;for(int i=0;i<150;i++){vec3 p=ro+rd*t;vec2 h=car(p);
    if(h.x<.0012){vec2 e=vec2(.002,0);vec3 n=normalize(vec3(car(p+e.xyy).x-car(p-e.xyy).x,car(p+e.yxy).x-car(p-e.yxy).x,car(p+e.yyx).x-car(p-e.yyx).x));int id=int(h.y+.5);
      vec3 r=reflect(rd,n);float fr=pow(1.-max(dot(n,-rd),0.),2.6);
      float strip=smoothstep(.06,.0,abs(r.y-.42-.04*sin(p.x*2.)))+.5*smoothstep(.03,.0,abs(r.y-.62));    // street lights sliding over the paint
      strip*=.35+.65*smoothstep(.2,.8,.5+.5*sin(p.x*3.5+w*6.));
      vec3 k=vec3(.006,.005,.006)+vec3(.03,.022,.025)*max(n.y,0.)+RED*fr*(.35+.5*max(n.y,0.));
      k+=vec3(.75,.16,.19)*strip*(id==2?.8:.45);
      if(id==2)k+=RED*.05;if(id==3)k=vec3(.003)+RED*fr*.12;if(id==4)k=RED*.9*(.4+.6*step(0.,sin(atan(p.y-.3,p.x-1.02*sign(p.x))*5.+w*22.)));
      if(id==5)k=vec3(.01)+RED*(.1+1.*step(n.x,-.6));if(id==6)k=vec3(5.,2.6,2.6);if(id==7)k=vec3(5.,.12,.2);
      return vec4(k,1);}
    t+=h.x*.75;if(t>8.)break;}
  return vec4(0);}
vec3 flame(vec2 p){                                          // jet and tail light trails, tail at the origin, running to -x
  float w=TAU*uP,x=-p.x;if(x<0.)return vec3(0);float n=noise(vec2(x*5.-0.,p.y*9.)+vec2(0.,sin(w*8.)*2.));
  float L=.62+.12*sin(w*11.)+.06*sin(w*17.);float r=.10*(1.-x/L);float j=smoothstep(r,r*.1,abs(p.y-.03+.02*(n-.5)))*step(x,L);
  vec3 c=vec3(2.4,.5,.45)*j*(1.-x/L)+RED*j*1.2;
  float tr=smoothstep(.022,0.,abs(p.y+.02))+smoothstep(.016,0.,abs(p.y-.06))*.7;return c+RED*tr*exp(-x*.75)*1.1+RED*exp(-abs(p.y)*9.)*exp(-x*1.1)*.16;}
vec3 lamp(vec2 p){float x=p.x;if(x<0.)return vec3(0);float r=.03+.2*x;return vec3(1.,.34,.36)*smoothstep(r,0.,abs(p.y+.05*x))*exp(-x*1.25)*.5;}
vec3 world(vec2 uv){
  vec3 c=mix(vec3(.05,.0035,.008),vec3(.003,.002,.004),smoothstep(-.2,.45,uv.y));
  vec2 mc=vec2(-.95,.2);float md=length(uv-mc);c+=RED*.2*exp(-md*3.);c=mix(c,mix(vec3(1.1,.04,.055),vec3(.4,.006,.015),smoothstep(.4,.65,fbm((uv-mc)*9.+3.))),aa(md-.15,1.4/uR.y));
  c=mix(c,vec3(.02,.002,.004)+RED*.06*exp(-md*2.),.85*smoothstep(.45,.7,driftFbm(uv*vec2(1.6,6.),vec2(1.,0))));
  vec3 T;TWRAP=14.;T=towers(uv+vec2(9.+uP*14.*.13,.24),6.,.13,.12,.42,.08);c=mix(c,vec3(.016,.0015,.0035)+RED*T.y*.35,T.x);
  c+=RED*.05*smoothstep(.2,-.2,uv.y);
  TWRAP=12.;T=towers(uv+vec2(4.+uP*24.*.24,.24),31.,.24,.08,.34,.16);c=mix(c,vec3(.0045,.001,.002)+RED*T.y*.95,T.x);
  float s=.62,x=mod(uv.x+uP*s*14.,s)-s*.5;                                        // lamp posts
  float post=min(max(abs(x)-.004,abs(uv.y+.05)-.16),max(abs(x-.03)-.034,abs(uv.y-.112)-.004));c=mix(c,vec3(.003),aa(post,1.4/uR.y));
  c+=vec3(1.3,.16,.2)*exp(-length(vec2(x-.06,uv.y-.106)*vec2(1.,1.6))*46.)*1.6+RED*.07*exp(-length(vec2(x-.06,uv.y-.1))*9.);
  return c;}
void main(){
  vec2 uv=(gl_FragCoord.xy-.5*uR)/uR.y;const float G=-.17;float w=TAU*uP;
  vec2 org=vec2(.18+.05*sin(w),-.335);const float S=.36;vec3 c;
  if(uv.y>G)c=world(uv);
  else{float dp=.09/(G-uv.y+.02);float rx=(uv.x*dp*1.6);
    float rp=(noise(vec2(rx*7.+uP*0.,dp*22.+3.))-.5)*.035+(noise(vec2(uv.x*40.,uv.y*160.)+vec2(0.,sin(w)*3.))-.5)*.02;
    vec3 rf=vec3(0);for(int i=0;i<5;i++){float f=float(i)-2.;rf+=world(vec2(uv.x+rp*(1.+dp*.2),2.*G-uv.y+f*.02+abs(rp)));}
    c=vec3(.0035,.0025,.003)+rf/5.*.42;
    float ln=(uv.y+.262);float dsh=step(.5,fract(uv.x*1.2+uP*17.));c+=vec3(.11,.03,.035)*smoothstep(.006,.003,abs(ln))*dsh;
    float sp=rain(vec2(uv.y*3.+8.,-uv.x*.7),50.,1.2,0.,9.,5.);c+=vec3(.5,.1,.12)*sp*.05;}
  vec2 fp=(uv-org)/S;
  // reflection, glow, then the car itself
  if(uv.y<org.y+.05){vec2 m=vec2(fp.x+(noise(vec2(fp.x*9.,uv.y*90.)+sin(w)*2.)-.5)*.07,-fp.y+.0);vec4 r=drawCar(m);float k=exp(-max(-fp.y,0.)*1.8);c=mix(c,r.rgb*.5,r.a*.65*k);
    c+=(flame(m-vec2(-1.74,.275))+lamp(m-vec2(1.62,.31)))*.4*k;c*=1.-.6*exp(-pow(abs(fp.y)/.1,2.))*smoothstep(2.,1.5,abs(fp.x));}
  c+=flame(fp-vec2(-1.74,.275))+lamp(fp-vec2(1.62,.31));
  vec4 k=drawCar(fp);c=mix(c,k.rgb,k.a);
  float spray=smoothstep(.55,.9,noise(vec2(fp.x*4.+uP*0.,fp.y*9.)+vec2(sin(w*5.),cos(w*5.))*1.5));vec2 q=fp-vec2(-1.5,.05);if(q.x<0.)c+=vec3(.5,.09,.11)*spray*exp(q.x*1.6)*exp(-abs(q.y)*7.)*.35;
  c+=vec3(1.,.45,.48)*(rain(uv,46.,1.5,.75,12.,3.)*.09+rain(uv+7.,22.,1.,.9,10.,8.)*.07);
  O=vec4(c,1);
}
