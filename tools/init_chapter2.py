import json
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')

def load_json(filename):
    filepath = os.path.join(DATA_DIR, filename)
    if os.path.exists(filepath):
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    return [] if filename != 'campaign.json' else {}

def save_json(filename, data):
    filepath = os.path.join(DATA_DIR, filename)
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)

def main():
    print("Initializing Chapter 2...")
    
    # Update Campaign
    campaign = load_json('campaign.json')
    campaign['colony_stability'] = 8  # Inquietud
    if 'stability_log' not in campaign:
        campaign['stability_log'] = []
    save_json('campaign.json', campaign)
    print("Updated campaign.json")

    # Update Locations
    locations = load_json('locations.json')
    for loc in locations:
        loc_name = loc.get('name', '').lower()
        
        # Default for Chapter 2
        loc['stability'] = 10
        loc['tags'] = []

        # Exceptions
        # Radiotelescope and Tantalum Mine
        if 'radiotelescopio' in loc_name or 'radio' in loc_name or 'antena' in loc_name:
            loc['stability'] = 1
            loc['tags'] = ['UNKNOWN_STATUS', 'COMMUNICATIONS_LOST']
        elif 'mina' in loc_name or 'tantalio' in loc_name or 'tantalum' in loc_name:
            loc['stability'] = 1
            loc['tags'] = ['UNKNOWN_STATUS', 'ISOLATED']
        else:
            # Add general tags to some locations as requested:
            # 1. Escasez de material especializado e importaciones
            # 2. Escasez de componentes tecnológicos
            # 3. Aislamiento de la colonia
            # 4. Sistemas de terraformación y reciclaje con fallos
            if 'terraforma' in loc_name or 'reciclaje' in loc_name or 'atmosfer' in loc_name or 'soporte' in loc_name or 'procesador' in loc_name:
                loc['tags'].append('SYSTEM_FAILURE')
            if 'almac' in loc_name or 'logist' in loc_name or 'puerto' in loc_name:
                loc['tags'].extend(['SHORTAGE', 'IMPORT_DEPENDENCY'])
            if 'admin' in loc_name or 'centro' in loc_name:
                loc['tags'].extend(['COMMUNICATIONS_LOST', 'ISOLATED'])
                
    save_json('locations.json', locations)
    print("Updated locations.json")

if __name__ == "__main__":
    main()
