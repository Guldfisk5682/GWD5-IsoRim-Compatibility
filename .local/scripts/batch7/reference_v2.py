"""Read original 2D reference textures. DDS stays in memory; no native mesh is copied."""
import sys
sys.dont_write_bytecode=True
import ctypes,ctypes.util,struct,zipfile,io,json,hashlib,subprocess,base64
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parent))
from reference_batch7 import REFS,GWD,ISO,obj_metrics
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch7'
GAME=Path('/mnt/h/Steam/steamapps/common/RimWorld')

def zipped_texture(archive,name):
 with zipfile.ZipFile(archive) as z:
  item=z.getinfo(name)
  if item.compress_type!=93:return Image.open(io.BytesIO(z.read(item))).convert('RGBA')
  with open(archive,'rb') as f:
   f.seek(item.header_offset);header=f.read(30);n,e=struct.unpack_from('<HH',header,26);f.read(n+e);data=f.read(item.compress_size)
  lib=ctypes.CDLL(ctypes.util.find_library('zstd'))
  lib.ZSTD_decompress.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t];lib.ZSTD_decompress.restype=ctypes.c_size_t
  target=ctypes.create_string_buffer(item.file_size);size=lib.ZSTD_decompress(target,len(target),data,len(data));assert size==item.file_size
  # Waylith's .dds.split stores BC7 fields separately. Restore the original
  # DDS blocks with the game's own pure data conversion before Pillow reads it.
  proc=subprocess.run(['/home/txc_king/.dotnet/dotnet',str(HERE/'texture_runtime/bin/Release/net10.0/TextureJoin.dll')],input=base64.b64encode(target.raw[:size]),capture_output=True,check=True)
  return Image.open(io.BytesIO(base64.b64decode(proc.stdout))).convert('RGBA')

def main():
 refs=OUT/'references';refs.mkdir(exist_ok=True)
 textures=[('BroadshieldProjector',GAME/'Data/Royalty/Assets.zip','Textures/Things/Building/Security/BroadshieldProjector.psd.dds.split')]
 for stem in ['TurretMechMini_Top','TurretMechMini_Base','TurretMechLarge_Base']:
  textures.append((stem,GAME/'Assets.zip','Resources/Textures/Things/Building/Mech/'+stem+'.psd.dds.split'))
 items=[]
 for rel in REFS:items.append((Path(rel).name,Image.open(GWD/'Cont/Textures/Buildings'/rel).convert('RGBA')))
 for name,archive,entry in textures:
  im=zipped_texture(archive,entry);im.save(refs/(name+'.png'));items.append((name+' / vanilla 2D',im))
 font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',16)
 sheet=Image.new('RGB',(1440,70+365*5),(225,228,229));d=ImageDraw.Draw(sheet)
 d.text((20,20),'BATCH 7 v2 / ORIGINAL GWD5 + VANILLA 2D REFERENCES',font=font,fill=(25,35,40))
 for i,(label,im) in enumerate(items):
  x=i%4*360;y=70+i//4*365;d.rounded_rectangle((x+8,y+4,x+352,y+355),radius=8,fill=(245,245,241))
  im=im.crop(im.getbbox());scale=min(320/im.width,300/im.height);im=im.resize((max(1,round(im.width*scale)),max(1,round(im.height*scale))),Image.Resampling.LANCZOS);sheet.paste(im,(x+(360-im.width)//2,y+20+(300-im.height)//2),im)
  d.text((x+15,y+325),label,font=font,fill=(25,35,40))
 sheet.save(OUT/'ref_sheet.png')
 (HERE/'reference_audit_v2.json').write_text(json.dumps(dict(native_broadshield_read_only=obj_metrics(ISO/'Models/broadshield_projector.obj'),textures=[dict(name=n,archive=str(a),entry=e) for n,a,e in textures]),indent=2)+'\n')
 print('Read 20 original sprites; extracted reference PNGs only. Native shield metrics recorded read-only.')
if __name__=='__main__':main()
