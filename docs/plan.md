# Weapons plan: new weapons and ammo

**99 new weapons in 32 families, and 14 new ammo types.** They cover every MechWarrior 5 (Mercenaries and Clans) weapon that BATTLETECH lacks (survey: `weapons.html`). Each weapon is cloned from the nearest stock weapon, so it reuses its model, effect and sound. The numbers come from the tabletop through BATTLETECH's own scale.

| Phase | Weapons | New ammo | What it takes |
|---|---|---|---|
| 1 | 65 | 0 | A WeaponDef JSON each, reusing an existing ammo type. No code. |
| 2 | 7 | 4 | WeaponDefs plus, per new ammo type, an AmmunitionDef, an AmmunitionBoxDef and a line in `enums/AmmoCategory.json`. No code. |
| 3 | 27 | 10 | Data as above, plus a small Harmony patch for behaviour no stock weapon has. |

Files: 99 WeaponDefs, 14 AmmunitionDefs and 14 AmmunitionBoxDefs, 127 JSON files in all, for the stock (no "+") version of each. The "+", "++" and "+++" manufacturer variants, as stock weapons have, come later from the same table.

## Status
**Phase 1 is in: 64 weapons (lore pass, 2026-12-10).**
- **49 are tabletop BattleTech:**
  - Light and Heavy PPC;
  - Rotary AC/2 and /5;
  - light and heavy MGs;
  - Binary laser;
  - X-Pulse lasers;
  - the Clan ER, pulse and heavy lasers, ER PPC, Gauss, UACs, LB-Xs, SRMs, LRMs, MGs and flamer;
  - hot-loaded LRMs, LB-X slug ammo, SRM 4/6 Infernos.
- **15 are MechWarrior 5 weapons:** burst-fire ACs, short-burst lasers, Stream SRMs and LB-X burst. Their descriptions say "(From MechWarrior 5.)".

Each row's `lore` column records the source (checked against Sarna). Dropped in the lore pass:
- PPC-X: a fan mod's, not canon.
- Rotary AC/10 and /20: tabletop has only the RAC/2 and /5.

18 weapons are built on Heavy Metal DLC weapons and load only for its owners (`RequiredContentPack`).

**Not yet done:**
- **Fired in battle:** in particular the multi-shot lasers and ACs, whose effects were made for one shot.
- **Balance:** the numbers have had no balance pass.
- **Look:** every weapon still looks exactly like the weapon it is built on. A per-family tint and better-fitting effects (multi-bolt PPCs) are next, then range-based spread (code).

