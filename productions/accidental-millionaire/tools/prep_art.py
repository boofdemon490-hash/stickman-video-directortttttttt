"""Prepare project-local layers from the generated source sheets."""
from pathlib import Path
import numpy as np, cv2
from PIL import Image
R=Path(__file__).resolve().parents[1]
S=R/'art/source';L=R/'art/layers'
for n in ('street-dawn','apartment-night','sandwich-shop'):
    Image.open(S/f'{n}.png').convert('RGB').save(L/f'{n}.png')
im=np.array(Image.open(S/'props-ducks.png').convert('RGBA'))
rgb=im[...,:3].astype(float);a0=im[...,3].astype(float)
r,g,b=rgb[...,0],rgb[...,1],rgb[...,2]
# props sheet came back with alpha (dark vignette); use alpha + keep only strong paint
alpha=np.clip((a0-170)/60,0,1)
n,lab,st,_=cv2.connectedComponentsWithStats((alpha>.5).astype(np.uint8),8)
comps=[(i,st[i]) for i in range(1,n) if st[i][4]>1500]
comps.sort(key=lambda c:-c[1][4])
names={}
for i,s in comps[:6]:
    x,y,w,h,area=s
    print(i,x,y,w,h,area)
def save(i,name,pad=4):
    m=(lab==i)
    m=cv2.dilate(m.astype(np.uint8),np.ones((3,3)),iterations=1).astype(bool)
    ys,xs=np.nonzero(m);y0,y1,x0,x1=ys.min()-pad,ys.max()+pad,xs.min()-pad,xs.max()+pad
    y0=max(0,y0);x0=max(0,x0)
    out=np.dstack([im[...,:3],(alpha*255*m).astype(np.uint8)])[y0:y1+1,x0:x1+1]
    Image.fromarray(out).save(L/f'{name}.png');print(name,out.shape)
big=comps[0][0];save(big,'duck-mound')
rest=sorted(comps[1:6],key=lambda c:c[1][0])
for (i,s) in rest:print('rest',i,s)
for idx,name in ((12,'duck-side'),(17,'coins'),(14,'duck-tumble'),(2,'duck-loose-a'),(3,'duck-loose-b')):save(idx,name)
