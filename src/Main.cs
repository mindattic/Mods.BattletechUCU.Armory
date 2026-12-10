using System;
using System.IO;
using System.Reflection;
using Mods.BattletechUCU.MechCommander.Shared;

namespace Mods.BattletechUCU.MechCommander.Armory
{
    /// <summary>
    /// ModTek entry point (mod.json DLLEntryPoint). The Armory adds nothing to the game yet: it is planned (see
    /// docs\weapons.html) and is built, versioned and deployed with the other MechCommander mods so it is ready when
    /// its first weapons arrive. Weapons will be ModTek data (WeaponDef JSON in mod.json's Manifest) reusing the game's
    /// models, effects and sounds; code only for behaviour no stock weapon has.
    /// </summary>
    public static class Main
    {
        public static void Init(string modDirectory, string settingsJson)
        {
            Log.Open(Path.Combine(modDirectory, "Mods.BattletechUCU.MechCommander.Armory.log"));
            var a = (AssemblyInformationalVersionAttribute)Attribute.GetCustomAttribute(typeof(Main).Assembly, typeof(AssemblyInformationalVersionAttribute));
            Log.Info("Mods.BattletechUCU.MechCommander.Armory loaded v" + (a?.InformationalVersion ?? "?") + ": no weapons yet (planned, see docs\\weapons.html)");
        }
    }
}
