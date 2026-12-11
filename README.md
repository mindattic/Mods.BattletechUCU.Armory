# BattletechUCU Weapons

Formerly **Armory** (renamed 2026-12-11). Installing it removes the old `Mods.BattletechUCU.Armory` folder; the weapons keep their IDs, so saves with them still load.

**64 new weapons** for **BATTLETECH UCU**: 49 from tabletop BattleTech and 15 from MechWarrior 5 (each says so in its description, which starts with its BattleTech era and the year it was first built, e.g. "(Clan Invasion, 3057)": MegaMek's year for tabletop weapons, a best guess marked with ~ for MechWarrior 5's). They reuse BATTLETECH's own models, effects and sounds, and are sold in stores in Campaign and Career **in addition to** the usual stock, never instead of it. 18 build on Heavy Metal's weapons and load only for its owners; the other 46 work in the plain game.

Part of the **BattletechUCU** mods: works alone and with any combination of the others. Built with [BattletechUCU Shared](https://github.com/mindattic/Mods.BattletechUCU.Shared) (the shared build and the nightly UCU watch).

## Install
Unzip `dist/Mods.BattletechUCU.Weapons.2.4.6-5B.zip` into `BATTLETECH-UCU\Mods\` (folder `Mods.BattletechUCU.Weapons.2.4.6-5B`), or run `build.ps1`. Requires BATTLETECH UCU 2.4.6-5B with Mod support. In co-op, every player needs it.

## Ammo
Every weapon in the Weapons mod can be loaded, and every shop that sells a weapon also sells its ammo (Shared's ShopAmmo). LB-X and SRM Inferno ammo exist in the plain game only with Heavy Metal, so the Weapons mod ships **5 ammo types** of its own: LB 2-X, LB 5-X, LB 10-X, LB 20-X and SRM Inferno (`tools/gen_ammo.py` writes `data/ammunition`, `data/ammunitionBox` and adds them to `shopdef_Ammo_all`). Flamers use internal ammo.

## Docs
- [`docs/plan.md`](docs/plan.md): the plan, with 99 weapons in 32 families in three phases (data only, data plus new ammo, code); phase 1 is what ships.
- [`docs/weapons.html`](docs/weapons.html): every weapon in BATTLETECH (with Heavy Metal) and MechWarrior 5, which BATTLETECH already has, how each missing one could be added, and BATTLETECH's numbers against the tabletop rules.

## NexusMods

The NexusMods page is in [`nexus/`](nexus/): `summary.txt` (the short summary) and `description.bbcode` (the page). Requirement: BATTLETECH UCU 2.4.6-5B with Mod support.
