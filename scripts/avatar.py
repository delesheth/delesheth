import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
N=2000; rng=np.random.default_rng(12); G=nd.gaussian_filter
def fbm(sig,octs,seed):
    r=np.random.default_rng(seed);o=np.zeros((N,N),np.float32);a=1
    for _ in range(octs):
        k=max(1,int(sig/3)); n=r.standard_normal((N//k+3,N//k+3)).astype(np.float32)
        n=G(n,max(sig/k,.6)); n=nd.zoom(n,(N/ n.shape[0]),order=1)[:N,:N]
        o+=a*n/n.std();a*=.55;sig/=2
    return o/o.std()
# --- emblem outline
def bez(p):
    t=np.linspace(0,1,60)[1:,None];p=np.array(p,float)
    return (1-t)**3*p[0]+3*(1-t)**2*t*p[1]+3*(1-t)*t*t*p[2]+t**3*p[3]
R=[np.array([[0,-50],[8,-50],[17,-92],[28,-42]],float)]
for c in ([(28,-42),(44,-32),(62,-34),(76,-44)],[(76,-44),(98,-58),(104,-84),(92,-114)],[(92,-114),(190,-112),(292,-66),(350,34)],
          [(350,34),(300,8),(246,12),(216,56)],[(216,56),(184,28),(132,32),(106,72)],[(106,72),(70,58),(24,74),(0,136)]): R.append(bez(c))
R=np.vstack(R);P=np.vstack([R,(R*[-1,1])[::-1]])
k=N*.44/350
P=P*[k,k*1.5]+[N/2,N*.49]
m=Image.new('L',(N,N));ImageDraw.Draw(m).polygon([tuple(p) for p in P],fill=255);M=np.array(m)>127
edt=nd.distance_transform_edt(M).astype(np.float32)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32)
# --- fracture: cells get smaller near the impact point and toward the right wing tip
imp=np.array([N*.585,N*.47]); pts=[]
wx=fbm(60,4,1)*9;wy=fbm(60,4,2)*9
# impact fracture: jagged spokes from one point, joined by straight breaks between them
jag=fbm(34,5,51);jag2=fbm(150,2,52)
dx,dy=xx-imp[0],yy-imp[1];rad=np.hypot(dx,dy)
th=np.arctan2(dy,dx)+(jag*8+jag2*42*np.clip(rad/(N*.3),0,1))/(rad+N*.03)
th=np.mod(th,2*np.pi)
cuts=np.sort(np.mod(np.array([-.62,-.1,.3,.78,1.75,2.62,2.93,3.2,3.62,4.55,5.05])+rng.normal(0,.05,11),2*np.pi))
sec=np.searchsorted(cuts,th)%len(cuts);ID=np.zeros((N,N),int)
for q in range(len(cuts)):
    lo,hi=cuts[q-1],cuts[q]; w=(hi-lo)%(2*np.pi);mid=lo+w/2;c0=np.cos(mid)
    out=N*rng.uniform(.02,.12);step=.03 if c0<.5 else .026;br=[]
    while out<N*.56:
        br.append(out);g=1.75 if c0<.5 else 1.45
        out=out*rng.uniform(g-.12,g+.3)+N*.012
        if c0>.8 and out>N*.17: out=br[-1]+N*rng.uniform(.035,.075)
    sl_=rng.normal(0,.95,len(br)+1);n=np.zeros((N,N),int)
    dth=np.angle(np.exp(1j*(th-mid)))
    for z,bb in enumerate(br): n+=(rad*(np.cos(dth)+sl_[z]*np.sin(dth))+jag*7>bb)
    ID=np.where(sec==q,q*40+n,ID)
_,ID=np.unique(ID,return_inverse=True);ID=ID.reshape(N,N)
nn=ID.max()+1;cnt=np.maximum(nd.sum(M,ID,range(nn)),1)
C=np.column_stack([nd.sum(xx*M,ID,range(nn))/cnt,nd.sum(yy*M,ID,range(nn))/cnt]);print('shards',(cnt>60).sum())
# fine secondary cracks, kept only in patches
C2=np.column_stack([rng.uniform(0,N,1100),rng.uniform(0,N,1100)])
dd,_=cKDTree(C2).query(np.stack([xx+wx*1.6,yy+wy*1.6],-1).reshape(-1,2),k=2)
fine=(dd[:,1]-dd[:,0]).reshape(N,N).astype(np.float32)
patch=np.clip(fbm(130,2,5)-.25+1.3*np.exp(-np.hypot(xx-imp[0],yy-imp[1])/(N*.13)),0,1)
tex=fbm(26,6,3)
# --- move every shard
idm=-np.ones((N,N),int);sd=np.zeros((N,N),np.float32);sf=np.full((N,N),99,np.float32);st=np.zeros((N,N),np.float32);tilt=np.zeros((N,N),np.float32)
order=np.argsort(-C[:,0])
for i in order:
    c=C[i];mm=(ID==i)&M
    if mm.sum()<60: continue
    tip=np.clip((c[0]/N-.64)/.29,0,1);v=c-imp;dist=np.hypot(*v)+1
    off=v/dist*(2.5+N*.004*np.exp(-dist/(N*.12)))+rng.normal(0,1.5,2)
    off+=tip**2.1*np.array([N*.018,-N*.03])+tip**1.5*rng.normal(0,N*.017,2)
    a=rng.normal(0,.006+.36*tip**2);s=1-.3*tip**2*rng.random()
    b=nd.find_objects(mm.astype(int))[0];pad=int(np.hypot(*off)+60+.4*max(b[0].stop-b[0].start,b[1].stop-b[1].start)*abs(a)*2)
    y0,y1,x0,x1=max(0,b[0].start-pad),min(N,b[0].stop+pad),max(0,b[1].start-pad),min(N,b[1].stop+pad)
    X=xx[y0:y1,x0:x1]-c[0]-off[0];Y=yy[y0:y1,x0:x1]-c[1]-off[1]
    sx=(np.cos(a)*X+np.sin(a)*Y)/s+c[0];sy=(-np.sin(a)*X+np.cos(a)*Y)/s+c[1]
    hit=nd.map_coordinates(mm.astype(np.float32),[sy,sx],order=1)>.5
    sl=np.s_[y0:y1,x0:x1]
    idm[sl][hit]=i
    for dst,src in ((sd,edt),(sf,fine),(st,tex)): dst[sl][hit]=nd.map_coordinates(src,[sy,sx],order=1)[hit]
    g=rng.normal(0,.075+.16*tip,2);tilt[sl][hit]=((X*g[0]+Y*g[1]))[hit]
solid=idm>=0
edge=np.zeros((N,N),bool)
for ax in (0,1): edge|=np.roll(idm,1,ax)!=idm
E_=nd.distance_transform_edt(~edge).astype(np.float32)*solid   # distance to shard edge
# crack gap: carve main cracks with uneven width
gapw=np.clip(1.5+1.1*fbm(45,3,8)+4.5*np.exp(-rad/(N*.05)),.9,7)
body=solid&(E_>gapw)
fc=np.clip(1-sf/(3*patch+.01),0,1)*(patch>.3)*body
D=nd.distance_transform_edt(body).astype(np.float32)
bev=9*(1-np.exp(-D/4))+44*np.minimum(sd,46)/46
scr=np.zeros((N,N),np.float32);im=Image.new('L',(N,N));dr=ImageDraw.Draw(im)
for _ in range(330):
    x,y=rng.uniform(0,N,2);l=rng.uniform(30,260);a=rng.normal(-.6,.35);dr.line((x,y,x+l*np.cos(a),y+l*np.sin(a)),fill=int(rng.uniform(50,220)),width=int(rng.integers(1,3)))
scr=G(np.array(im)/255.,.7)
pit=np.clip(fbm(9,3,9)-1.55,0,1)
H=bev+tilt+st*1.5-fc*9-scr*1.6-pit*5
gy,gx=np.gradient(G(H,.8));nz=1/np.sqrt(gx**2+gy**2+1);nx,ny=-gx*nz,-gy*nz
def light(l,p):
    l=np.array(l,float);l/=np.linalg.norm(l);h=l+[0,0,1];h/=np.linalg.norm(h)
    return np.clip(nx*l[0]+ny*l[1]+nz*l[2],0,1),np.clip(nx*h[0]+ny*h[1]+nz*h[2],0,1)**p
d1,s1=light((-.55,-.75,.62),26);d2,s2=light((.75,.65,.35),14)
alb=np.clip(.052+.012*st-.05*pit+.05*scr,.012,.16)
ao=np.clip(D/16,.25,1)**.6
b=body[...,None]
grey=np.array([1,1,1.05]);red=np.array([1,.004,.02])
met=((alb*(.2+2.3*d1)+.32*s1*(.75+.2*st.clip(-2,2)))*ao)[...,None]*grey+((alb*1.5*d2+.3*s2)*ao)[...,None]*red
# --- background
r=np.hypot(xx-N/2,yy-N/2)/(N/2);bt=fbm(40,7,21);by,bx=np.gradient(G(bt,1)*7)
bg=(.03+.007*bt+.03*np.clip(-(bx+by)*.7,-1,1.5))*np.clip(1.15-r*.75,.15,1)
C3=np.array([imp+np.array([np.cos(t),np.sin(t)])*q for t,q in zip(rng.uniform(0,6.283,130),N*.75*rng.random(130)**.75)])
d3,_=cKDTree(C3).query(np.stack([xx+wx*2.2,yy+wy*2.2],-1).reshape(-1,2),k=2)
w3=(d3[:,1]-d3[:,0]).reshape(N,N);bc=np.clip(1-w3/5,0,1)*np.clip(fbm(150,2,31)+.5,0,1)
bg=np.clip(bg*(1-.85*bc),0,1)
shadow=G(body.astype(np.float32),26);shadow=np.roll(shadow,(22,14),(0,1))
halo=G(solid.astype(np.float32),95)
back=bg[...,None]*grey*(1-.75*shadow[...,None])+(halo**1.3*(.24+1.6*bg)*np.clip(1.2-r,0,1))[...,None]*red+(bc*halo*.42)[...,None]*red
# --- emission: gaps, fine cracks, broken neon rim
near=np.exp(-np.hypot(xx-imp[0],yy-imp[1])/(N*.15))
fill=nd.binary_closing(solid,iterations=9)
gap=(fill&~body).astype(np.float32)*(.07+1.4*near)
rim=np.exp(-((sd-13)/3.6)**2)*body*(1-.75*np.clip(-fbm(70,2,41)-.6,0,1))
em=G(gap,1.1)+G(fc,.8)*(.8*near**1.5)+rim*.85
glow=.4*G(em,6)+.45*G(em,20)+.7*G(em,75)
img=np.where(b,met,back)
soft=G(body.astype(np.float32),.9)[...,None];img=met*soft+back*(1-soft)
img=img*(1-np.clip(em,0,1)[...,None]*.8)
img+=np.clip(em,0,1.6)[...,None]*np.array([1.1,.006,.03])+np.clip(em-1,0,1)[...,None]*np.array([.3,.13,.15])
img+=glow[...,None]*np.array([1,.003,.018])*np.where(b,.12+2.4*alb[...,None],.8)
# embers and dust around the breaking wing
sp=np.zeros((N,N),np.float32)
for _ in range(240):
    u=rng.random()**.7;x=N*(.66+.27*u)+rng.normal(0,N*.03);y=N*.47+rng.normal(-N*.03,N*(.05+.09*u));q=rng.exponential(1.5)+.8
    if np.hypot(x-N/2,y-N/2)>N*.47: continue
    x,y,q2=int(x),int(y),int(q*2+2);sl=np.s_[y-q2:y+q2,x-q2:x+q2]
    sp[sl]=np.maximum(sp[sl],np.clip(q-np.hypot(xx[sl]-x,yy[sl]-y),0,1)*rng.uniform(.3,1))
sp*=~body
img+=(sp+1.6*G(sp,6))[...,None]*np.array([1,.01,.03])
img*=np.clip(1.25-.55*r**2,.3,1)[...,None]
img=1-np.exp(-1.55*np.clip(img,0,None));img=np.clip(img,0,1)**(1/1.75)
o=Image.fromarray((img*255+rng.uniform(0,1,img.shape)).clip(0,255).astype(np.uint8)).resize((1000,1000),Image.LANCZOS)
o.save(sys.argv[1])
def circ(s):
    i=o.resize((s,s),Image.LANCZOS);mk=Image.new('L',(s*4,s*4));ImageDraw.Draw(mk).ellipse((0,0,s*4,s*4),fill=255);c=Image.new('RGB',(s,s),(13,17,23));c.paste(i,mask=mk.resize((s,s),Image.LANCZOS));return c
sh=Image.new('RGB',(1500,1000),(13,17,23));sh.paste(o,(0,0));sh.paste(circ(296),(1100,60));sh.paste(circ(96),(1200,420));sh.paste(circ(40),(1228,580));sh.save(sys.argv[2])
