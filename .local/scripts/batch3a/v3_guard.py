"""The approved Archotech family is a strict read-only input to v3."""
import json,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def verify():
    locked=json.loads((HERE/'locked_model_hashes.json').read_text())
    candidates=list((ROOT/'Models').glob('archo_hunter*'))+list(HERE.glob('*archo_hunter*'))+list((ROOT/'.local/renders/batch3a/archo_hunter').rglob('*'))
    actual={str(p.relative_to(ROOT)) for p in candidates if p.is_file()}
    assert actual==set(locked),('APPROVED FILE SET CHANGED',actual^set(locked))
    for name,digest in locked.items():assert hashlib.sha256((ROOT/name).read_bytes()).hexdigest()==digest,('APPROVED FILE CHANGED',name)
    return len(locked)
if __name__=='__main__':print('APPROVED_FAMILY_UNCHANGED',verify())
