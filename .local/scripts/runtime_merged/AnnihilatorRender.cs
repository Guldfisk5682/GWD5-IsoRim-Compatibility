using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using HarmonyLib;
using IsoRim;
using RimWorld;
using UnityEngine;
using Verse;

namespace GWD5IsoRimCompat
{
    // Batch 5 only. No GD3 assembly reference. Model space is already world
    // cells (+Z North); neither drawSize 10 nor size (9,9) multiplies it.
    [StaticConstructorOnStartup]
    public static class AnnihilatorRender
    {
        public const string ModelDefName = "R3D_GWD5_Annihilator";
        private static readonly Type pawnType, turretType;
        private static readonly PropertyInfo damagedProperty, destroyedProperty, propsProperty;
        private static readonly FieldInfo drawOffsetField, animationField, gunField, rotationField;
        private static readonly FieldInfo angleOffsetField, groupField, smoothField, texturedField;
        private static readonly Dictionary<string, Kit> kits = new Dictionary<string, Kit>();
        private static readonly HashSet<string> failedRoots = new HashSet<string>();

        private static readonly string[] Keys = { "lf", "rf", "lm", "rm", "lh", "rh" };
        private static readonly string[] Groups = { "Annihilator_Leg_LFront", "Annihilator_Leg_RFront",
            "Annihilator_Leg_LMiddle", "Annihilator_Leg_RMiddle", "Annihilator_Leg_LHind", "Annihilator_Leg_RHind" };
        // World-anchored OBJ: T(pivot) * rotation * T(-pivot). Units: cells.
        // BEGIN_BATCH5_RIG
        private static readonly Vector3[] Pivots = {
            new Vector3(2.4000000f,2.5600000f,-0.8500000f),
            new Vector3(-2.4000000f,2.5600000f,-0.8500000f),
            new Vector3(2.9000000f,2.4000000f,0.3500000f),
            new Vector3(-2.9000000f,2.4000000f,0.3500000f),
            new Vector3(2.9000000f,2.6500000f,2.6000000f),
            new Vector3(-2.9000000f,2.6500000f,2.6000000f),
        };
        private static readonly Vector3[] FoldAxes = {
            new Vector3(-0.9620640f,0.0000000f,-0.2728241f),
            new Vector3(-0.9620640f,0.0000000f,0.2728241f),
            new Vector3(0.0000000f,0.0000000f,-0.9999999f),
            new Vector3(0.0000000f,0.0000000f,0.9999999f),
            new Vector3(0.8778956f,0.0000000f,-0.4788522f),
            new Vector3(0.8778956f,0.0000000f,0.4788522f),
        };
        private static readonly Vector3[] Mounts = {
            new Vector3(2.8500000f,4.2200000f,-0.6200000f),
            new Vector3(-2.8500000f,4.2200000f,-0.6200000f),
            new Vector3(2.6500000f,4.6500000f,3.6500000f),
            new Vector3(-2.6500000f,4.6500000f,3.6500000f),
        };
        private static readonly float[] FoldDegrees = {18.0f,18.0f,18.0f,18.0f,18.0f,18.0f};
        // END_BATCH5_RIG

        static AnnihilatorRender()
        {
            try
            {
                pawnType = AccessTools.TypeByName("GD3.Annihilator");
                turretType = AccessTools.TypeByName("GD3.CompAnnihilatorTurretGun");
                if (pawnType == null || turretType == null) return;
                damagedProperty = Required(AccessTools.Property(pawnType, "Damaged"), "Damaged");
                drawOffsetField = Required(AccessTools.Field(pawnType, "drawPosOffset"), "drawPosOffset");
                animationField = Required(AccessTools.Field(pawnType, "animation"), "animation");
                gunField = Required(AccessTools.Field(turretType, "gun"), "gun");
                rotationField = Required(AccessTools.Field(turretType, "curRotation"), "curRotation");
                destroyedProperty = Required(AccessTools.Property(turretType, "TurretDestroyed"), "TurretDestroyed");
                propsProperty = Required(AccessTools.Property(turretType, "Props"), "Props");
                angleOffsetField = Required(AccessTools.Field(propsProperty.PropertyType, "angleOffset"), "angleOffset");
                groupField = Required(AccessTools.Field(propsProperty.PropertyType, "linkedBodyPartsGroup"), "linkedBodyPartsGroup");
                smoothField = Required(AccessTools.Field(typeof(DynamicModels), "AnimalPart"), "AnimalPart");
                texturedField = Required(AccessTools.Field(typeof(DynamicModels), "SmoothTextured"), "SmoothTextured");
                // Public Api 62 drawer is called AFTER Mechs' visibility/rig checks,
                // so hidden pawns, draw toggles and third-party figure scopes work.
                Api.AddFigureDrawer(DrawFigure, FigureKinds.Mechs);
                // A scoped Harmony prefix warms the kit before the native rig is
                // built; it never suppresses native drawing if any asset is absent.
                new Harmony("guldfisk.GWD5IsoRimCompat.annihilator").Patch(
                    AccessTools.Method(typeof(Mechs), "Draw"),
                    prefix: new HarmonyMethod(typeof(AnnihilatorRender), nameof(PrepareKit)));
            }
            catch (Exception e)
            {
                Log.Error("[GWD5 IsoRim] Annihilator hooks unavailable: " + e);
            }
        }

