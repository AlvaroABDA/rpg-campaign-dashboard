import sys
import os

sys.path.insert(0, os.path.abspath("."))
from src.engines.storage_engine import load_json, save_json

UPDATES = {
    "1": {"buddy": "Rhea Kovacs", "rival": "Viktor Hale"},
    "2": {"buddy": "Mara Venn", "rival": "Tomas Vale"},
    "3": {"buddy": "Daniel Wu", "rival": "Rhea Kovacs"},
    "5": {"buddy": "Ivo Chen", "rival": "Gabriel Rusk"},
    "6": {"buddy": "Darius Holt", "rival": "Jonas Reeve"},
    "7": {"buddy": "Supervisor-7", "rival": "Gabriel Rusk"},
    "8": {"buddy": "Nia Okafor", "rival": "Viktor Hale"},
    "9": {"buddy": "Juno Kerra", "rival": "Pavel Orlov"},
    "10": {"buddy": "Dr. Elias Noren", "rival": "Pavel Orlov"},
    "11": {"buddy": "Arjun Rao", "rival": "Dr. Elias Noren"},
    "12": {"buddy": "Ibrahim Kader", "rival": "Kenji Arata"},
    "13": {"buddy": "Jonas Reeve", "rival": "Darius Holt"},
    "14": {"buddy": "Leah Morgan", "rival": "Viktor Hale"},
    "15": {"buddy": "Priya Das", "rival": "Anaïs Moreau"},
    "16": {"buddy": "Elena \"Nell\" Varga", "rival": "Rhea Kovacs"},
    "17": {"buddy": "Kellan \"Rick\" Orso", "rival": "Samuel Ortega"},
    "18": {"buddy": "Kellan \"Rick\" Orso", "rival": "Hector Bell"},
    "19": {"buddy": "", "rival": "Rhea Kovacs"},
    "20": {"buddy": "Juno Kerra", "rival": ""},
    "21": {"buddy": "Gabriel Rusk", "rival": "Elena \"Nell\" Varga"},
    "22": {"buddy": "Daniel Wu", "rival": "Viktor Hale"},
    "23": {"buddy": "Darius Holt", "rival": "Hector Bell"},
    "24": {"buddy": "Anaïs Moreau", "rival": "Hector Bell"},
    "25": {"buddy": "Gabriel Rusk", "rival": "Ivo Chen"},
    "26": {"buddy": "Kenji Arata", "rival": "Dr. Elias Noren"},
    "27": {"buddy": "Tomas Vale", "rival": "Rhea Kovacs"},
    "28": {"buddy": "Lidia Serrano", "rival": "Viktor Hale"},
    "29": {"buddy": "Naomi Price", "rival": "Samuel Ortega"},
    "30": {"buddy": "Anaïs Moreau", "rival": "Marta Ivers"},
    "31": {"buddy": "Supervisor-7", "rival": "Mara Venn"},
    "32": {"buddy": "Hector Bell", "rival": "Rhea Kovacs"},
    "40": {"buddy": "Amy Torelli", "rival": "Dani Korac"},
    "45": {"buddy": "Elena Torelli", "rival": ""},
    "46": {"buddy": "", "rival": ""},
    "48": {"buddy": "Elena Torelli", "rival": ""}
}

chars = load_json("characters.json")

updated_count = 0
for c in chars:
    cid = str(c.get("id"))
    if cid in UPDATES:
        c["buddy"] = UPDATES[cid]["buddy"]
        c["rival"] = UPDATES[cid]["rival"]
        updated_count += 1
        print(f"Updated [{cid}] {c.get('name')} -> Buddy: '{c['buddy']}' | Rival: '{c['rival']}'")

save_json("characters.json", chars)
print(f"\nSuccessfully updated {updated_count} characters in data/characters.json using atomic storage engine.")
