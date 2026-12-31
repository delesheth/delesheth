// work rides a belt through one inspection gate after another
const float GS=2.1,CS=1.4;                                   // gate and crate spacing; the belt moves 3 crates (2 gates) per loop
float trav(){return uP*CS*3.;}
vec2 map(vec3 p){
  float bl=box(p-vec3(0,-.12,0),vec3(20.,.09,.46),.03);bl=min(bl,box(vec3(p.x,p.y+.06,abs(p.z)-.5),vec3(20.,.12,.05),.02));
  bl=min(bl,box(vec3(mod(p.x,GS)-GS*.5,p.y+.65,abs(p.z)-.4),vec3(.07,.5,.07),.01));
  vec2 r=vec2(bl,1);r=U(r,vec2(p.y+1.05,2));
  vec3 g=vec3(mod(p.x+GS*.5,GS)-GS*.5,p.y,p.z);float az=abs(g.z);
  float gate=max(max(az-.74,g.y-1.22-.32*(1.-az/.74)),abs(g.x)-.15);gate=max(gate,-max(az-.53,g.y-.9-.26*(1.-az/.53)));gate=max(gate,-.95-g.y)*.8;
  r=U(r,vec2(gate,3));float ax=abs(g.x);r=U(r,vec2(max(abs(max(az-.53,g.y-.9-.26*(1.-az/.53)))-.022,abs(ax-.13)-.03)*.7,4));
  vec3 q=vec3(mod(p.x-trav()+CS*.5,CS)-CS*.5,p.y-.235,p.z);r=U(r,vec2(box(q,vec3(.23,.23,.23),.03),5));
  return r;}
float pass(float x){float c=mod(x-trav()+CS*.5,CS)-CS*.5;return exp(-c*c*14.);}
void main(){
  vec2 uv=(gl_FragCoord.xy-.5*uR)/uR.y;float w=TAU*uP;
  vec3 ta=vec3(.1,.28,0),ro=ta+vec3(2.7+.15*sin(w),1.75,4.3),f=normalize(ta-ro),s=normalize(cross(f,vec3(0,1,0))),u=cross(s,f);
  vec3 rd=normalize(f*2.0+(uv.x-.82)*s+(uv.y+.0)*u);float t=1.;vec2 h;bool hit=false;
  for(int i=0;i<170;i++){h=map(ro+rd*t);if(h.x<.0014){hit=true;break;}t+=h.x*.7;if(t>26.)break;}
  vec3 bg=vec3(.012,.0014,.003)+RED*.05*driftFbm(uv*vec2(1.5,3.),vec2(.5,0)),c=bg;
  if(hit){vec3 p=ro+rd*t;vec2 e=vec2(.002,0);vec3 n=normalize(vec3(map(p+e.xyy).x-map(p-e.xyy).x,map(p+e.yxy).x-map(p-e.yxy).x,map(p+e.yyx).x-map(p-e.yyx).x));int m=int(h.y+.5);
    float gi=floor(p.x/GS+.5),gx=gi*GS,ps=pass(gx);vec3 al=m==2?vec3(.02,.016,.018):m==3?vec3(.035,.03,.034):vec3(.03,.025,.028);
    vec3 L=normalize(vec3(-.4,.9,.45));float fr=pow(1.-max(dot(n,-rd),0.),3.);
    vec3 k=al*(.12+.55*max(dot(n,L),0.))*vec3(1.,.75,.78)+RED*fr*.16;
    vec3 gl=vec3(gx,.75,0)-p;float d2=dot(gl,gl);k+=al*RED*(3.+11.*ps)*(max(dot(n,normalize(gl)),0.)+.15)/(.3+d2*1.6);
    if(m==1&&n.y>.7){float x=p.x-trav();k+=vec3(.05,.01,.013)*smoothstep(.06,.02,abs(mod(x,.35)-.175))*step(abs(p.z),.42);}
    if(m==2){k+=RED*.02*smoothstep(.03,.0,min(abs(mod(p.x,.7)-.35),abs(mod(p.z,.7)-.35)));}
    if(m==4)k=vec3(1.5,.10,.13)*(.45+1.9*ps);
    if(m==5){float cx=floor((p.x-trav())/CS+.5)*CS+trav();vec3 q=abs(vec3(p.x-cx,p.y-.235,p.z));vec3 a=step(.2,q);float edge=step(1.5,a.x+a.y+a.z);
      float done=smoothstep(-1.6,2.6,cx+.9);k=vec3(.03,.02,.023)*(.2+max(dot(n,L),0.))+RED*fr*.2;k+=vec3(1.4,.09,.12)*edge*(.12+1.5*done);
      vec2 fc=abs(n.y)>.6?q.xz:abs(n.x)>.6?q.zy:q.xy;float mk=smoothstep(.012,.0,abs(max(fc.x,fc.y)-.11));k+=vec3(1.6,.3,.33)*mk*done;
      float sc=exp(-pow((p.x-gx)*26.,2.));k+=vec3(2.6,.5,.55)*sc*step(abs(cx-gx),.34);}
    c=mix(bg,k,exp(-pow(max(t-5.,0.)*.13,2.)));}
  for(int i=-2;i<3;i++){float x=float(i)*GS;vec3 q=vec3(x,.6,0)-ro;float z=dot(q,f);vec2 sp=vec2(dot(q,s),dot(q,u))/z*2.+vec2(.82,0);c+=RED*(.05+.3*pass(x))*exp(-length(uv-sp)*7.5);}
  c*=1.-.93*smoothstep(.25,-.45,uv.x);O=vec4(c,1);
}
