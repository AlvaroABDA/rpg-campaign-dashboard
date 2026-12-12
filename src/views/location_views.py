import re
import json
from flask import Blueprint, render_template, request, redirect, url_for, jsonify
from src.engines.storage_engine import load_json, save_json, save_base64_as_file

location_bp = Blueprint('location', __name__)

@location_bp.route('/locations')
def locations():
    locs = load_json('locations.json')
    chars = load_json('characters.json')
    
    for loc in locs:
        active_chars_count = sum(
            1 for c in chars 
            if c.get('location', '').lower() == loc.get('name', '').lower() 
            and c.get('status') == 'ACTIVO'
        )
        loc['population'] = active_chars_count + int(loc.get('npc_count', 0))
        
    return render_template('locations.html', locations=locs)

@location_bp.route('/location/<loc_id>')
def location(loc_id):
    locs = load_json('locations.json')
    loc = next((l for l in locs if l.get('id') == loc_id), None)
    if not loc:
        return "Location not found", 404
        
    chars = load_json('characters.json')
    active_chars = [
        c for c in chars 
        if c.get('location', '').lower() == loc.get('name', '').lower() 
        and c.get('status') == 'ACTIVO'
    ]
    
    if request.args.get('partial') == '1' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render_template('partials/location_sheet.html', location=loc, active_chars=active_chars)

    return render_template('location.html', location=loc, active_chars=active_chars)

@location_bp.route('/location/save', methods=['POST'])
def location_save():
    locs = load_json('locations.json')
    loc_id = request.form.get('id')
    
    if not loc_id:
        name = request.form.get('name', 'New Location')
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
    except (ValueError, TypeError):
        loc['stability'] = 10
        
    tags_raw = request.form.get('tags', '')
    loc['tags'] = [t.strip().upper() for t in tags_raw.split(',') if t.strip()]
    loc['description'] = request.form.get('description', '')
    loc['threats'] = request.form.get('threats', '')
    loc['notes'] = request.form.get('notes', '')
    
    audio_tracks_json = request.form.get('audio_tracks_json', '[]')
    try:
        loc['audio_tracks'] = json.loads(audio_tracks_json)
    except Exception:
        loc['audio_tracks'] = []
        
    events_raw = request.form.get('events', '')
    loc['events'] = [e.strip() for e in events_raw.split('\n') if e.strip()]
    
    try:
        loc['npc_count'] = int(request.form.get('npc_count', 0))
    except (ValueError, TypeError):
        loc['npc_count'] = 0
    
    env_images_json = request.form.get('env_images_json', '[]')
    try:
        raw_envs = json.loads(env_images_json)
        loc['env_images'] = [save_base64_as_file(img, 'locations', f"loc_{loc_id}_env") for img in raw_envs]
    except Exception:
        loc['env_images'] = []
        
    map_images_json = request.form.get('map_images_json', '[]')
    try:
        raw_maps = json.loads(map_images_json)
        loc['map_images'] = [save_base64_as_file(img, 'locations', f"loc_{loc_id}_map") for img in raw_maps]
    except Exception:
        loc['map_images'] = []
        
    try:
        loc['main_env_idx'] = int(request.form.get('main_env_idx', 0))
    except (ValueError, TypeError):
        loc['main_env_idx'] = 0
        
    try:
        loc['main_map_idx'] = int(request.form.get('main_map_idx', 0))
    except (ValueError, TypeError):
        loc['main_map_idx'] = 0
        
    save_json('locations.json', locs)
    
    # Sincronización de personajes asignados a la localización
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
        
    return redirect(url_for('editor.editor', edit_loc=loc_id))

@location_bp.route('/api/location/<loc_id>/update', methods=['POST'])
def api_update_location(loc_id):
    from flask import session
    from src.views.auth_views import get_current_user
    user = get_current_user()
    is_dir = (user and user.get('role') == 'director') or session.get('is_gm', False)
    if not is_dir:
        return jsonify({'error': 'Solo el Director de Juego puede modificar instalaciones'}), 403

    locs = load_json('locations.json')
    loc = next((l for l in locs if str(l.get('id')) == str(loc_id)), None)
    if not loc:
        return jsonify({'error': 'Location not found'}), 404

    data = request.json or {}
    old_name = loc.get('name', '')
    new_name = data.get('name', old_name).strip()

    if new_name:
        loc['name'] = new_name

    if 'status' in data:
        loc['status'] = data['status']

    if 'stability' in data:
        try:
            loc['stability'] = max(0, min(10, int(data['stability'])))
        except (ValueError, TypeError):
            pass

    if 'type' in data:
        loc['type'] = data['type']

    if 'danger_level' in data:
        loc['danger_level'] = data['danger_level']

    if 'description' in data:
        loc['description'] = data['description']

    if 'threats' in data:
        loc['threats'] = data['threats']

    if 'notes' in data:
        loc['notes'] = data['notes']

    if 'npc_count' in data:
        try:
            loc['npc_count'] = max(0, int(data['npc_count']))
        except (ValueError, TypeError):
            pass

    if 'tags' in data:
        tags_val = data['tags']
        if isinstance(tags_val, list):
            loc['tags'] = [str(t).strip().upper() for t in tags_val if str(t).strip()]
        elif isinstance(tags_val, str):
            loc['tags'] = [t.strip().upper() for t in tags_val.split(',') if t.strip()]

    if 'events' in data:
        events_val = data['events']
        if isinstance(events_val, list):
            loc['events'] = [str(e).strip() for e in events_val if str(e).strip()]
        elif isinstance(events_val, str):
            loc['events'] = [e.strip() for e in events_val.split('\n') if e.strip()]

    # Process environment image
    if 'env_image' in data and data['env_image']:
        raw_env = data['env_image']
        if str(raw_env).startswith('data:image'):
            saved_path = save_base64_as_file(raw_env, 'locations', f"loc_{loc_id}_env")
            if 'env_images' not in loc or not isinstance(loc['env_images'], list):
                loc['env_images'] = []
            if saved_path not in loc['env_images']:
                loc['env_images'].insert(0, saved_path)
            loc['image'] = saved_path
            loc['main_env_idx'] = 0
        elif raw_env:
            loc['image'] = raw_env

    # Process facility map image
    if 'map_image' in data and data['map_image']:
        raw_map = data['map_image']
        if str(raw_map).startswith('data:image'):
            saved_map_path = save_base64_as_file(raw_map, 'locations', f"loc_{loc_id}_map")
            if 'map_images' not in loc or not isinstance(loc['map_images'], list):
                loc['map_images'] = []
            if saved_map_path not in loc['map_images']:
                loc['map_images'].insert(0, saved_map_path)
            loc['main_map_idx'] = 0

    save_json('locations.json', locs)

    # If name changed, synchronize characters location attribute
    if new_name and old_name and new_name.lower() != old_name.lower():
        chars = load_json('characters.json')
        changed = False
        for c in chars:
            if c.get('location', '').strip().lower() == old_name.strip().lower():
                c['location'] = new_name
                changed = True
        if changed:
            save_json('characters.json', chars)

    return jsonify({'success': True, 'location': loc})
