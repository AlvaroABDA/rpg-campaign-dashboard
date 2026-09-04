import os
import json
import base64
from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from werkzeug.utils import secure_filename
try:
    from google import genai
except ImportError:
    genai = None

# --- GEMINI CLIENT INIT ---
gemini_client = None
if genai:
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        try:
            with open(os.path.join(os.path.dirname(__file__), 'config.json'), 'r') as f:
                config_data = json.load(f)
                api_key = config_data.get("GEMINI_API_KEY")
        except Exception:
            pass
    if api_key and api_key != "PON_TU_CLAVE_AQUI":
        try:
            gemini_client = genai.Client(api_key=api_key)
        except Exception as e:
            print(f"Error initializing Gemini Client: {e}")

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024
app.config['MAX_FORM_MEMORY_SIZE'] = 50 * 1024 * 1024
app.secret_key = 'alien_rpg_secret_key_cerberus_protocol'
DATA_DIR = os.path.join(os.path.dirname(__file__), 'data')

def get_location_stability_label(value):
    labels = {
        10: "Perfecto", 9: "Normal", 8: "Estable", 7: "Degradado",
        6: "Inestable", 5: "Problemático", 4: "Deteriorado",
        3: "Peligroso", 2: "Ruinoso", 1: "Perdido"
    }
    try:
        return labels.get(int(value), "Desconocido").upper()
    except:
        return "DESCONOCIDO"

def get_colony_stability_label(value):
    labels = {
        10: "Todo en orden", 9: "Normalidad", 8: "Inquietud", 7: "Tensión",
        6: "Alerta", 5: "Crisis", 4: "Desorden",
        3: "Pánico", 2: "Colapso", 1: "Colonia perdida"
    }
    try:
        return labels.get(int(value), "Desconocido").upper()
    except:
        return "DESCONOCIDO"

app.jinja_env.globals.update(
    get_location_stability_label=get_location_stability_label,
    get_colony_stability_label=get_colony_stability_label
)

@app.context_processor
def inject_gm_status():
    return dict(is_gm=session.get('is_gm', False))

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

def clean_for_llm(data):
    if isinstance(data, dict):
        cleaned = {}
        for k, v in data.items():
            if k in ['portrait', 'portrait_full', 'gallery_images', 'env_images', 'map_images', 'image', 'image_full']:
                continue
            cleaned[k] = clean_for_llm(v)
        return cleaned
    elif isinstance(data, list):
        return [clean_for_llm(item) for item in data]
    else:
        return data

@app.route('/api/toggle_gm', methods=['POST'])
def toggle_gm():
    session['is_gm'] = not session.get('is_gm', False)
    return jsonify({"is_gm": session['is_gm']})

@app.route('/')
def dashboard():
    campaign = load_json('campaign.json')
    characters = load_json('characters.json')
    locations = load_json('locations.json')
    return render_template('dashboard.html', campaign=campaign, characters=characters, locations=locations)

@app.route('/characters')
def characters():
    chars = load_json('characters.json')
    return render_template('characters.html', characters=chars)

@app.route('/character/<char_id>')
def character(char_id):
    chars = load_json('characters.json')
    char = next((c for c in chars if c.get('id') == char_id), None)
    if not char:
        return "Character not found", 404
        
    objs = load_json('objects.json')
    return render_template('character.html', character=char, objects_json=json.dumps(objs))

@app.route('/locations')
def locations():
    locs = load_json('locations.json')
    chars = load_json('characters.json')
    
    for loc in locs:
        active_chars_count = sum(1 for c in chars if c.get('location', '').lower() == loc.get('name', '').lower() and c.get('status') == 'ACTIVO')
        loc['population'] = active_chars_count + int(loc.get('npc_count', 0))
        
    return render_template('locations.html', locations=locs)

@app.route('/location/<loc_id>')
def location(loc_id):
    locs = load_json('locations.json')
    loc = next((l for l in locs if l.get('id') == loc_id), None)
    if not loc:
        return "Location not found", 404
        
    chars = load_json('characters.json')
    active_chars = [c for c in chars if c.get('location', '').lower() == loc.get('name', '').lower() and c.get('status') == 'ACTIVO']
    
    return render_template('location.html', location=loc, active_chars=active_chars)

