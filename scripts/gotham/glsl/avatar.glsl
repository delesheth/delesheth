vec2 map(vec3 p){vec2 r=sdBatman(p);return r;}
vec3 nrm(vec3 p){vec2 e=vec2(.0006,0);return normalize(vec3(map(p+e.xyy).x-map(p-e.xyy).x,map(p+e.yxy).x-map(p-e.yxy).x,map(p+e.yyx).x-map(p-e.yyx).x));}
void main(){
  vec2 uv=(gl_FragCoord.xy-.5*uR)/uR.y;float px=1.4/uR.y;
  vec2 mc=vec2(0.,.06);float md=length(uv-mc),MR=.4;
  vec3 c=mix(vec3(.012,.0012,.003),vec3(.003,.002,.004),smoothstep(-.4,.5,uv.y));
  c+=RED*(.055*exp(-max(md-MR,0.)*9.)+.004*exp(-max(md-MR,0.)*2.));
  vec2 m=(uv-mc)/MR;float mz=sqrt(max(1.-dot(m,m),0.));vec2 ms=m*(1.+.25*(1.-mz))*1.5;
  float mare=smoothstep(.42,.66,fbm(ms*1.6+3.4)),fine=fbm(ms*7.+9.);
  c=mix(c,mix(vec3(.62,.012,.02),vec3(.13,.0016,.005),mare)*(.75+.5*fine)*(.42+.62*mz),aa(md-MR,px));
  vec2 cp=vec2(uv.x*2.2,uv.y*6.);float d1=fbm(cp+vec2(0,2.)),d2=fbm(cp*2.+5.);
  float dens=smoothstep(.5,.74,d1*.7+d2*.3+.2*smoothstep(.0,-.3,uv.y));
  c=mix(c,vec3(.014,.004,.007)+RED*exp(-max(md-MR*.7,0.)*3.)*(.04+.2*pow(1.-dens,2.))*(.4+d2),dens*.9);
  vec3 ro=vec3(.0,1.66,2.6),ta=vec3(0,1.682,0);ro.xz=rot(-.3)*ro.xz;ro.y-=.12;
  vec3 f=normalize(ta-ro),s=normalize(cross(f,vec3(0,1,0))),u=cross(s,f);vec3 rd=normalize(f*4.05+uv.x*s+uv.y*u);
  float t=1.6;vec2 h;bool hit=false;for(int i=0;i<220;i++){h=map(ro+rd*t);if(h.x<.0003){hit=true;break;}t+=h.x*.7;if(t>4.5)break;}
  if(hit){
    vec3 p=ro+rd*t,n=nrm(p);int id=int(h.y+.5);
    if(id==1||id==2||id==3){float e=.0012;vec2 a=p.xy*210.;n=normalize(n+.07*vec3(noise(a)-.5,noise(a+9.)-.5,0));}
    vec3 Lk=normalize(-f*.55+s*-.8+u*.75),Lm1=normalize(f*.75+s*.85+u*.45),Lm2=normalize(f*.75-s*.85+u*.45);
    float sh=1.;{float q=.02;for(int i=0;i<30;i++){float d=map(p+n*.004+Lk*q).x;sh=min(sh,12.*d/q);q+=clamp(d,.008,.05);if(q>.7)break;}sh=clamp(sh,0.,1.);}
    float ao=clamp(map(p+n*.03).x/.026,.25,1.);
    vec3 al=id==4?vec3(.15,.062,.05):id==2?vec3(.011,.0105,.013):vec3(.034,.033,.038);
    float dk=max(dot(n,Lk),0.)*sh;vec3 H=normalize(Lk-rd);
    vec3 k=al*(.02*ao+1.05*dk)*vec3(1.,.8,.82);
    k+=vec3(1.,.55,.58)*pow(max(dot(n,H),0.),id==4?18.:42.)*sh*(id==2?.012:id==4?.02:.07);
    float fr=pow(1.-max(dot(n,-rd),0.),3.4);
    k+=RED*fr*(max(dot(n,Lm1)+.3,0.)*1.7+max(dot(n,Lm2)+.3,0.)*1.1)*ao;
    if(id==1&&p.z>0.){float e=emblem2((p.xy-vec2(0,1.37))/.135);float ed=smoothstep(0.,-.09,e);k+=RED*(.2+.5*(1.-ed)+.25*dk)*aa(e*.135,.002);}
    if(id==5)k=vec3(4.,.35,.42);
    c=k;
  }
  for(int i=0;i<3;i++){float f=float(i);c+=vec3(1.,.5,.53)*rain(uv+f*3.7,22.+f*16.,1.1+f*.5,.16,9.,f*13.+4.)*(.09-.02*f);}
  c*=1.-.6*smoothstep(.38,.72,length(uv));O=vec4(c,1);
}
