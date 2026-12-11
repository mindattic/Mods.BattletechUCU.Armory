"""Writes the Weapons mod's game data from one table, data/weapons.csv.

Each row clones a stock weapon from the installed game (its model, effect, sound, Type and WeaponSubType, so hit rolls
and the AI treat it like the weapon it is built on) and changes the fields in its "set" column. Output, committed:
  data/weapon/<id>.json            one WeaponDef per row (ModTek manifest type WeaponDef)
  data/merges/<shop>.json          AdvancedJSONMerge: adds the rows to the game's shops (ArrayConcat on Specials)
A row whose stock weapon is a DLC's (Heavy Metal's UAC, LB-X, Inferno; read from its asset bundle by tools/dlc.py)
goes to data/weapon-<pack>/ and data/merges-<pack>/ instead, which mod.json loads with "RequiredContentPack": a player
without that DLC never sees those weapons.
Each description starts with the weapon's era and the year it was first built (owner, 2026-12-11): "(Clan Invasion,
3057) ...". The "year" column is MegaMek's first-built year (prototype, else production) for tabletop weapons; a "~"
year is a best guess (MechWarrior 5 weapons, which tabletop has no year for).
Run: python tools/gen.py [path to BATTLETECH-UCU]   (the default is the owner's install)
"""
import csv, json, os, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dlc

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = sys.argv[1] if len(sys.argv) > 1 else r"D:\Games\Steam\steamapps\common\BATTLETECH-UCU"
STOCK = os.path.join(GAME, "BattleTech_Data", "StreamingAssets", "data", "weapon")

# Which game shops carry each table "shop" value. Specials are always offered where the shop appears; Weight picks among them.
SHOPS = {
    "special": ["shopdef_Components_special_1", "shopdef_Components_special_2", "shopdef_Components_special_3"],
    "blackmarket": ["shopdef_Components_special_3"],
}
CLAN_TAGS = ["armory_clan"]


# BattleTech's timeline eras (Sarna, the official era names): the first year of each.
ERAS = [(2005, "Age of War"), (2571, "Star League"), (2781, "Early Succession Wars"), (2901, "Late Succession Wars"),
        (3050, "Clan Invasion"), (3062, "Civil War"), (3068, "Jihad"), (3081, "Early Republic"), (3101, "Late Republic"),
        (3131, "Dark Age"), (3151, "ilClan")]


def era_stamp(year):
    """'(Star League, 2590)' for a known year, '(Jihad, ~3070)' for a guess ('~3070')."""
    y = int(year.lstrip("~"))
    name = ERAS[0][1]
    for start, n in ERAS:
        if y >= start:
            name = n
    return f"({name}, {year})"


def setting(d, key, raw):
    """Sets d[key] (dotted keys reach into objects) to raw, read as a number, a | list of numbers, or text."""
    *path, last = key.split(".")
    for p in path:
        d = d[p]
    if "|" in raw:
        value = [int(x) for x in raw.split("|")]
    else:
        try:
            value = int(raw)
        except ValueError:
            try:
                value = float(raw)
            except ValueError:
                value = raw
    if last not in d:
        raise KeyError(f"{key}: the stock weapon has no such field")
    d[last] = value


def main():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "data", "weapons.csv"), encoding="utf-8")))
    data = os.path.join(ROOT, "data")
    for d in os.listdir(data):
        if os.path.isdir(os.path.join(data, d)) and (d.startswith("weapon") or d.startswith("merges")):
            shutil.rmtree(os.path.join(data, d))
    shops = {}
    ids = set()
    for r in rows:
        core = os.path.join(STOCK, f"Weapon_{r['base']}_0-STOCK.json")
        if os.path.exists(core):
            pack, base = None, json.load(open(core, encoding="utf-8-sig"))
        else:
            pack, base = dlc.find(GAME, f"Weapon_{r['base']}_0-STOCK")
            if base is None:
                raise FileNotFoundError(f"{r['code']}: no stock weapon {r['base']} in the game or its DLC bundles")
        family = r["base"].split("_")[0]
        wid = f"Weapon_{family}_{r['code']}_0-ARMORY"
        if wid in ids:
            raise ValueError("two rows make " + wid)
        ids.add(wid)
        for pair in filter(None, r["set"].split(";")):
            k, v = pair.split("=", 1)
            setting(base, k.strip(), v.strip())
        desc = base["Description"]
        # Lore source (tabletop BattleTech or MechWarrior 5), checked against Sarna; said in the description and a tag.
        lore = r["lore"]
        if lore not in ("tabletop", "MechWarrior 5"):
            raise ValueError(f"{r['code']}: lore must be 'tabletop' or 'MechWarrior 5'")
        details = era_stamp(r["year"]) + " " + r["details"] + ("" if lore == "tabletop" else " (From MechWarrior 5.)")
        desc.update(Id=wid, Name=r["ui"], UIName=r["ui"], Details=details, Manufacturer="Armory",
                    Purchasable=True, Rarity=1 if r["shop"] == "special" else 2)
        tags = [t for t in base["ComponentTags"]["items"] if t != "component_type_stock"]
        tags += ["component_type_variant", "armory", "armory_lore_" + ("tabletop" if lore == "tabletop" else "mw5")] + (CLAN_TAGS if r["clan"] == "1" else [])
        base["ComponentTags"]["items"] = tags
        out = os.path.join(data, "weapon" + (f"-{pack}" if pack else ""))
        os.makedirs(out, exist_ok=True)
        with open(os.path.join(out, wid + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(base, f, indent=2)
        for shop in SHOPS[r["shop"]]:
            shops.setdefault((pack, shop), []).append({"ID": wid, "Type": "Weapon", "DiscountModifier": 1.0, "Count": 0, "Weight": 1})

    for (pack, shop), items in sorted(shops.items(), key=lambda kv: (kv[0][0] or "", kv[0][1])):
        merges = os.path.join(data, "merges" + (f"-{pack}" if pack else ""))
        os.makedirs(merges, exist_ok=True)
        merge = {"TargetID": shop, "Instructions": [{"JSONPath": "Specials", "Action": "ArrayConcat", "Value": items}]}
        with open(os.path.join(merges, shop + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(merge, f, indent=2)
    write_manifest(sorted({p for p, _ in shops}, key=lambda p: p or ""))
    print(f"{len(rows)} weapons, {len(shops)} shop merges")


def write_manifest(packs):
    """mod.json's Manifest: the core folders, plus each DLC's folders loaded only for players who own that DLC; other entries are kept."""
    path = os.path.join(ROOT, "mod.json")
    mod = json.load(open(path, encoding="utf-8"), object_pairs_hook=__import__("collections").OrderedDict)
    # Entries this script doesn't write (the ammo folders, from gen_ammo.py) stay, first.
    manifest = [e for e in mod.get("Manifest", []) if e.get("Type") not in ("WeaponDef", "AdvancedJSONMerge")]
    for pack in packs:
        suffix = f"-{pack}" if pack else ""
        for kind, folder in (("WeaponDef", "weapon"), ("AdvancedJSONMerge", "merges")):
            entry = {"Type": kind, "Path": f"data/{folder}{suffix}"}
            if pack:
                entry["RequiredContentPack"] = pack
            manifest.append(entry)
    mod["Manifest"] = manifest
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(mod, indent=2) + "\n")


if __name__ == "__main__":
    main()