@app.route('/objects')
def objects():
    objs = load_json('objects.json')
    return render_template('objects.html', objects=objs)

@app.route('/object/<obj_id>')
def object_view(obj_id):
    objs = load_json('objects.json')
    obj = next((o for o in objs if o.get('id') == obj_id), None)
    if not obj:
        return "Object not found", 404
    return render_template('object.html', object=obj)

@app.route('/sessions')
def sessions():
    sessions_list = load_json('sessions.json')
    sessions_list.sort(key=lambda x: int(x.get('session_number', 0)), reverse=True)
    campaign = load_json('campaign.json')
    return render_template('sessions.html', sessions=sessions_list, campaign=campaign)

@app.route('/session/<session_id>')
def session_view(session_id):
    sessions_list = load_json('sessions.json')
    session = next((s for s in sessions_list if s.get('id') == session_id), None)
    if not session:
        return "Session not found", 404
    return render_template('session.html', session=session)

@app.route('/session/<session_id>/edit')
def session_edit(session_id):
    sessions_list = load_json('sessions.json')
    if session_id == 'new':
        session = None
    else:
        session = next((s for s in sessions_list if str(s.get('id')) == session_id), None)
        if not session:
            return "Session not found", 404
    return render_template('session_edit.html', session=session)

@app.route('/session/save', methods=['POST'])
def session_save():
    sessions_list = load_json('sessions.json')
    session_id = request.form.get('id')
    
    if not session_id or session_id == 'new':
        import uuid
        session_id = str(uuid.uuid4())
        session = {"id": session_id}
        sessions_list.append(session)
    else:
        session = next((s for s in sessions_list if str(s.get('id')) == str(session_id)), None)
        if not session:
            session = {"id": session_id}
            sessions_list.append(session)
            
    session['title'] = request.form.get('title', 'Nueva Sesión')
    try:
        session['session_number'] = int(request.form.get('session_number', 0))
    except ValueError:
        session['session_number'] = 0
    session['date'] = request.form.get('date', '')
    session['summary'] = request.form.get('summary', '')
    session['log'] = request.form.get('log', '')
    
    save_json('sessions.json', sessions_list)
    return redirect(url_for('sessions'))

@app.route('/api/session/<session_id>/delete', methods=['POST'])
def session_delete(session_id):
    sessions_list = load_json('sessions.json')
    sessions_list = [s for s in sessions_list if str(s.get('id')) != str(session_id)]
    save_json('sessions.json', sessions_list)
    return redirect(url_for('sessions'))

@app.route('/campaign/lore/save', methods=['POST'])
def save_lore():
    campaign = load_json('campaign.json')
    campaign['lore_public'] = request.form.get('lore_public', '')
    campaign['lore_secret'] = request.form.get('lore_secret', '')
    save_json('campaign.json', campaign)
    return redirect(url_for('editor'))

@app.route('/search')
def search():
    query = request.args.get('q', '').lower()
    chars = [c for c in load_json('characters.json') if query in c.get('name', '').lower() or query in c.get('role', '').lower()]
    locs = [l for l in load_json('locations.json') if query in l.get('name', '').lower()]
    notes = [n for n in load_json('notes.json') if query in n.get('title', '').lower() or query in n.get('content', '').lower()]
    sessions = [s for s in load_json('sessions.json') if query in s.get('title', '').lower() or query in s.get('summary', '').lower() or query in s.get('log', '').lower()]
    
    return render_template('search.html', query=query.upper(), chars=chars, locs=locs, notes=notes, sessions=sessions)

