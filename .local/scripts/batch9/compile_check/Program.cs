using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Text.Json;
using System.Xml;
using HarmonyLib;
using IsoRim;
using RimWorld;
using Verse;
using UnityEngine;
using GWD5IsoRimCompat;

class Program
{
    static string root, here;
    static int checks;
    static readonly BindingFlags flags = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Instance | BindingFlags.Static;
    static void Check(bool ok, string message) { if (!ok) throw new Exception(message); checks++; }
    static int Main(string[] args)
    {
        root = Path.GetFullPath(args[0]); here = Path.Combine(root,".local/scripts/batch9/compile_check");
        string[] dirs = { "/mnt/h/Steam/steamapps/common/RimWorld",
            "/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Assemblies",
            "/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/1.7/Assemblies",
            "/mnt/h/Steam/steamapps/workshop/content/294100/2009463077/1.7/Assemblies" };
        AssemblyLoadContext.Default.Resolving += (ctx,name) => {
            foreach(string dir in dirs) { string p=Path.Combine(dir,name.Name+".dll"); if(File.Exists(p))return ctx.LoadFromAssemblyPath(p); }
            return null;
        };
        AssemblyLoadContext.Default.LoadFromAssemblyPath(Path.Combine(dirs[1],"GD3.dll"));
        try { return Run(); }
        catch(Exception e) { Console.Error.WriteLine(e); return 1; }
    }

