// Batman seen from afar: fp in metres from his feet. yaw 0 faces us, PI shows his back. L: where the red light comes from (view space)
vec3 fnrm(vec3 p){vec2 e=vec2(.0018,0);return normalize(vec3(sdBatman(p+e.xyy).x-sdBatman(p-e.xyy).x,sdBatman(p+e.yxy).x-sdBatman(p-e.yxy).x,sdBatman(p+e.yyx).x-sdBatman(p-e.yyx).x));}
vec4 figure(vec2 fp,float yaw,vec3 L,float rim,float fill){
  if(abs(fp.x)>2.1||fp.y<-.05||fp.y>2.15)return vec4(0);
  vec3 ro=vec3(fp,3.),rd=vec3(0,0,-1);ro.xz=rot(yaw)*ro.xz;rd.xz=rot(yaw)*rd.xz;L.xz=rot(yaw)*L.xz;L=normalize(L);
  float t=0.;for(int i=0;i<140;i++){vec2 h=sdBatman(ro+rd*t);
    if(h.x<.0012){vec3 p=ro+rd*t,n=fnrm(p);int id=int(h.y+.5);float fr=pow(1.-max(dot(n,-rd),0.),2.4);
      vec3 k=vec3(.008,.0065,.008)*(.4+n.y*.4)+vec3(.05,.03,.033)*fill*max(dot(n,normalize(-rd+vec3(0,.8,0))),0.);
      k+=RED*rim*fr*max(dot(n,L)+.35,0.);if(id==5)k=vec3(3.,.22,.28);
      if(id==1&&p.z>0.)k+=RED*.35*step(emblem2((p.xy-vec2(0,1.37))/.135),0.);return vec4(k,1);}
    t+=h.x*.8;if(t>6.)break;}
  return vec4(0);
}