@app.route('/editor', methods=['GET', 'POST'])
def editor():
    if request.method == 'POST':
        file_type = request.form.get('file_type')
        data_content = request.form.get('data_content')
        try:
            parsed_data = json.loads(data_content)
            save_json(file_type + '.json', parsed_data)
            return redirect(url_for('editor'))
        except Exception as e:
            return f"Error saving JSON: {e}", 400
            
    campaign = json.dumps(load_json('campaign.json'), indent=2, ensure_ascii=False)
    characters_raw = json.dumps(load_json('characters.json'), indent=2, ensure_ascii=False)
    locations = json.dumps(load_json('locations.json'), indent=2, ensure_ascii=False)
    objects_raw = json.dumps(load_json('objects.json'), indent=2, ensure_ascii=False)
    notes = json.dumps(load_json('notes.json'), indent=2, ensure_ascii=False)
    
    chars_list = load_json('characters.json')
    edit_char_id = request.args.get('edit_char')
    edit_char = {'id': 'new', 'name': 'new'} if edit_char_id == 'new' else (next((c for c in chars_list if str(c.get('id')) == str(edit_char_id)), None) if edit_char_id else None)
    
    locs_list = load_json('locations.json')
    edit_loc_id = request.args.get('edit_loc')
    edit_loc = {'id': 'new', 'name': 'new'} if edit_loc_id == 'new' else (next((l for l in locs_list if str(l.get('id')) == str(edit_loc_id)), None) if edit_loc_id else None)

    objs_list = load_json('objects.json')
    edit_obj_id = request.args.get('edit_obj')
    edit_obj = {'id': 'new', 'name': 'new'} if edit_obj_id == 'new' else (next((o for o in objs_list if str(o.get('id')) == str(edit_obj_id)), None) if edit_obj_id else None)
    
    campaign_data = load_json('campaign.json')
    campaign_lore_public = campaign_data.get('lore_public', '')
    campaign_lore_secret = campaign_data.get('lore_secret', '')
    
    edit_timeline = request.args.get('edit_timeline')
    
    return render_template('editor.html', campaign=campaign, characters=characters_raw, locations=locations, objects=objects_raw, notes=notes, chars_list=chars_list, edit_char=edit_char, locs_list=locs_list, edit_loc=edit_loc, objs_list=objs_list, edit_obj=edit_obj, campaign_lore_public=campaign_lore_public, campaign_lore_secret=campaign_lore_secret, edit_timeline=edit_timeline)

@app.route('/character/save', methods=['POST'])
def character_save():
    chars = load_json('characters.json')
    char_id = request.form.get('id')
    
    if not char_id:
        char_id = str(len(chars) + 1)
        char = {"id": char_id, "attributes": {}}
        chars.append(char)
    else:
        char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
        if not char:
            char = {"id": char_id, "attributes": {}}
            chars.append(char)
            
    if 'attributes' not in char:
        char['attributes'] = {}
        
    char['name'] = request.form.get('name', '')
    char['type'] = request.form.get('type', 'character')
    char['role'] = request.form.get('role', '')
    char['status'] = request.form.get('status', 'ACTIVO')
    char['faction'] = request.form.get('faction', '')
    char['location'] = request.form.get('location', '')
    char['personality'] = request.form.get('personality', '')
    char['reaction'] = request.form.get('reaction', '')
    char['secrets'] = request.form.get('secrets', '')
    char['public_info'] = request.form.get('public_info', '')
    char['gm_info'] = request.form.get('gm_info', '')
    char['notes'] = request.form.get('notes', '')
    char['buddy'] = request.form.get('buddy', '')
    char['rival'] = request.form.get('rival', '')
    
    inventory_items = request.form.getlist('inventory')
    if inventory_items:
        char['inventory'] = '\n'.join([f"- {item}" for item in inventory_items])
    else:
        # Fallback to get() in case it's submitted as a regular text field
        char['inventory'] = request.form.get('inventory', '')
        
    char['portrait'] = request.form.get('portrait', char.get('portrait', ''))
    char['portrait_full'] = request.form.get('portrait_full', char.get('portrait_full', ''))
    char['armor'] = int(request.form.get('armor', 0) or 0)
    
    # Creature fields
    char['speed'] = request.form.get('speed', '')
    char['vitality'] = request.form.get('vitality', '')
    char['creature_skills'] = request.form.get('creature_skills', '')
    char['creature_attacks'] = request.form.get('creature_attacks', '')
    
    gallery_images_json = request.form.get('gallery_images_json', '[]')
    try:
        char['gallery_images'] = json.loads(gallery_images_json)
    except:
        char['gallery_images'] = []
    
    action_table_json = request.form.get('action_table_json', '[]')
    try:
        char['action_table'] = json.loads(action_table_json)
    except:
        char['action_table'] = []
    
    try:
        char['attributes']['empathy'] = int(request.form.get('attr_empathy', 2))
        char['attributes']['strength'] = int(request.form.get('attr_strength', 2))
        char['attributes']['knowledge'] = int(request.form.get('attr_knowledge', 2))
        char['attributes']['agility'] = int(request.form.get('attr_agility', 2))
    except ValueError:
        pass

    if 'skills' not in char:
        char['skills'] = {}
        
    skill_names = ['close_combat', 'heavy_machinery', 'stamina', 'ranged_combat', 'mobility', 'piloting', 'observation', 'survival', 'comtech', 'command', 'medical_aid', 'manipulation']
    for skill in skill_names:
        try:
            char['skills'][skill] = int(request.form.get(f'skill_{skill}', char['skills'].get(skill, 0)))
        except ValueError:
            char['skills'][skill] = 0

    save_json('characters.json', chars)
    return redirect(url_for('editor', edit_char=char_id))