## How each weapon is made
1. **One table, many files.** `data/weapons.csv` gives each weapon:
   - its base (the stock weapon cloned);
   - its tabletop damage, heat, ranges (hexes), tonnage and slots;
   - its tags (Clan, era, faction).

   `tools/gen.py` writes the WeaponDef JSON into `data/weapon/` and the shop merges (ModTek AdvancedJSONMerge, ArrayConcat on a shop's Specials) into `data/merges/`. mod.json's Manifest loads both, and Shared's build ships `data\**` in the zip. The generated JSON is committed; the table is the source.
2. **Conversion** (from the survey; BATTLETECH's own numbers):
   - Ranges: hexes × 30 m. Minimum range kept. RangeSplit is [short, medium, long].
   - Damage: about tabletop × 5. Cluster weapons count per missile or pellet: SRM 2 → 8 a missile, LRM 1 → 4.
   - Heat: matched to the stock weapon of the same class (e.g. a medium laser's 3 heat is 12).
   - Weight and slots: tabletop tonnage and criticals.
   - Last, a balance pass against the stock weapon it sits beside.
3. **Reused assets:** the base weapon's `PrefabIdentifier`, `WeaponEffectID`, icon, `Type` and `WeaponSubType`. The last two are fixed lists in the game's code; they decide how hits are rolled and how the AI rates the weapon.
4. **Into Campaign and Career:**
   - Rows in `itemCollections/*.csv` (shops, salvage, black market) by faction and era tags. Clan tech appears only late or in the black market.
   - New MechDef variants carry them in enemy lances.
   - Any random swap at contract start is seeded by the contract, so every co-op player gets the same result.

## Rule variants: existing effects, new rules
Many weapons need no new art at all. A stock weapon gets a new rule by changing its WeaponDef fields, for example:
- Hot-loaded LRMs: `MinRange` 0.
- `RefireModifier`.
- `AccuracyModifier`.
- `HeatGenerated`.
- `Instability`.
- `ShotsWhenFired`.
- `ProjectilesPerShot`.
- `IndirectFireCapable`.
- `statusEffects` such as heat on hit or a sensor-lock debuff.

That makes each variant a phase 1 row in the table. Rules the data can't express, like hot-loaded ammo exploding when the launcher is hit, become a small phase 3 patch keyed to that weapon's ID. More variants are added as more rows, the same way.

## Code (phase 3)
Each patch below is deterministic and applies only to the Weapons mod's own weapon IDs:
- **Streak SRM:** if the first missile would miss, nothing fires and no ammo is spent; otherwise every missile hits.
- **ATM / LB-X / chemical lasers:** a fire mode or ammo switch in battle (ER / HE, slug / cluster). Until then, one fixed-ammo weapon each.
- **Rifles:** reduced damage against heavy armour.
- **Hand-held melee:** equipment that raises the Mech's melee damage (data). Its own attack and animation are the largest piece of code.

## Every family
| Family | Weapons | New ammo | Phase | Cloned from | Note |
|---|---|---|---|---|---|
| Light AC/2, /5 | 2 | Light AC/2, Light AC/5 | 2 | AC/2, AC/5 | Lighter, shorter range; light-AC ammo per tabletop. |
| Burst-fire AC | 4 | reuses AC/2-20 | 1 | AC/2-20 | 2-3 shots at a share of the damage (ShotsWhenFired). |
| Rapid-fire AC | 4 | reuses AC/2-20 | 1 | UAC/2-20 | 5+ small shots; UAC stream effect. |
| LB-X solid slug | 4 | reuses LB-X | 1 | LB 2-20-X | Single-shot variant now; switching ammo in battle is phase 3. |
| LB-X solid burst | 4 | reuses LB-X | 1 | LB 2-20-X | 2-3 solid shots. |
| Light / Heavy MG | 2 | reuses MG | 1 | MG | Range and damage per tabletop. |
| Rifles | 3 | Light Rifle, Medium Rifle, Heavy Rifle | 3 | AC/5, AC/10, AC/20 | Reduced damage against heavy armour needs a damage patch. |
| Burst-fire Rifles | 3 | reuses Rifle | 3 | Rifles | Share the rifle ammo. |
| Clan Gauss | 1 | reuses Gauss | 1 | Gauss Rifle | 12 t, Clan tags. |
| Clan UAC | 4 | reuses UAC | 1 | UAC/2-20 | Lighter, longer range. |
| Clan LB-X | 4 | reuses LB-X | 1 | LB 2-20-X | Lighter, longer range. |
| Clan Light / Heavy MG | 2 | reuses MG | 1 | MG | Lighter. |
| Binary Laser | 1 | none | 1 | Large Laser | 9 t, 4 slots, high heat. |
| Short-burst lasers | 4 | none | 1 | S/M/L, ER L Laser | 3 shots at a third of the damage. |
| Chemical lasers | 3 | Chem Small, Chem Medium, Chem Large | 3 | S/M/L Laser | Lasers that use ammo: test AmmoCategory on an energy weapon, else a patch. |
| X-Pulse lasers | 3 | none | 1 | S/M/L Pulse | More accuracy, more heat. |
| PPC-X | 1 | none | 1 | PPC | Solaris variant. |
| Clan ER lasers | 3 | none | 1 | ER S/M/L Laser | More damage and range, more heat. |
| Clan pulse lasers | 3 | none | 1 | S/M/L Pulse | Lighter, longer range. |
| Clan heavy lasers | 3 | none | 1 | S/M/L Laser | High damage, accuracy penalty. |
| Clan ER PPC | 1 | none | 1 | ER PPC | 6 t, more damage. |
| Clan Flamer | 1 | none | 1 | Flamer | 0.5 t. |
| Streak SRM | 3 | Streak SRM | 3 | SRM 2/4/6 | All missiles hit or none fire: a hit-roll patch. |
| Streamfire SRM | 3 | reuses SRM | 1 | SRM 2/4/6 | Tighter spread. |
| SRM 4 / 6 Infernos | 2 | reuses Inferno | 1 | SRM Infernos | Same heat ammo as the 2-tube. |
| MRM | 4 | MRM | 2 | SRM 6 | Direct-fire cluster, poor accuracy. |
| ATM | 4 | ATM, ATM ER, ATM HE | 3 | SRM / LRM | Standard ammo as data first; switching ER/HE in battle needs code. |
| Arrow IV | 1 | Arrow IV | 2 | Mech Mortar | Indirect, area damage; TAG guidance later (code). |
| Clan SRM / LRM | 7 | reuses SRM, LRM | 1 | SRM / LRM | Lighter, no LRM minimum range. |
| Clan Streak SRM | 3 | reuses Streak SRM | 3 | Streak SRM | Shares Streak ammo and its patch. |
| Hot-loaded LRM | 4 | reuses LRM | 1 | LRM 5-20 | Rule variant: MinRange 0 (a WeaponDef field), more heat; the ammo-explosion risk when hit comes later (code). |
| Hand-held melee | 8 | none | 3 | (equipment) | Raise melee damage (data); own attack and animation need code. |

Data for this page: `plan.json` (one record per family).

## Packs
Big packs (BTA, BEX:T) replace the item schema with CustomComponents and MechEngineer. The Weapons mod targets vanilla UCU first; per-pack data is a later decision (see Shared `docs/launcher-and-modpacks.md`).
