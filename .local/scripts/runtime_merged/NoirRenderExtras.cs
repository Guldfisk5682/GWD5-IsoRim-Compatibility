using System;
using System.Reflection;
using HarmonyLib;
using IsoRim;
using UnityEngine;
using Verse;

namespace GWD5IsoRimCompat
{
    // IsoRim skips the pawn render tree after Mechs.Draw succeeds. Recreate
    // only the four GWD5 orbital pods from their live comp state, in 3D.
    [StaticConstructorOnStartup]
    public static class NoirRenderExtras
    {
        private static readonly Type cannonType;
        private static readonly FieldInfo gunField, rotationField, offsetField, angleOffsetField, smoothField;
        private static readonly PropertyInfo propsProperty, angleProperty, destroyedProperty;

        static NoirRenderExtras()
        {
            cannonType = AccessTools.TypeByName("GD3.CompFloatingCannon");
            if (cannonType == null) return;
            gunField = AccessTools.Field(cannonType, "gun");
            rotationField = AccessTools.Field(cannonType, "curRotation");
            propsProperty = AccessTools.Property(cannonType, "Props");
            angleProperty = AccessTools.Property(cannonType, "Angle");
            destroyedProperty = AccessTools.Property(cannonType, "TurretDestroyed");
            offsetField = AccessTools.Field(propsProperty?.PropertyType, "offset");
            angleOffsetField = AccessTools.Field(propsProperty?.PropertyType, "angleOffset");
            smoothField = AccessTools.Field(typeof(DynamicModels), "AnimalPart");
            if (gunField == null || rotationField == null || angleProperty == null ||
                offsetField == null || angleOffsetField == null || destroyedProperty == null || smoothField == null)
            {
                Log.Error("[GWD5 IsoRim] Orbital pod render hooks are unavailable.");
                return;
            }
            new Harmony("guldfisk.GWD5IsoRimCompat.noirExtras").Patch(
                AccessTools.Method(typeof(Mechs), "Draw"),
                postfix: new HarmonyMethod(typeof(NoirRenderExtras), nameof(AfterMechDraw)));
        }

        public static bool UsesOrbitalPods(string modelDef) =>
            modelDef == "R3D_GWD5_BlackTesseron" || modelDef == "R3D_GWD5_Exp10A_Mech_BlackTesseron_player";

        // Matches PawnRenderNodeWorker_FloatingCannon's world-axis orbit.
        // Raised into real 3D space so emitters clear the recoiling flank gun.
        public static Vector3 OrbitOffset(float angle, float radius)
        {
            float radians = angle * Mathf.Deg2Rad;
            return new Vector3(radius * Mathf.Cos(radians), 1.13f, radius * Mathf.Sin(radians));
        }

        // curRotation already includes GWD5's sprite angleOffset (-90).
        // Our exported emitter aims along +X, whose zero-to-north turn is -90.
        public static float PodYaw(float rotation, float angleOffset) => rotation - angleOffset - 90f;

        private static void AfterMechDraw(Pawn pawn, Vector3 drawLoc, bool __result)
        {
            if (!__result || pawn == null || pawn.DeadOrDowned || pawn.def == null ||
                !ModelLibrary.TryGet(pawn.def, out var entry) || !UsesOrbitalPods(entry.def?.defName)) return;
            foreach (var comp in pawn.AllComps)
            {
                if (!cannonType.IsInstanceOfType(comp) || (bool)destroyedProperty.GetValue(comp)) continue;
                var gun = gunField.GetValue(comp) as Thing;
                if (gun == null) continue;
                var model = WeaponModels.ModelOf(gun);
                if (model == null) continue;
                float angle = (float)angleProperty.GetValue(comp);
                var props = propsProperty.GetValue(comp);
                float radius = (float)offsetField.GetValue(props);
                float angleOffset = (float)angleOffsetField.GetValue(props);
                float rotation = (float)rotationField.GetValue(comp);
                var local = OrbitOffset(angle, radius);
                var location = drawLoc;
                float lift = Carried.LiftOf(pawn, ref location);
                var position = new Vector3(location.x + local.x, lift + local.y + Hover.Current(pawn), location.z + local.z);
                bool smoothWas = (bool)smoothField.GetValue(null);
                try
                {
                    smoothField.SetValue(null, true);
                    // DrawLocal applies IsoRim's vertical squash and floor placement.
                    DynamicModels.DrawLocal(model, position, PodYaw(rotation, angleOffset), Matrix4x4.identity, Color.white, null);
                }
                finally { smoothField.SetValue(null, smoothWas); }
            }
        }
    }
}