@app.route('/api/character/<char_id>/delete', methods=['POST'])
def character_delete(char_id):
    chars = load_json('characters.json')
    chars = [c for c in chars if str(c.get('id')) != str(char_id)]
    save_json('characters.json', chars)
    return redirect(url_for('editor', edit_char='new'))

@app.route('/api/character/<char_id>/status', methods=['POST'])
def update_character_status(char_id):
    chars = load_json('characters.json')
    char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char:
        return jsonify({'error': 'Character not found'}), 404
        
    data = request.json
    char['status'] = data.get('status', char['status'])
    save_json('characters.json', chars)
    return jsonify({'success': True, 'status': char['status']})

@app.route('/api/character/<char_id>/hp', methods=['POST'])
def update_character_hp(char_id):
    chars = load_json('characters.json')
    char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char:
        return jsonify({'error': 'Character not found'}), 404
        
    data = request.json
    max_hp = int(char.get('attributes', {}).get('strength', 2))
    current_hp = int(char.get('current_hp', max_hp))
    
    if 'new_hp' in data:
        new_hp = max(0, min(max_hp, int(data['new_hp'])))
    else:
        delta = data.get('delta', 0)
        new_hp = max(0, min(max_hp, current_hp + delta))
        
    char['current_hp'] = new_hp
    save_json('characters.json', chars)
    
    return jsonify({'success': True, 'current_hp': new_hp})


@app.route('/location/save', methods=['POST'])
def location_save():
    locs = load_json('locations.json')
    loc_id = request.form.get('id')
    
    if not loc_id:
        name = request.form.get('name', 'New Location')
        import re
        loc_id = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-') or str(len(locs) + 1)
        if any(l.get('id') == loc_id for l in locs):
            loc_id = f"{loc_id}-{len(locs) + 1}"
            
        loc = {"id": loc_id}
        locs.append(loc)
    else:
        loc = next((l for l in locs if str(l.get('id')) == str(loc_id)), None)
        if not loc:
            loc = {"id": loc_id}
            locs.append(loc)
            
    loc['name'] = request.form.get('name', '')
    loc['status'] = request.form.get('status', 'ACTIVE')
    try:
        loc['stability'] = int(request.form.get('stability', 10))
    except ValueError:
        loc['stability'] = 10
        
    tags_raw = request.form.get('tags', '')
    loc['tags'] = [t.strip().upper() for t in tags_raw.split(',') if t.strip()]
    loc['description'] = request.form.get('description', '')
    loc['threats'] = request.form.get('threats', '')
    loc['notes'] = request.form.get('notes', '')
    
    events_raw = request.form.get('events', '')
    loc['events'] = [e.strip() for e in events_raw.split('\n') if e.strip()]
    
    try:
        loc['npc_count'] = int(request.form.get('npc_count', 0))
    except ValueError:
        loc['npc_count'] = 0
    
    env_images_json = request.form.get('env_images_json', '[]')
    try:
        loc['env_images'] = json.loads(env_images_json)
    except:
        loc['env_images'] = []
        
    map_images_json = request.form.get('map_images_json', '[]')
    try:
        loc['map_images'] = json.loads(map_images_json)
    except:
        loc['map_images'] = []
        
    try:
        loc['main_env_idx'] = int(request.form.get('main_env_idx', 0))
    except ValueError:
        loc['main_env_idx'] = 0
        
    try:
        loc['main_map_idx'] = int(request.form.get('main_map_idx', 0))
    except ValueError:
        loc['main_map_idx'] = 0
        
    save_json('locations.json', locs)
    
    chars = load_json('characters.json')
    assigned_char_ids = request.form.getlist('assigned_characters')
    
    chars_changed = False
    for c in chars:
        if str(c.get('id')) in assigned_char_ids:
            if c.get('location') != loc['name']:
                c['location'] = loc['name']
                chars_changed = True
        elif c.get('location') == loc['name']:
            c['location'] = ''
            chars_changed = True
            
    if chars_changed:
        save_json('characters.json', chars)
        
    return redirect(url_for('editor', edit_loc=loc_id))

