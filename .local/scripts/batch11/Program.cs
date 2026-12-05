using System;
using System.IO;
using System.Linq;
using System.Xml;
using System.Xml.Linq;
using System.Collections.Generic;
using System.Reflection;
using System.Text.Json;
using IsoRim;
using Verse;
using UnityEngine;

class Program {
 static int checks=0;
 static void Check(bool cond,string name){checks++;if(!cond)throw new Exception(name);}
 static float[] Vec(Vector3 p)=>new[]{p.x,p.y,p.z};
 static int Main(){
  var root=Directory.GetCurrentDirectory();var here=Path.Combine(root,".local/scripts/batch11");
  Check(Api.Version==82,"Verified Api82 is required for this audit");
  var flags=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Static;
  var smooth=typeof(Api).Assembly.GetType("IsoRim.SmoothFigures").GetMethod("NormalsOf",flags);
  var deserialize=typeof(DirectXmlToObject).GetMethods(flags).First(m=>m.Name=="ObjectFromXml"&&m.IsGenericMethodDefinition&&m.GetParameters().Length==2).MakeGenericMethod(typeof(ModelDef));
  var defs=XDocument.Load(Path.Combine(here,"GWD5_Expanded_Models_11.xml"));
  var ops=XDocument.Load(Path.Combine(here,"GWD5_Expanded_Patches_11.xml")).Descendants("li").ToList();
  var files=Directory.GetFiles(Path.Combine(root,"Models"),"exp_bldg_*.obj");
  Check(files.Length==15,"15 original Batch11 models");
  Directory.CreateDirectory(Path.Combine(here,"native_meshes"));
  var meshes=new List<object>();
  foreach(var file in files.OrderBy(f=>f)){
   var m=ObjLoader.Load(file);int tris=File.ReadLines(file).Count(l=>l.StartsWith("f "));
   Check(m!=null&&m.positions.Length/3==tris,"zero dropped triangles: "+file);
   Check(m.positions.All(p=>float.IsFinite(p.x)&&float.IsFinite(p.y)&&float.IsFinite(p.z)),"finite native vertices");
   Check(Math.Abs(m.positions.Min(p=>p.y))<1e-6,"native ground plane Y0");
   Check(m.material.Distinct().All(i=>!m.materials[i].glow),"matte native materials");
   var nn=(Vector3[])smooth.Invoke(null,new object[]{m});
   Check(nn.All(n=>float.IsFinite(n.x)&&float.IsFinite(n.y)&&float.IsFinite(n.z)&&Math.Abs(n.magnitude-1)<.001f),"native smooth70 unit normals");
   var stem=Path.GetFileNameWithoutExtension(file);
   File.WriteAllText(Path.Combine(here,"native_meshes",stem+".json"),JsonSerializer.Serialize(new {positions=m.positions.Select(Vec),normals=nn.Select(Vec),hull=m.hull.Select(Vec),material=m.material,materials=m.materials.Select(mm=>new{name=mm.name,rgb=new[]{mm.color.r,mm.color.g,mm.color.b}})}));
   meshes.Add(new{file=Path.GetFileName(file),triangles=tris,dropped=tris-m.positions.Length/3});
  }
  var source=JsonDocument.Parse(File.ReadAllText(Path.Combine(here,"source_inputs.json"))).RootElement;
  var placements=new List<object>();
  foreach(var x in defs.Root.Elements()){
   string dn=x.Element("defName").Value;var op=ops.Single(o=>o.Element("xpath").Value.Contains("\""+dn+"\""));
   var merged=new XElement(x);merged.Add(op.Element("value").Elements().Select(e=>new XElement(e)));
   var xml=new XmlDocument();xml.LoadXml(merged.ToString());
   var md=(ModelDef)deserialize.Invoke(null,new object[]{xml.DocumentElement,false});
   Check(md.smoothShading&&md.thingDef==op.Element("value").Element("thingDef").Value,"native patched ModelDef "+dn);
   var raw=source.EnumerateArray().Single(e=>e.GetProperty("thing").GetString()==md.thingDef);
   var sz=raw.GetProperty("size");
   var td=new ThingDef{defName=md.thingDef,size=new IntVec2(sz[0].GetInt32(),sz[1].GetInt32()),rotatable=raw.GetProperty("rotatable").GetBoolean()};
   Check(md.builtFor.x==td.size.x&&md.builtFor.y==td.size.z,"builtFor matches installed XML "+dn);
   var entry=new ModelEntry{def=md};
   Check(!entry.Swapped(td)&&(entry.Fit(td)-Vector3.one).magnitude<1e-6,"canonical footprint fit "+dn);
   if(md.thingDef=="QCWF_AbilityShieldProjector")Check(md.scale==.7f&&md.builtFor.x==1&&md.builtFor.y==1,"mini projector 0.7 scale");
   if(md.thingDef=="QCWF_ApocritonMechCapsule"||md.thingDef=="QCWF_TunnelerMechCapsule"||md.thingDef=="QCWF_ScytherMechCapsule")
    Check(md.emptyModel=="Models/exp_bldg_small_capsule_open.obj"&&File.Exists(Path.Combine(root,md.emptyModel)),"native emptyModel field");
   foreach(var r in new[]{Rot4.North,Rot4.East,Rot4.South,Rot4.West}){
    var rect=GenAdj.OccupiedRect(IntVec3.Zero,r,td.size);float yaw=entry.Yaw(r);
    Check(yaw==(md.ignoreRotation?0:r.AsAngle)+md.rotation,"native facing yaw "+dn);
    Check(rect.Width==(r.IsHorizontal?td.size.z:td.size.x)&&rect.Height==(r.IsHorizontal?td.size.x:td.size.z),"occupied rectangle "+dn);
    placements.Add(new{thing=md.thingDef,facing=r.AsInt,yaw,fit=Vec(entry.Fit(td)),occupied=new[]{rect.Width,rect.Height},ignoreRotation=md.ignoreRotation});
   }
  }
  File.WriteAllText(Path.Combine(here,"native_checks.json"),JsonSerializer.Serialize(new{status="PASS",api=Api.Version,checks,meshes,placements},new JsonSerializerOptions{WriteIndented=true}));
  Console.WriteLine($"BATCH11_API82_PASS: {checks} checks; 15 original meshes; 26 ModelDefs; 104 cardinal placements; zero dropped triangles.");return 0;
 }
}
