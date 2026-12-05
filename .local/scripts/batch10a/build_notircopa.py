"""Independent ivory Apocriton derivative, generated from the read-only recipe.
No runtime reference to private IsoRim geometry or the reference pack.
"""
from kit import *
def build():
 key='exp_notircopa';m=setup(key);v=load_library('apocriton');vm=make_materials(v.PALETTE)
 ss=v.Surface();v.build_body(ss,vm);body=ss.object(key+'_body',vm)
 ss=v.Surface();v.build_head(ss,vm);head=ss.object(key+'_head',vm)
 ss=v.Surface();v.build_gun(ss);g=ss.object(key+'_weapon',vm);transform(g,offset=v.GUN_PIVOT)
 for o in [body,head,g]:
  for slot in o.material_slots:
   k=slot.material.name.split('.')[0].replace('apocriton_','').replace('needle_','')
   suffix=dict(mid='rim',lens='visor',crimson='red',body='taupe',collar='rim',barrel='steel',toxic='core').get(k,k)
   slot.material=m[key+'_'+suffix]
 # The Expansion declares a player allegiance mask; tint actual ceramic shoulders
 # and the tip shield with exact matching ivory base, never raised decals.
 body.data.materials.append(m[key+'_faction']);idx=len(body.data.materials)-1
 body.data.update()
 for p in body.data.polygons:
  if p.material_index<len(body.data.materials)-1 and body.data.materials[p.material_index].name==key+'_shell':
   q=p.center
   if (1.36<q.z<1.53 and abs(q.x)>.31) or (.78<q.z<.90 and abs(q.x)>.22):p.material_index=idx
 a=anchor(key,m,(0,-.05,1))
 return save(key,[a,body,head,g],a,[joint(body,'upper'),joint(head,'fixed',parent=body),joint(g,'weapon',v.GUN_PIVOT,body,weapon='Gun_ToxicNeedle')],'Mech_Notircopa',2,2200,['Independent locally generated S-spine / six crescent wings / seven optics, using approved vanilla Apocriton proportions. Weapon is owned by this pack; no private OBJ dependency.'])
