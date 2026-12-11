# Plan: the 18 Heavy Metal weapons only for its owners (MAT-T643)

Written 2026-12-10 for another CLI to carry out.

## Findings (2026-12-10, read before the steps below): the premise is wrong, no patch written
Read from ModTek 4.5.2 (the one UCU installs) and UCU 2.4.5-5B, decompiled into a scratch folder, not the repo:
- **ModTek does honour `RequiredContentPack` for the 18 WeaponDefs.** `ModsManifest.AddEntryToBTRL` →
  `TrackModEntryOwnershipIfApplicable` → `BetterCPI.TrackModEntry` maps each id to `heavymetal`. ModTek's prefix on
  `ContentPackIndex.IsResourceOwned` returns `BetterCPI.IsResourceOwned`, which says false for them when Heavy Metal
  isn't owned. Its `TypedManifest` filters `EntryByID`/`AllEntriesOfResource` with it, and `BetterCPI.PatchMDD` writes
  them into the MDD's ContentPackItem table. ModTek.log shows `Add: Weapon_Autocannon_LB2XS_0-ARMORY (WeaponDef
  RequiredContentPack=heavymetal)`. Step 2 (map the ids into `resourceMap`) would only repeat what ModTek already does.
- **It ignores the field only for merges**: ModTek.log prints `Specified RequiredContentPack is being ignored.` for the
  3 `data/merges-heavymetal` files. Harmless: shop rolls go through `ItemCollectionResultGenerator.GenerateItemCollection`,
  which drops any entry whose `EntryByID(..., filterByOwnership: true)` is null.
- **Bigger, separate finding: `ShopDef.Specials` is dead data in UCU 2.4.5.** In the whole Assembly-CSharp, only
  `DataManager` loads ShopDefs; nothing reads `Specials`, and no game data names `shopdef_Components_special_*`. Shops
  are built only from `StarSystemDef.SystemShopItems`/`FactionShopItems`/`BlackMarketShopItems` (ItemCollectionDefs).
  If that holds in the game, all 6 of the Weapons mod's shop merges (`data/merges*`) put no weapon in any shop, for owners
  and non-owners alike. That's its own ticket, not this one.

**Verified in the game 2026-12-11** with `src/HeavyMetalCheck.cs`, which logs the game's own ownership answer for
the 18 once the DLC check is done. With `BTU6_DENY_CONTENT_PACKS=heavymetal`: `Heavy Metal not owned: 0 of 18 Weapons mod
Heavy Metal weapons available` (ModTek.log: owned packs flashpoint, urbanwarfare). Without it: `Heavy Metal owned: 18 of
18`. 0 errors in the Weapons mod's log and ModTek.log both times. Store contents themselves wait on MAT-T648.

What was left of this plan before that check: step 1 in the game (the 18 should vanish under the switch, through ModTek, with no Weapons mod
code), then step 5. Steps 2 to 4 are not needed unless step 1 shows a Heavy Metal weapon from the Weapons mod to a non-owner.
Co-op (step 6): UCU lends packs to a guest with `ContentPackIndex.LendContentPacks` (sets `Owned` = true for the
session), but ModTek's `BetterCPI` copies the owned packs only in `TryFinalizeDataLoad` (start-up) and nothing in
ModTek refreshes it, so ModTek probably never sees a lent pack. That would hide *all* Heavy Metal content from a guest,
the game's own included, not only the Weapons mod's: a ModTek/UCU co-op issue, not a Weapons mod one. Check it in the game.

## The problem
The README and the Nexus page say 18 of the Weapons mod's weapons "build on Heavy Metal's weapons and load only for its owners". That isn't true today:
- `mod.json` marks `data/weapon-heavymetal` and `data/merges-heavymetal` with `"RequiredContentPack": "heavymetal"`, but ModTek ignores that field.
- The Heavy Metal asset bundle (`BattleTech_Data/StreamingAssets/data/assetbundles/heavymetal`, 610 MB) is in the base Steam depot 637092, so the models load for everyone.

So every player gets all 18 weapons, plus the 3 shop merges that sell them, whether or not they own the DLC.

The 18 weapons:
- LB-X: LB 2/5/10/20-X, each in S and B forms (`Weapon_Autocannon_LB{2,5,10,20}X{S,B}_0-ARMORY`)
- Clan LB-X (`CLB{2,5,10,20}X`)
- Clan Ultra ACs (`CUAC{2,5,10,20}`)
- SRM Inferno 4/6 (`Weapon_Inferno_INF{4,6}_0-ARMORY`)

The Weapons mod's 5 ammo types (LB-X and Inferno) stay for everyone. They are the Weapons mod's own and harmless without their weapons.

## The decision (recommended)
Gate the weapons in code, so the docs become true and nobody gets DLC content they didn't buy. Use the game's own ownership system, not a check of our own.

## How the game does it (decompiled UCU 2.4.5-5B, Assembly-CSharp; nothing decompiled goes in the repo)
- `BattleTech.Data.ContentPackIndex` (on `DataManager.ContentPackIndex`):
  - `private Dictionary<string, string> resourceMap` maps a resource id to its content pack ("heavymetal").
  - `IsResourceOwned(id)` returns `loadedContentPacks[pack].Owned` for a mapped id, and `true` for an unmapped one. The Weapons mod's ids are unmapped today, so the game treats them as owned.
  - `IsContentPackOwned(name, strict)`.
  - `TrackContentPackAddendum(resourceId, VersionManifestAddendum)` fills `resourceMap` from each pack's manifest.
- `BattleTechResourceLocator.RefreshTypedEntries()` and `AllEntriesOfResource(type, filterByOwnership)` drop unowned entries. The shops, salvage, Skirmish Mech lists and Mech Lab all filter with `IsResourceOwned`.
- Test switch built into the game: start it with env **`BTU6_DENY_CONTENT_PACKS=heavymetal`** to play as a non-owner (`ContentPackIndex.DeniedContentPacksForTest`).

## Steps
1. **See it first.** Start the game with `BTU6_DENY_CONTENT_PACKS=heavymetal` and today's Weapons mod. Check that the game's own Heavy Metal weapons are gone from a store (a high-tech planet's store, or COOP > CHEATS if CampaignCoop is installed) and the Weapons mod's are not. This confirms the switch works and the gap is real. Log what you see in the ticket.
2. **Map the Weapons mod's ids to the pack.** In `src/Main.cs`, or a new `src/Patches/HeavyMetalGate.cs`, add a Harmony postfix on `ContentPackIndex.TrackContentPackAddendum`:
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
   - 0 errors in `Mods.BattletechUCU.Weapons.log` and ModTek's log both times.
6. **Co-op note.** A host who owns Heavy Metal can sell or salvage these to a guest who doesn't. UCU's co-op already handles the game's own DLC items between players. Check that a Heavy Metal weapon from the Weapons mod a non-owning guest receives behaves like a game Heavy Metal weapon (not a hang). If it doesn't, file a separate ticket; don't widen this one.
7. **Docs and release.**
   - The README and Nexus text ("load only for its owners") become true. Change them only if the behaviour differs, e.g. "sold only to its owners".
   - Rebuild (`build.ps1`), commit `dist/Weapons.2.4.5-5B.zip`, and copy it to `D:\Games\BattletechUCU Mods 2.4.5-5B\`.
   - Close MAT-T643 with what you saw in steps 1 and 5.

## Rules that apply
- No decompiled code or game DLLs in the repo.
- A patch never stops the game.
- No hotkeys.
- Tests run only when the owner types /test.
- Say "Mech", never "'Mech".
