// eight rooms cut open, an agent at work in each
const vec3 RM=vec3(1.5,1.1,1.);
vec2 idOf(vec3 p){return vec2(clamp(floor(p.x/RM.x+2.),0.,3.),clamp(floor(p.y/RM.y),0.,1.));}
float live(vec2 id){float h=h21(id+3.7);return .5+.5*smoothstep(-.5,.5,sin(TAU*(uP*(1.+floor(h*2.))+h*5.)));}
vec2 map(vec3 p){
  vec2 id=idOf(p);float h=h21(id+1.3),w=TAU*uP;vec3 q=p-vec3((id.x-1.5)*RM.x,id.y*RM.y,0);
  float shell=max(box(p-vec3(0,1.1,-.05),vec3(3.08,1.16,.62),.02),-box(q-vec3(0,.54,.2),vec3(.70,.49,.76),.01));
  shell=min(shell,box(p-vec3(0,2.32,-.05),vec3(3.2,.06,.7),.02));shell=min(shell,box(p-vec3(0,-.1,0),vec3(3.3,.06,.85),.02));
  shell=min(shell,box(p-vec3(1.9,2.6,-.2),vec3(.3,.25,.25),.02));shell=min(shell,cap(p,vec3(-2.2,2.3,-.2),vec3(-2.2,3.1,-.2),.02,.008));
  vec2 r=vec2(shell,1);float f=h>.5?1.:-1.;vec3 k=vec3(q.x*f,q.yz);
  float desk=min(box(k-vec3(.12,.34,.02),vec3(.32,.02,.17),.008),box(vec3(abs(k.x-.12)-.29,k.y-.19,k.z-.02),vec3(.014,.15,.15),.005));
  r=U(r,vec2(desk,2));r=U(r,vec2(box(k-vec3(.2,.51,.02),vec3(.014,.1,.15),.006),3));
  float bob=.012*sin(w*(3.+floor(h*3.))+h*9.);vec3 a=k-vec3(-.24,bob,.02);
  float ag=cap(a,vec3(0,.3,0),vec3(.01,.48,0),.085,.07);ag=min(ag,length(a-vec3(.02,.67,0))-.095);
  float ty=.02*sin(w*floor(8.+h*5.)+h*4.);ag=smin(ag,cap(a,vec3(.02,.46,.08),vec3(.26,.39+ty,.09),.026,.022),.03);ag=min(ag,cap(a,vec3(.0,.26,.05),vec3(.17,.05,.05),.045,.03));
  r=U(r,vec2(ag,4));r=U(r,vec2(box(a-vec3(.105,.68,0),vec3(.02,.018,.06),.01),5));
  float sh=box(k-vec3(-.56,.4,-.42),vec3(.1,.4,.1),.01);sh=max(sh,-box(vec3(k.x+.56,mod(k.y,.2)-.1,k.z+.32),vec3(.08,.075,.09),.0));r=U(r,vec2(sh,2));
  r=U(r,vec2(box(q-vec3(0,1.0,.05),vec3(.3,.012,.04),.005),6));
  return r;}
void main(){
  vec2 uv=(gl_FragCoord.xy-.5*uR)/uR.y;float w=TAU*uP;
  vec3 c=mix(vec3(.028,.002,.005),vec3(.003,.002,.004),smoothstep(-.4,.4,uv.y));c+=RED*.07*exp(-length((uv-vec2(.95,.0))*vec2(.8,1.))*2.4);
  vec3 T=towers(uv+vec2(5.,.52),9.,.13,.12,.62,.05);c=mix(c,vec3(.009,.0013,.003)+RED*T.y*.3,T.x);c+=RED*.03*driftFbm(uv*vec2(2.,4.),vec2(.6,0))*smoothstep(.2,-.5,uv.y);
  c+=vec3(1.,.4,.43)*(rain(uv,60.,1.7,.12,12.,3.)*.03);
  float yaw=.34+.07*sin(w);vec2 s=uv-vec2(.87,.0);vec3 ro=vec3(0,1.95,8.2),rd=normalize(vec3(s,-2.12));rd.yz=rot(.1)*rd.yz;ro.xz=rot(yaw)*ro.xz;rd.xz=rot(yaw)*rd.xz;
  float t=5.;bool hit=false;vec2 h;if(uv.x>-.25)for(int i=0;i<150;i++){h=map(ro+rd*t);if(h.x<.0012){hit=true;break;}t+=h.x*.7;if(t>12.)break;}
  if(hit){vec3 p=ro+rd*t;vec2 e=vec2(.002,0);vec3 n=normalize(vec3(map(p+e.xyy).x-map(p-e.xyy).x,map(p+e.yxy).x-map(p-e.yxy).x,map(p+e.yyx).x-map(p-e.yyx).x));
    vec2 id=idOf(p);int m=int(h.y+.5);float lv=live(id);vec3 q=p-vec3((id.x-1.5)*RM.x,id.y*RM.y,0);bool in_=abs(q.x)<.73&&q.y>.03&&q.y<1.05&&p.z<.58&&p.z>-.58&&p.y<2.2;
    vec3 al=m==1?vec3(.045,.03,.033):m==2?vec3(.05,.022,.025):m==4?vec3(.09,.075,.08):vec3(.02);
    vec3 k=al*.05+RED*.12*pow(1.-max(dot(n,-rd),0.),4.);
    if(in_){vec3 l=vec3(0,.96,.1)-q;float d2=dot(l,l);l=normalize(l);float sd=1.,qd=.03;for(int i=0;i<34;i++){float dd=map(p+n*.006+l*qd).x;sd=min(sd,5.*dd/qd);qd+=clamp(dd*.6,.012,.05);if(qd*qd>d2*.85)break;}
      k+=al*vec3(1.,.13,.15)*6.5*lv*(max(dot(n,l),0.)*clamp(sd,0.,1.)*.8+.12)/(.35+d2*2.2);
      float f=h21(id+1.3)>.5?1.:-1.;vec3 sl=vec3(.17*f,.52,.02)-q;float s2=dot(sl,sl);k+=al*vec3(1.,.55,.57)*.45*max(dot(n,normalize(sl)),0.)/(.03+s2)*step(0.,-(q.x-.18*f)*f);}
    if(m==3)k=(q.x-.2*(h21(id+1.3)>.5?1.:-1.))*(h21(id+1.3)>.5?1.:-1.)<0.?vec3(1.5,.5,.52)*(.6+.4*step(.5,fract(q.y*22.+uP*6.))):vec3(.06,.01,.012);
    if(m==5)k=vec3(3.,.25,.3);if(m==6)k=vec3(2.2,.35,.38)*lv;
    c=k;}
  c*=1.-.7*smoothstep(.0,-.9,uv.x);O=vec4(c,1);
}
