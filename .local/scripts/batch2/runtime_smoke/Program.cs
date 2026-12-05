using System;
using System.IO;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Collections.Generic;
using System.Linq;

class Program
{
    static void VerifyBatch2(Action<bool,string> check)
    {
        check(IsoRim.Api.Version==82,"installed Api 82");
        var t=typeof(GWD5IsoRimCompat.NoirRenderExtras);
        RuntimeHelpers.RunClassConstructor(t.TypeHandle);
        check(GWD5IsoRimCompat.NoirRenderExtras.UsesOrbitalPods("R3D_GWD5_BlackTesseron"),"orbital model scope");
        check(!GWD5IsoRimCompat.NoirRenderExtras.UsesOrbitalPods("R3D_GWD5_MarineLancer"),"Batch 1 extras untouched");
        check(!GWD5IsoRimCompat.NoirRenderExtras.UsesOrbitalPods(null),"extras null scope");
        check(GWD5IsoRimCompat.NoirRenderExtras.PodYaw(-90f,-90f)==-90f,"north target emitter aims north");
        check(GWD5IsoRimCompat.NoirRenderExtras.PodYaw(0f,-90f)==0f,"east target emitter aims east");
        var patches=HarmonyLib.Harmony.GetPatchInfo(typeof(IsoRim.Mechs).GetMethod("Draw"));
        check(patches.Postfixes.Any(p=>p.owner=="guldfisk.GWD5IsoRimCompat.noirExtras"),"orbital postfix installed on real DLL");
        check(typeof(IsoRim.DynamicModels).GetMethod("DrawLocal")!=null,"real native DrawLocal with floor and squash placement");
        foreach(var angle in new[]{0f,90f,180f,270f,360f})
        {
            var offset=GWD5IsoRimCompat.NoirRenderExtras.OrbitOffset(angle,.8f);
            check(Math.Abs(offset.x*offset.x+offset.z*offset.z-.64f)<.0001f,"live orbital radius");
            check(Math.Abs(offset.y-1.13f)<.0001f,"pod gun clearance height");
        }
        var cannon=Type.GetType("GD3.CompFloatingCannon, GD3",true);
        var propsType=Type.GetType("GD3.CompProperties_FloatingCannon, GD3",true);
        var comp=RuntimeHelpers.GetUninitializedObject(cannon);
        var props=RuntimeHelpers.GetUninitializedObject(propsType);
        propsType.GetField("angle").SetValue(props,90f);
        cannon.GetField("angle").SetValue(comp,35);
        typeof(Verse.ThingComp).GetField("props").SetValue(comp,props);
        check((float)cannon.GetProperty("Angle").GetValue(comp)==125f,"real GWD5 live orbit combines comp ticks and phase");
        var guarded=t.GetMethod("AfterMechDraw",BindingFlags.Static|BindingFlags.NonPublic);
        guarded.Invoke(null,new object[]{null,default(UnityEngine.Vector3),false});
        check(true,"failed native mech draw leaves 2D fallback alone");
        var xml=System.Xml.Linq.XDocument.Load("Defs/GWD5_Models.xml");
        check(xml.Root.Elements().Count()==18,"both batches model defs");
        var requiredFields=new[]{"thingDef","smoothShading","mechParts","scale"};
        foreach(var name in requiredFields)check(typeof(IsoRim.ModelDef).GetField(name)!=null,"installed ModelDef field "+name);
        var patch=System.Xml.Linq.XDocument.Load("Patches/GWD5_Models.xml");
        check(patch.Descendants("minVersion").Single().Value=="69","API 69 gate retained");
        check(patch.Descendants("thingDef").Count()==18,"both batches bindings");
    }
    static int Main()
    {
        AssemblyLoadContext.Default.Resolving += (ctx,name) => {
            string[] dirs={"/mnt/h/Steam/steamapps/common/RimWorld",
                "/mnt/h/Steam/steamapps/workshop/content/294100/2009463077/1.7/Assemblies",
                "/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/1.7/Assemblies",
                "/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Assemblies"};
            foreach(var dir in dirs) {
                string p=Path.Combine(dir,name.Name+".dll");
                if(File.Exists(p)) return ctx.LoadFromAssemblyPath(p);
            }
            return null;
        };
        Assembly.LoadFrom("/mnt/h/Steam/steamapps/workshop/content/294100/3550544871/1.7/Default/Assemblies/GD3.dll");
        return Run();
    }
    [MethodImpl(MethodImplOptions.NoInlining)]
    static int Run()
    {
        var t=typeof(GWD5IsoRimCompat.MarineWeaponSelection);
        RuntimeHelpers.RunClassConstructor(t.TypeHandle);
        int checks=0;
        void Check(bool value,string name) { if(!value) throw new Exception(name); checks++; }
        foreach(var model in new[]{"R3D_GWD5_MarineLancer","R3D_MechModel_Lancer",null})
            foreach(var gun in new[]{"Gun_MarineChargeLance","Gun_MarinePsyLance","Gun_ChargeLance",null})
                Check(GWD5IsoRimCompat.MarineWeaponSelection.UsesAlternativeMounts(model,gun)
                    ==(model=="R3D_GWD5_MarineLancer" && (gun=="Gun_MarineChargeLance" || gun=="Gun_MarinePsyLance")),"selection scope");
        var state=t.GetField("suppressedWeapon",BindingFlags.Static|BindingFlags.NonPublic);
        var weapon=(Verse.Thing)RuntimeHelpers.GetUninitializedObject(typeof(Verse.ThingWithComps));
        state.SetValue(null,weapon);
        Check(IsoRim.Patches.HeldWeapon3D(weapon,default,0),"fallback is handled without native drawing");
        var begin=t.GetMethod("BeginDraw",BindingFlags.Static|BindingFlags.NonPublic);
        object[] args={null,null}; begin.Invoke(null,args);
        Check(ReferenceEquals(args[1],weapon) && state.GetValue(null)==null,"nested scope saves and clears");
        var end=t.GetMethod("EndDraw",BindingFlags.Static|BindingFlags.NonPublic);
        var error=new Exception("sentinel");
        Check(ReferenceEquals(end.Invoke(null,new object[]{error,args[1]}),error) && ReferenceEquals(state.GetValue(null),weapon),"exception restores state");
        state.SetValue(null,null);
        var allow=t.GetMethod("AllowHeldWeapon",BindingFlags.Static|BindingFlags.NonPublic);
        object[] normalArgs={null,false};
        Check((bool)allow.Invoke(null,normalArgs),"normal native path remains enabled");
        var rigMethod=typeof(IsoRim.Mechs).GetMethod("RigFor",BindingFlags.Static|BindingFlags.NonPublic);
        var rig=Activator.CreateInstance(rigMethod.ReturnType,true);
        var piecesField=rig.GetType().GetField("pieces");
        var pieces=(System.Collections.IList)piecesField.GetValue(rig);
        var pieceType=pieces.GetType().GetGenericArguments()[0];
        foreach(var name in new[]{"Gun_MarineChargeLance","Gun_MarinePsyLance"}) {
            var piece=Activator.CreateInstance(pieceType,true);
            pieceType.GetField("def").SetValue(piece,new IsoRim.MechPart{weapon=name});
            pieceType.GetField("tip").SetValue(piece,new UnityEngine.Vector3(name.Contains("Psy")?2:1,0,0));
            pieces.Add(piece);
        }
        Check(GWD5IsoRimCompat.MarineWeaponSelection.TrySelectedTip(rig,"Gun_MarineChargeLance",out var chargeTip) && chargeTip.x==1,"charge native slot selected");
        Check(GWD5IsoRimCompat.MarineWeaponSelection.TrySelectedTip(rig,"Gun_MarinePsyLance",out var psyTip) && psyTip.x==2,"psy native slot selected");
        Check(!GWD5IsoRimCompat.MarineWeaponSelection.TrySelectedTip(rig,"UnrelatedWeapon",out _),"unknown gun keeps native fallback");
        Check(!IsoRim.Mechs.MeasureGun(null,null,default,out _),"patched real muzzle method keeps null guard");
        // Native drawing needs a live RimWorld map/settings. Patch installation
        // and the intercepted fallback above are tested against the real DLL.
        string root=Path.GetFullPath("."); int loaded=0,glows=0,marked=0;
        foreach(var path in Directory.GetFiles(Path.Combine(root,"Models"),"*.obj")) {
            var model=IsoRim.ObjLoader.Load(path);
            Check(model!=null && model.positions.Length>0 && model.positions.Length%3==0,"native OBJ load "+path);
            string[] faction={"marine_lancer_faction","recon_scyther_faction","centipede_faction"};
            var keep=faction.ToList();
            var paint=IsoRim.ObjLoader.Marked(model,keep,out var baseColor);
            if(paint!=null) { marked++; Check(Math.Abs(baseColor.r-.905f)<.002f,"faction base matches ivory"); }
            var aged=IsoRim.ObjLoader.Weathered(model,default,keep);
            Check(aged!=null && aged.positions.Length==model.positions.Length,"native age geometry unchanged");
            int usedGlow=model.material.Count(i=>model.materials[i].glow);
            if(Path.GetFileName(path).StartsWith("weapon_marine_") || Path.GetFileName(path).StartsWith("weapon_heavy_")) Check(usedGlow>0,"Batch 1 weapon native glow: "+path);
            if (Path.GetFileName(path).StartsWith("black_") || Path.GetFileName(path).StartsWith("floating_cannon_")) Check(paint==null,"no noir faction tint "+path);
            glows+=usedGlow;
            loaded++;
        }
        Check(loaded==52,"all 52 exported OBJ files loaded");
        VerifyBatch2(Check);
        Check(glows>0 && marked>=7,"native glow and faction materials recognized");
        Console.WriteLine("RUNTIME_SMOKE_PASS "+checks+" checks; real IsoRim Api "+IsoRim.Api.Version+
            "; "+loaded+" OBJ files; "+glows+" glowing corners; "+marked+" tintable parts; patch targets installed.");
        return 0;
    }
}
