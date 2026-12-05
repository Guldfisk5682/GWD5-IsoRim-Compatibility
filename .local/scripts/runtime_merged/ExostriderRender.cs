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
    // Staged Batch 9 + Expanded Batch 11 player Exostrider hooks. No GD3/MK3expand
    // assembly reference. Native TurretTop's Building_Turret parent hook drives
    // the main +X topModel at topHeight.
    [StaticConstructorOnStartup]
    public static class ExostriderRender
    {
        public const string HullDef = "R3D_GWD5_Exostrider";
        public const string PlayerHullDef = "R3D_GWD5_Expanded_ExostriderPlayer";
        public const string WoundedState = "gwd5_exostrider_wounded";
        public const string LitState = "gwd5_puzzle_lit";
        public const string HarmonyId = "guldfisk.GWD5IsoRimCompat.exostrider.batch9";
        private static readonly Type exoType, shoulderType, playerExoType, playerShoulderType, puzzleType;
        private static readonly FieldInfo health, extensionHealth, target, changeAngle, turretDef, shoulderOffset;
        private static readonly FieldInfo playerHealth, playerExtensionHealth, playerTarget, playerChangeAngle, playerTurretDef, playerShoulderOffset;
        private static readonly FieldInfo puzzleState, puzzleIsPuzzle, smooth, textured;
        private static readonly PropertyInfo extension, top, playerExtension, playerTop, puzzleProps;
        private static readonly Action<ThingWithComps, Vector3, bool> baseDraw;
        private static readonly Dictionary<string, Kit> kits = new Dictionary<string, Kit>();

        static ExostriderRender()
        {
            try
            {
                exoType = AccessTools.TypeByName("GD3.Exostrider");
                shoulderType = AccessTools.TypeByName("GD3.CompExostriderTurret");
                playerExoType = AccessTools.TypeByName("MK3expand.ExostriderPlayerBase");
                playerShoulderType = AccessTools.TypeByName("MK3expand.CompExostriderTurretPlayer");
                puzzleType = AccessTools.TypeByName("GD3.CompPuzzle");
                var harmony = new Harmony(HarmonyId);
                bool hasBase = exoType != null && shoulderType != null;
                bool hasPlayer = playerExoType != null && playerShoulderType != null;
                if (hasBase || hasPlayer)
                {
                    smooth = Required(AccessTools.Field(typeof(DynamicModels), "AnimalPart"), "AnimalPart");
                    textured = Required(AccessTools.Field(typeof(DynamicModels), "SmoothTextured"), "SmoothTextured");
                    baseDraw = AccessTools.MethodDelegate<Action<ThingWithComps, Vector3, bool>>(
                        AccessTools.DeclaredMethod(typeof(ThingWithComps), "DrawAt", new[] { typeof(Vector3), typeof(bool) }),
                        null, false, (Type[])null);
                }
                if (hasBase)
                {
                    health = Required(AccessTools.Field(exoType, "health"), "Exostrider.health");
                    extension = Required(AccessTools.Property(exoType, "extension"), "Exostrider.extension");
                    extensionHealth = Required(AccessTools.Field(extension.PropertyType, "health"), "extension.health");
                    top = Required(AccessTools.Property(exoType, "Top"), "Exostrider.Top");
                    target = Required(AccessTools.Field(shoulderType, "currentTarget"), "shoulder.currentTarget");
                    var props = Required(AccessTools.Property(shoulderType, "Props"), "shoulder.Props").PropertyType;
                    changeAngle = Required(AccessTools.Field(props, "changeAngle"), "shoulder.changeAngle");
                    turretDef = Required(AccessTools.Field(props, "turretDef"), "shoulder.turretDef");
                    shoulderOffset = Required(AccessTools.Field(props, "drawOffset"), "shoulder.drawOffset");
                    harmony.Patch(Required(AccessTools.DeclaredMethod(exoType, "DrawAt"), "Exostrider.DrawAt"),
                        prefix: new HarmonyMethod(typeof(ExostriderRender), nameof(ExostriderPrefix)));
                    harmony.Patch(Required(AccessTools.DeclaredMethod(shoulderType, "PostDraw"), "shoulder.PostDraw"),
                        prefix: new HarmonyMethod(typeof(ExostriderRender), nameof(ShoulderPrefix)));
                }
                if (hasPlayer)
                {
                    playerHealth = Required(AccessTools.Field(playerExoType, "health"), "ExostriderPlayerBase.health");
                    playerExtension = Required(AccessTools.Property(playerExoType, "extension"), "ExostriderPlayerBase.extension");
                    playerExtensionHealth = Required(AccessTools.Field(playerExtension.PropertyType, "health"), "playerExtension.health");
                    playerTop = Required(AccessTools.Property(playerExoType, "Top"), "ExostriderPlayerBase.Top");
                    playerTarget = Required(AccessTools.Field(playerShoulderType, "currentTarget"), "playerShoulder.currentTarget");
                    var playerProps = Required(AccessTools.Property(playerShoulderType, "Props"), "playerShoulder.Props").PropertyType;
                    playerChangeAngle = Required(AccessTools.Field(playerProps, "changeAngle"), "playerShoulder.changeAngle");
                    playerTurretDef = Required(AccessTools.Field(playerProps, "turretDef"), "playerShoulder.turretDef");
                    playerShoulderOffset = Required(AccessTools.Field(playerProps, "drawOffset"), "playerShoulder.drawOffset");
                    harmony.Patch(Required(AccessTools.DeclaredMethod(playerExoType, "DrawAt"), "ExostriderPlayerBase.DrawAt"),
                        prefix: new HarmonyMethod(typeof(ExostriderRender), nameof(ExostriderPrefix)));
                    harmony.Patch(Required(AccessTools.DeclaredMethod(playerShoulderType, "PostDraw"), "playerShoulder.PostDraw"),
                        prefix: new HarmonyMethod(typeof(ExostriderRender), nameof(ShoulderPrefix)));
                }
                if (puzzleType != null)
                {
                    puzzleState = Required(AccessTools.Field(puzzleType, "state"), "CompPuzzle.state");
                    puzzleProps = Required(AccessTools.Property(puzzleType, "Props"), "CompPuzzle.Props");
                    puzzleIsPuzzle = Required(AccessTools.Field(puzzleProps.PropertyType, "isPuzzle"), "CompPuzzle.isPuzzle");
                    harmony.Patch(Required(AccessTools.DeclaredMethod(puzzleType, "PostDraw"), "CompPuzzle.PostDraw"),
                        prefix: new HarmonyMethod(typeof(ExostriderRender), nameof(PuzzlePrefix)));
                }
                Api.AddModelState(ModelState);
            }
            catch (Exception e) { Log.Error("[GWD5 IsoRim] Batch 9 hooks unavailable: " + e); }
        }

        public static bool IsSupportedHull(string defName)
        {
            return defName == HullDef || defName == PlayerHullDef;
        }

        public static bool IsSubTurret(string defName)
        {
            return defName == "Artillery_Exostrider_Sub" || defName == "Artillery_Exostrider_SubPlayer";
        }

        private static T Required<T>(T value, string name) where T : class
        {
            if (value == null) throw new MissingMemberException("Batch 9 " + name);
            return value;
        }

        private static bool IsWounded(Thing thing, FieldInfo hField, PropertyInfo extProp, FieldInfo extHField)
        {
            if (hField == null || extProp == null || extHField == null) return false;
            object ext = extProp.GetValue(thing, null);
            return ext != null && (int)hField.GetValue(thing) <= (int)extHField.GetValue(ext) / 2;
        }

        public static string ModelState(Thing thing)
        {
            if (thing == null || thing.def == null) return null;
            if (exoType != null && exoType.IsInstanceOfType(thing))
                return IsWounded(thing, health, extension, extensionHealth) ? WoundedState : null;
            if (playerExoType != null && playerExoType.IsInstanceOfType(thing))
                return IsWounded(thing, playerHealth, playerExtension, playerExtensionHealth) ? WoundedState : null;
            var twc = thing as ThingWithComps;
            if (twc == null || puzzleType == null || puzzleState == null || !IsPillar(thing.def.defName)) return null;
            foreach (ThingComp comp in twc.AllComps)
                if (puzzleType.IsInstanceOfType(comp))
                    return !(bool)puzzleIsPuzzle.GetValue(puzzleProps.GetValue(comp, null)) || (bool)puzzleState.GetValue(comp)
                        ? LitState : null;
            return null;
        }

        private static bool IsPillar(string name)
        {
            return name == "PuzzlePillar_True" || name == "PuzzlePillar_False" || name == "PuzzlePillar_Center";
        }

        private sealed class Kit
        {
            public Model Sub, Charge, PlayerCharge;
            public bool Ready;
        }

        private static Kit ReadyKit(Thing thing)
        {
            if (thing == null || thing.def == null || !Api.ModelStandsIn(thing)) return null;
            ModelEntry entry;
            if (!ModelLibrary.TryGet(thing.def, out entry) || !IsSupportedHull(entry.def.defName) || entry.top == null
                || entry.byState == null || !entry.byState.ContainsKey(WoundedState)) return null;
            string root = entry.def.modContentPack == null ? null : entry.def.modContentPack.RootDir;
            if (string.IsNullOrEmpty(root)) return null;
            Kit kit;
            if (!kits.TryGetValue(root, out kit))
            {
                string playerChargePath = Path.Combine(root, "Models", "exp_exostrider_player_cannon_charge.obj");
                kit = new Kit {
                    Sub = ModelLibrary.LoadFile(Path.Combine(root, "Models", "exostrider_cannon_sub.obj")),
                    Charge = ModelLibrary.LoadFile(Path.Combine(root, "Models", "exostrider_cannon_charge.obj")),
                    PlayerCharge = File.Exists(playerChargePath) ? ModelLibrary.LoadFile(playerChargePath) : null };
                kit.Ready = kit.Sub != null && kit.Charge != null;
                kits.Add(root, kit);
            }
            return kit.Ready ? kit : null;
        }

        // Full source DrawAt contains the flat gun, damage flash and a plane
        // health bar. In 3D use the native rotating top and the nonvirtual base
        // draw, preserving every comp. A missing kit or 2D view runs the source.
        private static bool ExostriderPrefix(Building_Turret __instance, Vector3 drawLoc, bool flip)
        {
            bool isPlayer = playerExoType != null && playerExoType.IsInstanceOfType(__instance);
            PropertyInfo topProp = isPlayer ? playerTop : top;
            if (baseDraw == null || topProp == null || ReadyKit(__instance) == null) return true;
            var turretTop = topProp.GetValue(__instance, null) as TurretTop;
            if (turretTop == null) return true;
            // Native TurretTop.DrawTurret prefix consumes topModel and follows
            // Top.CurRotation for every Building_Turret, including GD3.Exostrider & ExostriderPlayerBase.
            turretTop.DrawTurret(drawLoc, Vector3.zero, 0f);
            baseDraw(__instance, drawLoc, flip);
            return false;
        }

        public static Vector3 ShoulderMount(bool sub, bool right)
        {
            return sub ? new Vector3(right ? 2.45f : -2.45f, 4.14f, 3.20f)
                       : new Vector3(right ? 2.52f : -2.52f, 4.14f, .60f);
        }

        // +X-authored barrels: native Unity yaw 90 is South (-Z).
        // GWD5's public curRotation is never written; its PostDraw instead
        // shadows it with a target-derived local variable. Read the real target.
        public static float ShoulderYaw(bool changes, LocalTargetInfo aim, Vector3 ground)
        {
            if (!changes || !aim.IsValid) return 90f;
            Vector3 delta = aim.CenterVector3 - ground;
            if (delta.x * delta.x + delta.z * delta.z < .000001f) return 90f;
            return Mathf.Atan2(delta.x, delta.z) * Mathf.Rad2Deg - 90f;
        }

        private static bool ShoulderPrefix(ThingComp __instance)
        {
            bool isPlayer = playerShoulderType != null && playerShoulderType.IsInstanceOfType(__instance);
            Type expectedParent = isPlayer ? playerExoType : exoType;
            var parent = __instance.parent;
            if (expectedParent == null || !expectedParent.IsInstanceOfType(parent)) return true;
            Kit kit = ReadyKit(parent);
            if (kit == null) return true;
            var gun = (isPlayer ? playerTurretDef : turretDef).GetValue(__instance.props) as ThingDef;
            if (gun == null) return true;
            bool sub = IsSubTurret(gun.defName);
            if (!sub && gun.defName != "Artillery_Exostrider_Charge") return true;
            // drawOffset is read for handedness; fixed deck positions are the
            // exact same generated 3D rig used in previews and collision tests.
            Vector3 sourceOffset = (Vector3)(isPlayer ? playerShoulderOffset : shoulderOffset).GetValue(__instance.props);
            Vector3 mount = ShoulderMount(sub, sourceOffset.x > 0f);
            Vector3 at = parent.DrawPos; at.y = 0f;
            float yaw = ShoulderYaw((bool)(isPlayer ? playerChangeAngle : changeAngle).GetValue(__instance.props),
                (LocalTargetInfo)(isPlayer ? playerTarget : target).GetValue(__instance), at + new Vector3(mount.x, 0f, mount.z));
            var local = Matrix4x4.Translate(mount) * Matrix4x4.Rotate(Quaternion.AngleAxis(yaw, Vector3.up));
            bool oldSmooth = (bool)smooth.GetValue(null), oldTextured = (bool)textured.GetValue(null);
            try
            {
                smooth.SetValue(null, true); textured.SetValue(null, false);
                Model chargeModel = isPlayer && kit.PlayerCharge != null ? kit.PlayerCharge : kit.Charge;
                DynamicModels.DrawLocal(sub ? kit.Sub : chargeModel, at, 0f, local, Color.white, null);
            }
            finally { smooth.SetValue(null, oldSmooth); textured.SetValue(null, oldTextured); }
            return false;
        }

        private static bool PuzzlePrefix(ThingComp __instance)
        {
            return __instance.parent == null || __instance.parent.def == null
                || !IsPillar(__instance.parent.def.defName) || !Api.ModelStandsIn(__instance.parent);
        }
    }
}
