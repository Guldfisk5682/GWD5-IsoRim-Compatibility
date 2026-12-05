using System;
using System.IO;
using System.Linq;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using System.Runtime.CompilerServices;
using System.Runtime.Loader;
using System.Xml;
using System.Xml.Linq;

class Program {
    static int checks=0;
    static void Check(bool value,string message) {if(!value)throw new Exception(message);checks++;}
    static int Main() {
        AssemblyLoadContext.Default.Resolving+=(ctx,n)=>{
            foreach(string dir in new[]{"/mnt/h/Steam/steamapps/common/RimWorld","/mnt/h/Steam/steamapps/workshop/content/294100/3819577715/1.7/Assemblies"}) {
                string p=Path.Combine(dir,n.Name+".dll");if(File.Exists(p))return ctx.LoadFromAssemblyPath(p);
            }
            return null;
        };
        return Run();
    }
    [MethodImpl(MethodImplOptions.NoInlining)]
    static int Run() {
        string root=Directory.GetCurrentDirectory(),stage=Path.Combine(root,".local/scripts/batch3a");
        IsoRim.IsoRimMod.RootDir=root;
        Check(IsoRim.Api.Version==82,"Installed IsoRim Api 82");
        XDocument defs=XDocument.Load(Path.Combine(stage,"defs_batch3a.xml"));
        XDocument patches=XDocument.Load(Path.Combine(stage,"patches_batch3a.xml"));
        Check(defs.Root.Elements().Count()==4,"Exactly four staged defs");
        Check(patches.Root.Elements().Count()==4,"Exactly four staged patches");
        int files=0,triangles=0,markedParts=0;
        foreach(XElement x in defs.Root.Elements()) {
            string name=x.Element("defName").Value;
            var operation=patches.Root.Elements().Single(p=>p.Element("xpath").Value.Contains("\""+name+"\""));
            foreach(var value in operation.Element("value").Elements())x.Add(new XElement(value));
            Check(x.Element("thingDef")!=null && x.Element("smoothShading").Value=="true",name+" patch mapping");
            // Deserialize every staged field against the actual installed ModelDef/MechPart types.
            // A whole game DefDatabase bootstrap requires live Unity; these defs contain no Def cross-references.
            var xmlDoc=new XmlDocument();xmlDoc.LoadXml(x.ToString());
            var parsed=Verse.DirectXmlToObject.ObjectFromXml<IsoRim.ModelDef>(xmlDoc.DocumentElement,false);
            Check(parsed!=null && parsed.defName==name && parsed.model==x.Element("model").Value,"native XML scalar ModelDef deserialization "+name);
            // ListFromXml forces child PostLoad, whose profiler needs a live Unity loop.
            // Parse each real MechPart with PostLoad disabled, then assemble the list.
            parsed.mechParts=new List<IsoRim.MechPart>();
            foreach(XmlNode child in xmlDoc.DocumentElement["mechParts"].ChildNodes) {
                var part=Verse.DirectXmlToObject.ObjectFromXml<IsoRim.MechPart>(child,false);
                Check(part!=null && part.model==child["model"].InnerText && part.motion==child["motion"].InnerText,"native XML MechPart deserialization");
                parsed.mechParts.Add(part);
            }
            var def=new IsoRim.ModelDef();
            foreach(var field in x.Elements()) {
                FieldInfo f=typeof(IsoRim.ModelDef).GetField(field.Name.LocalName);
                Check(f!=null,"native ModelDef field "+field.Name);
                if(f.FieldType==typeof(string))f.SetValue(def,field.Value);
                else if(f.FieldType==typeof(bool))f.SetValue(def,bool.Parse(field.Value));
                else if(f.FieldType==typeof(float))f.SetValue(def,float.Parse(field.Value,System.Globalization.CultureInfo.InvariantCulture));
                else if(field.Name=="factionMaterials")def.factionMaterials=field.Elements().Select(v=>v.Value).ToList();
                else if(field.Name=="mechParts") {
                    def.mechParts=new List<IsoRim.MechPart>();
                    foreach(var p in field.Elements()) {
                        var part=new IsoRim.MechPart();
                        foreach(var e in p.Elements()) {
                            FieldInfo pf=typeof(IsoRim.MechPart).GetField(e.Name.LocalName);Check(pf!=null,"native MechPart field "+e.Name);
                            if(pf.FieldType==typeof(string))pf.SetValue(part,e.Value);
                            else if(e.Name=="pivot") {
                                var xyz=e.Value.Trim('(',')').Split(',').Select(v=>float.Parse(v,System.Globalization.CultureInfo.InvariantCulture)).ToArray();
                                part.pivot=new UnityEngine.Vector3(xyz[0],xyz[1],xyz[2]);
                            } else throw new Exception("Unhandled staged field "+e.Name);
                        }
                        Check(part.motion=="upper" || part.motion=="fixed","rigid shared-yaw rig");
                        def.mechParts.Add(part);
                    }
                } else throw new Exception("Unhandled staged field "+field.Name);
            }
            Check(parsed.mechParts.Count==def.mechParts.Count && parsed.smoothShading==def.smoothShading && parsed.thingDef==def.thingDef,"native XML def and strict field mapping agree");
            for(int i=0;i<def.mechParts.Count;i++)Check(parsed.mechParts[i].parent==def.mechParts[i].parent && parsed.mechParts[i].model==def.mechParts[i].model,"native XML parent mapping");
            def=parsed;
            var models=new List<IsoRim.Model>();
            foreach(string file in new[]{def.model}.Concat(def.mechParts.Select(p=>p.model))) {
                var model=IsoRim.ObjLoader.Load(Path.Combine(root,file));
                Check(model!=null && model.positions.Length>0 && model.positions.Length%3==0,"native OBJ load "+file);
                if(file==def.model) {
                    model=IsoRim.ObjLoader.WithoutSmallOutlines(model,def.outlineMinSize);
                    Check(model.noOutline!=null && model.noOutline.All(v=>v),"native hidden anchor outline suppression");
                }
                var normals=IsoRim.SmoothFigures.NormalsOf(model);
                Check(normals!=null && normals.Length==model.positions.Length,"native Api 69 smooth normal generation");
                int exported=File.ReadLines(Path.Combine(root,file)).Count(line=>line.StartsWith("f "));
                Check(exported==model.positions.Length/3,"native loader retains every exported triangle "+file);
                models.Add(model);files++;triangles+=model.positions.Length/3;
                var paint=IsoRim.ObjLoader.Marked(model,def.factionMaterials,out var baseColor);
                if(paint!=null) {markedParts++;Check(def.factionMaterials!=null && def.factionMaterials.Count==1,"faction binding");}
                if(name.EndsWith("ArchoHunter"))Check(paint==null,"fixed Archo palette");
                var aged=IsoRim.ObjLoader.Weathered(model,default,UnityKeep(def.factionMaterials));
                Check(aged!=null && aged.positions.Length==model.positions.Length,"native 100+ age preserves geometry");
            }
            // Build the actual native mech rig, with absolute read-only geometry paths.
            foreach(var part in def.mechParts)part.model=Path.Combine(root,part.model);
            var entry=new IsoRim.ModelEntry{def=def,variants=new[]{models[0]}};
            MethodInfo build=typeof(IsoRim.Mechs).GetMethod("Build",BindingFlags.NonPublic|BindingFlags.Static);
            object rig=build.Invoke(null,new object[]{entry,-1});Check(rig!=null,"native rig construction "+name);
            var pieces=(IList)rig.GetType().GetField("pieces").GetValue(rig);
            Check(pieces.Count==def.mechParts.Count,"all staged native parts loaded "+name);
            for(int i=1;i<pieces.Count;i++)Check((int)pieces[i].GetType().GetField("parent").GetValue(pieces[i])==0,"parent resolves to upper root");
            Check(def.scale==1f,"adult cell scale is explicit geometry scale");
            Console.WriteLine("DEF_LOAD_PASS "+name+" -> "+def.thingDef+"; "+pieces.Count+" native rig pieces; smooth="+def.smoothShading);
        }
        // Animals.SizeOf uses life-stage factor, not graphicData.drawSize. Verify real IL invocation.
        var pawn=(Verse.Pawn)RuntimeHelpers.GetUninitializedObject(typeof(Verse.Pawn));
        var size=typeof(IsoRim.Animals).GetMethod("SizeOf",BindingFlags.Static|BindingFlags.NonPublic);
        Check(Math.Abs((float)size.Invoke(null,new object[]{pawn})-1f)<.0001f,"native default adult SizeOf = 1");
        Check(markedParts>=6,"native tintable body, abdomen and wing geometry recognized");
        Console.WriteLine("RUNTIME_SMOKE_PASS "+checks+" checks; Api "+IsoRim.Api.Version+"; 4 defs; "+files+" OBJ files; "+triangles+" triangles; "+markedParts+" marked parts.");
        Console.WriteLine("Headless loader/rig/age checks only; no live-map visual draw claimed.");
        return 0;
    }
    static List<string> UnityKeep(List<string> keep) {return keep??new List<string>();}
}
