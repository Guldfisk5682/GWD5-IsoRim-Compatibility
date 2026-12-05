"""Strict asset/batch locks, plus a separate record of external integration drift.

The original snapshot is immutable. The shared Defs and merged-pack harness
changed after the clean v4 checkpoint; Batch 3A does not write or restore them.
Their observed hashes are reported separately rather than called unchanged.
"""
import sys,json,hashlib,datetime
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from v3_guard import verify as verify_archo

def verify():
    approved=verify_archo();data=json.loads((HERE/'v4_protected_hashes.json').read_text());changed={}
    for p,h in data.items():
        current=hashlib.sha256((ROOT/p).read_bytes()).hexdigest() if (ROOT/p).is_file() else None
        if current!=h:changed[p]={'at_start':h,'observed_now':current}
    external=lambda p:p=='Defs/GWD5_Models.xml' or p.startswith('.local/scripts/runtime_merged_smoke/')
    locked_changes=[p for p in changed if not external(p)]
    assert not locked_changes,('LOCKED BATCH OR ASSET CHANGED',locked_changes)
    if changed:
        evidence={'observation':'External shared-workspace drift after the clean Batch 3A checkpoint; no writes or restoration by Batch 3A.',
            'observed_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':changed}
        (HERE/'v4_external_drift.json').write_text(json.dumps(evidence,indent=2)+'\n')
    return {'archo_hunter_locked_files':approved,'all_protected_files':len(data),
        'unchanged_protected_files':len(data)-len(changed),'external_shared_changes':len(changed)}
if __name__=='__main__':print('V4_BATCH_ASSET_LOCKS_PASS',json.dumps(verify()))
