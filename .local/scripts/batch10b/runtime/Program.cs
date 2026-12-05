using System;
using System.IO;
using System.Linq;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Text.Json;
using System.Xml.Linq;

class Program
{
    static readonly string Here=".local/scripts/batch10b";
    static int Main()
    {
        AssemblyLoadContext.Default.Resolving += (ctx,name) => {
            foreach(string dir in new[]{"/mnt/h/Steam/steamapps/common/RimWorld",
                "/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/1.7/Assemblies"}) {
                string file=Path.Combine(dir,name.Name+".dll");
                if(File.Exists(file))return ctx.LoadFromAssemblyPath(file);
            }
            return null;
        };
        return Run();
    }
    [MethodImpl(MethodImplOptions.NoInlining)]
    static int Run()
    {
        int checks=0;
        void Check(bool condition,string label) {if(!condition)throw new Exception(label);checks++;}
        Check(IsoRim.Api.Version==82,"installed Api82");
        var dll=typeof(IsoRim.Api).Assembly;
        var size=typeof(IsoRim.Animals).GetMethod("SizeOf",BindingFlags.Static|BindingFlags.NonPublic);
        var pawn=(Verse.Pawn)RuntimeHelpers.GetUninitializedObject(typeof(Verse.Pawn));
        Check(Math.Abs((float)size.Invoke(null,new object[]{pawn})-1f)<1e-7,"native fully formed scale multiplier 1");
        foreach(string name in new[]{"scale","mechParts","factionMaterials","thingDef","smoothShading","layFlat"})
            Check(typeof(IsoRim.ModelDef).GetField(name)!=null,"real schema "+name);
        foreach(string name in new[]{"model","motion","pivot","parent","weapon","beat","swing"})
            Check(typeof(IsoRim.MechPart).GetField(name)!=null,"real part schema "+name);
        var defs=XDocument.Load(Here+"/GWD5_Expanded_Models_10b.xml");
        var patches=XDocument.Load(Here+"/GWD5_Expanded_Patches_10b.xml");
        var defNames=defs.Root.Elements().Select(x=>x.Element("defName").Value).ToArray();
        Check(defNames.Length==5&&defNames.Distinct().Count()==5,"five unique definitions");
        var things=patches.Descendants("thingDef").Select(x=>x.Value).ToArray();
        Check(things.Length==5&&things.Distinct().Count()==5,"five unique bindings");
        foreach(var d in defs.Root.Elements())
            Check(float.Parse(d.Element("scale").Value,System.Globalization.CultureInfo.InvariantCulture)==1,"geometry authored in world cells");
        var march=defs.Root.Elements().Single(x=>x.Element("defName").Value.EndsWith("_March"));
        Check(march.Descendants("li").Any(x=>x.Element("motion")?.Value=="weapon"&&x.Element("weapon")?.Value=="QCWF_MarchingDestroyerCannon"),"native weapon slot claims March primary and suppresses fallback gun card");
        var files=Directory.GetFiles("Models","exp_*.obj").Where(x=>new[]{"exp_ergate","exp_march","exp_tyrant"}.Any(p=>Path.GetFileName(x).StartsWith(p))).OrderBy(x=>x).ToArray();
        var expected=JsonDocument.Parse(File.ReadAllText(Here+"/build_stats.json"));
        var results=new List<object>();var loaded=new Dictionary<string,IsoRim.Model>();
        foreach(string path in files) {
            string stem=Path.GetFileNameWithoutExtension(path);
            var model=IsoRim.ObjLoader.Load(Path.GetFullPath(path));
            Check(model!=null&&model.positions.Length>0,"native loader "+stem);
            int triangles=model.positions.Length/3;
            Check(triangles==expected.RootElement.GetProperty(stem).GetProperty("triangles").GetInt32(),"zero triangles dropped "+stem);
            Check(model.positions.All(v=>float.IsFinite(v.x)&&float.IsFinite(v.y)&&float.IsFinite(v.z)),"finite loaded positions "+stem);
            Check(model.normals.All(v=>float.IsFinite(v.x)&&float.IsFinite(v.y)&&float.IsFinite(v.z)&&Math.Abs(v.magnitude-1)<.001f),"finite native unit normals "+stem);
            double signedVolume=0;
            for(int i=0;i<model.positions.Length;i+=3) {
                var a=model.positions[i];var b=model.positions[i+1];var c=model.positions[i+2];
                var cross=UnityEngine.Vector3.Cross(b-a,c-a);
                Check(UnityEngine.Vector3.Dot(cross,model.normals[i])>0,"native normal agrees with loaded outward winding "+stem);
                signedVolume+=UnityEngine.Vector3.Dot(a,UnityEngine.Vector3.Cross(b,c))/6.0;
            }
            Check(signedVolume>0,"native outward volume "+stem);
            Check(model.hull.All(v=>float.IsFinite(v.x)&&float.IsFinite(v.y)&&float.IsFinite(v.z)),"finite native outline hull "+stem);
            Check(model.positions.Min(v=>v.y)>=-1e-6f,"ground clearance "+stem);
            Check(!model.materials.Any(m=>m.glow),"zero emissive clutter "+stem);
            string family=new[]{"exp_ergate","exp_march","exp_tyrant"}.Single(p=>stem.StartsWith(p));
            var colors=new List<string>{family+"_faction"};
            var marked=IsoRim.ObjLoader.Marked(model,colors,out var baseColor);
            int paint=marked==null?0:marked.tinted.Count(x=>x);
            if(paint>0)Check(Math.Abs(baseColor.r-236f/255)<.002&&Math.Abs(baseColor.b-228f/255)<.002,"faction paint matches ivory "+stem);
            var aged=IsoRim.ObjLoader.Weathered(model,default,colors);
            Check(aged!=null&&aged.positions.Length==model.positions.Length,"native ancient geometry "+stem);
            results.Add(new {file=path,triangles,dropped=0,paintCorners=paint,finite=true,unitNormals=true,signedVolume,minHeight=model.positions.Min(v=>v.y)});
            loaded[stem]=model;
        }
        int expectedFiles=defs.Descendants("model").Select(x=>x.Value).Distinct().Count();
        Check(files.Length==expectedFiles,"all referenced Batch10B OBJ files");
        var bounds=new Dictionary<string,object>();
        foreach(string fam in new[]{"exp_ergate","exp_march","exp_tyrant"}) {
            using var mf=JsonDocument.Parse(File.ReadAllText(Here+"/manifest_"+fam+".json"));
            var root=mf.RootElement;
            var paths=new[]{root.GetProperty("body").GetString()}.Concat(root.GetProperty("parts").EnumerateArray().Select(p=>p.GetProperty("model").GetString()));
            var vv=paths.SelectMany(p=>loaded[Path.GetFileNameWithoutExtension(p)].positions).ToArray();
            var dims=new[]{vv.Max(v=>v.x)-vv.Min(v=>v.x),vv.Max(v=>v.z)-vv.Min(v=>v.z),vv.Max(v=>v.y)-vv.Min(v=>v.y)};
            float w=fam=="exp_ergate"?2.5f:fam=="exp_march"?4:4.2f;
            float l=fam=="exp_ergate"?3.8f:fam=="exp_march"?5.2f:5.4f;
            if(root.TryGetProperty("target_world_footprint",out var target)) {w=target[0].GetSingle();l=target[1].GetSingle();}
            Check(Math.Abs(dims[0]-w)<.0001&&Math.Abs(dims[1]-l)<.0001,"exact world cell bounds "+fam);
            bounds[fam]=dims;
        }
        string output=JsonSerializer.Serialize(new {api=IsoRim.Api.Version,installedAssembly=dll.Location,
            assemblySha256=Convert.ToHexString(System.Security.Cryptography.SHA256.HashData(File.ReadAllBytes(dll.Location))),
            checks,loaded=files.Length,droppedTriangles=0,nativeFullyFormedSize=1,bounds_WLH=bounds,files=results},new JsonSerializerOptions{WriteIndented=true});
        File.WriteAllText(Here+"/api82_results.json",output);
        Console.WriteLine("BATCH10B_API82_PASS "+checks+" checks; "+files.Length+" actual ObjLoader.Load calls; zero dropped triangles");
        return 0;
    }
}
