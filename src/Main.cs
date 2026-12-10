using System;
using System.IO;
using System.Linq;
using System.Reflection;
using Mods.BattletechUCU.Shared;

namespace Mods.BattletechUCU.Armory
{
    /// <summary>
    /// ModTek entry point (mod.json DLLEntryPoint). The Armory adds nothing to the game yet: it is planned (see
    /// docs\weapons.html) and is built, versioned and deployed with the other BattletechUCU mods so it is ready when
    /// its first weapons arrive. Weapons will be ModTek data (WeaponDef JSON in mod.json's Manifest) reusing the game's
    /// models, effects and sounds; code only for behaviour no stock weapon has.
    /// </summary>
    public static class Main
    {
        public static void Init(string modDirectory, string settingsJson)
        {
            Log.Open(Path.Combine(modDirectory, "Mods.BattletechUCU.Armory.log"));
            var a = (AssemblyInformationalVersionAttribute)Attribute.GetCustomAttribute(typeof(Main).Assembly, typeof(AssemblyInformationalVersionAttribute));
            // The weapons are data (data\\weapon, data\\merges in the mod.json Manifest): ModTek loads them, no code runs for them.
            // data\\weapon, plus data\\weapon-<DLC> folders that ModTek loads only for owners of that DLC (RequiredContentPack).
            string data = Path.Combine(modDirectory, "data");
            int weapons = Directory.Exists(data) ? Directory.GetDirectories(data, "weapon*").Sum(d => Directory.GetFiles(d, "*.json").Length) : 0;
            Log.Info("Mods.BattletechUCU.Armory loaded v" + (a?.InformationalVersion ?? "?") + ": " + weapons + " weapons in the shops, DLC ones included (data\\weapon*; plan: docs\\plan.md)");
        }
    }
}
