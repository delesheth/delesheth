void main(){
  vec2 uv=(gl_FragCoord.xy-.5*uR)/uR.y;float w=TAU*uP,px=1.4/uR.y;
  float on=smoothstep(.05,.055,uP)*(1.-smoothstep(.93,.97,uP));
  if(uP>.055&&uP<.13)on*=.35+.65*step(.4,h11(floor(uP*160.)));on*=.94+.06*sin(w*9.);
  vec2 lamp=vec2(-.02,-.30),disc=vec2(.36,.2);float R=.17;
  vec3 c=mix(vec3(.013,.0016,.003),vec3(.003,.002,.004),smoothstep(-.4,.4,uv.y));
  float d1=driftFbm(uv*vec2(1.6,3.4)+4.,vec2(.6,0)),d2=driftFbm(uv*vec2(3.4,6.4)+9.,vec2(1.1,.0));
  float cl=smoothstep(.38,.78,d1*.65+d2*.35+.1*smoothstep(0.,.4,uv.y));
  c+=vec3(.02,.0045,.007)*cl*(.4+d2);
  float dd=length((uv-disc)*vec2(1.,1.12));
  c+=RED*on*cl*.2*exp(-max(dd-R,0.)*6.);                       // light spilling into the cloud
  vec2 warp=vec2(d2-.5,d1-.5)*.03;float dw=length((uv-disc+warp)*vec2(1.,1.12));
  float e=emblem2((uv-disc+warp)*vec2(1.,1.12)/(R*.86))*R;
  float inb=smoothstep(.006,-.006,e)*on;c*=1.-.0*inb;
  float lit=smoothstep(R+.012,R-.012,dw)*smoothstep(-.006,.006,e);
  c+=vec3(.95,.022,.036)*on*lit*(.35+.95*d2+.25*cl);
c+=RED*on*.22*smoothstep(.012,.0,abs(dw-R));
  // the beam
  vec2 ax=disc-lamp;float al=dot(uv-lamp,ax)/dot(ax,ax);vec2 nr=normalize(vec2(-ax.y,ax.x));float off=dot(uv-lamp,nr);
  float bw=mix(.028,R*.96,clamp(al,0.,1.));float bm=smoothstep(bw,bw*.72,abs(off))*smoothstep(-.01,.03,al)*smoothstep(1.02,.7,al);
  float dust=.65+.7*driftFbm(vec2(al*3.,off*9.),vec2(1.4,.3));
  float beam=bm*dust*(.30*exp(-al*1.1)+.05)*(.6+.4*(1.-abs(off)/bw));c+=RED*on*beam*1.5+vec3(.4,.12,.14)*on*bm*exp(-al*7.);
  float g=exp(-length(uv-lamp)*2.2)*on;
  vec3 T=towers(uv+vec2(5.,.42),5.,.10,.07,.34,.06);c=mix(c,vec3(.008,.0014,.0025)+RED*.03*g+RED*T.y*.4,T.x);
  float mist=driftFbm(vec2(uv.x*2.,uv.y*5.),vec2(-.6,0));c+=RED*(.02+.12*g)*mist*smoothstep(0.,-.5,uv.y);
  T=towers(uv+vec2(11.,.46),14.,.17,.03,.2,.12);c=mix(c,vec3(.0035,.0012,.0018)+RED*T.y*1.1,T.x);
  float rn=rain(uv,64.,1.7,.14,11.,3.)*.5+rain(uv+4.,100.,2.4,.14,13.,9.)*.35;
  c+=vec3(1.,.4,.43)*rn*(.05+.9*beam*on+.2*on*exp(-dd*5.));
  c=mix(c,vec3(.03,.0012,.003),inb*.9);
  // rooftop and lamp
  float roof=max(uv.y+.40,abs(uv.x-lamp.x)-.2);roof=min(roof,max(abs(uv.y+.395)-.012,abs(uv.x-lamp.x)-.215));c=mix(c,vec3(.006,.0025,.0035)+RED*.05*g*smoothstep(-.43,-.385,uv.y),aa(roof,px));
  vec2 q=uv-lamp;q=vec2(dot(q,normalize(ax)),dot(q,nr));float can=max(abs(q.y)-.036-.02*q.x,abs(q.x+.022)-.03);can=min(can,length(q+vec2(.05,0))-.03);
  can=min(can,max(abs(uv.x-lamp.x+.012)-.008,abs(uv.y+.355)-.045));c=mix(c,vec3(.008,.004,.005),aa(can,px));
  c+=vec3(1.7,.5,.55)*on*smoothstep(.006,.0,abs(q.x-.01))*smoothstep(.038,.03,abs(q.y));
  c+=RED*on*beam*.7*step(-.29,uv.y)*smoothstep(.45,.0,al);
  // he sees it
  float ed=max(uv.y+.335,.78-uv.x);ed=min(ed,max(abs(uv.y+.342)-.014,.755-uv.x));c=mix(c,vec3(.0045,.002,.003)+RED*.05*on*smoothstep(-.36,-.33,uv.y),aa(ed,px));
  vec4 f=figure((uv-vec2(1.04,-.33))/.305,3.1416-.3,vec3(-.8,.45,-.6),.12+1.1*on,.06);c=mix(c,f.rgb,f.a);
  c+=vec3(1.,.5,.53)*rain(uv+9.,24.,1.05,.2,9.,77.)*.045;
  c*=1.-.45*smoothstep(-.1,-1.2,uv.x);
  O=vec4(c,1);
}
