using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Reflection;
using System.Text.Json;
using System.Xml;
using IsoRim;
using Verse;
using UnityEngine;
class Program {
 static void Check(bool value,string text){if(!value)throw new Exception(text);}
 static float[] Vec(Vector3 v)=>new[]{v.x,v.y,v.z};
 static void Main(string[] args){
  string root=args[0],here=Path.Combine(root,".local/scripts/batch7");
  Check(Api.Version==82,"Installed Api must be 82");
  var doc=new XmlDocument();doc.Load(Path.Combine(here,"GWD5_Models_batch7.xml"));
  var patches=new XmlDocument();patches.Load(Path.Combine(here,"GWD5_Patches_batch7.xml"));
  Check(patches.SelectSingleNode("/Patch/Operation/minVersion").InnerText=="69","Api 69 gate");
  foreach(XmlNode op in patches.SelectNodes("//li[@Class='PatchOperationAdd']")){
   var patch=DirectXmlToObject.ObjectFromXml<PatchOperationAdd>(op,false);
   // Invoke the actual patch worker; Apply's profiling wrapper needs live Prefs.
   var worker=typeof(PatchOperationAdd).GetMethod("ApplyWorker",BindingFlags.NonPublic|BindingFlags.Instance);
   Check((bool)worker.Invoke(patch,new object[]{doc}),"Actual Verse.PatchOperationAdd.ApplyWorker");
  }
  var models=new Dictionary<string,Model>();var results=new List<object>();
  var smooth=typeof(Api).Assembly.GetType("IsoRim.SmoothFigures").GetMethod("NormalsOf",BindingFlags.NonPublic|BindingFlags.Public|BindingFlags.Static);
  foreach(string path in Directory.GetFiles(Path.Combine(root,"Models"),"*.obj").Where(p=>Path.GetFileName(p).StartsWith("turret_gwd5_")||Path.GetFileName(p).StartsWith("shield_gwd5_")).OrderBy(p=>p)){
   var m=ObjLoader.Load(path);Check(m!=null&&m.positions.Length>0,"Native Load "+path);models["Models/"+Path.GetFileName(path)]=m;
   int input=File.ReadLines(path).Count(x=>x.StartsWith("f "));Check(input==m.positions.Length/3,"Dropped faces "+path);
   Check(m.positions.All(v=>float.IsFinite(v.x)&&float.IsFinite(v.y)&&float.IsFinite(v.z)),"Nonfinite native positions");
   Check(m.normals.All(v=>float.IsFinite(v.x)&&float.IsFinite(v.y)&&float.IsFinite(v.z)),"Nonfinite native normals");
   var normals=(Vector3[])smooth.Invoke(null,new object[]{m});Check(normals.Length==m.positions.Length,"Actual native smooth normals");
   Check(normals.All(v=>float.IsFinite(v.x)&&float.IsFinite(v.y)&&float.IsFinite(v.z)),"Native smooth normals finite");
   int glows=m.materials.Count(q=>q.glow);Check(glows==0,"v2 must have zero emissive materials: "+path);
   results.Add(new{file=Path.GetFileName(path),triangles=input,native_triangles=m.positions.Length/3,dropped=0,glow_materials=glows,minY=m.positions.Min(v=>v.y),maxY=m.maxY,pass=true});
  }
  var defs=new List<object>();
  foreach(XmlNode n in doc.DocumentElement.ChildNodes){
   if(n.NodeType!=XmlNodeType.Element)continue;
   var d=DirectXmlToObject.ObjectFromXml<ModelDef>(n,false);Check(d.smoothShading,"Smooth shading binding");
   Check(d.surfaceHeight==0,"Surface height");Check(models.ContainsKey(d.model),"Base path");
   var thing=new ThingDef{defName=d.thingDef,size=new IntVec2(d.thingDef=="PlayerTurret_AutoMortar"?3:(int)d.builtFor.x,d.thingDef=="PlayerTurret_AutoMortar"?3:(int)d.builtFor.y)};
   var entry=new ModelEntry();entry.def=d;
   var fit=(Vector3)typeof(ModelEntry).GetMethod("FootprintFit",BindingFlags.NonPublic|BindingFlags.Instance).Invoke(entry,new object[]{thing});
   float expected=d.thingDef=="PlayerTurret_AutoMortar"?1.5f:1f;Check(Math.Abs(fit.x-expected)<1e-6f&&Math.Abs(fit.y-expected)<1e-6f&&Math.Abs(fit.z-expected)<1e-6f,"Native footprint scale");
   float gap=0;
   if(!string.IsNullOrEmpty(d.topModel)){
    Check(models.ContainsKey(d.topModel),"Top path");gap=(d.topHeight+models[d.topModel].positions.Min(v=>v.y)-models[d.model].maxY)*fit.y;
    Check(gap>.009f&&gap<.03f,"Bearing gap "+d.thingDef);
    var m=models[d.topModel];Check(m.positions.Max(v=>v.x)>.3f,"Positive X barrel extent");
   }
   defs.Add(new{thing=d.thingDef,model=d.model,topModel=d.topModel,builtFor=new[]{d.builtFor.x,d.builtFor.y},actualSize=new[]{thing.size.x,thing.size.z},fit=Vec(fit),topHeight=d.topHeight,bearing_vertical_gap=gap,pass=true});
  }
  Check(defs.Count==21&&models.Count==24,"Full explicit roster and asset count");
  // Native reference measured in memory only; never serialize native mesh data.
  var stock=ObjLoader.Load("/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Models/mech_turret_gun_chargeblaster.obj");
  Check(stock.positions.Max(v=>v.x)>Math.Abs(stock.positions.Min(v=>v.x)),"Native reference +X axis");
  File.WriteAllText(Path.Combine(here,"runtime_verification.json"),JsonSerializer.Serialize(new{api=Api.Version,isorim_dll=typeof(Api).Assembly.Location,model_count=models.Count,xml_count=defs.Count,patches_applied=defs.Count,stock_forward="+X",models=results,bindings=defs,pass=true},new JsonSerializerOptions{WriteIndented=true}));
  Console.WriteLine("BATCH7_API82_PASS: "+models.Count+" real ObjLoader.Load calls; 0 dropped faces; "+defs.Count+" native patched XML defs; native footprint fit and smooth normals verified.");
 }
}