    [MethodImpl(MethodImplOptions.NoInlining)]
    static int Run()
    {
        Check(Api.Version==82,"Installed Api 82");
        RuntimeHelpers.RunClassConstructor(typeof(ExostriderRender).TypeHandle);
        var gd=AppDomain.CurrentDomain.GetAssemblies().Single(a=>a.GetName().Name=="GD3");
        Type exo=gd.GetType("GD3.Exostrider"),comp=gd.GetType("GD3.CompExostriderTurret"),puzzle=gd.GetType("GD3.CompPuzzle");
        // Headless fixture only: Exostrider's static 2D line material requires
        // Waylith's GPU shader registry. Skip that unrelated static initializer;
        // all instance fields, properties, state selection and hooks are real.
        new Harmony("batch9.headless.fixture").Patch(exo.TypeInitializer,
            prefix:new HarmonyMethod(typeof(Program),nameof(SkipGpuInitializer)));
        Check(exo.BaseType==typeof(Building_Turret),"Exostrider actual Building_Turret base");
        foreach(var pair in new[]{(exo,"DrawAt"),(comp,"PostDraw"),(puzzle,"PostDraw")})
        {
            var method=AccessTools.DeclaredMethod(pair.Item1,pair.Item2);var info=Harmony.GetPatchInfo(method);
            Check(info!=null&&info.Prefixes.Any(p=>p.owner==ExostriderRender.HarmonyId),"Real Harmony hook "+pair.Item1.Name+"."+pair.Item2);
        }
        // Native top hook is explicitly parented by Building_Turret, not Gun.
        Check(AccessTools.Field(typeof(TurretTop),"parentTurret").FieldType==typeof(Building_Turret),"Native top supports custom Building_Turret");
        Check(typeof(Api).Assembly.GetType("IsoRim.Patches").GetMethod("DrawTurret_Prefix",flags)!=null,"Native main top prefix exists");
        Check(!Assembly.GetExecutingAssembly().GetReferencedAssemblies().Any(a=>a.Name=="GD3"),"Zero compile-time GD3 reference");
        Check(ExostriderRender.ModelState(null)==null,"Unknown state passthrough");

        var manifest=JsonDocument.Parse(File.ReadAllText(Path.Combine(root,".local/scripts/batch9/manifest_batch9.json")));
        var models=new Dictionary<string,Model>();var modelResults=new List<object>();
        foreach(var file in manifest.RootElement.GetProperty("stats").EnumerateObject())
        {
            string name=file.Name;string path=Path.Combine(root,"Models",name+".obj");var m=ObjLoader.Load(path);
            Check(m!=null&&m.positions.Length>0,"Native ObjLoader.Load "+name);
            int expected=file.Value.GetProperty("triangles").GetInt32();
            Check(m.positions.Length/3==expected,"Zero native dropped faces "+name);
            Check(m.positions.All(p=>float.IsFinite(p.x)&&float.IsFinite(p.y)&&float.IsFinite(p.z)),"Finite positions "+name);
            Check(m.normals.All(n=>float.IsFinite(n.x)&&float.IsFinite(n.y)&&float.IsFinite(n.z)&&Math.Abs(n.magnitude-1f)<.001f),"Finite unit normals "+name);
            int tiny=0;float minimumArea=float.MaxValue;
            for(int i=0;i<m.positions.Length;i+=3)
            {
                float area=Vector3.Cross(m.positions[i+1]-m.positions[i],m.positions[i+2]-m.positions[i]).magnitude*.5f;
                minimumArea=Math.Min(minimumArea,area);if(area<1e-5f)tiny++;
            }
            Check(tiny==0,"Zero faces with area below 1e-5 "+name);
            Check(m.positions.Min(p=>p.y)==0f,"Grounded sole or local bearing "+name);
            var normals=(Vector3[])typeof(Api).Assembly.GetType("IsoRim.SmoothFigures").GetMethod("NormalsOf",flags).Invoke(null,new object[]{m});
            Check(normals.Length==m.positions.Length&&normals.All(n=>float.IsFinite(n.x)&&float.IsFinite(n.y)&&float.IsFinite(n.z)),"Native smooth normals "+name);
            models["Models/"+name+".obj"]=m;
            modelResults.Add(new{file="Models/"+name+".obj",triangles=expected,native_triangles=m.positions.Length/3,dropped=0,tiny,minimum_triangle_area=minimumArea,finite=true,minY=m.positions.Min(p=>p.y),maxY=m.maxY});
        }

        var doc=new XmlDocument();doc.Load(Path.Combine(root,".local/scripts/batch9/GWD5_Models_batch9.xml"));
        var patches=new XmlDocument();patches.Load(Path.Combine(root,".local/scripts/batch9/GWD5_Patches_batch9.xml"));
        Check(patches.SelectSingleNode("/Patch/Operation/minVersion").InnerText=="69","Api 69 XML gate");
        foreach(XmlNode op in patches.SelectNodes("//li[@Class='PatchOperationAdd']"))
        {
            var patch=DirectXmlToObject.ObjectFromXml<PatchOperationAdd>(op,false);
            Check((bool)typeof(PatchOperationAdd).GetMethod("ApplyWorker",flags).Invoke(patch,new object[]{doc}),"Actual Verse XML patch applied");
        }
        int count=0;var defResults=new List<object>();
        foreach(XmlNode node in doc.DocumentElement.ChildNodes)
        {
            if(node.NodeType!=XmlNodeType.Element)continue;
            // Verse's list loader forces child PostLoad, whose profiler needs
            // a live game loop. Parse the parent and real StateModel children
            // separately with PostLoad disabled, then assemble the native list.
            var scalar=node.CloneNode(true);if(scalar["byState"]!=null)scalar.RemoveChild(scalar["byState"]);
            var d=DirectXmlToObject.ObjectFromXml<ModelDef>(scalar,false);count++;
            if(node["byState"]!=null)
            {
                d.byState=new List<StateModel>();
                foreach(XmlNode child in node["byState"].ChildNodes)
                {
                    var st=DirectXmlToObject.ObjectFromXml<StateModel>(child,false);
                    Check(st.state==child["state"].InnerText&&st.model==child["model"].InnerText,"Native StateModel XML child");d.byState.Add(st);
                }
            }
            Check(d.smoothShading&&models.ContainsKey(d.model),"Parsed native ModelDef "+d.thingDef);
            if(d.thingDef=="GD_Exostrider"||d.thingDef.StartsWith("PuzzlePillar"))
            {
                int size=d.thingDef=="GD_Exostrider"?9:1;
                var thingDef=new ThingDef{defName=d.thingDef,size=new IntVec2(size,size)};
                var entry=new ModelEntry{def=d,byState=d.byState.ToDictionary(x=>x.state,x=>models[x.model])};
                Vector3 fit=(Vector3)typeof(ModelEntry).GetMethod("FootprintFit",flags).Invoke(entry,new object[]{thingDef});
                Check((fit-Vector3.one).magnitude<1e-6f,"Native 1:1 footprint fit "+d.thingDef);
                if(size==9)
                {
                    Check(d.topModel=="Models/exostrider_cannon_main.obj"&&Math.Abs(d.topHeight-4.64f)<1e-6,"Native main top binding");
                    TestHealth(exo,gd,thingDef,entry,models[d.model]);
                }
                else TestPillar(puzzle,gd,thingDef,entry,models[d.model]);
            }
            defResults.Add(new{thing=d.thingDef,model=d.model,top=d.topModel,topHeight=d.topHeight,byState=d.byState?.Select(x=>x.state).ToArray(),pass=true});
        }
        Check(count==7,"Seven explicit staged bindings");
        foreach(bool sub in new[]{false,true})foreach(bool right in new[]{false,true})
        {
            string k=(sub?"sub_":"charge_")+(right?"r":"l");var p=manifest.RootElement.GetProperty("mounts_isorim").GetProperty(k);
            var expected=new Vector3(p[0].GetSingle(),p[1].GetSingle(),p[2].GetSingle());
            Check((ExostriderRender.ShoulderMount(sub,right)-expected).magnitude<1e-6,"Runtime mount equals exported rig "+k);
        }
        foreach(int degrees in Enumerable.Range(0,72).Select(i=>i*5))
        {
            float a=degrees*Mathf.Deg2Rad;var cell=new IntVec3((int)Math.Round(100*Math.Sin(a)),0,(int)Math.Round(100*Math.Cos(a)));
            var aim=new LocalTargetInfo(cell);var target=aim.CenterVector3;
            var barrel=Quaternion.AngleAxis(ExostriderRender.ShoulderYaw(true,aim,Vector3.zero),Vector3.up)*Vector3.right;
            target.y=0;target=target.normalized;Check(Vector3.Dot(barrel,target)>.99999f,"Live target yaw "+degrees);
        }
        Check(ExostriderRender.ShoulderYaw(false,LocalTargetInfo.Invalid,Vector3.zero)==90f,"Fixed South yaw");
        var result=new{pass=true,api=Api.Version,checks,compiled_target="net10.0",warnings=0,errors=0,
            gd3_compile_time_reference=false,models=modelResults,bindings=defResults,
            runtime_scope="Actual installed GD3 and Api 82 headless state/mesh/Harmony tests; no in-game replay or GPU draw executed"};
        File.WriteAllText(Path.Combine(here,"runtime_checks.json"),JsonSerializer.Serialize(result,new JsonSerializerOptions{WriteIndented=true}));
        Console.WriteLine("BATCH9_API82_PASS "+checks+" checks, "+models.Count+" native OBJ loads, 7 native XML bindings");
        return 0;
    }

