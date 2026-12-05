"""Original CPU ray-marched 3D card art; independent of the reference mockups."""
import numpy as np
from PIL import Image, ImageFilter
from pathlib import Path
OUT=Path(__file__).resolve().parents[1]/'public/assets'
N=512

def norm(v):return v/np.maximum(np.linalg.norm(v,axis=-1,keepdims=True),1e-8)
def box(p,b):
 q=np.abs(p)-b;return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(np.max(q,axis=-1),0)
def cyl(p,r,h):
 q=np.abs(np.stack([np.linalg.norm(p[..., [0,2]],axis=-1),p[...,1]],-1))-np.array([r,h]);return np.linalg.norm(np.maximum(q,0),axis=-1)+np.minimum(np.max(q,axis=-1),0)
def tor(p,r,t):return np.sqrt((np.linalg.norm(p[..., [0,2]],axis=-1)-r)**2+p[...,1]**2)-t

def scene(p,k,mat=False):
 d=cyl(p-[0,.13,0],1.02,.12);m=np.ones_like(d)
 def add(a,b):
  nonlocal d,m
  choose=a<d;d=np.minimum(d,a);m=np.where(choose,b,m)
 add(tor(p-[0,.22,0],1.01,.023),3);add(cyl(p-[0,.29,0],.82,.075),1);add(tor(p-[0,.37,0],.76,.022),3);add(cyl(p-[0,.39,0],.67,.035),2)
 if k==0:
  q=p-[0,1.04,0];add(np.linalg.norm(q,axis=-1)-.57,2);add(tor(q,.74,.021),3);add(tor(q[..., [1,0,2]],.585,.022),3);add(tor(q[..., [2,1,0]],.585,.019),3);add(cyl(p-[0,.48,0],.12,.12),1)
  # Three concentric signal rings around a central core on the front hemisphere.
  q=p-[0,1.04,.55]
  for r in [.14,.25,.36]:add(tor(q[..., [0,2,1]],r,.018),3)
  add(np.linalg.norm(q,axis=-1)-.065,3)
 elif k==1:
  for i in range(4):
   q=p-[-.46+(i%2)*.85,.66+(i//2)*.50,((i%2)-.5)*.55];add(box(q,np.array([.30]*3))-.035,2);a=np.abs(q);e=np.minimum(np.linalg.norm(a[..., [0,1]]-.30,axis=-1),np.minimum(np.linalg.norm(a[..., [0,2]]-.30,axis=-1),np.linalg.norm(a[..., [1,2]]-.30,axis=-1)));add(np.where(np.max(a,axis=-1)<.36,e-.024,100),3)
 elif k==2:
  for i in range(2):
   q=p-[-.32+i*.64,.78+i*.48,-i*.28];add(box(q,np.array([.52,.28,.14]))-.09,2);add(box(q-[-.27,-.30,0],np.array([.11,.15,.11]))-.025,2)
   for j in range(3):add(np.linalg.norm(q-[-.27+j*.27,.02,.235],axis=-1)-.057,3)
 else:
  q=p-[-.15,1.05,0];q=q.copy();q[...,1:]=q[...,1:]@np.array([[.25,.968],[-.968,.25]])
  add(tor(q,.62,.065),1);add(tor(q,.58,.028),3);add(cyl(q,.53,.035),2);add(box(p-[.49,.51,0],np.array([.12,.28,.12]))-.045,1)
  for i in range(3):add(box(p-[-.39+i*.24,.84+i*.12,.31],np.array([.065,.13+i*.095,.045])),3)
 return (d,m) if mat else d

def render(k):
 y,x=np.mgrid[0:N,0:N].astype(np.float32);s=np.stack([(x/(N-1)-.5)*2,(y/(N-1)-.5)*2],-1).reshape(-1,2);ro=np.array([3.2,2.6,5.6],np.float32);f=norm(np.array([0,.84,0])-ro);r=norm(np.cross(f,[0,1,0]));u=np.cross(r,f);rd=norm(f+(s[:,0,None]*r-s[:,1,None]*u)*.24).astype(np.float32);t=np.zeros(len(s),np.float32);active=np.arange(len(s));hit=np.zeros(len(s),bool)
 for _ in range(105):
  if not len(active):break
  d=scene(ro+rd[active]*t[active,None],k);done=d<.002;hit[active[done]]=True;keep=(~done)&(t[active]<12);active=active[keep];t[active]+=np.maximum(d[keep]*.8,.001)
 i=np.where(hit)[0];p=ro+rd[i]*t[i,None];_,m=scene(p,k,True);e=.0015;n=norm(np.stack([scene(p+np.eye(3)[j]*e,k)-scene(p-np.eye(3)[j]*e,k) for j in range(3)],-1));view=-rd[i];l=norm(np.array([-3,5,4]));l2=norm(np.array([3,1,-2]));dif=np.maximum(n@l,0);rim=(1-np.clip(np.sum(n*view,axis=-1),0,1))**2;refl=rd[i]-2*np.sum(rd[i]*n,axis=-1,keepdims=True)*n;strip=np.abs(np.sin(refl[:,1]*9+refl[:,0]*3))**14;spec=np.maximum(refl@l,0)**30;spec2=np.maximum(refl@l2,0)**18
 metal=np.array([.025,.075,.15])+dif[:,None]*[.22,.38,.55]+strip[:,None]*[.35,.62,.95]+spec[:,None]*[.9,1,1]+spec2[:,None]*[.03,.3,.9]+rim[:,None]*[.03,.25,.7]
 glass=np.array([.012,.09,.24])+dif[:,None]*[.08,.38,.77]+rim[:,None]*[.22,.8,1]+spec[:,None]*[.9,1,1]+strip[:,None]*[.035,.2,.55]
 glow=np.array([.22,.82,1])+dif[:,None]*[.28,.2,.1]+spec[:,None]
 col=np.where((m<1.5)[:,None],metal,np.where((m<2.5)[:,None],glass,glow));rgba=np.zeros((N*N,4),np.uint8);rgba[i,:3]=np.clip(col*255,0,255).astype(np.uint8);rgba[i,3]=255
 im=Image.fromarray(rgba.reshape(N,N,4),'RGBA');alpha=im.getchannel('A');blur=alpha.filter(ImageFilter.GaussianBlur(9));halo=Image.new('RGBA',im.size,(0,103,255,0));halo.putalpha(blur.point(lambda v:int(v*.36)));im=Image.alpha_composite(halo,im);im.save(OUT/f'feature-{k}.webp',quality=88,method=6);print(k,(OUT/f'feature-{k}.webp').stat().st_size,flush=True)
for k in range(4):render(k)
