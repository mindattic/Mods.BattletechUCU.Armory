# Mods.BattletechUCU.MechCommander.Armory

Planned ModTek/Harmony mod for **BATTLETECH UCU** in the owner's **MechCommander** family (2026-12-10): add MechWarrior 5 weapons (then equipment, pilots, ...) by reusing the game's assets, distributed across Campaign and Career. Research stage: `docs/weapons.html` is the survey (owner reviews it later). The mod is a skeleton (`src/Main.cs` logs that it is loaded, adds nothing) so it is built, versioned and deployed with the others; don't add weapons until the owner asks. Current focus is CampaignCoop/CareerCoop and BattleLog.

## Rules shared by every MechCommander mod
- One name, no hyphen, for repo, GitHub, game Mods folder, DLL, log, mod.json Name and C# namespace: `Mods.BattletechUCU.MechCommander.Armory`. Version = the UCU release (`TARGET_VERSION.txt`). The only file in `dist\` is `MechCommander.Armory.<UCU release>.zip`.
- Built by MechCommander Shared: the csproj sets `ModName` and imports `..\Mods.BattletechUCU.MechCommander.Shared\build\Mod.targets`; Shared's `src\Common` (Log, SettingsReader) is compiled in. `build.ps1` deploys into `<GameDir>\Mods\Mods.BattletechUCU.MechCommander.Armory` (its own folder), like every MechCommander mod. Shared's nightly UCU watch bumps, tests, pushes and deploys it (`tools\mods.json`).
- Works alone and in any combination with the other MechCommander mods: no references or DependsOn between them; links only through a public `...Api` class found by name at runtime.
- Anything that runs in battle is deterministic (co-op runs every order on every player's game). A patch never stops the game: catch, log, carry on.
- Weapons are data (WeaponDef/AmmunitionDef JSON in the ModTek manifest) reusing PrefabIdentifier, WeaponEffectID and an existing Type/WeaponSubType (both are fixed C# enums); code only for new behaviour (Streak, ammo modes, rifles vs armor, hand-held melee).
