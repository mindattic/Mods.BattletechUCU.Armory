"""The Weapons mod's ammo: every ammo type one of its weapons fires that the plain game sells no box for.

The game defines the LB-X and SRM Inferno ammo categories, but their boxes come only with the Heavy Metal DLC, and
ModTek ignores RequiredContentPack. Without this, an LB-X or Inferno weapon could be bought with no way to load it.
Each box is cloned from the plain game's box for the same size of weapon (LB 10-X from AC/10, Inferno from SRM).
All of them are added to shopdef_Ammo_all's Inventory: always stocked wherever the plain game sells ammo.

Writes data/ammunition, data/ammunitionBox and data/merges/shopdef_Ammo_all.json.
Run: python tools/gen_ammo.py [--game "D:\\Games\\Steam\\steamapps\\common\\BATTLETECH-UCU"]
"""
import argparse
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
DATA = os.path.join(ROOT, "data")

# category: (plain-game box it is cloned from, capacity factor, name, details)
AMMO = {
    "LB2X": ("AC2", 1.0, "LB 2-X Ammo", "Cluster rounds for an LB 2-X autocannon."),
    "LB5X": ("AC5", 1.0, "LB 5-X Ammo", "Cluster rounds for an LB 5-X autocannon."),
    "LB10X": ("AC10", 1.0, "LB 10-X Ammo", "Cluster rounds for an LB 10-X autocannon."),
    "LB20X": ("AC20", 1.0, "LB 20-X Ammo", "Cluster rounds for an LB 20-X autocannon."),
    "SRMInferno": ("SRM", 0.5, "SRM Inferno Ammo", "Incendiary missiles for SRM Inferno launchers: they set targets burning hot."),
}


def lenient(text):
    text = re.sub(r",(\s*[}\]])", r"\1", text.lstrip("\ufeff"))
    return json.loads(text)


def used_categories():
    cats = set()
    for folder in ("weapon", "weapon-heavymetal"):
        d = os.path.join(DATA, folder)
        for name in sorted(os.listdir(d)) if os.path.isdir(d) else []:
            with open(os.path.join(d, name), encoding="utf-8") as f:
                cat = lenient(f.read()).get("ammoCategoryID")
            if cat and cat != "NotSet":
                cats.add(cat)
    return cats


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--game", default=r"D:\Games\Steam\steamapps\common\BATTLETECH-UCU")
    a = ap.parse_args()
    game = os.path.join(a.game, "BattleTech_Data", "StreamingAssets", "data")
    have = {f[len("Ammo_AmmunitionBox_Generic_"):-5] for f in os.listdir(os.path.join(game, "ammunitionBox")) if f.startswith("Ammo_AmmunitionBox_Generic_")}
    need = sorted(used_categories())
    missing = [c for c in need if c.upper() not in {h.upper() for h in have}]
    unknown = [c for c in missing if c not in AMMO]
    if unknown:
        raise SystemExit("the Weapons mod's weapons fire ammo nobody sells and gen_ammo.py has no recipe for: " + ", ".join(unknown))

    for sub in ("ammunition", "ammunitionBox"):
        os.makedirs(os.path.join(DATA, sub), exist_ok=True)
    shop = []
    for cat in missing:
        src, factor, name, details = AMMO[cat]
        with open(os.path.join(game, "ammunition", "Ammunition_%s.json" % src), encoding="utf-8") as f:
            ammo = lenient(f.read())
        with open(os.path.join(game, "ammunitionBox", "Ammo_AmmunitionBox_Generic_%s.json" % src), encoding="utf-8") as f:
            box = lenient(f.read())
        ammo_id = "Ammunition_%s-ARMORY" % cat
        box_id = "Ammo_AmmunitionBox_%s-ARMORY" % cat
        ammo["Description"].update({"Id": ammo_id, "Name": name, "Details": details})
        ammo["Category"] = cat
        cap = max(1, int(round(box["Capacity"] * factor)))
        box["AmmoID"] = ammo_id
        box["Capacity"] = cap
        box["Description"].update({
            "Id": box_id, "Name": name, "UIName": name, "Model": cat,
            "Details": "%s\n\nEach bin holds %d rounds and may feed every weapon of its kind. Bins explode when they take a critical hit." % (details, cap),
        })
        with open(os.path.join(DATA, "ammunition", ammo_id + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(ammo, f, indent=2)
        with open(os.path.join(DATA, "ammunitionBox", box_id + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(box, f, indent=2)
        shop.append({"ID": box_id, "Type": "AmmunitionBox", "DiscountModifier": 1.0, "Count": 0})

    merge = {"TargetID": "shopdef_Ammo_all", "Instructions": [{"JSONPath": "Inventory", "Action": "ArrayConcat", "Value": shop}]}
    with open(os.path.join(DATA, "merges", "shopdef_Ammo_all.json"), "w", encoding="utf-8", newline="\n") as f:
        json.dump(merge, f, indent=2)
    print("The Weapons mod's weapons fire: " + ", ".join(need))
    print("Boxes added (always in stock): " + (", ".join(missing) or "none needed"))


if __name__ == "__main__":
    main()
