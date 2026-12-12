import json
objs = json.load(open('data/objects.json', encoding='utf-8'))
for o in objs:
    if o.get('category') == 'ARMAS':
        print(f"{o['name']} | Image: {bool(o.get('image'))} | Desc: {o.get('description', '')[:30]}")
