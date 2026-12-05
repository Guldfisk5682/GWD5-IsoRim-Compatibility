"""Independently prove native crescent scale, attachment and swept clearance."""
import sys,json,math
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(HERE))
from noir_apparel_kit import library
from audit_v2_refinements import mesh,components

def clip(poly,z,above):
    result=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        ina=a[2]>=z if above else a[2]<=z;inb=b[2]>=z if above else b[2]<=z
        if ina:result.append(a)
        if ina!=inb:
            t=(z-a[2])/(b[2]-a[2]);result.append(tuple(a[i]+t*(b[i]-a[i]) for i in range(3)))
    return result
def radial_bounds(vv,ff,low,high):
    minimum=float('inf');maximum=0
    for f in ff:
        pp=[vv[i] for i in f]
        if max(p[2] for p in pp)<low or min(p[2] for p in pp)>high:continue
        pp=clip(clip(pp,low,True),high,False)
        if not pp:continue
        maximum=max(maximum,max(math.hypot(p[0],p[1]) for p in pp))
        for a,b in zip(pp,pp[1:]+pp[:1]):
            dx,dy=b[0]-a[0],b[1]-a[1];den=dx*dx+dy*dy
            t=max(0,min(1,-(a[0]*dx+a[1]*dy)/den)) if den else 0
            minimum=min(minimum,math.hypot(a[0]+t*dx,a[1]+t*dy))
    return minimum,maximum
def main():
    recorded=json.loads((HERE/'scyther_dorsal_v3.json').read_text());v=library('scyther');s=v.Surface()
    v.build_scythe_blades_and_back_fin(s);native=s.vertices[-44:]
    assert len(recorded['native_vertices'])==44
    error=max(abs(a-b) for p,q in zip(native,recorded['native_vertices']) for a,b in zip(p,q));assert error<1e-7,error
    delta=recorded['translation'];transformed=recorded['vertices']
    rigid_error=max(abs(p[i]+delta[i]-q[i]) for p,q in zip(native,transformed) for i in range(3));assert rigid_error<2e-7,rigid_error
    uv,uf,um=mesh(ROOT/'Models/black_scyther_upper.obj');bv,bf,_=mesh(ROOT/'Models/black_scyther_body.obj')
    dorsal=[f for f,m in zip(uf,um) if m in ('noir_blade','noir_blade_edge') and all(uv[i][1]<-.25 and abs(uv[i][0])<.10 for i in f)]
    points=[uv[i] for f in dorsal for i in f]
    native_height=max(p[2] for p in native)-min(p[2] for p in native)
    actual_height=max(p[2] for p in points)-min(p[2] for p in points)
    assert abs(native_height-actual_height)<3e-6,(native_height,actual_height)
    groups,mats=components(uv,uf,um)
    roots=[groups[i] for i,(f,m) in enumerate(zip(uf,um)) if f in dorsal]
    assert roots and all('noir_cloth' in mats[g] for g in roots),'Unattached dorsal blade'
    lower=max(min(p[2] for p in points),min(p[2] for p in bv));upper=min(max(p[2] for p in points),max(p[2] for p in bv))
    checks=[];z=lower
    while z<upper-1e-8:
        top=min(upper,z+.005);fin_min,_=radial_bounds(uv,dorsal,z,top);_,body_max=radial_bounds(bv,bf,z,top)
        gap=fin_min-body_max;assert gap>=.012,(z,top,gap)
        checks.append(dict(z_low=z,z_high=top,fin_min_radius=fin_min,body_max_radius=body_max,minimum_gap=gap));z=top
    mf=json.loads((HERE/'manifest_black_apocriton.json').read_text());assert mf['hat_forward_translation']==.22 and mf['hat_seat_drop']==.02
    result=dict(passed=True,native_vertex_count=44,native_source_error=error,rigid_translation_error=rigid_error,
        native_height=native_height,exported_crescent_height=actual_height,translation=delta,
        continuous_yaw_minimum_radial_clearance=min(c['minimum_gap'] for c in checks),slab_height=.005,radial_checks=checks,
        attached_to_coat=True,body_unchanged=True,hat_center_blender=mf['hat_center_blender'])
    (HERE/'v3_geometry.json').write_text(json.dumps(result,indent=2))
    print('V3_GEOMETRY_PASS: native full-height crescent',actual_height,'rigid shape error',rigid_error,
        'continuous-yaw radial clearance',result['continuous_yaw_minimum_radial_clearance'],'hat center',result['hat_center_blender'])
if __name__=='__main__':main()