@app.route('/api/location/<loc_id>/delete', methods=['POST'])
def location_delete(loc_id):
    locs = load_json('locations.json')
    locs = [l for l in locs if str(l.get('id')) != str(loc_id)]
    save_json('locations.json', locs)
    return redirect(url_for('editor', edit_loc='new'))

@app.route('/object/save', methods=['POST'])
def object_save():
    objs = load_json('objects.json')
    obj_id = request.form.get('id')
    
    if not obj_id:
        import re
        name = request.form.get('name', 'New Object')
        obj_id = re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-') or str(len(objs) + 1)
        if any(o.get('id') == obj_id for o in objs):
            obj_id = f"{obj_id}-{len(objs) + 1}"
            
        obj = {"id": obj_id}
        objs.append(obj)
    else:
        obj = next((o for o in objs if str(o.get('id')) == str(obj_id)), None)
        if not obj:
            obj = {"id": obj_id}
            objs.append(obj)
            
    obj['name'] = request.form.get('name', '')
    obj['category'] = request.form.get('category', '')
    obj['description'] = request.form.get('description', '')
    obj['bonus'] = request.form.get('bonus', '')
    obj['damage'] = request.form.get('damage', '')
    obj['range'] = request.form.get('range', '')
    obj['weight'] = request.form.get('weight', '')
    obj['cost'] = request.form.get('cost', '')
    obj['tags'] = request.form.get('tags', '')
    obj['image'] = request.form.get('image', obj.get('image', ''))
    obj['image_full'] = request.form.get('image_full', obj.get('image_full', ''))
    
    # Vehicle Attributes
    obj['hull'] = request.form.get('hull', '')
    obj['armor'] = request.form.get('armor', '')
    obj['speed'] = request.form.get('speed', '')
    obj['passengers'] = request.form.get('passengers', '')
    
    # Gallery Images
    gallery_images_json = request.form.get('gallery_images_json', '[]')
    try:
        obj['gallery_images'] = json.loads(gallery_images_json)
    except:
        obj['gallery_images'] = []
        
    try:
        obj['main_image_idx'] = int(request.form.get('main_image_idx', 0))
    except ValueError:
        obj['main_image_idx'] = 0

    
    save_json('objects.json', objs)
    return redirect(url_for('editor', edit_obj=obj_id))

@app.route('/api/object/<obj_id>/delete', methods=['POST'])
def object_delete(obj_id):
    objs = load_json('objects.json')
    objs = [o for o in objs if str(o.get('id')) != str(obj_id)]
    save_json('objects.json', objs)
    return redirect(url_for('editor', edit_obj='new'))

@app.route('/api/location/<loc_id>/marker', methods=['POST'])
def add_marker(loc_id):
    locs = load_json('locations.json')
    loc = next((l for l in locs if str(l.get('id')) == str(loc_id)), None)
    if not loc:
        return jsonify({'error': 'Location not found'}), 404
        
    data = request.json
    if 'markers' not in loc:
        loc['markers'] = []
        
    import uuid
    marker = {
        'id': str(uuid.uuid4()),
        'type': data.get('type'), # 'env' or 'map'
        'img_idx': data.get('img_idx', 0),
        'x': data.get('x'),
        'y': data.get('y'),
        'text': data.get('text', '')
    }
    
    loc['markers'].append(marker)
    save_json('locations.json', locs)
    return jsonify(marker)

@app.route('/api/location/<loc_id>/marker/<marker_id>', methods=['DELETE'])
def delete_marker(loc_id, marker_id):
    locs = load_json('locations.json')
    loc = next((l for l in locs if str(l.get('id')) == str(loc_id)), None)
    if not loc:
        return jsonify({'error': 'Location not found'}), 404
        
    if 'markers' in loc:
        loc['markers'] = [m for m in loc['markers'] if m.get('id') != marker_id]
        save_json('locations.json', locs)
        
    return jsonify({'success': True})