        private static T Required<T>(T value, string name) where T : class
        {
            if (value == null) throw new MissingMemberException("Annihilator hook " + name);
            return value;
        }

        private sealed class Kit
        {
            public readonly Model[,] Torso = new Model[2,2];
            public readonly Model[] Joints = new Model[2];
            public readonly Model[,,] Legs = new Model[2,6,2];
            public readonly Model[,] Guns = new Model[2,2];
            public bool Ready = true;
        }

        private static Model Load(Kit kit, string root, string stem, bool ancient)
        {
            var model = ModelLibrary.LoadFile(Path.Combine(root, "Models", stem + (ancient ? "_ancient" : "") + ".obj"));
            kit.Ready &= model != null;
            return model;
        }

        private static Kit KitFor(ModelDef def)
        {
            string root = def.modContentPack == null ? null : def.modContentPack.RootDir;
            if (string.IsNullOrEmpty(root)) return null;
            Kit kit;
            if (!kits.TryGetValue(root, out kit))
            {
                kit = new Kit();
                for (int palette = 0; palette < 2; palette++)
                {
                    bool ancient = palette == 1;
                    kit.Torso[palette,0] = Load(kit,root,"annihilator_torso",ancient);
                    kit.Torso[palette,1] = Load(kit,root,"annihilator_torso_dmg",ancient);
                    kit.Joints[palette] = Load(kit,root,"annihilator_joints",ancient);
                    for (int leg = 0; leg < 6; leg++)
                        for (int damage = 0; damage < 2; damage++)
                            kit.Legs[palette,leg,damage] = Load(kit,root,"annihilator_leg_" + Keys[leg] + (damage == 1 ? "_dmg" : ""),ancient);
                    kit.Guns[palette,0] = Load(kit,root,"turret_annihilator_charge",ancient);
                    kit.Guns[palette,1] = Load(kit,root,"turret_annihilator_arc",ancient);
                }
                kits.Add(root,kit);
                if (!kit.Ready && failedRoots.Add(root))
                    Log.Error("[GWD5 IsoRim] Incomplete Annihilator kit; retaining assembled native model: " + root);
            }
            return kit.Ready ? kit : null;
        }

        private static void PrepareKit(Pawn pawn)
        {
            if (pawn == null || pawn.def == null || !pawnType.IsInstanceOfType(pawn)) return;
            ModelEntry entry;
            if (ModelLibrary.TryGet(pawn.def,out entry) && entry.def.defName == ModelDefName) KitFor(entry.def);
        }

        // FixedRotation East means native Animals.Track starts at 90 degrees.
        // Mechs.fixedFacing instead forces South (180), ignoring fixedRotation.
        // Our art is authored North and bypasses BOTH paths: yaw is always zero.
        public static float HullYaw(Rot4 rotation) { return 0f; }
        public static float TurretYaw(float rotation, float angleOffset) { return rotation - angleOffset; }

        public static bool LegPresent(Pawn pawn, string group)
        {
            if (pawn.health == null || pawn.health.hediffSet == null) return true;
            foreach (BodyPartRecord part in pawn.health.hediffSet.GetNotMissingParts())
                foreach (BodyPartGroupDef g in part.groups)
                    if (g.defName == group) return true;
            return false;
        }

        // Smooth functions use game ticks (pause stable), never renderer deltaTime.
        public struct Pose
        {
            public float Tuck, HullLift, WholeLift;
        }
        public static Pose EvaluatePose(string animation, int tick, int duration, bool flying, float air, float clock)
        {
            float u = Mathf.Clamp01((float)tick / Math.Max(duration - 1,1));
            float ease = u*u*(3f-2f*u);
            var p = new Pose { Tuck = Mathf.Clamp01(air), WholeLift = .75f*Mathf.Clamp01(air) };
            if (animation == "Annihilator_Jump" || animation == "Annihilator_Jump_Light")
                p.HullLift = ease;
            else if (animation == "Annihilator_Jumping") { p.Tuck = .45f*ease; p.HullLift = 1f; }
            else if (animation == "Annihilator_ReadySuspend" || animation == "Annihilator_ReadySuspend_Light")
            {
                p.Tuck = Mathf.Lerp(animation.EndsWith("_Light") ? 0f : .45f,1f,ease);
                p.HullLift = 1f-ease;
            }
            else if (animation == "Annihilator_ResetPosture") p.Tuck = 1f-ease;
            else if (animation == "Annihilator_Suspending") p.Tuck = Mathf.Clamp01(air);
            // Jump rise moves the whole assembly, keeping the swept barrels
            // clear throughout the transition. Flight also extends the hull.
            p.WholeLift += p.HullLift;
            p.HullLift = 0f;
            // One common flight transform keeps every bearing physically seated.
            p.WholeLift += .035f*Mathf.Clamp01(air)*Mathf.Sin(clock*.025f);
            return p;
        }

