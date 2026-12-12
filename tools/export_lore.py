import json

with open("data/characters.json", "r", encoding="utf-8") as f:
    chars = json.load(f)

talassa_ids = {4, 34, 36, 37, 38, 39, 41, 42, 43, 44, 47}
creature_ids = {33, 35}

with open("tools/colony_npcs_lore.txt", "w", encoding="utf-8") as out:
    for c in chars:
        cid = c.get("id")
        if cid in talassa_ids or cid in creature_ids:
            continue
        out.write("=" * 80 + "\n")
        out.write(f"[{cid}] {c.get('name')} | Role: {c.get('role')} | Faction: {c.get('faction')} | Loc: {c.get('location')}\n")
        out.write(f"  Personalidad: {c.get('personality')}\n")
        out.write(f"  Public: {c.get('public_info')}\n")
        out.write(f"  GM: {c.get('gm_info')}\n")
        out.write(f"  Secretos: {c.get('secrets')}\n")
        out.write(f"  Reaccion: {c.get('reaction')}\n")
        if c.get('relationships'):
            out.write(f"  Relaciones: {c.get('relationships')}\n")
        if c.get('notes'):
            out.write(f"  Notas: {c.get('notes')}\n")
        if c.get('buddy') or c.get('rival'):
            out.write(f"  Buddy: {c.get('buddy')} | Rival: {c.get('rival')}\n")
print("Saved to tools/colony_npcs_lore.txt")
