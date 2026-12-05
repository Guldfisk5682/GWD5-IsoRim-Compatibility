"""Read-only source sprites, review sheet, and pre-task isolation snapshot."""
from pathlib import Path
import hashlib, json
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
OUT = ROOT / '.local/renders/batch9'
TEX = Path('/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/Cont/Textures')
REFS = ['Exostrider', 'Exostrider_Wounded', 'Exostrider_m', 'ExostriderCannon',
        'ExostriderSubCannon', 'Buildings/Puzzle/PuzzlePillar',
        'Buildings/Puzzle/PuzzlePillar_True', 'Buildings/Puzzle/PuzzlePillar_Center']

def allowed(p):
    s = p.relative_to(ROOT).as_posix()
    return s.startswith(('Models/exostrider_', 'Models/bldg_gwd5_puzzle_pillar',
                         '.local/scripts/batch9/', '.local/renders/batch9/'))

def snapshot():
    return {p.relative_to(ROOT).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in ROOT.rglob('*') if p.is_file() and '.git' not in p.parts and not allowed(p)}

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    baseline = HERE / 'isolation_baseline.json'
    if not baseline.exists():
        baseline.write_text(json.dumps(snapshot(), indent=2) + '\n')
    sheet = Image.new('RGB', (1800, 980), '#20252a')
    d = ImageDraw.Draw(sheet)
    font = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 19)
    for i, rel in enumerate(REFS):
        im = Image.open(TEX / (rel + '.png')).convert('RGBA')
        x, y = (i % 4)*450, (i//4)*490
        d.text((x+18, y+15), rel.split('/')[-1], font=font, fill='#eee9d8')
        d.text((x+18, y+43), f'{im.width} x {im.height} / original alpha', font=font, fill='#aeb6bc')
        im.thumbnail((414, 396), Image.Resampling.LANCZOS)
        sheet.paste(im, (x+225-im.width//2, y+85+(390-im.height)//2), im)
    sheet.save(OUT/'ref_sheet.png')

if __name__ == '__main__': main()
