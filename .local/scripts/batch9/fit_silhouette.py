"""Fit real master-leg planform to the fixed, unwarped source alpha mask.

Exploratory helper; the production builder locks the reviewed parameters.
Only geometry parameters are varied. Image registration, reference scale,
orientation, alpha threshold and 11.8-cell canvas stay fixed throughout.
"""
import sys
sys.dont_write_bytecode=True
from pathlib import Path
import json,math
import numpy as np
from PIL import Image,ImageDraw
HERE=Path(__file__).resolve().parent;OUT=HERE.parents[2]/'.local/renders/batch9'
data=json.loads((HERE/'silhouette_parts.json').read_text());N=256
ref=np.array(Image.open('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Exostrider.png').resize((N,N),Image.Resampling.LANCZOS))[:,:,3]>128
def draw(v,f):
 im=Image.new('1',(N,N));d=ImageDraw.Draw(im)
 for q in f:d.polygon([((v[i,0]/11.8+.5)*N,(.5-v[i,1]/11.8)*N) for i in q],fill=1)
 return np.array(im)
base=draw(np.array(data['base']['vertices']),data['base']['faces'])
v=np.array(data['master']['vertices']);faces=data['master']['faces']

def mapped(p):
 # width of femur / knee / shin, transverse bow, front socket/angle,
 # lateral socket, hind socket/angle. Identical mirrored module for all six.
 a,b,c,bow,fx,fy,fa,mx,my,hx,hy,ha=p
 width=np.interp(v[:,0],[-.4,.3,1.25,1.8,2.6,3.2,3.54],[1,a,a,b,c,1,1])
 q=v.copy();q[:,1]=v[:,1]*width+bow*np.sin(np.clip(v[:,0]/3.54,0,1)*math.pi)**2
 groups=[]
 for x,y,ang in [(fx,fy,fa),(mx,my,0),(hx,hy,ha)]:
  t=math.radians(ang);r=q.copy();r[:,0]=x+q[:,0]*math.cos(t)-q[:,1]*math.sin(t);r[:,1]=y+q[:,0]*math.sin(t)+q[:,1]*math.cos(t)
  groups.append(r);l=r.copy();l[:,0]*=-1;groups.append(l)
 return groups

def score(p,save=False):
 groups=mapped(p);mask=base.copy()
 for g in groups:
  if np.max(np.abs(g[:,0]))>5.8 or np.min(g[:,1])< -5.4 or np.max(g[:,1])>5.4:return 1
  mask|=draw(g,faces)
 iou=(mask&ref).sum()/(mask|ref).sum()
 if save:
  rgb=np.zeros((N,N,3),dtype=np.uint8)+25;rgb[ref]=(126,69,72);rgb[mask]=(65,133,153);rgb[ref&mask]=(185,195,154)
  Image.fromarray(rgb).resize((1024,1024)).save(OUT/'fitted_silhouette_probe.png')
 return 1-iou

def main():
 bounds=[(1.2,2.4),(1.1,2.0),(1.0,2.3),(-1.4,.25),
         (1.6,2.6),(-2.3,-1.5),(-76,-50),(1.75,2.22),(-.1,.5),
         (1.7,2.4),(1.1,2.4),(15,48)]
 rng=np.random.default_rng(9);lo=np.array([a for a,b in bounds]);hi=np.array([b for a,b in bounds])
 pop=rng.uniform(lo,hi,(60,len(bounds)));scores=np.array([score(p) for p in pop])
 for gen in range(60):
  for i in range(len(pop)):
   ids=rng.choice([j for j in range(len(pop)) if j!=i],3,replace=False)
   proposal=np.clip(pop[ids[0]]+.65*(pop[ids[1]]-pop[ids[2]]),lo,hi)
   cross=rng.random(len(lo))<.75;cross[rng.integers(len(lo))]=True
   proposal=np.where(cross,proposal,pop[i]);s=score(proposal)
   if s<scores[i]:pop[i]=proposal;scores[i]=s
  if gen%10==0:print(gen,1-scores.min(),flush=True)
 i=np.argmin(scores);best=pop[i];score(best,True)
 out={'iou_lowres':float(1-scores[i]),'parameters':best.tolist(),'reference_scale':11.8,'reference_shift':0,'warning':'Geometry fitting; final full-resolution verification remains mandatory'}
 (HERE/'silhouette_fit.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(out))

if __name__=='__main__':main()