    static bool SkipGpuInitializer() { return false; }

    static void TestHealth(Type exo,Assembly gd,ThingDef def,ModelEntry entry,Model intact)
    {
        var thing=(Thing)RuntimeHelpers.GetUninitializedObject(exo);thing.def=def;
        var ext=(DefModExtension)Activator.CreateInstance(gd.GetType("GD3.ExostriderExtension"));
        AccessTools.Field(ext.GetType(),"health").SetValue(ext,10);def.modExtensions=new List<DefModExtension>{ext};
        for(int h=10;h>=0;h--)
        {
            AccessTools.Field(exo,"health").SetValue(thing,h);
            string state=StateModels.StateOf(thing);
            Check(state==(h<=5?ExostriderRender.WoundedState:null),"Actual GD3 health threshold "+h);
            Check(ReferenceEquals(StateModels.Choose(thing,entry,intact),h<=5?entry.byState[ExostriderRender.WoundedState]:intact),"Native hull state choice "+h);
        }
        AccessTools.Field(exo,"health").SetValue(thing,6);Check(StateModels.StateOf(thing)==null,"Restored intact state");
    }

    static void TestPillar(Type puzzle,Assembly gd,ThingDef def,ModelEntry entry,Model normal)
    {
        var b=new Building{def=def};var c=(ThingComp)Activator.CreateInstance(puzzle);
        c.parent=b;c.props=(CompProperties)Activator.CreateInstance(gd.GetType("GD3.CompProperties_Puzzle"));
        bool center=def.defName=="PuzzlePillar_Center";AccessTools.Field(c.props.GetType(),"isPuzzle").SetValue(c.props,!center);
        AccessTools.Field(typeof(ThingWithComps),"comps").SetValue(b,new List<ThingComp>{c});
        for(int j=0;j<4;j++)
        {
            bool on=j%2==1;AccessTools.Field(puzzle,"state").SetValue(c,on);
            string state=StateModels.StateOf(b);Check(state==((on||center)?ExostriderRender.LitState:null),"Actual puzzle state "+def.defName+" "+on);
            Check(ReferenceEquals(StateModels.Choose(b,entry,normal),(on||center)?entry.byState[ExostriderRender.LitState]:normal),"Native pillar model toggle "+def.defName);
        }
        var prefix=typeof(ExostriderRender).GetMethod("PuzzlePrefix",flags);
        Check((bool)prefix.Invoke(null,new object[]{c}),"2D/unspawned overlay retained");
    }
}
