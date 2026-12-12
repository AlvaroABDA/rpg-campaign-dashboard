import json

with open("data/characters.json", "r", encoding="utf-8") as f:
    chars = json.load(f)

print(f"Total characters: {len(chars)}")
for c in chars:
    cid = c.get("id")
    name = c.get("name", "")
    role = c.get("role", "")
    ctype = c.get("type", "")
    faction = c.get("faction", "")
    buddy = c.get("buddy", "")
    rival = c.get("rival", "")
    print(f"[{cid:2}] {name:<25} | {role:<25} | {ctype:<8} | {faction:<18} | B: {str(buddy):<18} | R: {str(rival):<18}")
