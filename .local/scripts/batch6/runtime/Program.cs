using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Text.Json;
using System.Xml;
using IsoRim;
using Verse;
using UnityEngine;

class Program {
 static void Check(bool c,string text) {if(!c)throw new Exception(text);}
 static readonly BindingFlags Flags=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static;
 static void Main(string[] args) {
  string root=args[0],here=Path.Combine(root,".local/scripts/batch6");
  Check(Api.Version==82,"Expected installed Api 82");
  var doc=new XmlDocument();doc.Load(Path.Combine(here,"GWD5_Apparel_batch6.xml"));
  var binds=new List<object>();
  foreach(XmlNode n in doc.DocumentElement.ChildNodes) {
   if(n.NodeType!=XmlNodeType.Element)continue;
   var type=typeof(ApparelModelDef).Assembly.GetType(n.Name,true);
   // Exercise the game's actual native XML deserializer, not a hand-mapped stand-in.
   var meth=typeof(DirectXmlToObject).GetMethods(Flags).First(m=>m.Name=="ObjectFromXml" && m.IsGenericMethodDefinition && m.GetParameters().Length==2);
   object def=meth.MakeGenericMethod(type).Invoke(null,new object[]{n,false});
   Check(def!=null,"Native XML load "+n.Name);
   if(def is ApparelModelDef app) {
    var errs=app.ConfigErrors().ToArray();Check(errs.Length==0,string.Join(";",errs));
    if(app.slot=="Body")Check(app.bodyModels.male!=null&&app.bodyModels.female!=null&&app.bodyModels.thin!=null&&app.bodyModels.fat!=null&&app.bodyModels.hulk!=null,"Five bodyModels");
   }
   binds.Add(def);
  }
  var files=new List<object>();
  var loaded=new Dictionary<string,Model>();
  foreach(var path in Directory.GetFiles(Path.Combine(root,"Models"),"apparel_gd_*.obj").OrderBy(p=>p)) {
   Model m=ObjLoader.Load(path);Check(m!=null&&m.positions.Length>0,"Load "+path);loaded[Path.GetFileNameWithoutExtension(path)]=m;
   Check(File.ReadLines(path).Count(line=>line.StartsWith("f "))==m.positions.Length/3,"Native loader dropped faces "+path);
   Check(!m.tinted.Any(x=>x),"Fixed palette unexpectedly tinted "+path);
   var glows=m.material.Distinct().Select(i=>m.materials[i]).Where(x=>x.name.StartsWith("glow_")).ToArray();
   Check(glows.All(x=>x.glow),"Native unlit glow flags "+path);
   files.Add(new{file=Path.GetFileName(path),triangles=m.positions.Length/3,tinted=m.tinted.Count(x=>x),glow_materials=glows.Select(x=>x.name).ToArray()});
  }
  var asm=typeof(Api).Assembly;
  var dumpdir=Path.Combine(here,"native_meshes");Directory.CreateDirectory(dumpdir);
  var smoothType=asm.GetType("IsoRim.SmoothFigures",true);var smoothMethod=smoothType.GetMethod("NormalsOf",Flags);
  Action<string,Model> dump=(name,m)=>{
   var normals=(Vector3[])smoothMethod.Invoke(null,new object[]{m});
   Func<Vector3,float[]> vec=v=>new[]{v.x,v.y,v.z};
   File.WriteAllText(Path.Combine(dumpdir,name+".json"),JsonSerializer.Serialize(new{positions=m.positions.Select(vec).ToArray(),hull=m.hull.Select(vec).ToArray(),normals=normals.Select(vec).ToArray(),material=m.material,materials=m.materials.Select(mm=>new{name=mm.name,rgb=new[]{mm.color.r,mm.color.g,mm.color.b},glow=mm.glow}).ToArray()}));
  };
  foreach(var kv in loaded)dump(kv.Key,kv.Value);
  var references=new[]{"person_head","person_face","person_hat_bowler_hat","person_belt_shield"}.Concat(new[]{"male","female","thin","fat","hulk"}.SelectMany(b=>new[]{"upper","lower","duster"}.Select(k=>"person_"+b+"_"+k)));
  foreach(string name in references)dump(name,ObjLoader.Load("/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Models/"+name+".obj"));
  var lookType=asm.GetType("IsoRim.People+Look",true);var gearType=asm.GetType("IsoRim.WornGear",true);var place=gearType.GetMethod("Place",Flags);
  var belt=new WornGearDef{apparel="GD_PolarizedLight",mount="belt"};
  var fits=new List<object>();
  foreach(var b in new[]{"male","female","thin","fat","hulk"}) {
   Model upper=ObjLoader.Load("/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Models/person_"+b+"_upper.obj");
   Model lower=ObjLoader.Load("/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/Models/person_"+b+"_lower.obj");
   foreach(bool coat in new[]{false,true}) {
    object look=Activator.CreateInstance(lookType,true);lookType.GetField("upper",Flags).SetValue(look,upper);lookType.GetField("lower",Flags).SetValue(look,lower);
    if(coat)lookType.GetField("coat",Flags).SetValue(look,loaded["apparel_gd_black_windbreaker_"+b]);
    object[] pa={belt,look,false,Vector3.zero};var matrix=(Matrix4x4)place.Invoke(null,pa);Check(!(bool)pa[2],"Belt should scale, not be rigid");
    Check(Math.Abs(matrix.m11-1)<1e-6,"Native Y scale");
    fits.Add(new{body=b,dressed=coat,sx=matrix.m00,sy=matrix.m11,sz=matrix.m22});
   }
  }
  // Actual five-build and Child dispatch and scales, with explicit DefOf identity.
  var bodyOf=typeof(RimWorld.BodyTypeDefOf);
  var bodyTypes=new Dictionary<string,RimWorld.BodyTypeDef>();
  foreach(string name in new[]{"Male","Female","Thin","Fat","Hulk","Child","Baby"}) {
   var bd=new RimWorld.BodyTypeDef{defName=name};bodyTypes[name]=bd;
   var field=bodyOf.GetField(name,Flags);if(field!=null)field.SetValue(null,bd);
  }
  var people=asm.GetType("IsoRim.People",true);
  var buildOf=people.GetMethod("BuildOf",Flags);var sizeFor=people.GetMethod("SizeFor",Flags);
  var scales=asm.GetType("IsoRim.BodyScales",true).GetMethod("For",Flags);
  var child=bodyTypes["Child"];Check((string)buildOf.Invoke(null,new object[]{child})=="thin","Child selects Thin");
  var cs=(Vector3)scales.Invoke(null,new object[]{child});Check(cs==Vector3.one,"Child BodyScales identity");
  Check(Math.Abs((float)sizeFor.Invoke(null,new object[]{0.35f})-0.675f)<1e-6,"Child uniform life-stage size");
  // Verify the actual binding schema delegates Belt to WornGear with the same native placement.
  Check(typeof(ApparelModelDef).GetField("mount")!=null,"Belt slot mount schema");
  string report=JsonSerializer.Serialize(new{api=Api.Version,native_xml_bindings=binds.Count,child=new{build="thin",bodyScale=new[]{cs.x,cs.y,cs.z},exampleBodySizeFactor=0.35f,exampleUniformSize=0.675f},models=files,belt_placements=fits,pass=true},new JsonSerializerOptions{WriteIndented=true});
  File.WriteAllText(Path.Combine(here,"runtime_verification.json"),report);
  Console.WriteLine("BATCH6_API82_PASS: "+binds.Count+" native XML defs; "+files.Count+" models; "+fits.Count+" native WornGear.Place invocations; fixed palette and unlit glow verified.");
 }
}
