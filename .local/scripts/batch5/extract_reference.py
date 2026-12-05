"""Read-only sprite contour extraction; authored assets remain full 3D volumes."""
from pathlib import Path
import json,cv2,numpy as np
from PIL import Image
HERE=Path(__file__).resolve().parent
REF=Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Annihilator')
result={}
for key,path in [('torso','Torso/Torso_Normal.png'),('lf','Leg/LeftFront_Normal.png'),('lm','Leg/LeftMid_Normal.png'),('lh','Leg/LeftHind_Normal.png')]:
 a=np.array(Image.open(REF/path).convert('RGBA'))[:,:,3]
 contours,_=cv2.findContours((a>100).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
 c=max(contours,key=cv2.contourArea)
 pts=cv2.approxPolyDP(c,4.0,True).reshape(-1,2)
 result[key]=[[(float(x)-512)*10/1024,(512-float(y))*10/1024] for x,y in pts]
 print(key,len(pts),result[key])
(HERE/'reference_contours.json').write_text(json.dumps(result,indent=2))
