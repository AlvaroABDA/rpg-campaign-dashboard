import json

TALASSA_CREW_NAMES = {
    "Faridah Malik", "Anna Callahan", "Alistair Ward", "Marcus Carver", 
    "Tina Carver", "Martin Lennox", "Lennox", "Joseph Korso", "Korso",
    "M. Wachoski", "Wachoski", "Mike Wachowski", "Yuna H.", "Yuna", 
    "Konrad Schmidt", "Schmidt", "Blake"
}

UPDATES = {
    1: {"buddy": "Rhea Kovacs", "rival": "Viktor Hale"},
    2: {"buddy": "Mara Venn", "rival": "Tomas Vale"},
    3: {"buddy": "Daniel Wu", "rival": "Rhea Kovacs"},
    5: {"buddy": "Ivo Chen", "rival": "Gabriel Rusk"},
    6: {"buddy": "Darius Holt", "rival": "Jonas Reeve"},
    7: {"buddy": "Supervisor-7", "rival": "Gabriel Rusk"},
    8: {"buddy": "Nia Okafor", "rival": "Viktor Hale"},
    9: {"buddy": "Juno Kerra", "rival": "Pavel Orlov"},
    10: {"buddy": "Dr. Elias Noren", "rival": "Pavel Orlov"},
    11: {"buddy": "Arjun Rao", "rival": "Dr. Elias Noren"},
    12: {"buddy": "Ibrahim Kader", "rival": "Kenji Arata"},
    13: {"buddy": "Jonas Reeve", "rival": "Darius Holt"},
    14: {"buddy": "Leah Morgan", "rival": "Viktor Hale"},
    15: {"buddy": "Priya Das", "rival": "Anaïs Moreau"},
    16: {"buddy": "Elena \"Nell\" Varga", "rival": "Rhea Kovacs"},
    17: {"buddy": "Kellan \"Rick\" Orso", "rival": "Samuel Ortega"},
    18: {"buddy": "Kellan \"Rick\" Orso", "rival": "Hector Bell"},
    19: {"buddy": "", "rival": "Rhea Kovacs"},
    20: {"buddy": "Juno Kerra", "rival": ""},
    21: {"buddy": "Gabriel Rusk", "rival": "Elena \"Nell\" Varga"},
    22: {"buddy": "Daniel Wu", "rival": "Viktor Hale"},
    23: {"buddy": "Darius Holt", "rival": "Hector Bell"},
    24: {"buddy": "Anaïs Moreau", "rival": "Hector Bell"},
    25: {"buddy": "Gabriel Rusk", "rival": "Ivo Chen"},
    26: {"buddy": "Kenji Arata", "rival": "Dr. Elias Noren"},
    27: {"buddy": "Tomas Vale", "rival": "Rhea Kovacs"},
    28: {"buddy": "Lidia Serrano", "rival": "Viktor Hale"},
    29: {"buddy": "Naomi Price", "rival": "Samuel Ortega"},
    30: {"buddy": "Anaïs Moreau", "rival": "Marta Ivers"},
    31: {"buddy": "Supervisor-7", "rival": "Mara Venn"},
    32: {"buddy": "Hector Bell", "rival": "Rhea Kovacs"},
    40: {"buddy": "Amy Torelli", "rival": "Dani Korac"},
    45: {"buddy": "Elena Torelli", "rival": ""},
    46: {"buddy": "", "rival": ""},
    48: {"buddy": "Elena Torelli", "rival": ""}
}

with open("data/characters.json", "r", encoding="utf-8") as f:
    chars = json.load(f)

print("=== VERIFYING PROPOSED BUDDY & RIVAL UPDATES ===")
violations = []
for cid, pair in UPDATES.items():
    char = next((c for c in chars if str(c.get("id")) == str(cid)), None)
    if not char:
        print(f"ERROR: ID {cid} not found!")
        continue
    b = pair["buddy"]
    r = pair["rival"]
    for t in TALASSA_CREW_NAMES:
        if t in b:
            violations.append(f"Talassa member '{t}' found in ID {cid} ({char['name']}) BUDDY: '{b}'")
        if t in r:
            violations.append(f"Talassa member '{t}' found in ID {cid} ({char['name']}) RIVAL: '{r}'")
    print(f"[{cid:2}] {char['name']:<24} -> BUDDY: {b:<22} | RIVAL: {r:<22}")

if violations:
    print("\nVIOLATIONS FOUND:")
    for v in violations:
        print("  -", v)
else:
    print("\nSUCCESS: 0 violations! Talassa crew is 100% excluded from colony relationships.")
