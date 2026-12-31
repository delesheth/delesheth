// a facade with sixteen windows. The grid matches WIN in scenes.js, in pixels of a 1200 x 420 frame
float lit(float i){float t=fract(uP-mod(i*7.,16.)/16.);return .16+.84*smoothstep(0.,.02,t)*(1.-smoothstep(.2,.55,t));}
void main(){
  vec2 uv=(gl_FragCoord.xy-.5*uR)/uR.y;vec2 P=vec2(gl_FragCoord.x,uR.y-gl_FragCoord.y)*420./uR.y;float w=TAU*uP;const float px=.7;
  vec3 c=mix(vec3(.03,.002,.005),vec3(.004,.002,.004),smoothstep(.1,.5,uv.y));
  vec2 mc=vec2(-.98,.36);float md=length(uv-mc);c+=RED*.18*exp(-md*4.);c=mix(c,mix(vec3(1.1,.04,.055),vec3(.4,.006,.015),smoothstep(.4,.65,fbm((uv-mc)*8.+3.))),aa(md-.10,1.4/uR.y));
  c=mix(c,vec3(.02,.002,.004)+RED*.08*exp(-md*3.),.85*smoothstep(.45,.7,driftFbm(uv*vec2(1.6,6.),vec2(.8,0))));
  vec3 T=towers(uv+vec2(5.,-.16),9.,.1,.02,.24,.06);if(uv.y>.1)c=mix(c,vec3(.012,.0014,.003)+RED*T.y*.4,T.x);
  c+=vec3(1.,.4,.43)*rain(uv,60.,1.7,.12,11.,3.)*.05;
  vec4 f=figure((uv-vec2(1.08,.295))/.098,-.3,vec3(-.8,.4,-.5),1.1,.15);c=mix(c,f.rgb,f.a);
  if(P.y>86.){                                               // stone
    float n=fbm(P*.02),n2=fbm(P*.11);vec3 st=vec3(.0135,.0115,.013)*(.45+.6*n+.4*n2);
    vec2 bk=vec2(P.x/46.+.5*mod(floor(P.y/19.),2.),P.y/19.);vec2 bf=min(fract(bk),1.-fract(bk))*vec2(46.,19.);st*=.6+.4*smoothstep(0.,1.6,min(bf.x,bf.y));
    c=st;float gy=mod(P.y-100.,78.),r=floor((P.y-100.)/78.);
    vec3 g=vec3(0);
    for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++){vec2 id=vec2(floor((P.x-236.)/236.)+float(x),r+float(y));if(id.x<0.||id.x>3.||id.y<0.||id.y>3.)continue;
      vec2 ce=vec2(236.+id.x*236.+110.,100.+id.y*78.+33.),q=abs(P-ce)-vec2(106.,28.);float d=length(max(q,0.))+min(max(q.x,q.y),0.),i=id.y*4.+id.x,l=lit(i);
      if(d<0.){vec2 z=(P-ce)/vec2(106.,28.);vec3 k=vec3(.42,.006,.02)*l*(1.-.35*length(z*vec2(.6,.8)))+vec3(.006,.003,.004);
        k*=.86+.14*noise(vec2(P.x*.09,1.)+i);k*=1.-.55*smoothstep(-7.,0.,d);k+=RED*.25*l*smoothstep(-2.5,-.5,d);g=k;c=vec3(0);break;}
      g+=RED*l*.055*exp(-d*.07);vec2 sl=abs(P-ce-vec2(0,34.))-vec2(114.,4.);float sd=max(sl.x,sl.y);c=mix(c,vec3(.022,.017,.019)+RED*.10*l*step(P.y,ce.y+33.),aa(sd,px));
      float fr=abs(d-3.)-2.;c=mix(c,vec3(.018,.014,.016)+RED*.05*l,aa(fr,px));}
    c+=g;}
  float co=max(abs(P.y-86.)-5.,-1.);c=mix(c,vec3(.03,.021,.024)*(1.-.5*smoothstep(82.,90.,P.y)),aa(co,px));
  float de=max(abs(P.y-94.)-4.,abs(mod(P.x,24.)-12.)-6.);c=mix(c,vec3(.02,.015,.017),aa(de,px));
  c+=vec3(1.,.45,.48)*rain(uv+9.,26.,1.05,.2,9.,77.)*.035;
  O=vec4(c,1);
}
