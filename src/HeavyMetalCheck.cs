using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using BattleTech.Data;
using HarmonyLib;
using Mods.BattletechUCU.Shared;

namespace Mods.BattletechUCU.Weapons
{
    /// <summary>
    /// Logs, once the game knows which DLC the player owns, how many of the Weapons mod's Heavy Metal weapons it will show.
    /// The gating itself is ModTek's: mod.json gives data\weapon-heavymetal "RequiredContentPack": "heavymetal", and
    /// ModTek's ContentPackIndex.IsResourceOwned then says false for them without Heavy Metal (MAT-T643). Only reads.
    /// </summary>
    public static class HeavyMetalCheck
    {
        static string[] ids = new string[0];
        static bool logged;

        /// <summary>The weapon ids in data\weapon-heavymetal (file name = the def's Description.Id).</summary>
        public static string[] IdsIn(string folder) =>
            Directory.Exists(folder)
                ? Directory.GetFiles(folder, "*.json").Select(Path.GetFileNameWithoutExtension).OrderBy(s => s, StringComparer.Ordinal).ToArray()
                : new string[0];

        /// <summary>The log line: how many of the ids the game reports owned, and whether that matches the pack.</summary>
        public static string Report(bool packOwned, IList<string> ids, Func<string, bool> isOwned)
        {
            int shown = ids.Count(isOwned);
            bool right = packOwned ? shown == ids.Count : shown == 0;
            return "Heavy Metal " + (packOwned ? "owned" : "not owned") + ": " + shown + " of " + ids.Count
                + " Heavy Metal weapons from the Weapons mod available" + (right ? "" : " (expected " + (packOwned ? ids.Count : 0) + ")");
        }

        internal static void Install(string modDirectory)
        {
            try
            {
                ids = IdsIn(Path.Combine(modDirectory, "data", "weapon-heavymetal"));
                var target = AccessTools.Method(typeof(ContentPackIndex), "TryFinalizeDataLoad");
                if (target == null) { Log.Info("heavy metal check: ContentPackIndex.TryFinalizeDataLoad not found; not checked"); return; }
                new Harmony("mindattic.Mods.BattletechUCU.Weapons.HeavyMetalCheck")
                    .Patch(target, postfix: new HarmonyMethod(typeof(HeavyMetalCheck), nameof(Loaded)));
            }
            catch (Exception e) { Log.Error("heavy metal check: patch failed; not checked", e); }
        }

        static void Loaded(ContentPackIndex __instance)
        {
            try
            {
                if (logged || ids.Length == 0 || !__instance.AllContentPacksLoaded()) return;
                logged = true;
                Log.Info(Report(__instance.IsContentPackOwned("heavymetal"), ids, __instance.IsResourceOwned));
            }
            catch (Exception e) { Log.Error("heavy metal check failed", e); }
        }
    }
}
