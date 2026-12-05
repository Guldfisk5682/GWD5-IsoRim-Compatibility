using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Text.RegularExpressions;
using System.Xml.Linq;
using IsoRim;
using GWD5IsoRimCompat;

class Program
{
    static void Check(bool cond, string msg) { if (!cond) throw new Exception("FAIL: " + msg); }

    static List<XElement> LoadPatchOps(string path, int expected)
    {
        var doc = XDocument.Load(path);
        var op = doc.Root.Element("Operation");
        Check(op != null && op.Attribute("Class")?.Value == "IsoRimPackGate.PatchOperation_IfIsoRimApi", $"{path}: missing IfIsoRimApi root");
        var apply = op.Element("apply");
        Check(apply != null && apply.Attribute("Class")?.Value == "PatchOperationSequence", $"{path}: missing <apply Class=\"PatchOperationSequence\">");
        var ops = apply.Element("operations")?.Elements("li").ToList();
        Check(ops != null && ops.Count == expected, $"{path}: Expected {expected} PatchOps, got {ops?.Count ?? 0}");
        return ops;
    }

    static int Main()
    {
        var root = Directory.GetCurrentDirectory();
        Check(Api.Version >= 69, "IsoRim Api >= 69");

        // Verify LoadFolders.xml
        var lfDoc = XDocument.Load(Path.Combine(root, "LoadFolders.xml"));
        var v17 = lfDoc.Root.Element("v1.7")?.Elements("li").ToList();
        Check(v17 != null && v17.Count == 3, "LoadFolders.xml v1.7 must have 3 entries");
        Check(v17[0].Value.Trim() == "/", "LoadFolders[0] == /");
        Check(v17[1].Value.Trim() == "1.7", "LoadFolders[1] == 1.7");
        Check(v17[2].Value.Trim() == "1.7/Expanded" && v17[2].Attribute("IfModActive")?.Value == "qiuci.GD5.Expansion",
            "LoadFolders[2] == 1.7/Expanded IfModActive=qiuci.GD5.Expansion");

        // Base + Expanded Defs & Patches
        var baseDefs = XDocument.Load(Path.Combine(root, "Defs/GWD5_Models.xml")).Root.Elements("IsoRim.ModelDef").ToList();
        var baseOps = LoadPatchOps(Path.Combine(root, "Patches/GWD5_Models.xml"), 77);
        Check(baseDefs.Count == 77, $"Expected 77 Base ModelDefs, got {baseDefs.Count}");

        var expDefs = XDocument.Load(Path.Combine(root, "1.7/Expanded/Defs/GWD5_Expanded_Models.xml")).Root.Elements("IsoRim.ModelDef").ToList();
        var expOps = LoadPatchOps(Path.Combine(root, "1.7/Expanded/Patches/GWD5_Expanded_Models.xml"), 54);
        Check(expDefs.Count == 54, $"Expected 54 Expanded ModelDefs, got {expDefs.Count}");

        var defs = baseDefs.Concat(expDefs).ToList();
        var ops = baseOps.Concat(expOps).ToList();

        var defNames = defs.Select(d => d.Element("defName")?.Value?.Trim()).ToList();
        Check(defNames.Distinct().Count() == defs.Count, "Duplicate ModelDef defName found across Base+Expanded");
        var defNameSet = new HashSet<string>(defNames);

        var thingDefs = ops.Select(li => li.Element("value")?.Element("thingDef")?.Value?.Trim()).ToList();
        Check(thingDefs.Distinct().Count() == ops.Count, "Duplicate patched thingDef found across Base+Expanded");

        var rx = new Regex(@"defName=""([^""]+)""");
        foreach (var li in ops)
        {
            var xp = li.Element("xpath")?.Value?.Trim() ?? "";
            var m = rx.Match(xp);
            Check(m.Success && defNameSet.Contains(m.Groups[1].Value), $"Patch xpath targets unknown defName: {xp}");
        }

        var apparelDoc = XDocument.Load(Path.Combine(root, "Defs/GWD5_Apparel.xml")).Root;
        var apparelDefs = apparelDoc.Elements("IsoRim.ApparelModelDef").ToList();
        var gearDefs = apparelDoc.Elements("IsoRim.WornGearDef").ToList();
        Check(apparelDefs.Count == 2, $"Expected 2 ApparelModelDefs, got {apparelDefs.Count}");
        Check(gearDefs.Count == 1, $"Expected 1 WornGearDef, got {gearDefs.Count}");

        var objs = new HashSet<string>();
        foreach (var d in defs)
        {
            foreach (var tag in new[] { "model", "topModel", "spinModel", "emptyModel", "openModel" })
            {
                var v = d.Element(tag)?.Value?.Trim();
                if (!string.IsNullOrEmpty(v)) objs.Add(v);
            }
            foreach (var p in d.Descendants("mechParts").Elements("li").Elements("model"))
                objs.Add(p.Value.Trim());
            foreach (var s in d.Descendants("byState").Elements("li").Elements("model"))
                objs.Add(s.Value.Trim());
        }
        foreach (var a in apparelDefs)
        {
            var m = a.Element("model")?.Value?.Trim();
            if (!string.IsNullOrEmpty(m)) objs.Add(m);
            foreach (var bm in a.Descendants("bodyModels").Elements())
                objs.Add(bm.Value.Trim());
        }
        foreach (var g in gearDefs)
        {
            var m = g.Element("model")?.Value?.Trim();
            if (!string.IsNullOrEmpty(m)) objs.Add(m);
        }
        string[] keys = { "lf", "rf", "lm", "rm", "lh", "rh" };
        for (int pal = 0; pal < 2; pal++)
        {
            string suf = pal == 1 ? "_ancient" : "";
            objs.Add($"Models/annihilator_torso{suf}.obj");
            objs.Add($"Models/annihilator_torso_dmg{suf}.obj");
            objs.Add($"Models/annihilator_joints{suf}.obj");
            objs.Add($"Models/turret_annihilator_charge{suf}.obj");
            objs.Add($"Models/turret_annihilator_arc{suf}.obj");
            foreach (var k in keys)
            {
                objs.Add($"Models/annihilator_leg_{k}{suf}.obj");
                objs.Add($"Models/annihilator_leg_{k}_dmg{suf}.obj");
            }
        }
        objs.Add("Models/exp_exostrider_player_cannon_charge.obj");

        int loaded = 0;
        int totalTris = 0;
        foreach (var rel in objs.OrderBy(x => x))
        {
            var full = Path.Combine(root, rel);
            Check(File.Exists(full), $"Missing OBJ: {rel}");
            var model = ObjLoader.Load(full);
            Check(model != null && (model.positions.Length / 3) > 0, $"ObjLoader.Load({rel})");
            loaded++;
            totalTris += (model.positions.Length / 3);
        }

        Check(MarineWeaponSelection.UsesAlternativeMounts("R3D_GWD5_MarineLancer", "Gun_MarineChargeLance"), "Marine charge slot");
        Check(MarineWeaponSelection.UsesAlternativeMounts("R3D_GWD5_CataphractCentipede", "CataphractCentipede_FY"), "Cataphract FY slot");
        Check(NoirRenderExtras.UsesOrbitalPods("R3D_GWD5_BlackTesseron"), "NoirRenderExtras Base BlackTesseron");
        Check(NoirRenderExtras.UsesOrbitalPods("R3D_GWD5_Exp10A_Mech_BlackTesseron_player"), "NoirRenderExtras Expanded BlackTesseron_player");
        Check(typeof(CataphractAncientPaint) != null, "CataphractAncientPaint loaded");
        Check(AnnihilatorRender.HullYaw(Verse.Rot4.East) == 0f, "Annihilator HullYaw North");
        Check(AnnihilatorRender.DeckLiftOf(null) == 0f, "Annihilator DeckLiftOf null safety");
        Check(ExostriderRender.ModelState(null) == null, "ExostriderRender ModelState null safety");
        Check(ExostriderRender.IsSupportedHull("R3D_GWD5_Expanded_ExostriderPlayer"), "ExostriderRender Expanded ExostriderPlayer");
        Check(ExostriderRender.IsSubTurret("Artillery_Exostrider_SubPlayer"), "ExostriderRender Expanded SubPlayer");

        Console.WriteLine($"FULL_PACK_SMOKE_PASS: Api {Api.Version}; Base {baseDefs.Count} + Expanded {expDefs.Count} = {defs.Count} ModelDefs + {apparelDefs.Count} ApparelDefs + {gearDefs.Count} WornGearDefs; {ops.Count} unique bindings; {loaded} unique OBJs loaded ({totalTris:N0} total tris); ALL 5 runtime modules + LoadFolders verified!");
        return 0;
    }
}
