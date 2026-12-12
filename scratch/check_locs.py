import sys
import os
sys.path.insert(0, os.path.abspath('.'))

from src.engines.storage_engine import load_json
locs = load_json('locations.json')
chars = load_json('characters.json')
for l in locs:
    active = [c for c in chars if c.get('location', '').lower() == l.get('name', '').lower() and c.get('status') == 'ACTIVO']
    npc_cnt = int(l.get('npc_count', 0))
    total = len(active) + npc_cnt
    print(f"Loc {l.get('id')} ({l.get('name')}): active={len(active)}, npc_count={npc_cnt}, total={total}")
    if len(active) > 0:
        for c in active[:3]:
            print(f"   - {c.get('name')} (is_pc={c.get('is_pc')}, role={c.get('role')}, portrait={bool(c.get('portrait'))})")
