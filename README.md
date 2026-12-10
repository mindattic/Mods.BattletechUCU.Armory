# BattletechUCU Armory

**Now in the game:** 64 new weapons, all of phase 1: 49 from tabletop BattleTech, 15 from MechWarrior 5 (said in their descriptions). 18 need the Heavy Metal DLC and load only for its owners.

Planned mod for **BATTLETECH UCU**, part of the **BattletechUCU** mods: more weapons and equipment from MechWarrior 5 (Mercenaries and Clans), added by reusing BATTLETECH's own models, effects and sounds, and spread through shops, salvage and enemy loadouts in both Campaign and Career.

**Status: research, for later review.** Current work is on BattletechUCU CampaignCoop, CareerCoop and BattleLog. The mod builds and installs already (it adds nothing yet), with the same shared build and nightly UCU watch as the others ([BattletechUCU Shared](https://github.com/mindattic/Mods.BattletechUCU.Shared)).

- [`docs/plan.md`](docs/plan.md): the plan, with 99 new weapons in 32 families and 14 new ammo types in three phases (data only, data plus new ammo, code), how each weapon is generated from one table, and how it reaches Campaign and Career.
- [`docs/weapons.html`](docs/weapons.html): every weapon in BATTLETECH (UCU 2.4.4-5B with Heavy Metal) and MechWarrior 5, which BATTLETECH already has, and how each missing one could be added (data only, or data plus a small patch). It also compares BATTLETECH's numbers with the tabletop rules and gives the recipe for adding and distributing a weapon.

Like every BattletechUCU mod it will work alone and with any combination of the others, and install into its own folder, `BATTLETECH-UCU\Mods\Mods.BattletechUCU.Armory`, built and deployed by `build.ps1` like every BattletechUCU mod. The download will be `dist\Armory.<UCU release>.zip`.

## Ammo
Every Armory weapon can be loaded. LB-X and SRM Inferno ammo exist in the plain game only with the Heavy Metal DLC, so the Armory ships its own boxes for them (`tools/gen_ammo.py` writes `data/ammunition`, `data/ammunitionBox` and adds them to `shopdef_Ammo_all`). Every shop that sells a weapon also sells its ammo (Shared's ShopAmmo).
