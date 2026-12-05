using System;
using System.Collections;
using System.Collections.Generic;
using System.Reflection;
using HarmonyLib;
using IsoRim;
using Verse;
using UnityEngine;
using RimWorld;

namespace GWD5IsoRimCompat
{
    // Api 82 normally excludes faction materials from age weathering, even on
    // wild mechanoids. Cataphract's supplied 100+ sprite ages its ivory paint
    // together with its armor. Keep this correction local to that wild look.
    [StaticConstructorOnStartup]
    public static class CataphractAncientPaint
    {
        private static readonly FieldInfo rigBody, pieceModel;
        private static readonly Func<int, Vector3> wornOffset;
        private static readonly Dictionary<Model, Model[]> wildWorn = new Dictionary<Model, Model[]>();

        static CataphractAncientPaint()
        {
            try
            {
                var pick = AccessTools.Method(typeof(Mechs), "Pick");
                var rig = AccessTools.Method(typeof(Mechs), "RigFor").ReturnType;
                var pieces = AccessTools.Field(rig, "pieces").FieldType.GetGenericArguments()[0];
                rigBody = AccessTools.Field(rig, "body");
                pieceModel = AccessTools.Field(pieces, "model");
                wornOffset = (Func<int, Vector3>)AccessTools.Method(typeof(Mechs), "WornOffset").CreateDelegate(typeof(Func<int, Vector3>));
                new Harmony("guldfisk.GWD5IsoRimCompat.cataphractAncientPaint").Patch(pick,
                    prefix: new HarmonyMethod(typeof(CataphractAncientPaint), nameof(PickWildAncient)));
            }
            catch (Exception e)
            {
                // Private API drift must leave the model's native age look available.
                Log.Warning("[GWD5 IsoRim] Native Cataphract weathering retained: " + e.Message);
            }
        }

        private static bool PickWildAncient(object rig, ModelDef def, object p, int worn, bool marked, ref Model __result)
        {
            if (def?.defName != "R3D_GWD5_CataphractCentipede" || marked || worn < 0 || worn > 2)
                return true;
            var source = (Model)(p == null ? rigBody.GetValue(rig) : pieceModel.GetValue(p));
            if (source == null) return true;
            if (!wildWorn.TryGetValue(source, out var looks))
            {
                looks = new Model[3];
                wildWorn.Add(source, looks);
            }
            if (looks[worn] == null)
                looks[worn] = ObjLoader.Weathered(source, wornOffset(worn), null);
            __result = looks[worn];
            return false;
        }
    }

    // IsoRim treats every mismatched weapon slot as a generic held-gun draw.
    // For our two alternative slots that would duplicate the equipped weapon.
    // Suppress only that fallback while a registered matching slot is drawn.
    [StaticConstructorOnStartup]
    public static class MarineWeaponSelection
    {
        [ThreadStatic] private static Thing suppressedWeapon;
        private static readonly MethodInfo rigFor;
        private static readonly FieldInfo rigPieces, pieceDef, pieceTip;
        private static readonly Func<Pawn, float> sizeOf;
        private delegate float? DrawnYaw(Pawn pawn, out int age);
        private static readonly DrawnYaw drawnYaw;

        static MarineWeaponSelection()
        {
            var draw = AccessTools.Method(typeof(Mechs), "Draw");
            var held = AccessTools.Method(typeof(IsoRim.Patches), "HeldWeapon3D");
            if (draw == null || held == null)
            {
                Log.Error("[GWD5 IsoRim] Marine weapon selection targets are unavailable.");
                return;
            }
            var harmony = new Harmony("guldfisk.GWD5IsoRimCompat.weaponSelection");
            harmony.Patch(draw,
                prefix: new HarmonyMethod(typeof(MarineWeaponSelection), nameof(BeginDraw)),
                finalizer: new HarmonyMethod(typeof(MarineWeaponSelection), nameof(EndDraw)));
            harmony.Patch(held,
                prefix: new HarmonyMethod(typeof(MarineWeaponSelection), nameof(AllowHeldWeapon)));
            try
            {
                rigFor = AccessTools.Method(typeof(Mechs), "RigFor") ?? throw new MissingMethodException("Mechs.RigFor");
                rigPieces = AccessTools.Field(rigFor.ReturnType, "pieces") ?? throw new MissingFieldException("Rig.pieces");
                var pieceType = rigPieces.FieldType.GetGenericArguments()[0];
                pieceDef = AccessTools.Field(pieceType, "def") ?? throw new MissingFieldException("Piece.def");
                pieceTip = AccessTools.Field(pieceType, "tip") ?? throw new MissingFieldException("Piece.tip");
                sizeOf = (Func<Pawn, float>)AccessTools.Method(typeof(Animals), "SizeOf").CreateDelegate(typeof(Func<Pawn, float>));
                drawnYaw = (DrawnYaw)AccessTools.Method(typeof(Animals), "DrawnYaw").CreateDelegate(typeof(DrawnYaw));
                harmony.Patch(AccessTools.Method(typeof(Mechs), "MeasureGun"),
                    prefix: new HarmonyMethod(typeof(MarineWeaponSelection), nameof(MeasureSelectedGun)));
            }
            catch (Exception e)
            {
                // A future IsoRim private rig change must not disable the render
                // selection guard or prevent the pack's models from loading.
                Log.Warning("[GWD5 IsoRim] Native muzzle measurement retained: " + e.Message);
            }
        }

