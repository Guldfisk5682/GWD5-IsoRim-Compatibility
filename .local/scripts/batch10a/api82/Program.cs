using System;
using System.IO;
using System.Linq;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Text.Json;
using System.Security.Cryptography;
using System.Xml;
using IsoRim;
using Verse;
using UnityEngine;
class Program {
 static string root,stage;
 static int checks;
 static BindingFlags flags=BindingFlags.Static|BindingFlags.Instance|BindingFlags.Public|BindingFlags.NonPublic;
 static void Check(bool v,string s) { if(!v)throw new Exception(s);checks++; }
 static int Main(string[] args) {
  root=Path.GetFullPath(args[0]);stage=Path.Combine(root,".local/scripts/batch10a");
  AssemblyLoadContext.Default.Resolving+=(ctx,n)=>{
   foreach(string d in new[]{"/mnt/h/Steam/steamapps/common/RimWorld","/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/1.7/Assemblies"}){
    string p=Path.Combine(d,n.Name+".dll");if(File.Exists(p))return ctx.LoadFromAssemblyPath(p);
   }return null;
  };
  try{return Run();}catch(Exception e){Console.Error.WriteLine(e);return 1;}
 }
 [MethodImpl(MethodImplOptions.NoInlining)]
 static int Run() {
  Check(Api.Version==82,"Installed Api 82");IsoRimMod.RootDir=root;
  var defs=new XmlDocument();defs.Load(Path.Combine(stage,"GWD5_Expanded_Models_10a.xml"));
  var patches=new XmlDocument();patches.Load(Path.Combine(stage,"GWD5_Expanded_Patches_10a.xml"));
  foreach(XmlNode node in patches.SelectNodes("//li[@Class='PatchOperationAdd']")){
   var patch=DirectXmlToObject.ObjectFromXml<PatchOperationAdd>(node,false);
   Check((bool)typeof(PatchOperationAdd).GetMethod("ApplyWorker",flags).Invoke(patch,new object[]{defs}),"Native Verse patch applied");
  }
  var meshes=new Dictionary<string,Model>();var meshResults=new List<object>();
  var paths=defs.SelectNodes("//model").Cast<XmlNode>().Select(n=>n.InnerText).Distinct().OrderBy(s=>s).ToArray();
  int inheritedDrops=0,inheritedTiny=0;
  foreach(string rel in paths) {
   string path=Path.Combine(root,rel);Model m=ObjLoader.Load(path);Check(m!=null&&m.positions.Length>0,"Native ObjLoader.Load "+rel);
   int exported=File.ReadLines(path).Count(s=>s.StartsWith("f ")),actual=m.positions.Length/3,dropped=exported-actual,tiny=0;
   float minArea=float.MaxValue;
   for(int i=0;i<m.positions.Length;i+=3){float a=Vector3.Cross(m.positions[i+1]-m.positions[i],m.positions[i+2]-m.positions[i]).magnitude*.5f;minArea=Math.Min(minArea,a);if(a<1e-5f)tiny++;}
   Check(m.positions.All(p=>float.IsFinite(p.x)&&float.IsFinite(p.y)&&float.IsFinite(p.z)),"Finite native positions "+rel);
   Check(m.normals.All(p=>float.IsFinite(p.x)&&float.IsFinite(p.y)&&float.IsFinite(p.z)),"Finite normals "+rel);
   int nonUnitNormals=m.normals.Count(p=>Math.Abs(p.magnitude-1)>=.001);
   var smooth=SmoothFigures.NormalsOf(m);Check(smooth.Length==m.positions.Length&&smooth.All(n=>float.IsFinite(n.x)&&float.IsFinite(n.y)&&float.IsFinite(n.z)),"Native smooth normals "+rel);
   bool fresh=Path.GetFileName(rel).StartsWith("exp_");
   if(fresh){Check(nonUnitNormals==0,"New unit normals "+rel);Check(dropped==0,"Zero new dropped faces "+rel);Check(tiny==0,"Zero new areas under 1e-5 "+rel);}else {inheritedDrops+=dropped;inheritedTiny+=tiny;}
   meshes[rel]=m;meshResults.Add(new{file=rel,new_10a=fresh,exported_triangles=exported,native_triangles=actual,dropped,nonUnitNormals,tiny_area_1e_5=tiny,minArea,minY=m.positions.Min(p=>p.y),maxY=m.maxY});
  }
  var defResults=new List<object>();int count=0;
  foreach(XmlNode node in defs.DocumentElement.ChildNodes){
   if(node.NodeType!=XmlNodeType.Element)continue;count++;
   var scalar=node.CloneNode(true);if(scalar["mechParts"]!=null)scalar.RemoveChild(scalar["mechParts"]);if(scalar["factionMaterials"]!=null)scalar.RemoveChild(scalar["factionMaterials"]);
   var d=DirectXmlToObject.ObjectFromXml<ModelDef>(scalar,false);Check(d.smoothShading&&meshes.ContainsKey(d.model),"Native ModelDef parse "+d.defName);
   if(node["factionMaterials"]!=null)d.factionMaterials=node["factionMaterials"].ChildNodes.Cast<XmlNode>().Select(n=>n.InnerText).ToList();
   int marked=0;
   if(d.mech){
    d.mechParts=new List<MechPart>();
    foreach(XmlNode child in node["mechParts"].ChildNodes){var p=DirectXmlToObject.ObjectFromXml<MechPart>(child,false);Check(p.model==child["model"].InnerText,"Native MechPart parse");d.mechParts.Add(p);}
    float ground=new[]{d.model}.Concat(d.mechParts.Select(p=>p.model)).Select(p=>meshes[p].positions.Min(v=>v.y)).Min();if(Path.GetFileName(d.model).StartsWith("exp_"))Check(Math.Abs(ground)<.00001f,"Assembled new adult grounded "+d.thingDef);
    foreach(string p in new[]{d.model}.Concat(d.mechParts.Select(p=>p.model))){
     var model=meshes[p];var paint=ObjLoader.Marked(model,d.factionMaterials,out var color);if(paint!=null)marked++;
     var worn=ObjLoader.Weathered(model,Vector3.zero,d.factionMaterials??new List<string>());Check(worn.positions.Length==model.positions.Length,"Native age geometry invariant");
    }
    if(d.factionMaterials!=null)Check(marked>0,"Native faction material recognized "+d.thingDef);
    // Native Build resolves every model from this compatibility pack RootDir.
    var entry=new ModelEntry{def=d,variants=new[]{meshes[d.model]}};
    object rig=typeof(Mechs).GetMethod("Build",flags).Invoke(null,new object[]{entry,-1});Check(rig!=null,"Native rig built "+d.thingDef);
    var pieces=(IList)rig.GetType().GetField("pieces",flags).GetValue(rig);
    Check(pieces.Count==d.mechParts.Count(p=>p.motion!="fixed"||!string.IsNullOrEmpty(p.parent)),"All moving/parented native pieces loaded");
    for(int i=0;i<pieces.Count;i++){
     object p=pieces[i];var pd=(MechPart)p.GetType().GetField("def",flags).GetValue(p);int parent=(int)p.GetType().GetField("parent",flags).GetValue(p);
     if(!string.IsNullOrEmpty(pd.parent))Check(parent>=0&&parent<i,"Parent order resolves "+pd.parent);
    }
    if(d.thingDef.Contains("HermitCrab")||d.thingDef=="Mech_GrenadierPikeman"){
     var guards=d.mechParts.Where(p=>p.motion=="weapon").ToArray();Check(guards.Length==1&&string.IsNullOrEmpty(guards[0].weapon),"Single wildcard integrated weapon consumer "+d.thingDef);
     Check((bool)rig.GetType().GetField("weaponPart",flags).GetValue(rig),"Native weaponPart enabled");
     var hidden=ObjLoader.WithoutSmallOutlines(meshes[guards[0].model],d.outlineMinSize);Check(hidden.noOutline.All(x=>x),"Tiny equipment consumer has no outline");
    }
   } else Check(d.anyArt&&d.layFlat,"Explicit 3D standalone art binding "+d.thingDef);
   defResults.Add(new{thing=d.thingDef,defName=d.defName,scale=d.scale,mech=d.mech,marked_parts=marked,pass=true});
  }
  Check(count==20,"20 staged bindings");Check(typeof(ModelDef).GetField("hideWeapon")==null,"Api82 has no hideWeapon field");
  var r=new{pass=true,api=Api.Version,checks,installed_dll_sha256=Convert.ToHexString(SHA256.HashData(File.ReadAllBytes(typeof(Api).Assembly.Location))).ToLowerInvariant(),obj_loads=meshes.Count,models=meshResults,bindings=defResults,inherited_dropped_faces=inheritedDrops,inherited_loaded_tiny_faces=inheritedTiny,scope="Native installed DLL loader, Verse XML patch/parser, rig hierarchy, smooth normals, age/faction and weaponPart fields. No live-map GPU drawing or weapon-fire replay."};
  File.WriteAllText(Path.Combine(stage,"api82_checks.json"),JsonSerializer.Serialize(r,new JsonSerializerOptions{WriteIndented=true}));
  Console.WriteLine("API82_PASS "+checks+" checks; "+meshes.Count+" OBJ loads; 20 staged bindings; inherited drops="+inheritedDrops+", inherited tiny="+inheritedTiny);return 0;
 }
}
