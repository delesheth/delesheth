// one tower gives orders to the whole map
const float G=1.;
float hgt(vec2 id){float h=h21(id+7.3),r=length(id+.5);if(r<1.2)return 0.;return .12+.75*h*h*smoothstep(9.,2.,r)+.1*h;}
vec2 map(vec3 p){
  vec2 id=floor(p.xz/G);vec3 q=vec3(p.x-(id.x+.5)*G,p.y,p.z-(id.y+.5)*G);float h=hgt(id);
  vec2 r=vec2(p.y,1);if(h>0.)r=U(r,vec2(min(box(q-vec3(0,h*.5,0),vec3(.36,h*.5,.36),.01),box(q-vec3(0,h,0),vec3(.2,.1*h+.03,.2),.01)),2));
  float a=max(abs(p.x),abs(p.z)),b=(abs(p.x)+abs(p.z))*.707;float o=max(a,b);
  float tw=max(o-.42+.05*p.y,p.y-1.5);tw=min(tw,max(o-.55,abs(p.y-1.5)-.05));tw=min(tw,max(o-.24*(1.-(p.y-1.5)/1.5),abs(p.y-2.2)-.7));tw=min(tw,max(o-.8,p.y-.16));
  return U(r,vec2(tw*.8,3));}
const int N=8;
vec2 node(int i){float f=float(i),a=f*TAU/8.+.35+.5*(h11(f)-.5);vec2 p=vec2(cos(a),sin(a))*(2.6+2.1*h11(f*3.+1.));return (floor(p)+.5);}
vec3 ro,F,S,Uv;
vec3 proj(vec3 p){vec3 q=p-ro;float z=dot(q,F);return vec3(vec2(dot(q,S),dot(q,Uv))/z*2.0+vec2(.80,-.02),z);}
float seg(vec2 p,vec2 a,vec2 b,out float h){vec2 q=p-a,d=b-a;h=clamp(dot(q,d)/dot(d,d),0.,1.);return length(q-d*h);}
void main(){
  vec2 uv=(gl_FragCoord.xy-.5*uR)/uR.y;float w=TAU*uP,yaw=.55+.22*sin(w);vec3 ta=vec3(0,1.5,0);ro=ta+vec3(sin(yaw)*7.2,4.3,cos(yaw)*7.2);
  F=normalize(ta-ro);S=normalize(cross(F,vec3(0,1,0)));Uv=cross(S,F);vec3 rd=normalize(F*2.0+(uv.x-.80)*S+(uv.y+.02)*Uv);
  float t=3.;vec2 h;bool hit=false;for(int i=0;i<150;i++){h=map(ro+rd*t);if(h.x<.0015){hit=true;break;}t+=h.x*.65;if(t>24.)break;}
  vec3 bg=vec3(.014,.0012,.003)+RED*.05*exp(-abs(uv.y-.36)*5.),c=bg;float pu=fract(uP*2.);
  if(hit){vec3 p=ro+rd*t;vec2 e=vec2(.002,0);vec3 n=normalize(vec3(map(p+e.xyy).x-map(p-e.xyy).x,map(p+e.yxy).x-map(p-e.yxy).x,map(p+e.yyx).x-map(p-e.yyx).x));
    float R=length(p.xz);vec3 k=vec3(.012,.009,.011)*(.25+.8*max(dot(n,normalize(vec3(-.5,.8,.3))),0.))+RED*.05*pow(1.-max(dot(n,-rd),0.),3.);
    float wave=exp(-pow((R-pu*8.)*2.2,2.))*(1.-pu)+.0;                         // order ripples outwards
    if(h.y<1.5){vec2 g=abs(fract(p.xz/G+.5)-.5);float st=smoothstep(.028,.012,min(g.x,g.y));k+=RED*st*(.13*exp(-R*.25)+1.1*wave)+RED*.05*exp(-R*.9);}
    else if(h.y<2.5){vec2 id=floor(p.xz/G);vec2 q=vec2(abs(n.x)>.5?p.z:p.x,p.y)*vec2(9.,11.);float win=smoothstep(.3,.22,abs(fract(q.x)-.5))*smoothstep(.34,.26,abs(fract(q.y)-.5))*step(abs(n.y),.4);
      float l=step(.72,h21(floor(q)+id*3.));k+=RED*win*l*.6+RED*wave*(.15+.3*max(n.y,0.));
      for(int i=0;i<N;i++)if(all(lessThan(abs(node(i)-id-.5),vec2(.1)))){float on=smoothstep(.0,.25,fract(uP*2.-float(i)/8.*1.-.5));on=1.-on*.6;k+=vec3(1.1,.06,.09)*(n.y>.5?1.:.12+win*.8)*on;}}
    else{vec2 q=vec2(atan(p.x,p.z)*9.,p.y*8.);float win=smoothstep(.3,.2,abs(fract(q.x)-.5))*smoothstep(.36,.26,abs(fract(q.y)-.5))*step(abs(n.y),.4)*step(p.y,1.42)*step(.2,p.y);
      k+=vec3(1.4,.12,.15)*win*(.35+.65*h21(floor(q)));k+=vec3(1.6,.12,.16)*smoothstep(.04,.02,abs(p.y-1.5))*step(.3,length(p.xz));k+=RED*.12*max(p.y-1.5,0.);}
    c=mix(bg,k,exp(-pow(t*.062,4.)));}
  // arcs with packets, drawn over the map
  vec3 top=vec3(0,2.9,0);vec3 a0=proj(top);c+=vec3(1.4,.2,.24)*exp(-length(uv-a0.xy)*30.)*(1.+.5*sin(w*4.));c+=RED*.2*exp(-length(uv-a0.xy)*6.);
  for(int i=0;i<N;i++){vec2 q=node(i);vec3 e=vec3(q.x,hgt(floor(q))+.05,q.y);float ph=float(i)/8.;vec2 la=a0.xy;
    vec3 ep=proj(e);if(uv.x<min(la.x,ep.x)-.12||uv.x>max(la.x,ep.x)+.12)continue;
    for(int j=1;j<=14;j++){float g=float(j)/14.;vec3 m=mix(top,e,g);m.y+=1.1*g*(1.-g)*2.;vec2 b=proj(m).xy;float hh;float d=seg(uv,la,b,hh);float gg=(float(j)-1.+hh)/14.;la=b;
      float pk=0.;for(int o=0;o<2;o++){float z=fract(uP*2.+ph+float(o)*.5)-gg;pk+=z>0.?exp(-z*16.):exp(-z*z*9000.);}
      c+=RED*smoothstep(.0045,.0012,d)*(.10+1.6*pk)*.6;c+=RED*.09*exp(-d*90.)*pk;}
    c+=RED*.35*exp(-length(uv-ep.xy)*34.);}
  c*=1.-.92*smoothstep(.2,-.45,uv.x);O=vec4(c,1);
}
