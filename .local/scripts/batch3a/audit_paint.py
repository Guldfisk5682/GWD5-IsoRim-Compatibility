"""Independent visible material-ID rays against the exported OBJ surfaces."""
import json,sys
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'.local/scripts/batch1'))
from audit_batch1 import read_obj
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def main():
    report={}
    for key in ['observer','archo_hunter','firefly','mosquito']:
        mf=json.loads((HERE/f'manifest_{key}.json').read_text());v=[];f=[];materials=[];owners=[]
        for file in [mf['body']]+[p['model'] for p in mf['parts']]:
            vv,ff=read_obj(ROOT/file);off=len(v);v+=vv;f += [tuple(i+off for i in p) for p in ff]
            owners += [Path(file).stem]*len(ff)
            m=None
            for line in (ROOT/file).read_text().splitlines():
                if line.startswith('usemtl '):m=line.split()[1]
                elif line.startswith('f '):materials.append(m)
        tree=BVHTree.FromPolygons(v,f,all_triangles=True,epsilon=0)
        xmin,xmax=min(p.x for p in v),max(p.x for p in v);ymin,ymax=min(p.y for p in v),max(p.y for p in v)
        zmin,zmax=min(p.z for p in v),max(p.z for p in v)
        views={}
        for view in ['south','east','north']:
            paint=0;body=0;glow=0;regions={'wing':0,'abdomen':0,'collar':0,'brow':0};part_hits={}
            for iz in range(160):
                z=zmin+(iz+.5)*(zmax-zmin)/160
                for ix in range(160):
                    t=(ix+.5)/160
                    origin=Vector((xmin+t*(xmax-xmin),4.5,z)) if view=='south' else Vector((xmin+t*(xmax-xmin),-4.5,z)) if view=='north' else Vector((4.5,ymin+t*(ymax-ymin),z))
                    direction=Vector((0,-1,0)) if view=='south' else Vector((0,1,0)) if view=='north' else Vector((-1,0,0))
                    pos,normal,index,d=tree.ray_cast(origin,direction,10)
                    if index is None:continue
                    body+=1
                    part_hits[owners[index]]=part_hits.get(owners[index],0)+1
                    if materials[index].startswith('glow_'):glow+=1
                    if materials[index] in mf['factionMaterials']:
                        paint+=1
                        if key=='firefly':regions['wing' if owners[index].startswith('firefly_wing') else 'abdomen']+=1
                        elif key=='mosquito':regions['wing' if owners[index].startswith('mosquito_wing') else 'collar']+=1
                        else:regions['brow']+=1
            views[view]=dict(painted=paint,silhouette=body,paint_fraction=round(paint/max(body,1),4),glow_pixels=glow,regions=regions,visible_parts=part_hits)
            assert body>0
            assert (paint==0 if key=='archo_hunter' else paint>10),(key,view,views[view])
        if key=='archo_hunter':assert all(v['glow_pixels']>0 for v in views.values()),views
        if key=='firefly':assert views['north']['regions']['abdomen']>100 and views['south']['regions']['wing']>10
        if key=='firefly':assert sum(v for p,v in views['east']['visible_parts'].items() if p.startswith('firefly_wing'))>1200,views
        if key=='mosquito':assert views['south']['regions']['collar']>10 and all(v['regions']['wing']>10 for v in views.values())
        report[key]=views;print('PAINT_PASS',key,views,flush=True)
    (HERE/'paint_visibility.json').write_text(json.dumps(report,indent=2))
if __name__=='__main__':main()
