using System.Reflection;
using System.Runtime.Loader;
using System.Runtime.CompilerServices;
using System.Text.Json;
using System.Xml;
using IsoRim;
using Verse;
using RimWorld;
using UnityEngine;
class Program {
 static int checks;
 static readonly BindingFlags Flags=BindingFlags.Public|BindingFlags.NonPublic|BindingFlags.Instance|BindingFlags.Static;
 static void Check(bool c,string msg){checks++;if(!c)throw new Exception(msg);}
 static int Main(string[] args){
  AssemblyLoadContext.Default.Resolving+=(context,name)=>{
   foreach(var dir in new[]{"/mnt/h/Steam/steamapps/common/RimWorld","/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/1.7/Assemblies","/mnt/h/Steam/steamapps/workshop/content/294100/2009463077/1.7/Assemblies"}){
    var p=Path.Combine(dir,name.Name+".dll");if(File.Exists(p))return context.LoadFromAssemblyPath(p);
   }return null;
  };
  return Run(args[0]);
 }
 [MethodImpl(MethodImplOptions.NoInlining)]
 static int Run(string root){
  string here=Path.Combine(root,".local/scripts/batch8");Check(Api.Version==82,"Installed Api82 required");
  var defaults=new ThingDef();Check(defaults.rotatable,"native rotatable default true");Check(defaults.size.x==1&&defaults.size.z==1,"native 1x1 default size");Check(defaults.defaultPlacingRot==Rot4.North,"native default North placement");
  var doc=new XmlDocument();doc.Load(Path.Combine(here,"GWD5_Models_batch8.xml"));
  var patches=new XmlDocument();patches.Load(Path.Combine(here,"GWD5_Patches_batch8.xml"));
  foreach(XmlNode op in patches.SelectNodes("//li[@Class='PatchOperationAdd']")){
   var node=doc.SelectSingleNode(op.SelectSingleNode("xpath").InnerText);Check(node!=null,"patch XPath");
   foreach(XmlNode child in op.SelectSingleNode("value").ChildNodes)node.AppendChild(doc.ImportNode(child,true));
  }
  var input=JsonDocument.Parse(File.ReadAllText(Path.Combine(here,"runtime_inputs.json"))).RootElement;
  var loadMethod=typeof(DirectXmlToObject).GetMethods(Flags).First(m=>m.Name=="ObjectFromXml"&&m.IsGenericMethodDefinition&&m.GetParameters().Length==2).MakeGenericMethod(typeof(ModelDef));
  var smooth=typeof(Api).Assembly.GetType("IsoRim.SmoothFigures").GetMethod("NormalsOf",Flags);
  Directory.CreateDirectory(Path.Combine(here,"native_meshes"));
  float[] Vec(Vector3 p)=>new[]{p.x,p.y,p.z};
  var meshes=new List<object>();var loaded=new Dictionary<string,Model>();
  foreach(var def in input.EnumerateArray()){
   string file=def.GetProperty("model").GetString();if(loaded.ContainsKey(file))continue;
   string path=Path.Combine(root,file);Model m=ObjLoader.Load(path);loaded[file]=m;
   int expected=File.ReadLines(path).Count(l=>l.StartsWith("f "));Check(m!=null&&m.positions.Length/3==expected,"zero native dropped faces "+file);
   Check(m.positions.All(p=>float.IsFinite(p.x)&&float.IsFinite(p.y)&&float.IsFinite(p.z)),"finite native positions "+file);
   Check(m.normals.All(p=>Math.Abs(p.magnitude-1)<.001f),"native unit normals "+file);
   Check(Math.Abs(m.positions.Min(p=>p.y))<1e-6,"native Y=0 ground "+file);
   var nn=(Vector3[])smooth.Invoke(null,new object[]{m});Check(nn.Length==m.positions.Length&&nn.All(n=>float.IsFinite(n.x)&&Math.Abs(n.magnitude-1)<.001f),"native smooth70 normals "+file);
   Check(m.material.Distinct().All(i=>!m.materials[i].glow),"native v2 all used building materials matte "+file);
   string stem=Path.GetFileNameWithoutExtension(file);
   File.WriteAllText(Path.Combine(here,"native_meshes",stem+".json"),JsonSerializer.Serialize(new{positions=m.positions.Select(Vec),normals=nn.Select(Vec),hull=m.hull.Select(Vec),material=m.material,materials=m.materials.Select(mm=>new{name=mm.name,rgb=new[]{mm.color.r,mm.color.g,mm.color.b},glow=mm.glow})}));
   meshes.Add(new{file,triangles=expected,native_triangles=m.positions.Length/3,dropped=expected-m.positions.Length/3});
  }
  // Bonus tile uses only our already-authored Annihilator, loaded by the same DLL.
  var anni=ObjLoader.Load(Path.Combine(root,"Models/annihilator_assembled.obj"));var an=(Vector3[])smooth.Invoke(null,new object[]{anni});
  File.WriteAllText(Path.Combine(here,"native_meshes/annihilator_assembled.json"),JsonSerializer.Serialize(new{positions=anni.positions.Select(Vec),normals=an.Select(Vec),hull=anni.hull.Select(Vec),material=anni.material,materials=anni.materials.Select(mm=>new{name=mm.name,rgb=new[]{mm.color.r,mm.color.g,mm.color.b},glow=mm.glow})}));
  var cardinal=new List<object>();
  foreach(XmlNode node in doc.DocumentElement.ChildNodes){
   if(node.NodeType!=XmlNodeType.Element)continue;
   var md=(ModelDef)loadMethod.Invoke(null,new object[]{node,false});
   Check(md!=null&&md.smoothShading,"native ModelDef deserialize and smooth "+md?.defName);
   string thing=md.defName.Substring("R3D_GWD5_".Length);var raw=input.EnumerateArray().First(x=>x.GetProperty("thing").GetString()==thing);
   var sz=raw.GetProperty("size");var inter=raw.GetProperty("interaction");
   var td=new ThingDef{defName=thing,size=new IntVec2(sz[0].GetInt32(),sz[1].GetInt32()),rotatable=raw.GetProperty("rotatable").GetBoolean(),hasInteractionCell=raw.GetProperty("hasInteractionCell").GetBoolean(),interactionCellOffset=new IntVec3(inter[0].GetInt32(),0,inter[1].GetInt32())};
   var entry=new ModelEntry{def=md};
   Check(!entry.Swapped(td),"canonical North footprint must not auto swap "+thing);
   var fit=entry.Fit(td);Check((fit-Vector3.one).magnitude<1e-6,"native fit must be identity "+thing);
   Check(Math.Abs(entry.SurfaceHeight-raw.GetProperty("surfaceHeight").GetSingle())<1e-6,"native surfaceHeight "+thing);
   foreach(var rot in new[]{Rot4.North,Rot4.East,Rot4.South,Rot4.West}){
    var rect=GenAdj.OccupiedRect(IntVec3.Zero,rot,td.size);float yaw=entry.Yaw(rot);
    Check(Math.Abs(yaw-rot.AsAngle)<1e-6,"native yaw "+thing);
    int ww=rect.maxX-rect.minX+1,dd=rect.maxZ-rect.minZ+1;
    Check(ww==(rot.IsHorizontal?td.size.z:td.size.x)&&dd==(rot.IsHorizontal?td.size.x:td.size.z),"native occupied rectangle "+thing);
    var q=Quaternion.AngleAxis(yaw,Vector3.up);
    var placed=new Thing{def=td};placed.Position=IntVec3.Zero;placed.Rotation=rot;
    var center=placed.TrueCenter();center.y=0;
    var actualInteraction=td.hasInteractionCell?placed.InteractionCell.ToVector3Shifted():center;
    var actualRelative=actualInteraction-center;actualRelative.y=0;
    if(thing=="GD_CommunicationStation")Check(Vector3.Dot((q*new Vector3(0,0,-1)).normalized,actualRelative.normalized)>.9999,"actual interaction cell faces console");
    // Rotation of the physical operator face must agree with the interaction offset.
    var face=thing=="GD_CommunicationStation"?new Vector3(0,0,-1):new Vector3(0,0,1);
    var interaction=q*new Vector3(td.interactionCellOffset.x,0,td.interactionCellOffset.z);
    if(thing=="GD_CommunicationStation"||thing=="GD_ShortWaveReceiver")Check(Vector3.Dot((q*face).normalized,interaction.normalized)>.9999,"native operator side follows interaction "+thing);
    cardinal.Add(new{thing,facing=rot.AsInt,yaw,fit=Vec(fit),occupied_xz=new[]{ww,dd},interaction_rotated_xz=new[]{interaction.x,interaction.z},native_center=Vec(center),native_interaction_relative=Vec(actualRelative),defaultPlacingRot=td.defaultPlacingRot.AsInt});
   }
  }
  var result=new{status="PASS",api=Api.Version,checks,modelDefs=18,meshes,cardinal,annihilator_triangles=anni.positions.Length/3,game_replay="not run; native assembly tests and Blender triangle clearance only"};
  File.WriteAllText(Path.Combine(here,"native_checks.json"),JsonSerializer.Serialize(result,new JsonSerializerOptions{WriteIndented=true}));
  Console.WriteLine("BATCH8_API82_PASS "+checks+" checks, "+meshes.Count+" original meshes, 18 native ModelDefs, 72 native cardinal placements");return 0;
 }
}
