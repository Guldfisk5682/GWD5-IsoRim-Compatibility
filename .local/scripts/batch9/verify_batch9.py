"""Reproducible staged verification. Python: latticerun-vllm environment."""
from pathlib import Path
import json,subprocess,sys,hashlib
import xml.etree.ElementTree as ET
from PIL import Image,ImageDraw,ImageFont
import numpy as np
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch9'

def call(command,log):
 with (HERE/log).open('w') as f:
  r=subprocess.run(command,cwd=ROOT,stdout=f,stderr=subprocess.STDOUT)
 if r.returncode:raise RuntimeError(f'{command[0]} failed: {HERE/log}')

def obj(stem):
 v=[];f=[]
 for l in (ROOT/'Models'/(stem+'.obj')).read_text().splitlines():
  if l.startswith('v '):x,y,z=map(float,l.split()[1:4]);v.append((x,-z,y))
  elif l.startswith('f '):f.append([int(x.split('/')[0])-1 for x in l.split()[1:]])
 return np.array(v),f

def silhouette():
 n=1024;span=11.8;mask=Image.new('L',(n,n));d=ImageDraw.Draw(mask)
 v,f=obj('exostrider_hull')
 for q in f:d.polygon([((v[i,0]/span+.5)*n,(.5-v[i,1]/span)*n) for i in q],fill=255)
 actual=np.array(mask)>128
 ref=np.array(Image.open('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures/Exostrider.png'))[:,:,3]>128
 intersection=int((actual&ref).sum());union=int((actual|ref).sum());iou=intersection/union
 rgb=np.zeros((n,n,3),dtype=np.uint8)+27;rgb[ref]=(154,77,68);rgb[actual]=(68,135,164);rgb[ref&actual]=(193,196,163)
 im=Image.new('RGB',(n,1150),'#1b2025');im.paste(Image.fromarray(rgb),(0,100));dd=ImageDraw.Draw(im)
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22)
 dd.text((24,15),f'EXOSTRIDER / fixed 11.8-cell orthographic silhouette / IoU {iou:.5f}',font=font,fill='white')
 dd.text((24,49),'Ivory = overlap | rust = sprite only | blue = mesh only',font=font,fill='#c1c4b6')
 dd.text((24,1124),'1024 px | alpha > 128 | hull + six legs | zero outline inflation | South down',font=font,fill='#c1c4b6')
 im.save(OUT/'exostrider_silhouette_overlay.png')
 mask.save(OUT/'silhouette_mask.png')
 # Separately report registration including the original 2D +.5-cell drawOffset.
 shifted=Image.new('L',(n,n));shifted.paste(Image.fromarray((ref*255).astype('uint8')),(0,-round(.5/span*n)));s=np.array(shifted)>128
 return {'iou':iou,'intersection_pixels':intersection,'union_pixels':union,'world_span_cells':span,'reference_resolution':n,'reference_alpha_threshold':128,'method':'fixed original canvas, X east / North up; no scale fitting, crop, translation, rotation or outline inflation; hull and six legs only because source has no cannons','source_graphic_drawOffset_0_5_iou':float((actual&s).sum()/(actual|s).sum())}

def isolation():
 sys.path.insert(0,str(HERE));sys.dont_write_bytecode=True
 from reference_batch9 import snapshot
 old=json.loads((HERE/'isolation_baseline.json').read_text());now=snapshot()
 changed=[p for p in old if now.get(p)!=old[p]];created=[p for p in now if p not in old]
 assert not changed and not created,{'changed':changed,'created':created}
 return {'pass':True,'protected_files_hashed':len(old),'changed':changed,'created':created,'git_add_or_commit_run':False}

def main():
 m=json.loads((HERE/'manifest_batch9.json').read_text());budgets={'hull':9500,'main':1400,'sub':650,'charge':450,'pillar':450,'leg_reference':1200}
 for stem,s in m['stats'].items():
  assert s['triangles']<=(9800 if stem.endswith('wounded') else budgets[s['group']]),stem
  assert hashlib.sha256((ROOT/'Models'/(stem+'.obj')).read_bytes()).hexdigest()==s['sha256'],stem+' changed since builder geometry checks'
 weapons=m['stats']['exostrider_cannon_main']['triangles']+2*m['stats']['exostrider_cannon_sub']['triangles']+2*m['stats']['exostrider_cannon_charge']['triangles']
 totals={s:m['stats']['exostrider_hull'+('_wounded' if s=='wounded' else '')]['triangles']+weapons for s in ['intact','wounded']}
 assert max(totals.values())<=12000,totals
 for xml in ['GWD5_Models_batch9.xml','GWD5_Patches_batch9.xml']:ET.parse(HERE/xml)
 if '--skip-tools' not in sys.argv:
  call(['/home/txc_king/.dotnet/dotnet','build',str(HERE/'compile_check/Batch9Runtime.csproj'),'-c','Release','--nologo'],'compile_check/build.log')
  call(['/home/txc_king/.dotnet/dotnet',str(HERE/'compile_check/bin/Release/net10.0/Batch9Runtime.dll'),str(ROOT)],'compile_check/runtime.log')
  call(['/home/txc_king/.local/bin/blender','-b','-t','4','--python-exit-code','1','-P',str(HERE/'verify_geometry.py')],'verify_geometry.log')
 result={'pass':False,'assets':m['stats'],'live_triangles':totals,'silhouette':silhouette(),
         'runtime':json.loads((HERE/'compile_check/runtime_checks.json').read_text()),'geometry':json.loads((HERE/'geometry_checks.json').read_text()),'isolation':isolation(),
         'in_game_replay':'Not run; staged assets and source have not been installed into production'}
 result['pass']=result['silhouette']['iou']>=.80 and result['runtime']['pass'] and result['geometry']['pass']
 (HERE/'verification.json').write_text(json.dumps(result,indent=2)+'\n')
 assert result['pass'],f'Final gate failed: IoU {result["silhouette"]["iou"]}'
 print('BATCH9_VERIFY_PASS',totals,'IoU',result['silhouette']['iou'])

if __name__=='__main__':main()
