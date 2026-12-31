void main(){
  vec2 uv=(gl_FragCoord.xy-.5*uR)/uR.y;float w=TAU*uP,px=1.4/uR.y;vec2 sc=vec2(.40,-.17+.008*sin(w));
  float y=uv.y+.2,sd=length(uv-sc);
  vec3 c=mix(vec3(.75,.045,.05),vec3(.16,.005,.014),smoothstep(-.02,.28,y));c=mix(c,vec3(.018,.002,.005),smoothstep(.2,.75,y));
  c*=.35+.9*exp(-abs(uv.x-sc.x)*1.1);
  float ry=atan(uv.y-sc.y,uv.x-sc.x);c+=RED*.22*exp(-sd*2.2)*(.7+.3*sin(ry*14.+.6*sin(w))*sin(ry*9.-w));
  c=mix(c,vec3(2.3,.42,.32),aa(sd-.16,px*2.));c+=vec3(1.,.08,.07)*.5*exp(-max(sd-.16,0.)*7.);
  float d=driftFbm(uv*vec2(1.5,9.)+3.,vec2(.5,0)),cl=smoothstep(.46,.7,d+.05*smoothstep(.0,.4,uv.y));
  c=mix(c,vec3(.03,.002,.006)+vec3(.9,.06,.06)*exp(-sd*2.6)*pow(1.-cl,.8),cl*.8);
  for(int i=0;i<6;i++){float f=float(i),r=h11(f+4.),t=fract(uP+r);vec2 bp=vec2(1.3-1.9*t,.12+.22*h11(f*3.))+vec2(0,.03*sin(t*9.+f));float s=.014+.012*r;
    c=mix(c,vec3(.006,.001,.002),aa(bat2((uv-bp)/s,.7*sin(w*floor(11.+5.*r)+f))*s,px)*smoothstep(0.,.1,t)*smoothstep(1.,.75,t));}
  vec3 T=towers(uv+vec2(5.,.5),8.,.09,.12,.36,.02);c=mix(c,mix(vec3(.11,.004,.008),vec3(.3,.012,.018),exp(-abs(uv.x-sc.x)*3.)),T.x);
  c+=vec3(.5,.02,.03)*exp(-pow((uv.y+.3)*5.,2.))*driftFbm(uv*vec2(2.,6.),vec2(-.5,0))*(.2+.8*exp(-abs(uv.x-sc.x)*1.4));
  T=towers(uv+vec2(17.,.54),19.,.18,.06,.27,.05);c=mix(c,vec3(.010,.001,.0025)+RED*T.y*.5,T.x);
  float ed=min(max(uv.y+.40,.42-uv.x),max(abs(uv.y+.405)-.016,.39-uv.x));c=mix(c,vec3(.004,.001,.002),aa(ed,px));c+=vec3(.9,.06,.06)*smoothstep(.006,0.,abs(uv.y+.39))*step(.39,uv.x)*.35;
  vec4 f=figure((uv-vec2(.79,-.39))/.36,3.1416-.35,vec3(-.35,.25,-1.),1.5,.1);c=mix(c,f.rgb,f.a);
  c*=1.-.6*smoothstep(.2,-1.2,uv.x);O=vec4(c,1);
}
