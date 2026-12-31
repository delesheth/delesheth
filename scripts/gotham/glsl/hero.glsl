vec2 map(vec3 p){
  vec2 r=sdBatman(p);
  // the ledge he stands on
  vec3 q=p;float s=box(q-vec3(0,-.09,-.1),vec3(1.15,.09,.42),.02);
  s=min(s,box(q-vec3(0,-.25,-.12),vec3(1.02,.08,.36),.02));
  s=min(s,box(q-vec3(0,-1.3,-.2),vec3(.9,1.,.34),.02));
  float a=abs(mod(q.x+.22,.44)-.22);
  s=max(s,-max(max(a-.13,length(vec2(a,max(q.y+.72,0.)))-.13),-q.z+.05));
  s=min(s,box(vec3(mod(q.x+.09,.18)-.09,q.y+.2,q.z-.27),vec3(.045,.05,.06),.01)+step(1.,abs(q.x)));
  return U(r,vec2(s,8));
}
vec3 nrm(vec3 p){vec2 e=vec2(.0015,0);return normalize(vec3(map(p+e.xyy).x-map(p-e.xyy).x,map(p+e.yxy).x-map(p-e.yxy).x,map(p+e.yyx).x-map(p-e.yyx).x));}
float flash(){float a=smoothstep(.0,.006,uP-.56)*exp(-max(uP-.56,0.)*34.),b=smoothstep(.0,.006,uP-.61)*exp(-max(uP-.61,0.)*24.);return a*.7+b;}
void main(){
  vec2 uv=(gl_FragCoord.xy-.5*uR)/uR.y;float w=TAU*uP,fl=flash(),px=1.4/uR.y;
  vec2 sway=vec2(.012*sin(w),.004*cos(w));
  vec2 mc=vec2(.5,.09)+sway*.2;float md=length(uv-mc),MR=.335;
  // sky
  vec3 c=mix(vec3(.02,.002,.004),vec3(.003,.002,.004),smoothstep(-.4,.5,uv.y));
  c+=RED*(.16*exp(-max(md-MR,0.)*7.)+.022*exp(-max(md-MR,0.)*2.));
  // moon
  vec2 m=(uv-mc)/MR;float mz=sqrt(max(1.-dot(m,m),0.));vec2 ms=m*(1.+.25*(1.-mz))*1.5;
  float cr=fbm(ms*1.6+3.4),fine=fbm(ms*6.+9.);
  float mare=smoothstep(.42,.66,cr);
  vec3 moon=mix(vec3(1.25,.045,.06),vec3(.36,.005,.013),mare)*(.75+.5*fine)*(.42+.62*mz);
  c=mix(c,moon,aa(md-MR,px));
  // clouds, lit from behind by the moon
  vec2 cp=vec2(uv.x*1.5,uv.y*4.2);
  float d1=driftFbm(cp+vec2(0,2.),vec2(.7,0)),d2=driftFbm(cp*1.9+vec2(5.,1.),vec2(1.3,.0));
  float dens=smoothstep(.47,.72,d1*.72+d2*.28+.13*smoothstep(.12,-.2,uv.y)+.10*smoothstep(.25,.5,uv.y)-.03);
  float gl=exp(-max(md-MR*.7,0.)*3.6);
  vec3 cc=vec3(.012,.004,.007)+RED*gl*(.05+.3*pow(1.-dens,2.))*(.4+d2);
  cc+=vec3(1.,.42,.46)*fl*(.10+.55*exp(-length((uv-vec2(-.12,.25))*vec2(1.2,2.))*3.2))*(.3+d2);
  c=mix(c,cc,dens*.93);
  // lightning
  {float y=uv.y;float bx=-.13+.11*(noise(vec2(y*7.,3.))-.5)+.05*(noise(vec2(y*23.,8.))-.5)+.018*(noise(vec2(y*70.,1.))-.5)+.05*y;
   float b=abs(uv.x-bx)*(1.+0.);float on=step(-.3,y);
   float br=bx+(.21-y)*.55+.05*(noise(vec2(y*31.,12.))-.5);float b2=abs(uv.x-br)+step(.21,y)+step(y,-.02);
   c+=vec3(1.,.55,.58)*fl*on*(.0035/(b+.0012)*.55+.0012/(b2+.001)*.5);}
  // bats crossing the moon
  for(int i=0;i<9;i++){float f=float(i),r=h11(f+2.),r2=h11(f*3.+1.);
    float t=fract(uP+r);vec2 bp=vec2(1.25-2.*t,.02+.32*r2+.1*sin(t*9.+f)+.06*t);
    float s=.012+.017*r2*r2+.004*r;float d=bat2((uv-bp)/s,.75*sin(w*floor(14.+6.*r)+f))*s;
    float fade=smoothstep(0.,.12,t)*smoothstep(1.,.7,t);c=mix(c,vec3(.004),aa(d,px)*fade*smoothstep(-.35,-.05,bp.x));}
  // three rows of city with mist between
  float mist=driftFbm(vec2(uv.x*2.,uv.y*5.),vec2(-.6,0));
  vec3 T;float g=exp(-abs(uv.x-mc.x)*1.5);
  T=towers(uv+vec2(3.,.52)+sway*.6,3.,.085,.16,.44,.05);
  vec3 bc=vec3(.014,.002,.004)+RED*.04*g*smoothstep(.0,-.35,uv.y);c=mix(c,bc+vec3(.5,.2,.22)*fl*.08+RED*T.y*.3,T.x);
  c+=RED*(.018+.05*g)*smoothstep(.02,-.4,uv.y)*mist;
  T=towers(uv+vec2(7.,.52)+sway*1.3,11.,.12,.1,.36,.1);
  c=mix(c,vec3(.005,.0014,.002)+vec3(.5,.2,.22)*fl*.03+RED*T.y*.75,T.x);
  c+=RED*(.012+.04*g)*smoothstep(-.12,-.5,uv.y)*mist*1.3;
  T=towers(uv+vec2(13.,.54)+sway*2.2,23.,.19,.04,.22,.13);
  c=mix(c,vec3(.0035,.002,.003)+RED*T.y*1.3,T.x);
  c+=RED*.02*smoothstep(-.3,-.52,uv.y)*mist;
  float back=.0;for(int i=0;i<2;i++){float f=float(i);back+=rain(uv+f*3.1,70.+f*45.,1.7+f*.8,.16,14.+f*3.,f*31.)*(.55-.2*f);}
  c+=vec3(1.,.5,.52)*back*(.035+.10*gl+.35*fl);
  // Batman, orthographic
  vec2 fp=(uv-vec2(.47,-.345)-sway*3.)/.35;
  if(abs(fp.x-.2)<1.9&&fp.y<2.2){
    float yaw=-.42;vec3 ro=vec3(fp,3.),rd=vec3(0,0,-1);ro.xz=rot(yaw)*ro.xz;rd.xz=rot(yaw)*rd.xz;
    float t=0.,near=9.;vec2 h;bool hit=false;
    for(int i=0;i<150;i++){h=map(ro+rd*t);near=min(near,h.x);if(h.x<.0009){hit=true;break;}t+=h.x*.8;if(t>6.)break;}
    if(hit){
      vec3 p=ro+rd*t,n=nrm(p);int id=int(h.y+.5);
      vec3 Lm=vec3(.35,.5,-.8),Lf=normalize(vec3(-.7,.55,.6));Lm.xz=rot(yaw)*Lm.xz;Lf.xz=rot(yaw)*Lf.xz;Lm=normalize(Lm);
      float fr=pow(1.-max(dot(n,-rd),0.),2.4),bk=max(dot(n,Lm)+.35,0.);
      vec3 al=id==4?vec3(.16,.07,.065):id==2?vec3(.012):id==8?vec3(.03,.027,.03):vec3(.022,.021,.025);
      if(id==8)al*=.5+fbm(p.xy*9.+p.z*4.);
      vec3 k=al*(.05+.36*max(dot(n,Lf),0.))*vec3(1.,.72,.75);
      k+=RED*fr*bk*(id==8?.25:.8);
      k+=al*2.6*vec3(1.,.6,.63)*fl*max(dot(n,Lf),0.)+vec3(1.,.5,.54)*fl*pow(fr,1.4)*max(dot(n,Lf)+.3,0.)*.5;
      if(id==1&&p.z>0.){float e=emblem2((p.xy-vec2(0,1.37))/.135);k+=RED*.4*aa(e*.135,px*4.);}
      if(id==5)k=vec3(3.,.22,.28);if(id==7)k+=vec3(.05,.012,.014)*max(dot(n,Lf),0.);
      
      c=k;
    }
  }
  float fr=rain(uv+9.,26.,1.05,.2,11.,77.);c+=vec3(1.,.5,.53)*fr*(.05+.4*fl);
  c*=1.-.55*smoothstep(.1,-.9,uv.x)*(1.-fl*.5);                // quiet side for the name
  O=vec4(c,1);
}
