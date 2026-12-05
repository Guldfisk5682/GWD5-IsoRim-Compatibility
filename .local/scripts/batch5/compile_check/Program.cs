using System;
using System.IO;
using System.Linq;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Text.Json;
using System.Collections.Generic;

class Program
{
    static string[] dirs = {
        "/mnt/h/Steam/steamapps/common/RimWorld",
        "/mnt/h/Steam/steamapps/workshop/content/294100/2009463077/1.7/Assemblies",
        "/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/1.7/Assemblies",
        "/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Assemblies" };
    static int Main()
    {
        AssemblyLoadContext.Default.Resolving += (ctx,name) => {
            foreach (string dir in dirs) {
                string path=Path.Combine(dir,name.Name+".dll");
                if (File.Exists(path)) return ctx.LoadFromAssemblyPath(path);
            }
            return null;
        };
        AssemblyLoadContext.Default.LoadFromAssemblyPath(Path.Combine(dirs[3],"GD3.dll"));
        return Run();
    }
    [MethodImpl(MethodImplOptions.NoInlining)]
    static int Run()
    {
        int checks=0;
        void Check(bool condition,string name) { if(!condition) throw new Exception(name);checks++; }
        Check(IsoRim.Api.Version==82,"installed Api 82");
        Type render=typeof(GWD5IsoRimCompat.AnnihilatorRender);
        RuntimeHelpers.RunClassConstructor(render.TypeHandle);
        Check(HarmonyLib.Harmony.GetPatchInfo(typeof(IsoRim.Mechs).GetMethod("Draw")).Prefixes.Any(p=>p.owner=="guldfisk.GWD5IsoRimCompat.annihilator"),"actual Harmony warmup installed");
        var drawerType=typeof(IsoRim.Api).Assembly.GetType("IsoRim.FigureDrawers");
        var count=drawerType.GetField("Count",BindingFlags.Static|BindingFlags.Public|BindingFlags.NonPublic);
        Check((int)count.GetValue(null)>0,"public figure drawer registered");
        string[] expectedHooks={"pawnType","turretType","damagedProperty","destroyedProperty","propsProperty","drawOffsetField","animationField","gunField","rotationField","angleOffsetField","groupField","smoothField","texturedField"};
        foreach(string hook in expectedHooks) Check(render.GetField(hook,BindingFlags.Static|BindingFlags.NonPublic).GetValue(null)!=null,"real reflected hook "+hook);
        foreach(var rot in new[]{Verse.Rot4.North,Verse.Rot4.East,Verse.Rot4.South,Verse.Rot4.West})
            Check(GWD5IsoRimCompat.AnnihilatorRender.HullYaw(rot)==0,"North art independent of fixed East");
        foreach(float aim in new[]{0f,45f,90f,180f,270f}) {
            float yaw=GWD5IsoRimCompat.AnnihilatorRender.TurretYaw(aim-90,-90);
            var direction=UnityEngine.Quaternion.AngleAxis(yaw,UnityEngine.Vector3.up)*UnityEngine.Vector3.forward;
            Check(Math.Abs(direction.x-(float)Math.Sin(aim*Math.PI/180))<1e-5,"turret east/north convention");
            Check(Math.Abs(direction.z-(float)Math.Cos(aim*Math.PI/180))<1e-5,"turret north/east convention");
        }
        // Boundary continuity across the real GWD5 animation sequence.
        string[] names={"Annihilator_Jump","Annihilator_Jumping","Annihilator_ReadySuspend","Annihilator_Suspending","Annihilator_ResetPosture","Annihilator_Ambient"};
        float last=0;
        foreach(string name in names) {
            for(int tick=0;tick<=120;tick++) {
                float air=name=="Annihilator_Suspending"?1:0;
                var p=GWD5IsoRimCompat.AnnihilatorRender.EvaluatePose(name,tick,121,air>0,air,0);
                Check(p.Tuck>=0&&p.Tuck<=1&&float.IsFinite(p.HullLift),"finite bounded animation "+name);
                if(tick>0) Check(Math.Abs(p.HullLift-last)<.05,"smooth hull interpolation "+name);
                last=p.HullLift;
            }
        }
        // Exact axle centres remain fixed for every leg throughout the full
        // continuous fold, in the same native matrices used by the renderer.
        var pivotField=render.GetField("Pivots",BindingFlags.Static|BindingFlags.NonPublic);
        var pivots=(UnityEngine.Vector3[])pivotField.GetValue(null);
        for(int leg=0;leg<6;leg++)for(int step=0;step<=20;step++) {
            var placed=GWD5IsoRimCompat.AnnihilatorRender.LegPose(leg,step/20f).MultiplyPoint3x4(pivots[leg]);
            Check((placed-pivots[leg]).magnitude<.00001f,"invariant bearing centre "+leg);
        }
        var results=new List<object>();
        var files=Directory.GetFiles("Models","annihilator*.obj").Concat(Directory.GetFiles("Models","turret_annihilator*.obj")).OrderBy(x=>x).ToArray();
        Check(files.Length==38,"38 explicit player/ancient kit OBJ files");
        using var manifest=JsonDocument.Parse(File.ReadAllText(".local/scripts/batch5/manifest_batch5.json"));
        var axes=(UnityEngine.Vector3[])render.GetField("FoldAxes",BindingFlags.Static|BindingFlags.NonPublic).GetValue(null);
        var mounts=(UnityEngine.Vector3[])render.GetField("Mounts",BindingFlags.Static|BindingFlags.NonPublic).GetValue(null);
        var folds=(float[])render.GetField("FoldDegrees",BindingFlags.Static|BindingFlags.NonPublic).GetValue(null);
        string[] legKeys={"lf","rf","lm","rm","lh","rh"};
        UnityEngine.Vector3 VectorFrom(JsonElement e) => new UnityEngine.Vector3(e[0].GetSingle(),e[1].GetSingle(),e[2].GetSingle());
        for(int i=0;i<6;i++) {
            Check((pivots[i]-VectorFrom(manifest.RootElement.GetProperty("pivots_isorim").GetProperty(legKeys[i]))).magnitude<.000001f,"compiled pivot equals exported rig "+legKeys[i]);
            Check((axes[i]-VectorFrom(manifest.RootElement.GetProperty("fold_axes_isorim").GetProperty(legKeys[i]))).magnitude<.000001f,"compiled radial fold axis equals exported rig "+legKeys[i]);
            Check(Math.Abs(folds[i]-manifest.RootElement.GetProperty("fold_angles").GetProperty(legKeys[i]).GetSingle())<.000001f,"compiled fold angle equals exported rig "+legKeys[i]);
        }
        for(int i=0;i<4;i++)
            Check((mounts[i]-VectorFrom(manifest.RootElement.GetProperty("turret_mounts_isorim").GetProperty(new[]{"lf","rf","lh","rh"}[i]))).magnitude<.000001f,"compiled turret remains on preserved deck "+i);
        foreach(string path in files) {
            var m=IsoRim.ObjLoader.Load(Path.GetFullPath(path));
            Check(m!=null&&m.positions.Length>0&&m.positions.Length%3==0,"native OBJ load "+path);
            string stem=Path.GetFileNameWithoutExtension(path);
            string key=stem.EndsWith("_ancient")?stem.Substring(0,stem.Length-8):stem;
            int expected=manifest.RootElement.GetProperty("stats").GetProperty(key).GetProperty("triangles").GetInt32();
            Check(m.positions.Length/3==expected,"native loader drops zero triangles "+path);
            Check(m.positions.All(p=>float.IsFinite(p.x)&&float.IsFinite(p.y)&&float.IsFinite(p.z)),"native coordinates finite");
            Check(m.normals.All(n=>Math.Abs(n.magnitude-1f)<.001),"native unit normals");
            if(key=="annihilator_torso_dmg" || key=="annihilator_corpse") {
                Check(m.materials.Any(x=>x.texture=="Annihilator/Torso/Torso_Damaged"),"native GWD5 corrosion content path");
                Check(m.uvs.All(uv=>uv.x>=370f/1024-.00001f && uv.x<=466f/1024+.00001f && uv.y>=1-652f/1024-.00001f && uv.y<=1-556f/1024+.00001f),"UVs inside verified opaque crop");
            }
            if(stem=="annihilator_assembled") {
                var bounds=manifest.RootElement.GetProperty("stats").GetProperty(key).GetProperty("bounds_blender").GetProperty("y_north");
                Check(Math.Abs(m.maxZ-bounds[1].GetSingle())<.001&&Math.Abs(m.minZ-bounds[0].GetSingle())<.001,"native North prow and South feet");
            }
            if(stem.StartsWith("annihilator_leg_")&&!stem.Contains("_dmg")&&!stem.Contains("_ancient")) {
                string keyLeg=stem.Substring(stem.Length-2);
                int index=Array.IndexOf(new[]{"lf","rf","lm","rm","lh","rh"},keyLeg);
                Check(m.positions.Min(p=>p.y)==0,"grounded soles "+keyLeg);
                var sole=m.positions.Where(p=>p.y<.000001f).ToArray();
                float soleZ=(sole.Min(p=>p.z)+sole.Max(p=>p.z))*.5f;
                if(keyLeg[1]=='m') Check(Math.Abs(soleZ-pivots[index].z)<.03f,"middle sole is laterally below hip "+keyLeg);
                if(keyLeg[1]=='h') Check(soleZ-pivots[index].z>.8f,"hind sole braces rearward "+keyLeg);
                var folded=GWD5IsoRimCompat.AnnihilatorRender.LegPose(index,1);
                Check(m.positions.Where(p=>p.y<.001f).All(p=>folded.MultiplyPoint3x4(p).y>.3f),"folded soles lift "+keyLeg);
            }
            if(stem=="annihilator_assembled_ancient") {
                int glow=Array.FindIndex(m.materials,x=>x.name=="glow_energy");
                Check(glow>=0&&m.materials[glow].glow,"native unlit energy material");
                Check(Math.Abs(m.materials[glow].color.r-56f/255)<.002f&&Math.Abs(m.materials[glow].color.g-216f/255)<.002f&&Math.Abs(m.materials[glow].color.b-238f/255)<.002f,"Ancient live muted cyan palette");
            }
            if(key=="annihilator_corpse") {
                int dead=Array.FindIndex(m.materials,x=>x.name=="glow_dead");
                Check(dead>=0&&m.material.Any(i=>i==dead)&&m.materials[dead].color.r>.6f&&m.materials[dead].color.g<.2f,"ruin uses subdued red dead-leg indicators");
            }
            results.Add(new{file=path,triangles=m.positions.Length/3});
        }
        var refs=Assembly.GetExecutingAssembly().GetReferencedAssemblies().Select(a=>a.Name).ToArray();
        Check(!refs.Contains("GD3"),"no hard compile-time GD3 dependency");
        string target=typeof(Verse.Pawn).Assembly.GetCustomAttribute<System.Runtime.Versioning.TargetFrameworkAttribute>()?.FrameworkName;
        var result=new{status="PASS",checks,api=IsoRim.Api.Version,installed_game_target=target,
            compiled_target="net10.0",net472="INCOMPATIBLE with installed net10 reference assemblies",files=results,
            live_in_game_replay="NOT RUN; headless native assembly/mesh and hook checks only"};
        File.WriteAllText(".local/scripts/batch5/compile_check/runtime_checks.json",JsonSerializer.Serialize(result,new JsonSerializerOptions{WriteIndented=true}));
        Console.WriteLine("BATCH5_RUNTIME_PASS "+checks+" checks, "+files.Length+" native-loaded meshes; game "+target);
        return 0;
    }
}
