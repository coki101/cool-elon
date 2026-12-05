"""Original 3840x2160 procedural planet and star field. No reference image pixels."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
rng=np.random.default_rng(49);W,H=3840,2160

def noise(w,h,levels):
 out=np.zeros((h,w),np.float32);total=0
 for nx,ny,a in levels:
  p=Image.fromarray(rng.integers(0,256,(ny,nx),dtype=np.uint8));out+=np.asarray(p.resize((w,h),Image.Resampling.BICUBIC),dtype=np.float32)*a/255;total+=a
 return out/total
# Low-frequency deep-blue nebula plus fine cloud structure.
f=noise(W,H,[(9,5,1),(30,17,.6),(90,51,.3),(240,135,.17),(720,405,.08)]);y,x=np.ogrid[0:H,0:W];cloud=(np.clip((f-.47)*3.6,0,1)**1.6)*(np.exp(-((y-H*.51)/(H*.27))**2))
base=np.zeros((H,W,3),np.uint8);base[:,:,0]=np.clip(2+cloud*23,0,255).astype('uint8');base[:,:,1]=np.clip(7+cloud*70,0,255).astype('uint8');base[:,:,2]=np.clip(17+cloud*147,0,255).astype('uint8');im=Image.fromarray(base,'RGB');del base,cloud,f
stars=Image.new('RGB',(W,H));d=ImageDraw.Draw(stars)
for i in range(1950):
 xx=int(rng.integers(0,W));yy=int(rng.integers(0,H));v=int(rng.integers(50,190));r=1 if i%16 else 2;d.ellipse((xx-r,yy-r,xx+r,yy+r),fill=(int(v*.6),int(v*.82),v))
 if i%100==0:d.line((xx-7,yy,xx+7,yy),fill=(60,122,200),width=1);d.line((xx,yy-7,xx,yy+7),fill=(60,122,200),width=1)
from PIL import ImageChops
im=ImageChops.add(im,stars);del stars
# Sphere with procedural geography, atmospheric rim, ocean/land and night lights.
R=760;S=R*2+100;xx,yy=np.meshgrid((np.arange(S,dtype=np.float32)-S/2)/R,(np.arange(S,dtype=np.float32)-S/2)/R);r2=xx**2+yy**2;z=np.sqrt(np.maximum(0,1-r2));lon=np.degrees(np.arctan2(xx,z))+20;lat=-np.degrees(np.arcsin(np.clip(yy,-1,1)));f=noise(S,S,[(13,13,1),(40,40,.6),(120,120,.35),(350,350,.19),(800,800,.1)]);fine=noise(S,S,[(40,40,1),(130,130,.5),(400,400,.3)]);land=np.full((S,S),-2.,np.float32)
for a,b,c,e in [(0,47,25,17),(-96,45,37,24),(-63,-12,22,33),(20,5,26,32),(88,48,64,24),(115,18,26,18),(135,-24,21,13)]:land=np.maximum(land,1-((lon-a)/c)**2-((lat-b)/e)**2)
land=np.clip((land+(f-.5)*1.15)*4,0,1);light=np.clip(-xx*.15-yy*.6+z*.32,0,1);rim=np.clip((1-z)**3,0,1);city=(rng.random((S,S))>.984)*land*np.clip((fine-.43)*4,0,1);cloud=np.clip((fine-.53)*3,0,1)*(.3+light*.5);tex=np.zeros((S,S,4),np.uint8)
for k,(oc,lc,at) in enumerate([(2,16,70),(11,58,181),(32,104,255)]):
 v=(oc+land*lc*(.24+f*1.1))*(.24+light*.9)+cloud*([20,50,90][k])+rim*at*.8+city*([80,190,255][k]);v=np.where(r2<1,v,at*.70);tex[:,:,k]=np.clip(v,0,255).astype('uint8')
a=np.where(r2<1,1,np.exp(-np.maximum(0,np.sqrt(r2)-1)*28)*.50);a=np.where(r2<1.13,a,0);tex[:,:,3]=np.clip(a*255,0,255).astype('uint8');planet=Image.fromarray(tex,'RGBA');im=im.convert('RGBA');im.alpha_composite(planet,(int(W*.34-S/2),int(H*.68-S/2)));im.convert('RGB').save(Path(__file__).resolve().parents[1]/'public/assets/space-4k.webp',quality=78,method=6)
