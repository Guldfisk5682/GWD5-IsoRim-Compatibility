"""Run using Blender -b -t 4 --python-exit-code 1 --python this_file."""
import sys, json
from pathlib import Path
sys.dont_write_bytecode=True
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import xml.etree.ElementTree as ET

def stage_xml(manifests):
    defs=ET.Element('Defs');patches=ET.Element('operations')
    for mf in manifests:
        d=ET.SubElement(defs,'IsoRim.ModelDef')
        for key,val in [('defName',mf['defName']),('model',mf['body']),('mech','true'),('outlineMinSize','0.02')]:ET.SubElement(d,key).text=val
        if mf['factionMaterials']:
            fm=ET.SubElement(d,'factionMaterials')
            for m in mf['factionMaterials']:ET.SubElement(fm,'li').text=m
        ps=ET.SubElement(d,'mechParts')
        for part in mf['parts']:
            p=ET.SubElement(ps,'li')
            for key,val in part.items():
                if key=='pivot':val='('+', '.join(map(str,val))+')'
                ET.SubElement(p,key).text=str(val)
        p=ET.SubElement(patches,'li',{'Class':'PatchOperationAdd'})
        ET.SubElement(p,'xpath').text='/Defs/IsoRim.ModelDef[defName="'+mf['defName']+'"]'
        v=ET.SubElement(p,'value');ET.SubElement(v,'thingDef').text=mf['thingDef'];ET.SubElement(v,'smoothShading').text='true'
    for root,name in [(defs,'defs_batch3a.xml'),(patches,'patches_batch3a.xml')]:
        ET.indent(root,space='  ');ET.ElementTree(root).write(HERE/name,encoding='utf-8',xml_declaration=True)

def main():
    manifests=[]
    from v4_guard import verify
    verify()
    for key in ['observer','archo_hunter','firefly','mosquito']:
        if key=='archo_hunter':manifests.append(json.loads((HERE/'manifest_archo_hunter.json').read_text()));continue
        module=__import__('build_'+key);manifests.append(module.build())
    stage_xml(manifests)
    verify()
if __name__=='__main__':main()
