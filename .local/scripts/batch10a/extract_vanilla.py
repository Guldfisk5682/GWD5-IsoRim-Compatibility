"""Read native 2D Apocriton art; no native OBJ files are copied."""
import sys,ctypes,ctypes.util,struct,zipfile,io,subprocess,base64,json
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];OUT=ROOT/'.local/renders/batch10a/references';OUT.mkdir(exist_ok=True)
archive=Path('/mnt/h/Steam/steamapps/common/RimWorld/Data/Biotech/Assets.zip')
def read_texture(name):
 with zipfile.ZipFile(archive) as z:
  item=z.getinfo(name)
  if item.compress_type==93:
   with open(archive,'rb') as f:
    f.seek(item.header_offset);h=f.read(30);n,e=struct.unpack_from('<HH',h,26);f.read(n+e);data=f.read(item.compress_size)
   lib=ctypes.CDLL(ctypes.util.find_library('zstd'));lib.ZSTD_decompress.argtypes=[ctypes.c_void_p,ctypes.c_size_t,ctypes.c_void_p,ctypes.c_size_t];lib.ZSTD_decompress.restype=ctypes.c_size_t
   target=ctypes.create_string_buffer(item.file_size);size=lib.ZSTD_decompress(target,len(target),data,len(data));assert size==item.file_size;data=target.raw[:size]
  else:data=z.read(item)
 proc=subprocess.run(['/home/txc_king/.dotnet/dotnet',str(ROOT/'.local/scripts/batch7/texture_runtime/bin/Release/net10.0/TextureJoin.dll')],input=base64.b64encode(data),capture_output=True,check=True)
 return Image.open(io.BytesIO(base64.b64decode(proc.stdout))).convert('RGBA')
files=[]
for folder,key in [('', 'Apocriton'),('','ApocritonAncient'),('AllegianceOverlays/','Mech_Apocriton')]:
 for view in ['south','east','north']:
  p=f'Textures/Things/Pawn/Mechanoid/{folder}{key}_{view}.png.dds.split';im=read_texture(p);im.save(OUT/(key+'_'+view+'.png'));files.append(key+'_'+view+'.png')
sheet=Image.new('RGB',(1000,1050),(29,34,40));d=ImageDraw.Draw(sheet);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',19)
for i,f in enumerate(files):
 im=Image.open(OUT/f).convert('RGBA');im=im.crop(im.getbbox());im.thumbnail((280,280));x=(i%3)*330;y=(i//3)*350;sheet.paste(im,(x+(330-im.width)//2,y+20+(280-im.height)//2),im);d.text((x+10,y+320),f,font=font,fill='white')
sheet.save(OUT.parent/'ref_notircopa.png');print('Extracted 9 vanilla Apocriton sprites and allegiance masks read-only')
