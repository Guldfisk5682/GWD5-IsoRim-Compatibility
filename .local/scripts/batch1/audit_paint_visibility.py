"""Independent OBJ material-ray check of the two explicitly untinted north masks."""
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from audit_batch1 import read_obj,ROOT,HERE

def main():
    result={}
    for name in ('marine_lancer','recon_scyther'):
        m=json.loads((HERE/('manifest_'+name+'.json')).read_text())
        files=[m['body']]+[p['model'] for p in m['parts'] if p['motion']!='weapon']
        verts=[];faces=[];mats=[]
        for file in files:
            vv,ff=read_obj(ROOT/file);offset=len(verts);verts.extend(vv);faces.extend(tuple(i+offset for i in f) for f in ff)
            mat=None
            for line in (ROOT/file).read_text().splitlines():
                if line.startswith('usemtl '):mat=line.split()[1]
                elif line.startswith('f '):mats.append(mat)
        bvh=BVHTree.FromPolygons(verts,faces,all_triangles=True)
        xmin,xmax=min(p.x for p in verts),max(p.x for p in verts);zmax=max(p.z for p in verts)
        counts={}
        for view,cy,dy in [('north',-4.5,1),('south',4.5,-1)]:
            count=0;paint_hits=[]
            for iz in range(256):
                for ix in range(128):
                    origin=Vector((xmin+(xmax-xmin)*(ix+.5)/128,cy,zmax*(iz+.5)/256))
                    hit,n,index,distance=bvh.ray_cast(origin,Vector((0,dy,0)),10)
                    if index is not None and mats[index] in m['factionMaterials']:
                        count+=1;paint_hits.append((origin.x,origin.z))
            counts[view]=count
            if view=='north' and paint_hits:print('NORTH_PAINT_BOUNDS',name,min(p[0] for p in paint_hits),max(p[0] for p in paint_hits),min(p[1] for p in paint_hits),max(p[1] for p in paint_hits))
        assert counts['south']>0 and counts['north']==0,(name,counts)
        result[name]=counts
        print('PAINT_VISIBILITY_PASS',name,counts,'(32,768 rays per view)')
    (HERE/'paint_visibility.json').write_text(json.dumps(result,indent=2))
if __name__=='__main__':main()