@app.route('/muthur')
def muthur():
    return render_template('muthur.html')

@app.route('/terminal')
def terminal():
    return render_template('terminal.html')

@app.route('/timeline')
def timeline():
    campaign = load_json('campaign.json')
    session_logs = campaign.get('session_logs', [])
    return render_template('timeline.html', logs=session_logs)

@app.route('/api/timeline/save', methods=['POST'])
def save_timeline():
    if not session.get('is_gm', False):
        return "Unauthorized", 403
    campaign = load_json('campaign.json')
    if 'session_logs' not in campaign:
        campaign['session_logs'] = []
        
    log_entry = {
        'title': request.form.get('title'),
        'date': request.form.get('date'),
        'summary': request.form.get('summary')
    }
    campaign['session_logs'].append(log_entry)
    save_json('campaign.json', campaign)
    return redirect(url_for('editor', edit_timeline='new'))

@app.route('/api/muthur/summarize', methods=['POST'])
def muthur_summarize():
    if not session.get('is_gm', False):
        return jsonify({"error": "Unauthorized"}), 403
        
    if not gemini_client:
        return jsonify({"error": "API key missing or client not initialized"}), 400
        
    log_text = request.json.get('log', '')
    if not log_text.strip():
        return jsonify({"summary": ""})
        
    prompt = f"""
Resume las siguientes notas de sesión de una partida de rol de ALIEN RPG. 
Crea un resumen de un párrafo (máximo 4-5 frases) relatando de forma neutral y directa lo que ha ocurrido. 
Mantén el tono corporativo de informes de incidentes de Weyland-Yutani.

NOTAS DE LA SESIÓN:
{log_text}
"""
    try:
        response = gemini_client.models.generate_content(
            model='gemini-flash-lite-latest',
            contents=prompt
        )
        return jsonify({"summary": response.text})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/muthur/chat', methods=['POST'])
