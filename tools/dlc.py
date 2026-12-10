"""Reads stock weapon JSON out of a DLC asset bundle (the text is stored uncompressed in it), for tools/gen.py."""
import json, mmap, os, re

PACKS = ["heavymetal", "flashpoint", "urbanwarfare"]


def _object_around(m, pos):
    """The JSON object holding byte offset pos: walks back to its '{' and forward to the matching '}' (strings respected)."""
    start = m.rfind(b'"Category"', 0, pos)
    start = m.rfind(b"{", 0, start)
    depth, i, in_str, esc = 0, start, False, False
    while True:
        c = m[i:i + 1]
        if in_str:
            if esc: esc = False
            elif c == b"\\": esc = True
            elif c == b'"': in_str = False
        elif c == b'"': in_str = True
        elif c == b"{": depth += 1
        elif c == b"}":
            depth -= 1
            if depth == 0:
                return m[start:i + 1]
        i += 1


def find(game, weapon_id):
    """(pack, def) for a stock weapon id found in a DLC bundle, or (None, None)."""
    for pack in PACKS:
        path = os.path.join(game, "BattleTech_Data", "StreamingAssets", "data", "assetbundles", pack)
        if not os.path.exists(path):
            continue
        with open(path, "rb") as f, mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ) as m:
            hit = re.search(rb'"Id"\s*:\s*"' + re.escape(weapon_id.encode()) + rb'"', m)
            if hit:
                return pack, json.loads(_object_around(m, hit.start()).decode("utf-8-sig"))
    return None, None
