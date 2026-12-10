"""Writes Armory's game data from one table, data/weapons.csv.

Each row clones a stock weapon from the installed game (its model, effect, sound, Type and WeaponSubType, so hit rolls
and the AI treat it like the weapon it is built on) and changes the fields in its "set" column. Output, committed:
  data/weapon/<id>.json            one WeaponDef per row (ModTek manifest type WeaponDef)
  data/merges/<shop>.json          AdvancedJSONMerge: adds the rows to the game's shops (ArrayConcat on Specials)
Run: python tools/gen.py [path to BATTLETECH-UCU]   (the default is the owner's install)
"""
import csv, json, os, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = sys.argv[1] if len(sys.argv) > 1 else r"D:\Games\Steam\steamapps\common\BATTLETECH-UCU"
STOCK = os.path.join(GAME, "BattleTech_Data", "StreamingAssets", "data", "weapon")

# Which game shops carry each table "shop" value. Specials are always offered where the shop appears; Weight picks among them.
SHOPS = {
    "special": ["shopdef_Components_special_1", "shopdef_Components_special_2", "shopdef_Components_special_3"],
    "blackmarket": ["shopdef_Components_special_3"],
}
CLAN_TAGS = ["armory_clan"]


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
    out = os.path.join(ROOT, "data", "weapon")
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out)
    shops = {}
    ids = set()
    for r in rows:
        base = json.load(open(os.path.join(STOCK, f"Weapon_{r['base']}_0-STOCK.json"), encoding="utf-8-sig"))
        family = r["base"].split("_")[0]
        wid = f"Weapon_{family}_{r['code']}_0-ARMORY"
        if wid in ids:
            raise ValueError("two rows make " + wid)
        ids.add(wid)
        for pair in filter(None, r["set"].split(";")):
            k, v = pair.split("=", 1)
            setting(base, k.strip(), v.strip())
        desc = base["Description"]
        desc.update(Id=wid, Name=r["ui"], UIName=r["ui"], Details=r["details"], Manufacturer="Armory",
                    Purchasable=True, Rarity=1 if r["shop"] == "special" else 2)
        tags = [t for t in base["ComponentTags"]["items"] if t != "component_type_stock"]
        tags += ["component_type_variant", "armory"] + (CLAN_TAGS if r["clan"] == "1" else [])
        base["ComponentTags"]["items"] = tags
        with open(os.path.join(out, wid + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(base, f, indent=2)
        for shop in SHOPS[r["shop"]]:
            shops.setdefault(shop, []).append({"ID": wid, "Type": "Weapon", "DiscountModifier": 1.0, "Count": 0, "Weight": 1})

    merges = os.path.join(ROOT, "data", "merges")
    shutil.rmtree(merges, ignore_errors=True)
    os.makedirs(merges)
    for shop, items in sorted(shops.items()):
        merge = {"TargetID": shop, "Instructions": [{"JSONPath": "Specials", "Action": "ArrayConcat", "Value": items}]}
        with open(os.path.join(merges, shop + ".json"), "w", encoding="utf-8", newline="\n") as f:
            json.dump(merge, f, indent=2)
    print(f"{len(rows)} weapons, {len(shops)} shop merges")


if __name__ == "__main__":
    main()