        public static bool UsesAlternativeMounts(string modelDef, string weaponDef)
        {
            return (modelDef == "R3D_GWD5_MarineLancer" &&
                (weaponDef == "Gun_MarineChargeLance" || weaponDef == "Gun_MarinePsyLance"))
                || (modelDef == "R3D_GWD5_CataphractCentipede" &&
                (weaponDef == "CataphractCentipede_FY" || weaponDef == "CataphractCentipede_SR"));
        }

        private static void BeginDraw(Pawn pawn, out Thing __state)
        {
            __state = suppressedWeapon;
            suppressedWeapon = null;
            var gun = pawn?.equipment?.Primary;
            if (gun != null && pawn.def != null && ModelLibrary.TryGet(pawn.def, out var entry)
                && UsesAlternativeMounts(entry.def?.defName, gun.def.defName))
            {
                suppressedWeapon = gun;
            }
        }

        // A finalizer restores the nested draw state even if another mod throws.
        private static Exception EndDraw(Exception __exception, Thing __state)
        {
            suppressedWeapon = __state;
            return __exception;
        }

        private static bool AllowHeldWeapon(Thing weapon, ref bool __result)
        {
            if (suppressedWeapon == null || !ReferenceEquals(weapon, suppressedWeapon))
                return true;
            __result = true;
            return false;
        }

        public static bool TrySelectedTip(object rig, string weapon, out Vector3 tip)
        {
            tip = default;
            if (rig == null || rigPieces == null || pieceDef == null || pieceTip == null) return false;
            foreach (var piece in (IEnumerable)rigPieces.GetValue(rig))
                if (((MechPart)pieceDef.GetValue(piece)).weapon == weapon)
                {
                    tip = (Vector3)pieceTip.GetValue(piece);
                    return true;
                }
            return false;
        }

        // Native MeasureGun stops at the first weapon slot, even for the other
        // equipped def. Use the selected native piece and its upper-body pivot
        // so off-screen shots have the same muzzle as the drawn Marine.
        private static bool MeasureSelectedGun(Pawn pawn, ThingDef gun, Vector3 dir,
            ref Vector3 at, ref bool __result)
        {
            if (pawn == null || gun == null || pawn.def == null || pawn.equipment?.Primary?.def != gun
                || pawn.GetPosture() != PawnPosture.Standing || !ModelLibrary.TryGet(pawn.def, out var entry)
                || !entry.HasModel || !UsesAlternativeMounts(entry.def?.defName, gun.defName)) return true;
            var rig = rigFor.Invoke(null, new object[] { entry, -1 });
            if (!TrySelectedTip(rig, gun.defName, out var tip)) return true;
            float yaw = drawnYaw(pawn, out _) ?? pawn.Rotation.AsAngle;
            float aim = dir.sqrMagnitude > .0001f ? dir.AngleFlat() : yaw;
            float size = entry.def.scale * (entry.def.lookBy == "lifeStage" ? 1f : sizeOf(pawn));
            var pivot = entry.def.mechParts.Find(p => p.motion == "upper")?.pivot ?? Vector3.zero;
            var local = Matrix4x4.Translate(pivot) * Matrix4x4.Rotate(Quaternion.AngleAxis(Mathf.DeltaAngle(yaw, aim), Vector3.up))
                * Matrix4x4.Translate(-pivot);
            var whole = Matrix4x4.Translate(new Vector3(0, Hover.Current(pawn), 0)) * Matrix4x4.Scale(Vector3.one * size);
            var loc = pawn.DrawPos;
            float lift = Carried.LiftOf(pawn, ref loc);
            var point = Quaternion.AngleAxis(yaw, Vector3.up) * (whole * local).MultiplyPoint3x4(tip);
            at = new Vector3(loc.x + point.x, lift + point.y, loc.z + point.z);
            __result = true;
            return false;
        }
    }
}