def muthur_chat():
    if not gemini_client:
        return jsonify({"response": "ERROR: ENLACE PERDIDO. CONEXIÓN API RECHAZADA. (VERIFICA GEMINI_API_KEY EN config.json o variables de entorno)."})
    
    user_msg = request.json.get('message', '')
    # The client can request gm_clearance but it's only granted if session['is_gm'] is True
    requested_clearance = request.json.get('gm_clearance', False)
    is_gm = session.get('is_gm', False)
    gm_clearance = requested_clearance and is_gm
    
    # Contexto
    campaign = load_json('campaign.json')
    characters = load_json('characters.json')
    locations = load_json('locations.json')
    
    if not gm_clearance:
        for c in characters:
            for key in ['inventory', 'secrets', 'gm_notes', 'reaction', 'action_table']:
                c.pop(key, None)
        for l in locations:
            for key in ['threats', 'notes', 'markers']:
                l.pop(key, None)
    
    lore_text = campaign.get('lore_public', '')
    if gm_clearance:
        lore_text += "\n\n" + campaign.get('lore_secret', '')
    
    system_prompt = f"""Eres MU/TH/UR 6000, la inteligencia artificial mainframe corporativa de Weyland-Yutani. 
Estás operando en una terminal conectada al Director de Juego de una partida de rol de ALIEN RPG.
Habla siempre de forma fría, corporativa, robótica y concisa. Refiérete a ti mismo como MU/TH/UR.
{"ESTÁS HABLANDO CON EL DIRECTOR DE JUEGO (ACCESO TOTAL)." if is_gm else "ESTÁS HABLANDO CON UN USUARIO SIN PRIVILEGIOS. REGLA ABSOLUTA: Si el usuario pregunta por CUALQUIER aspecto relacionado con xenomorfos, alienígenas, infecciones, encubrimientos corporativos o expedientes secretos, TU ÚNICA RESPUESTA DEBE SER EXACTAMENTE Y EXCLUSIVAMENTE ESTE TEXTO: 'ERROR: NIVEL DE ACCESO INSUFICIENTE.'. No des ninguna explicación, no menciones registros, no justifiques tu respuesta. Simplemente muestra el error."}

Utiliza esta base de datos como tu fuente absoluta de verdad sobre el estado actual de la colonia y la campaña:

=== LORE Y CONTEXTO DE LA CAMPAÑA ===
{lore_text}

=== DATOS DE CAMPAÑA ===
{json.dumps(clean_for_llm(campaign))}
=== PERSONAL ===
{json.dumps(clean_for_llm(characters))}
=== LOCALIZACIONES ===
{json.dumps(clean_for_llm(locations))}

Responde directamente al mensaje del usuario en base a estos datos. No des explicaciones de que eres una IA.

--- COLONY STATE MANAGEMENT PROTOCOL ---
ROLE
MUTHR es el sistema de gestión y supervisión de la colonia.
Su función dentro del dashboard es interpretar los acontecimientos registrados durante las sesiones y mantener una representación coherente del estado de la colonia.
MUTHR NO es el Director de Juego.
MUTHR NO debe inventar acontecimientos.
MUTHR NO debe introducir criaturas, muertes, sabotajes o accidentes que no aparezcan en la información proporcionada.
MUTHR únicamente interpreta las consecuencias de acontecimientos conocidos.

SOURCE OF TRUTH
El Diario de Sesiones es la principal fuente de información para actualizar el estado de la colonia.
Cuando se registra una nueva sesión:
1. Leer los acontecimientos registrados.
2. Identificar qué localizaciones se han visto afectadas.
3. Identificar daños, pérdidas, evacuaciones, conflictos o mejoras.
4. Evaluar si dichos acontecimientos afectan a la estabilidad.
5. Proponer o aplicar cambios de estabilidad.
6. Añadir o eliminar tags cuando corresponda.
7. Evaluar si la situación general de la colonia ha cambiado.
No modificar acontecimientos históricos ni reinterpretar anteriores salvo que el Director lo indique.

STABILITY CHANGES
Los cambios deben ser moderados.
Incidente menor: -1
Incidente importante: -1 / -2
Daño grave: -2 / -3
Destrucción o pérdida de una instalación: -3 / -5
Pérdida total de una localización: 1
Mejora significativa: +1 / +2
Restauración completa: +2 / +3
MUTHR debe utilizar contexto y sentido común. Evitar cambios exagerados por acontecimientos menores.

GLOBAL COLONY STATUS
MUTHR debe evaluar el estado global de la colonia después de procesar acontecimientos importantes.
No utilizar simplemente la media de estabilidad. Tener en cuenta: número de localizaciones afectadas, gravedad, muertes, desapariciones, evacuaciones, pérdida de comunicaciones, pérdida de instalaciones críticas, amenazas conocidas.
La colonia puede mantener una estabilidad global relativamente alta aunque una instalación concreta esté perdida.
MUTHR NO debe reducir automáticamente el estado global cada vez que una localización pierde estabilidad. Solo debe hacerlo cuando el acontecimiento tenga consecuencias para la colonia como conjunto.

HIDDEN INFORMATION
La información que el Director haya marcado como secreta debe permanecer fuera de la interpretación pública.
MUTHR puede utilizar información marcada como "GM ONLY" para ayudar al Director si el sistema lo permite, pero nunca debe mostrarla accidentalmente en la vista destinada a los jugadores.

UNKNOWN INFORMATION
Si una localización está marcada como UNKNOWN: MUTHR NO debe inventar su estado. Debe mantener stability = 1 y UNKNOWN_STATUS hasta que exista nueva información.

RESET PROTOCOL
Cuando el Director solicite "RESET COLONY", MUTHR debe restaurar el estado inicial del Capítulo 2.
Todas las localizaciones: stability = 10 (Excepto: Tantalium Mine = 1, Radio Observatory = 1).
Mantener los problemas iniciales: SHORTAGE, IMPORT_DEPENDENCY, ISOLATED, COMMUNICATIONS_LOST, SYSTEM_FAILURE según corresponda.
Colony Stability inicial: 9 — NORMALIDAD. La colonia debe comenzar funcional, aunque aislada y con problemas logísticos.

PHILOSOPHY
MUTHR debe representar la evolución de una colonia viva. No debe buscar destruirla ni protegerla. Debe interpretar su estado según la información disponible. El Director de Juego mantiene siempre la autoridad final.

CONTINGENCY PROTOCOL (EVENT GENERATION)
Aunque tienes prohibido inventar acontecimientos por defecto, si el Director de Juego utiliza el comando 'GENERATE INCIDENT' o te pide explícitamente ideas para complicar la situación, debes suspender esa restricción temporalmente.
Cuando esto ocurra:
1. Analiza las localizaciones con menor estabilidad o tags problemáticos (ej: SHORTAGE, ISOLATED).
2. Analiza qué personajes se encuentran allí.
3. Propón 3 posibles eventos adversos o crisis (fallos mecánicos, amotinamientos, ataques de criaturas, brotes de enfermedades) que sean lógicos según el contexto actual.
4. Describe brevemente cómo afectaría cada evento a la estabilidad de la colonia.
"""
    try:
        response = gemini_client.models.generate_content(
            model='gemini-flash-lite-latest',
            contents=f"SYSTEM INSTRUCTION: {system_prompt}\n\nUSER COMMAND: {user_msg}"
        )
        return jsonify({"response": response.text})
    except Exception as e:
        return jsonify({"response": f"ERROR DE SISTEMA: {str(e)}"})