        public static Matrix4x4 LegPose(int leg, float tuck)
        {
            var turn = Quaternion.AngleAxis(-FoldDegrees[leg]*tuck,FoldAxes[leg]);
            return Matrix4x4.Translate(Pivots[leg]) * Matrix4x4.Rotate(turn) * Matrix4x4.Translate(-Pivots[leg]);
        }

        public static float DeckLiftOf(Pawn pawn)
        {
            if (pawn == null || pawn.Map == null || pawn.Flying) return 0f;
            var list = pawn.Position.GetThingList(pawn.Map);
            for (int i = 0; i < list.Count; i++)
            {
                var t = list[i];
                if (t == null || t.def == null || t.def.defName != "CentralRecharger") continue;
                ModelEntry recharger;
                if (ModelLibrary.TryGet(t.def, out recharger) && recharger != null && recharger.def != null && recharger.def.surfaceHeight > 0f)
                    return recharger.def.surfaceHeight * recharger.Fit(t.def).y;
            }
            return 0f;
        }

        private static bool DrawFigure(FigureDrawContext context)
        {
            Pawn pawn = context.Pawn;
            if (pawn == null || pawn.def == null || !pawnType.IsInstanceOfType(pawn) || pawn.Dead || pawn.Downed) return false;
            ModelEntry entry;
            if (!ModelLibrary.TryGet(pawn.def,out entry) || entry.def.defName != ModelDefName) return false;
            Kit kit = KitFor(entry.def);
            if (kit == null) return false;
            int palette = pawn.Faction == Faction.OfPlayer ? 0 : 1;
            bool damaged = (bool)damagedProperty.GetValue(pawn,null);
            var animation = animationField.GetValue(pawn) as AnimationDef;
            int animationTick = pawn.Drawer.renderer.renderTree.AnimationTick;
            float flight = pawn.flight == null ? 0f : pawn.flight.PositionOffsetFactor;
            float clock = Find.TickManager == null ? 0 : Find.TickManager.TicksGame;
            Pose pose = EvaluatePose(animation == null ? "" : animation.defName,animationTick,
                animation == null ? 1 : animation.durationTicks,pawn.Flying,Api.AirborneFactor(pawn),clock);
            var location = context.DrawLoc;
            float lift = Carried.LiftOf(pawn,ref location) + DeckLiftOf(pawn);
            // Same inverse of Pawn_DrawTracker.FlyingOffset used in Animals.FlightOf.
            location.z -= .6f*flight;
            var offset = (Vector3)drawOffsetField.GetValue(pawn);
            var at = new Vector3(location.x+offset.x,lift+pose.WholeLift+offset.y,location.z+offset.z);
            float yaw = HullYaw(pawn.Rotation);
            var hull = Matrix4x4.Translate(new Vector3(0,pose.HullLift,0));
            bool smoothWas = (bool)smoothField.GetValue(null), texturedWas = (bool)texturedField.GetValue(null);
            try
            {
                smoothField.SetValue(null,true); texturedField.SetValue(null,false);
                DynamicModels.DrawLocal(kit.Torso[palette,damaged ? 1 : 0],at,yaw,hull,Color.white,null);
                DynamicModels.DrawLocal(kit.Joints[palette],at,yaw,Matrix4x4.identity,Color.white,null);
                for (int leg = 0; leg < 6; leg++)
                    DynamicModels.DrawLocal(kit.Legs[palette,leg,LegPresent(pawn,Groups[leg]) ? 0 : 1],at,yaw,
                        LegPose(leg,pose.Tuck),Color.white,null);
                foreach (ThingComp comp in pawn.AllComps)
                {
                    if (!turretType.IsInstanceOfType(comp) || (bool)destroyedProperty.GetValue(comp,null)) continue;
                    var props = propsProperty.GetValue(comp,null);
                    var group = groupField.GetValue(props) as BodyPartGroupDef;
                    int leg = group == null ? -1 : Array.IndexOf(Groups,group.defName);
                    if (leg < 0 || leg == 2 || leg == 3 || !LegPresent(pawn,Groups[leg])) continue;
                    if (!(gunField.GetValue(comp) is Thing)) continue;
                    int mount = leg < 2 ? leg : leg-2;
                    Vector3 position = Mounts[mount]; // fixed armored shoulder deck, common hull transform
                    float rotation = TurretYaw((float)rotationField.GetValue(comp),(float)angleOffsetField.GetValue(props));
                    var place = Matrix4x4.Translate(position) * Matrix4x4.Rotate(Quaternion.AngleAxis(rotation,Vector3.up));
                    DynamicModels.DrawLocal(kit.Guns[palette,leg < 2 ? 0 : 1],at,0,place,Color.white,null);
                }
                Model silhouette = entry.variants[0];
                context.NoteSelectionBox(at,0,lift,
                    new Vector3(silhouette.minX,0,silhouette.minZ),
                    new Vector3(silhouette.maxX,silhouette.maxY+pose.HullLift,silhouette.maxZ));
            }
            finally
            {
                smoothField.SetValue(null,smoothWas); texturedField.SetValue(null,texturedWas);
            }
            return true;
        }
    }
}
