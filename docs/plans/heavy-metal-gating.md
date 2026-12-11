# Plan: the 18 Heavy Metal weapons only for its owners (MAT-T643)

Written 2026-12-10 for another CLI to carry out. Nothing here has been done yet.

## The problem
The README and the Nexus page say 18 Armory weapons "build on Heavy Metal's weapons and load only for its owners". That isn't true today:
- `mod.json` marks `data/weapon-heavymetal` and `data/merges-heavymetal` with `"RequiredContentPack": "heavymetal"`, but ModTek ignores that field.
- The Heavy Metal asset bundle (`BattleTech_Data/StreamingAssets/data/assetbundles/heavymetal`, 610 MB) is in the base Steam depot 637092, so the models load for everyone.

So every player gets all 18 weapons, plus the 3 shop merges that sell them, whether or not they own the DLC.

The 18 weapons:
- LB-X: LB 2/5/10/20-X, each in S and B forms (`Weapon_Autocannon_LB{2,5,10,20}X{S,B}_0-ARMORY`)
- Clan LB-X (`CLB{2,5,10,20}X`)
- Clan Ultra ACs (`CUAC{2,5,10,20}`)
- SRM Inferno 4/6 (`Weapon_Inferno_INF{4,6}_0-ARMORY`)

The 5 Armory ammo types (LB-X and Inferno) stay for everyone. They are Armory's own and harmless without their weapons.

## The decision (recommended)
Gate the weapons in code, so the docs become true and nobody gets DLC content they didn't buy. Use the game's own ownership system, not a check of our own.

## How the game does it (decompiled UCU 2.4.5-5B, Assembly-CSharp; nothing decompiled goes in the repo)
- `BattleTech.Data.ContentPackIndex` (on `DataManager.ContentPackIndex`):
  - `private Dictionary<string, string> resourceMap` maps a resource id to its content pack ("heavymetal").
  - `IsResourceOwned(id)` returns `loadedContentPacks[pack].Owned` for a mapped id, and `true` for an unmapped one. Armory's ids are unmapped today, so the game treats them as owned.
  - `IsContentPackOwned(name, strict)`.
  - `TrackContentPackAddendum(resourceId, VersionManifestAddendum)` fills `resourceMap` from each pack's manifest.
- `BattleTechResourceLocator.RefreshTypedEntries()` and `AllEntriesOfResource(type, filterByOwnership)` drop unowned entries. The shops, salvage, Skirmish Mech lists and Mech Lab all filter with `IsResourceOwned`.
- Test switch built into the game: start it with env **`BTU6_DENY_CONTENT_PACKS=heavymetal`** to play as a non-owner (`ContentPackIndex.DeniedContentPacksForTest`).

## Steps
1. **See it first.** Start the game with `BTU6_DENY_CONTENT_PACKS=heavymetal` and today's Armory. Check that the game's own Heavy Metal weapons are gone from a store (a high-tech planet's store, or COOP > CHEATS if CampaignCoop is installed) and the Armory ones are not. This confirms the switch works and the gap is real. Log what you see in the ticket.
2. **Map Armory's ids to the pack.** In `src/Main.cs`, or a new `src/Patches/HeavyMetalGate.cs`, add a Harmony postfix on `ContentPackIndex.TrackContentPackAddendum`:
   - When `resourceId == "heavymetal"`, add each id from `data/weapon-heavymetal/*.json` (the file name without `.json`, which is the def's `Description.Id`) to `resourceMap` with value `"heavymetal"`.
   - Use `Traverse`/`AccessTools.Field`.
   - Read the ids from the folder at Init, so the list is never hand-kept.
   - Skip ids already mapped, because `Dictionary.Add` throws.
   - Catch and log every failure ("a patch must never stop the game").
   - If the pack is tracked before mods load (check the order in the log), also map them once at Init when `ContentPackIndex` already has the pack.
3. **Check the shop merges.** `data/merges-heavymetal/shopdef_Components_special_{1,2,3}.json` add the 18 to shop Specials.
   - If the shop roll doesn't filter Specials by `IsResourceOwned`, step 2 isn't enough. Then also patch where a shop's items are made (`Shop.RefreshShop` → `ItemCollectionResultGen.InsertShopDefItem`, or the shop's Specials list) to drop ids where `IsResourceOwned(id)` is false.
   - Find this by testing with the switch, not by guessing.
4. **Pure rule + tests.** Put the decision in a testable static, e.g. `HeavyMetalRules.Gated(ids, owned)`. Add NUnit tests in `tests/`, and a patch-target test that `ContentPackIndex.TrackContentPackAddendum`, `resourceMap` and `IsResourceOwned` exist with those names and types, alongside the other patch-target tests.
5. **Verify in game, both ways.**
   - With `BTU6_DENY_CONTENT_PACKS=heavymetal`: none of the 18 in stores, salvage or the Mech Lab component list; the other 46 and all 5 ammo types still there.
   - Without the switch (the owner owns Heavy Metal): all 64 there.
   - 0 errors in `Mods.BattletechUCU.Armory.log` and ModTek's log both times.
6. **Co-op note.** A host who owns Heavy Metal can sell or salvage these to a guest who doesn't. UCU's co-op already handles the game's own DLC items between players. Check that an Armory Heavy Metal weapon a non-owning guest receives behaves like a game Heavy Metal weapon (not a hang). If it doesn't, file a separate ticket; don't widen this one.
7. **Docs and release.**
   - The README and Nexus text ("load only for its owners") become true. Change them only if the behaviour differs, e.g. "sold only to its owners".
   - Rebuild (`build.ps1`), commit `dist/Armory.2.4.5-5B.zip`, and copy it to `D:\Games\BattletechUCU Mods 2.4.5-5B\`.
   - Close MAT-T643 with what you saw in steps 1 and 5.

## Rules that apply
- No decompiled code or game DLLs in the repo.
- A patch never stops the game.
- No hotkeys.
- Tests run only when the owner types /test.
- Say "Mech", never "'Mech".