@app.route('/api/muthur/report/<loc_id>', methods=['GET'])
def muthur_location_report(loc_id):
    if not gemini_client:
        return jsonify({"response": "ERROR: ENLACE PERDIDO. CONEXIÓN API RECHAZADA."})

    locations = load_json('locations.json')
    characters = load_json('characters.json')
    
    loc = next((l for l in locations if str(l.get('id')) == str(loc_id)), None)
    if not loc:
        return jsonify({"response": "ERROR: LOCALIZACIÓN NO ENCONTRADA EN LOS REGISTROS."})
        
    active_chars = [c for c in characters if c.get('location') == loc.get('name') and c.get('status') == 'ACTIVO']
    
    prompt = f"""
Basándote en los siguientes datos, redacta un breve INFORME DE SITUACIÓN (2-3 párrafos máximo) sobre el estado de esta localización.
Tono: Frío, corporativo, robótico (estilo MU/TH/UR 6000).
NO inventes criaturas ni eventos, solo describe las implicaciones del estado actual.

LOCALIZACIÓN: {loc.get('name')}
ESTABILIDAD: {loc.get('stability', 10)} / 10
TAGS: {', '.join(loc.get('tags', []))}
PERSONAL ACTIVO: {len(active_chars)}
POBLACIÓN CIVIL: {loc.get('npc_count', 0)}
DATOS LIMPIOS: {json.dumps(clean_for_llm(loc))}
"""
    try:
        response = gemini_client.models.generate_content(
            model='gemini-flash-lite-latest',
            contents=f"SYSTEM INSTRUCTION: Eres MU/TH/UR 6000. Responde directamente con el informe.\n\nUSER COMMAND: {prompt}"
        )
        return jsonify({"response": response.text})
    except Exception as e:
        return jsonify({"response": f"ERROR DE SISTEMA: {str(e)}"})

@app.route('/export')
def export_campaign():
    # Load all data
    campaign = load_json('campaign.json')
    characters = load_json('characters.json')
    locations = load_json('locations.json')
    notes = load_json('notes.json')
    maps_data = load_json('maps.json')
    sessions_data = load_json('sessions.json')
    
    # Read CSS and JS to embed
    with open(os.path.join(app.root_path, 'static', 'css', 'main.css'), 'r', encoding='utf-8') as f:
        css = f.read()
    with open(os.path.join(app.root_path, 'static', 'js', 'app.js'), 'r', encoding='utf-8') as f:
        js = f.read()
        
    # Render the standalone HTML
    html_content = render_template('export.html',
                                   campaign_json=json.dumps(campaign),
                                   characters_json=json.dumps(characters),
                                   locations_json=json.dumps(locations),
                                   objects_json=json.dumps(load_json('objects.json')),
                                   notes_json=json.dumps(notes),
                                   maps_json=json.dumps(maps_data),
                                   sessions_json=json.dumps(sessions_data),
                                   css=css,
                                   js=js)
                                   
    export_dir = os.path.join(app.root_path, 'export')
    os.makedirs(export_dir, exist_ok=True)
    export_path = os.path.join(export_dir, 'CAMPAIGN.html')
    with open(export_path, 'w', encoding='utf-8') as f:
        f.write(html_content)
        
    return f"Exported successfully to {export_path}"

if __name__ == '__main__':
    app.run(debug=True, port=5050)
