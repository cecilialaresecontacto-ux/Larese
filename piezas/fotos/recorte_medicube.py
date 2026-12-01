from PIL import Image, ImageDraw
import numpy as np
from scipy import ndimage
im=Image.open('piezas/fotos/medicube-ribbon-cherry-original.jpg').convert('RGB')
c=im.crop((30,440,805,1215)); a=np.array(c).astype(float)
bg=np.array([251,226,229.]); dist=np.sqrt(((a-bg)**2).sum(-1))
mx=a.max(-1); mn=a.min(-1); sat=(mx-mn)/np.maximum(mx,1)
core=(dist>50)&(sat>0.24); core[:140,:140]=False
core=ndimage.binary_opening(core,iterations=1)
lab,n=ndimage.label(core); sizes=ndimage.sum(np.ones_like(lab),lab,range(1,n+1))
keep=np.isin(lab,[i+1 for i,s in enumerate(sizes) if s>8000]); keep=ndimage.binary_closing(keep,iterations=3)
filled=ndimage.binary_fill_holes(keep)
holes=filled&~keep; hl,hn=ndimage.label(holes)
for i in range(1,hn+1):
    m=hl==i
    if m.sum()>3000 and dist[m].mean()<15: filled[m]=False
H,W=filled.shape
# contorno de la bola marcado a mano: todo lo de afuera (abajo/izquierda) es sombra
fuera=Image.new('L',(W,H),0)
curva=[(118,430),(112,500),(113,550),(124,600),(148,650),(190,700),(250,740),(330,762),(420,768),(520,764),(600,750)]
ImageDraw.Draw(fuera).polygon([(0,430)]+curva+[(600,775),(0,775)],fill=255)
filled&=~(np.array(fuera)>0)
# sombra a la derecha, debajo de la tapa
y0,y1,x0=int(H*0.36),int(H*0.62),int(W*0.84)
filled[y0:y1,x0:]&=~((sat[y0:y1,x0:]<0.22)&(dist[y0:y1,x0:]<75))
lab,n=ndimage.label(filled); sizes=ndimage.sum(np.ones_like(lab),lab,range(1,n+1))
filled=np.isin(lab,[i+1 for i,s in enumerate(sizes) if s>3000])
inner=ndimage.binary_erosion(filled,iterations=3); band=filled&~inner
soft=np.clip((dist-14)/40,0,1)
alpha=np.where(inner,1.0,np.where(band,soft,0.0))
# en el contorno marcado a mano, borde limpio (no depende del color)
cerca=ndimage.binary_dilation(np.array(fuera)>0,iterations=4)
alpha=np.where(cerca&filled,np.maximum(alpha,0.95),alpha)
alpha=ndimage.gaussian_filter(alpha,0.8)*ndimage.binary_dilation(filled,iterations=1)
A=np.clip(alpha,0.05,1)[...,None]
col=np.clip((a-(1-A)*bg)/A,0,255); col=np.where(alpha[...,None]>0.98,a,col)
out=Image.fromarray(np.dstack([col,alpha*255]).astype(np.uint8),'RGBA')
out=out.crop(out.getchannel('A').point(lambda v:255 if v>8 else 0).getbbox())
out.save('piezas/fotos/medicube-ribbon-cherry.png')
S=1400; cv=Image.new('RGBA',(S,S),(255,255,255,255))
esc=min(S*0.78/out.width,S*0.78/out.height); p=out.resize((int(out.width*esc),int(out.height*esc)),Image.LANCZOS)
cv.alpha_composite(p,((S-p.width)//2,(S-p.height)//2)); cv.convert('RGB').save('piezas/tienda/medicube-ribbon-cherry.jpg',quality=93)
print(out.size)
