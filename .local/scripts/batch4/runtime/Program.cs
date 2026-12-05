using System;
using System.IO;
using System.Linq;
using System.Collections;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Xml.Linq;

class Program
{
    static int Main()
    {
        AssemblyLoadContext.Default.Resolving += (ctx,name) => {
            foreach (string dir in new[]{"/mnt/h/Steam/steamapps/common/RimWorld",
                "/mnt/h/Steam/steamapps/workshop/content/294100/2009463077/1.7/Assemblies",
                "/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/1.7/Assemblies"}) {
                string path=Path.Combine(dir,name.Name+".dll");
                if(File.Exists(path)) return ctx.LoadFromAssemblyPath(path);
            }
            return null;
        };
        return Run();
    }
    [MethodImpl(MethodImplOptions.NoInlining)]
    static int Run()
    {
        int checks=0, loaded=0, marked=0, glows=0;
        void Check(bool value,string label) { if(!value) throw new Exception(label); checks++; }
        Check(IsoRim.Api.Version==82,"installed Api 82");
        var selection=typeof(GWD5IsoRimCompat.MarineWeaponSelection);
        RuntimeHelpers.RunClassConstructor(selection.TypeHandle);
        foreach(var model in new[]{"R3D_GWD5_MarineLancer","R3D_GWD5_CataphractCentipede","R3D_GWD5_BlackLancer",null})
            foreach(var weapon in new[]{"Gun_MarineChargeLance","Gun_MarinePsyLance","CataphractCentipede_FY","CataphractCentipede_SR","Other",null}) {
                bool expected=(model=="R3D_GWD5_MarineLancer" && (weapon=="Gun_MarineChargeLance" || weapon=="Gun_MarinePsyLance"))
                    || (model=="R3D_GWD5_CataphractCentipede" && (weapon=="CataphractCentipede_FY" || weapon=="CataphractCentipede_SR"));
                Check(GWD5IsoRimCompat.MarineWeaponSelection.UsesAlternativeMounts(model,weapon)==expected,"dual-slot exact scope");
            }
        var patches=HarmonyLib.Harmony.GetPatchInfo(typeof(IsoRim.Mechs).GetMethod("Draw"));
        Check(patches.Prefixes.Any(p=>p.owner=="guldfisk.GWD5IsoRimCompat.weaponSelection"),"real Draw prefix installed");
        var suppressed=selection.GetField("suppressedWeapon",BindingFlags.Static|BindingFlags.NonPublic);
        var gun=(Verse.Thing)RuntimeHelpers.GetUninitializedObject(typeof(Verse.ThingWithComps));
        suppressed.SetValue(null,gun);
        Check(IsoRim.Patches.HeldWeapon3D(gun,default,0),"mismatched native held-gun fallback suppressed");
        var begin=selection.GetMethod("BeginDraw",BindingFlags.Static|BindingFlags.NonPublic);
        object[] args={null,null};begin.Invoke(null,args);
        Check(ReferenceEquals(args[1],gun) && suppressed.GetValue(null)==null,"nested draw scope saved and cleared");
        var end=selection.GetMethod("EndDraw",BindingFlags.Static|BindingFlags.NonPublic);
        var sentinel=new Exception("sentinel");
        Check(ReferenceEquals(end.Invoke(null,new object[]{sentinel,args[1]}),sentinel) && ReferenceEquals(suppressed.GetValue(null),gun),"finalizer restores scope on exceptions");
        suppressed.SetValue(null,null);
        var rigFor=typeof(IsoRim.Mechs).GetMethod("RigFor",BindingFlags.Static|BindingFlags.NonPublic);
        var rig=Activator.CreateInstance(rigFor.ReturnType,true);
        var pieces=(IList)rig.GetType().GetField("pieces").GetValue(rig);
        var pieceType=pieces.GetType().GetGenericArguments()[0];
        foreach(var name in new[]{"CataphractCentipede_FY","CataphractCentipede_SR"}) {
            var piece=Activator.CreateInstance(pieceType,true);
            pieceType.GetField("def").SetValue(piece,new IsoRim.MechPart{weapon=name});
            pieceType.GetField("tip").SetValue(piece,new UnityEngine.Vector3(name.EndsWith("FY")?1:2,0,0));pieces.Add(piece);
        }
        Check(GWD5IsoRimCompat.MarineWeaponSelection.TrySelectedTip(rig,"CataphractCentipede_FY",out var fyTip) && fyTip.x==1,"FY native rig muzzle selected");
        Check(GWD5IsoRimCompat.MarineWeaponSelection.TrySelectedTip(rig,"CataphractCentipede_SR",out var srTip) && srTip.x==2,"SR native rig muzzle selected");
        Check(!GWD5IsoRimCompat.MarineWeaponSelection.TrySelectedTip(rig,"Unrelated",out _),"unknown muzzle native fallback preserved");
        RuntimeHelpers.RunClassConstructor(typeof(GWD5IsoRimCompat.CataphractAncientPaint).TypeHandle);
        var pick=typeof(IsoRim.Mechs).GetMethod("Pick",BindingFlags.Static|BindingFlags.NonPublic);
        var source=IsoRim.ObjLoader.Load(Path.GetFullPath("Models/cataphract_centipede_seg6.obj"));
        rig.GetType().GetField("body").SetValue(rig,source);
        var catDef=new IsoRim.ModelDef {defName="R3D_GWD5_CataphractCentipede",factionMaterials=new System.Collections.Generic.List<string>{"cataphract_centipede_faction"}};
        var offsetMethod=typeof(IsoRim.Mechs).GetMethod("WornOffset",BindingFlags.Static|BindingFlags.NonPublic);
        foreach(int worn in new[]{0,1,2}) {
            var look=(IsoRim.Model)pick.Invoke(null,new object[]{rig,catDef,null,worn,false});
            var exact=IsoRim.ObjLoader.Weathered(source,(UnityEngine.Vector3)offsetMethod.Invoke(null,new object[]{worn}),null);
            Check(look.colors.Select(c=>(c.r,c.g,c.b)).SequenceEqual(exact.colors.Select(c=>(c.r,c.g,c.b))),"wild ancient uses native weathering on paint too");
            Check(ReferenceEquals(look,pick.Invoke(null,new object[]{rig,catDef,null,worn,false})),"wild ancient look cached");
            var paintIndex=Array.FindIndex(source.material,i=>source.materials[i].name=="cataphract_centipede_faction");
            Check(paintIndex>=0 && Math.Abs(look.colors[paintIndex].r-source.colors[paintIndex].r)>.02f,"ancient rear patch ages with ivory");
        }
        Check(ReferenceEquals(source,pick.Invoke(null,new object[]{rig,catDef,null,-1,false})),"young wild look unchanged");
        var shellPiece=Activator.CreateInstance(pieceType,true);
        pieceType.GetField("model").SetValue(shellPiece,source);
        Check(ReferenceEquals(pick.Invoke(null,new object[]{rig,catDef,null,0,false}),pick.Invoke(null,new object[]{rig,catDef,shellPiece,0,false})),"articulated shell uses the same corrected native age cache");
        var otherDef=new IsoRim.ModelDef {defName="R3D_GWD5_MarineLancer",factionMaterials=catDef.factionMaterials};
        var otherLook=(IsoRim.Model)pick.Invoke(null,new object[]{rig,otherDef,null,0,false});
        var expectedOther=IsoRim.ObjLoader.Weathered(source,(UnityEngine.Vector3)offsetMethod.Invoke(null,new object[]{0}),catDef.factionMaterials);
        Check(otherLook.colors.Select(c=>(c.r,c.g,c.b)).SequenceEqual(expectedOther.colors.Select(c=>(c.r,c.g,c.b))),"other models retain native paint aging");
        var controlled=(IsoRim.Model)pick.Invoke(null,new object[]{rig,catDef,null,0,true});
        Check(controlled.tinted.Any(x=>x),"controlled ancient retains native faction tint");
        var size=typeof(IsoRim.Animals).GetMethod("SizeOf",BindingFlags.Static|BindingFlags.NonPublic);
        var pawn=(Verse.Pawn)RuntimeHelpers.GetUninitializedObject(typeof(Verse.Pawn));
        Check(Math.Abs((float)size.Invoke(null,new object[]{pawn})-1f)<1e-7,"native fully formed SizeOf is 1");
        var defs=XDocument.Load(".local/scripts/batch4/defs_batch4.xml");
        Check(defs.Root.Elements().Count()==3,"three staged model definitions");
        Check(Math.Abs(float.Parse(defs.Root.Elements().First().Element("scale").Value,System.Globalization.CultureInfo.InvariantCulture)-8f/3f)<1e-6,"explicit drawSize ratio 8/3");
        foreach(var field in new[]{"scale","thingDef","smoothShading","mechParts","factionMaterials","layFlat"})
            Check(typeof(IsoRim.ModelDef).GetField(field)!=null,"installed schema "+field);
        var files=defs.Descendants("model").Select(x=>x.Value).Distinct().ToArray();
        foreach(var path in files) {
            var model=IsoRim.ObjLoader.Load(Path.GetFullPath(path));
            Check(model!=null && model.positions.Length>0 && model.positions.Length%3==0,"real native OBJ load "+path);
            var colors=new System.Collections.Generic.List<string>{"cataphract_centipede_faction"};
            var paint=IsoRim.ObjLoader.Marked(model,colors,out var baseColor);
            if(paint!=null) { marked++;Check(Math.Abs(baseColor.r-.890f)<.002f && Math.Abs(baseColor.g-.880f)<.002f,"native paint base equals ivory"); }
            if(path.Contains("bridge") || path.Contains("weapon"))Check(paint==null,"bridge and weapons remain untinted");
            var aged=IsoRim.ObjLoader.Weathered(model,default,colors);
            Check(aged!=null && aged.positions.Length==model.positions.Length,"native 100+ geometry unchanged");
            int glow=model.material.Count(i=>model.materials[i].glow);glows+=glow;
            if(path.Contains("bridge") || path.Contains("weapon"))Check(glow>0,"native luminous circuits "+path);
            loaded++;
        }
        Check(loaded==13,"13 Batch 4 OBJ files loaded");
        Check(marked==6,"five flank stripes plus circular tail patch");
        Console.WriteLine("BATCH4_RUNTIME_PASS "+checks+" checks; IsoRim Api "+IsoRim.Api.Version+"; "+loaded+" exported OBJs; "+marked+" paint-bearing parts; "+glows+" glow corners. Dual-slot selection and model-specific wild ancient paint verified; proposed source compiled in local smoke executable only.");
        return 0;
    }
}
