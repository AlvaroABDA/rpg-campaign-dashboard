import json

with open("data/characters.json", "r", encoding="utf-8") as f:
    chars = json.load(f)

talassa_ids = {4, 34, 36, 37, 38, 39, 41, 42, 43, 44, 47}
creature_ids = {33, 35}

for c in chars:
    cid = c.get("id")
    if cid in talassa_ids or cid in creature_ids:
        continue
    print("=" * 80)
    print(f"[{cid}] {c.get('name')} | Role: {c.get('role')} | Faction: {c.get('faction')} | Loc: {c.get('location')}")
    print(f"  Personalidad: {c.get('personality')}")
    print(f"  Public: {c.get('public_info')}")
    print(f"  GM: {c.get('gm_info')}")
    print(f"  Secretos: {c.get('secrets')}")
    print(f"  Reacción: {c.get('reaction')}")
    if c.get('relationships'):
        print(f"  Relaciones: {c.get('relationships')}")
    if c.get('notes'):
        print(f"  Notas: {c.get('notes')}")
    if c.get('buddy') or c.get('rival'):
        print(f"  Buddy: {c.get('buddy')} | Rival: {c.get('rival')}")
