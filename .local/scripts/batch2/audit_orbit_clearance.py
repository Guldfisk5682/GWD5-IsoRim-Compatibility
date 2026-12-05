"""Conservative continuous-angle envelope proof for the four restored 3D pods."""
from pathlib import Path
import math,json
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
def vertices(path):
    pts=[]
    for line in path.read_text().splitlines():
        t=line.split()
        if t and t[0]=='v':
            x,z,ny=map(float,t[1:4]);pts.append((x,-ny,z))
    return pts
def main():
    mf=json.loads((HERE/'manifest_black_tesseron.json').read_text());scale=1.066667
    pod=vertices(ROOT/'Models/floating_cannon_charge.obj')
    # All four emitters share geometry; only their lens material differs.
    for name in ('emp','bomb','inferno'):assert vertices(ROOT/f'Models/floating_cannon_{name}.obj')==pod
    radius=max(math.hypot(x,y) for x,y,z in pod);pod_low=1.13+min(z for x,y,z in pod)
    checks=[]
    for part in [dict(model=mf['body'],motion='root')]+mf['parts']:
        points=vertices(ROOT/part['model'])
        if part['motion']=='weapon':
            top=max(z for x,y,z in points)*scale;gap=pod_low-top
            checks.append(dict(part=part['model'],method='vertical separation, any horizontal yaw/recoil',minimum_gap=gap))
        else:
            extent=max(math.hypot(x,y) for x,y,z in points)*scale;gap=.8-radius-extent
            checks.append(dict(part=part['model'],method='disjoint radial envelopes, all yaw/orbit/aim angles',minimum_gap=gap))
        assert gap>0,checks[-1]
    pod_gap=.8*math.sqrt(2)-2*radius;assert pod_gap>0
    result=dict(passed=True,orbit_radius=.8,pod_center_height=1.13,pod_horizontal_radius=radius,pod_minimum_height=pod_low,
       adjacent_pod_minimum_gap=pod_gap,checks=checks,
       assumptions='Current native 90-degree phases; standing adult scale <=1.066667; shared hover/platform lift; mounted BeamGraser; no vertical recoil.')
    (HERE/'orbit_clearance.json').write_text(json.dumps(result,indent=2))
    print('ORBIT_ENVELOPE_PASS: continuous yaw/orbit/aim separation; smallest conservative gap',min(c['minimum_gap'] for c in checks))
if __name__=='__main__':main()
