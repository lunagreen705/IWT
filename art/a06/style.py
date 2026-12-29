from PIL import Image,ImageFilter,ImageDraw
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter,minimum_filter,maximum_filter
import json
# Color adjustments measured on representative matched swatches. Smoothly varying material color correction.
COLORS={
'nora':[([241,204,183],[243,205,178]),([150,135,128],[165,145,132]),([71,60,58],[73,64,62]),([223,194,173],[229,197,165]),([72,62,64],[65,58,61]),([194,164,146],[200,170,148])],
'vera':[([241,214,197],[240,209,188]),([68,63,75],[53,50,65]),([119,80,76],[110,68,64]),([74,74,69],[70,73,69]),([77,69,73],[62,57,60]),([46,44,44],[45,42,44]),([98,79,74],[88,68,64])],
'mila':[([244,211,193],[250,205,177]),([70,67,84],[59,58,73]),([149,84,69],[155,78,59]),([85,75,83],[70,64,72]),([65,60,63],[65,60,65]),([55,69,71],[47,66,69]),([199,157,81],[213,166,60])],
'laurent':[([238,209,189],[247,216,192]),([90,70,72],[104,77,77]),([62,60,73],[65,62,77]),([80,82,86],[95,98,103]),([236,222,208],[244,236,221])],
'gideon':[([244,203,176],[248,204,171]),([96,77,72],[104,83,75]),([181,136,91],[189,142,91]),([81,79,77],[84,79,76]),([98,83,78],[104,87,83]),([136,101,70],[160,123,84])],
'aurelia':[([239,206,186],[245,207,180]),([83,63,61],[86,68,67]),([73,63,68],[75,63,69]),([162,102,79],[175,106,78]),([221,198,176],[227,203,177])]}
L=np.array([.299,.587,.114],dtype=np.float32)
def grade(im,id,ink=0.80):
 v=np.array(im.convert('RGBA')); rgb=v[:,:,:3].astype(np.float32); a=v[:,:,3]
 # Smooth source material grain just slightly. Prevent alpha edge color bleed.
 m=(a.astype(np.float32)/255)
 denom=gaussian_filter(m,.65).clip(1e-5)
 sm=np.stack([gaussian_filter(rgb[:,:,i]*m,.65)/denom for i in range(3)],axis=2)
 lum=sm@L
 # Weight palette anchors in RGB, with a neutral fallback and per-character fixed parameters.
 num=np.zeros_like(sm);den=np.zeros_like(lum)+.18
 for src,dst in COLORS[id]:
  delta=np.array(dst,dtype=np.float32)-src
  w=np.exp(-np.sum((sm-np.array(src,dtype=np.float32))**2,axis=2)/(2*19**2))
  num+=w[:,:,None]*delta;den+=w
 corrected=rgb + num/den[:,:,None]
 # Thin lines on the earlier images are conspicuously softer. Increase existing line contrast
 # narrowly around existing dark ridges, retaining skin, freckles, and original silhouettes.
 local=maximum_filter(lum,size=5)
 shade=np.clip((local-lum-7)/42,0,1)*np.clip((78-lum)/45,0,1)
 alpha=np.clip((a.astype(np.float32)-210)/40,0,1)
 nearby=maximum_filter(shade,size=3)
 amt=np.clip(.90*shade+.52*nearby,0,1)*alpha*ink
 # Shift toward the reference's brown-black ink without adding arbitrary contours.
 target=np.array([23,21,22],dtype=np.float32)
 corrected=corrected*(1-amt[:,:,None])+np.minimum(corrected,target)*amt[:,:,None]
 # preserve paper texture, reduce only very high frequency source grain
 corrected+=.38*(sm-rgb)
 out=v.copy();out[:,:,:3]=np.rint(corrected).clip(0,255).astype('uint8');out[a==0,:3]=v[a==0,:3]
 return Image.fromarray(out,'RGBA')
