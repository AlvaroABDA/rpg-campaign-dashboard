import os
import json
import uuid
import random
from flask import Blueprint, request, jsonify, session, redirect, url_for
from src.engines.storage_engine import load_json, save_json, clean_for_llm, save_base64_as_file
from src.engines.gemini_engine import get_gemini_client, gemini_generate
from src.engines.muthr_engine import (
    load_access_config, get_muthr_level, try_muthr_auth,
    filter_records_by_level, filter_status_entries, filter_intel_by_level,
    build_intel_block, build_colony_status_summary, build_muthr_prompt,
    MUTHR_BUSY_MESSAGE
)
from src.engines.export_engine import generate_campaign_export
from src.views.context_processors import get_colony_stability_label
from src.views.auth_views import user_can_edit_character, director_required

api_bp = Blueprint('api', __name__)

@api_bp.route('/api/toggle_gm', methods=['POST'])
def toggle_gm():
    session['is_gm'] = not session.get('is_gm', False)
    return jsonify({"is_gm": session['is_gm']})

@api_bp.route('/api/character/<char_id>/delete', methods=['POST'])
def character_delete(char_id):
    if not session.get('is_gm', False):
        return jsonify({'error': 'Solo el Director puede eliminar personajes'}), 403
    chars = load_json('characters.json')
    chars = [c for c in chars if str(c.get('id')) != str(char_id)]
    save_json('characters.json', chars)
    return redirect(url_for('editor.editor', edit_char='new'))

@api_bp.route('/api/character/<char_id>/status', methods=['POST'])
def update_character_status(char_id):
    if not user_can_edit_character(char_id):
        return jsonify({'error': 'No tienes autorización para modificar este personaje'}), 403
    chars = load_json('characters.json')
    char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char:
        return jsonify({'error': 'Character not found'}), 404
        
    data = request.json or {}
    char['status'] = data.get('status', char.get('status', 'ACTIVO'))
    save_json('characters.json', chars)
    return jsonify({'success': True, 'status': char['status']})

@api_bp.route('/api/character/<char_id>/hp', methods=['POST'])
def update_character_hp(char_id):
    if not user_can_edit_character(char_id):
        return jsonify({'error': 'No tienes autorización para modificar la salud de este personaje'}), 403
    chars = load_json('characters.json')
    char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char:
        return jsonify({'error': 'Character not found'}), 404
        
    data = request.json or {}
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

@api_bp.route('/api/character/<char_id>/update_pc_sheet', methods=['POST'])
def update_character_pc_sheet(char_id):
    if not user_can_edit_character(char_id):
        return jsonify({'error': 'No tienes autorización para modificar esta ficha táctica'}), 403
    chars = load_json('characters.json')
    char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char:
        return jsonify({'error': 'Character not found'}), 404
        
    data = request.json or {}
    
    # Direct scalar fields
    for field in ['stress', 'radiation', 'current_hp', 'story_points', 'experience', 'armor', 
                  'personal_agenda', 'signature_item', 'tiny_items', 'buddy', 'rival', 'type', 'is_pc',
                  'personality', 'reaction', 'name', 'role', 'faction', 'location']:
        if field in data:
            char[field] = data[field]
            
    # Conditions
    if 'conditions' in data and isinstance(data['conditions'], dict):
        if 'conditions' not in char or not isinstance(char['conditions'], dict):
            char['conditions'] = {}
        char['conditions'].update(data['conditions'])
        
    # Consumables
    if 'consumables' in data and isinstance(data['consumables'], dict):
        if 'consumables' not in char or not isinstance(char['consumables'], dict):
            char['consumables'] = {}
        char['consumables'].update(data['consumables'])
        
    # Attributes
    if 'attributes' in data and isinstance(data['attributes'], dict):
        if 'attributes' not in char or not isinstance(char['attributes'], dict):
            char['attributes'] = {}
        char['attributes'].update(data['attributes'])
        
    # Skills
    if 'skills' in data and isinstance(data['skills'], dict):
        if 'skills' not in char or not isinstance(char['skills'], dict):
            char['skills'] = {}
        char['skills'].update(data['skills'])
        
    # Talents
    if 'talents' in data and isinstance(data['talents'], list):
        char['talents'] = data['talents']
        
    # Critical injuries
    if 'critical_injuries' in data and isinstance(data['critical_injuries'], list):
        char['critical_injuries'] = data['critical_injuries']
        
    # Weapons equipped
    if 'weapons_equipped' in data and isinstance(data['weapons_equipped'], list):
        char['weapons_equipped'] = data['weapons_equipped']
        
    # Inventory items (structured list or string)
    if 'inventory' in data:
        char['inventory'] = data['inventory']
    if 'inventory_items' in data and isinstance(data['inventory_items'], list):
        char['inventory_items'] = data['inventory_items']
        lines = []
        for it in data['inventory_items']:
            if isinstance(it, dict):
                lines.append(f"- {it.get('name', '')}")
            else:
                lines.append(f"- {it}")
        char['inventory'] = '\n'.join(lines)

    save_json('characters.json', chars)
    return jsonify({'success': True, 'character': char})

@api_bp.route('/api/character/<char_id>/update_dossier', methods=['POST'])
def update_character_dossier(char_id):
    if not user_can_edit_character(char_id):
        return jsonify({'error': 'No tienes autorización para editar este dossier'}), 403
    chars = load_json('characters.json')
    char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char:
        return jsonify({'error': 'Character not found'}), 404
        
    data = request.json or {}
    
    # Textual narrative and tactical fields
    for field in ['name', 'role', 'faction', 'location', 'status', 'personality', 
                  'reaction', 'buddy', 'rival', 'public_info', 'gm_info', 'secrets', 'notes',
                  'vitality', 'speed', 'armor', 'creature_skills', 'creature_attacks']:
        if field in data:
            char[field] = data[field]

    # Type & is_pc handling
    if 'type' in data:
        char['type'] = data['type']
    if 'is_pc' in data:
        char['is_pc'] = bool(data['is_pc'])
    elif '(PJ)' in str(char.get('role', '')):
        char['is_pc'] = True

    # Process portrait image (base64 string converted to static disk file)
    if 'portrait' in data and data['portrait']:
        raw_portrait = data['portrait']
        if str(raw_portrait).startswith('data:image'):
            char['portrait'] = save_base64_as_file(raw_portrait, 'characters', f"char_{char_id}_portrait")
            if not char.get('portrait_full'):
                char['portrait_full'] = char['portrait']
        elif raw_portrait != char.get('portrait'):
            char['portrait'] = raw_portrait

    if 'portrait_full' in data and data['portrait_full']:
        raw_pf = data['portrait_full']
        if str(raw_pf).startswith('data:image'):
            char['portrait_full'] = save_base64_as_file(raw_pf, 'characters', f"char_{char_id}_full")
        else:
            char['portrait_full'] = raw_pf

    # Known players / Intelligence compartmentation (Director only)
    if 'known_to_all' in data:
        char['known_to_all'] = bool(data['known_to_all'])
    if 'known_by' in data:
        char['known_by'] = [str(x) for x in data['known_by']]

    save_json('characters.json', chars)
    return jsonify({'success': True, 'character': char})

@api_bp.route('/api/character/<char_id>/known_players', methods=['POST'])
@director_required
def update_character_known_players(char_id):
    """Actualiza qué jugadores tienen conocimiento de este PNJ (con ticks de GM)."""
    chars = load_json('characters.json')
    char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char:
        return jsonify({'error': 'Character not found'}), 404

    data = request.json or {}
    known_to_all = bool(data.get('known_to_all', False))
    known_by = [str(x) for x in data.get('known_by', [])]

    char['known_to_all'] = known_to_all
    char['known_by'] = known_by

    save_json('characters.json', chars)
    return jsonify({
        'success': True,
        'character_id': str(char_id),
        'known_to_all': known_to_all,
        'known_by': known_by
    })

@api_bp.route('/api/location/<loc_id>/delete', methods=['POST'])
def location_delete(loc_id):
    locs = load_json('locations.json')
    locs = [l for l in locs if str(l.get('id')) != str(loc_id)]
    save_json('locations.json', locs)
    return redirect(url_for('editor.editor', edit_loc='new'))

@api_bp.route('/api/location/<loc_id>/marker', methods=['POST'])
def add_marker(loc_id):
    locs = load_json('locations.json')
    loc = next((l for l in locs if str(l.get('id')) == str(loc_id)), None)
    if not loc:
        return jsonify({'error': 'Location not found'}), 404
        
    data = request.json or {}
    if 'markers' not in loc:
        loc['markers'] = []
        
    marker = {
        'id': str(uuid.uuid4()),
        'type': data.get('type'),  # 'env' or 'map'
        'img_idx': data.get('img_idx', 0),
        'x': data.get('x'),
        'y': data.get('y'),
        'text': data.get('text', '')
    }
    loc['markers'].append(marker)
    save_json('locations.json', locs)
    return jsonify(marker)

@api_bp.route('/api/location/<loc_id>/marker/<marker_id>', methods=['DELETE'])
def delete_marker(loc_id, marker_id):
    locs = load_json('locations.json')
    loc = next((l for l in locs if str(l.get('id')) == str(loc_id)), None)
    if not loc:
        return jsonify({'error': 'Location not found'}), 404
        
    if 'markers' in loc:
        loc['markers'] = [m for m in loc['markers'] if m.get('id') != marker_id]
        save_json('locations.json', locs)
        
    return jsonify({'success': True})

@api_bp.route('/api/object/<obj_id>/delete', methods=['POST'])
def object_delete(obj_id):
    objs = load_json('objects.json')
    objs = [o for o in objs if str(o.get('id')) != str(obj_id)]
    save_json('objects.json', objs)
    return redirect(url_for('editor.editor', edit_obj='new'))

@api_bp.route('/api/session/<session_id>/delete', methods=['POST'])
def session_delete(session_id):
    sessions_list = load_json('sessions.json')
    sessions_list = [s for s in sessions_list if str(s.get('id')) != str(session_id)]
    save_json('sessions.json', sessions_list)
    return redirect(url_for('session.sessions'))

@api_bp.route('/api/timeline/save', methods=['POST'])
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
    return redirect(url_for('editor.editor', edit_timeline='new'))

@api_bp.route('/api/muthur/status', methods=['GET'])
def muthur_status():
    access = load_access_config()
    level = get_muthr_level(session.get('muthr_level', 0), False, session.get('is_gm', False))
    return jsonify({"level": level, "name": access.get('levels', {}).get(str(level), str(level))})

@api_bp.route('/api/muthur/summarize', methods=['POST'])
def muthur_summarize():
    if not session.get('is_gm', False):
        return jsonify({"error": "Unauthorized"}), 403
        
    if not get_gemini_client():
        return jsonify({"error": "API key missing or client not initialized"}), 400
        
    log_text = (request.json or {}).get('log', '')
    if not log_text.strip():
        return jsonify({"summary": ""})
        
    prompt = f"""
Resume las siguientes notas de sesión de una partida de rol de ALIEN RPG. 
Crea un resumen de un párrafo (máximo 4-5 frases) relatando de forma neutral y directa lo que ha ocurrido. 
Mantén el tono corporativo de informes de incidentes de Weyland-Yutani.

NOTAS DE LA SESIÓN:
{log_text}
"""
    text, transient, err = gemini_generate(prompt)
    if text is not None:
        return jsonify({"summary": text})
    if transient:
        return jsonify({"error": "Sistema saturado por alta demanda. Reintenta en unos segundos."}), 503
    return jsonify({"error": err}), 500

@api_bp.route('/api/muthur/chat', methods=['POST'])
def muthur_chat():
    if not get_gemini_client():
        return jsonify({"response": "ERROR: ENLACE PERDIDO. CONEXIÓN API RECHAZADA. (VERIFICA GEMINI_API_KEY EN config.json o variables de entorno)."})
    
    user_msg = (request.json or {}).get('message', '')
    access = load_access_config()
    level_names = access.get('levels', {})
    field_visibility = access.get('field_visibility', {})

    codes = dict(access.get('codes', {}))
    for o in load_json('objects.json'):
        code = str(o.get('access_code', '')).strip()
        lvl = str(o.get('access_level', '')).strip()
        if code and lvl.isdigit():
            codes[code] = int(lvl)

    # --- AUTENTICACION DIEGETICA ---
    auth = try_muthr_auth(user_msg, codes)
    if auth:
        if auth['action'] == 'logout':
            session['muthr_level'] = 0
            return jsonify({"response": "SESIÓN CERRADA. NIVEL DE ACCESO: 0 — PÚBLICO.", "level": 0})
        if auth['action'] == 'grant':
            session['muthr_level'] = auth['level']
            name = level_names.get(str(auth['level']), str(auth['level']))
            return jsonify({"response": f"ACCESO CONCEDIDO. NIVEL {auth['level']} — {name}.", "level": auth['level']})
        return jsonify({"response": "ACCESO DENEGADO. CÓDIGO NO RECONOCIDO.", "level": get_muthr_level(session.get('muthr_level', 0))})

    requested_clearance = (request.json or {}).get('gm_clearance', False)
    is_gm = session.get('is_gm', False)
    level = get_muthr_level(session.get('muthr_level', 0), requested_clearance, is_gm)
    full_access = level >= 3
    level_name = level_names.get(str(level), str(level))

    campaign = load_json('campaign.json')
    characters = load_json('characters.json')
    locations = load_json('locations.json')

    if not full_access:
        characters = filter_records_by_level(characters, field_visibility.get('characters', {}), level)
        locations = filter_records_by_level(locations, field_visibility.get('locations', {}), level)
        campaign_fields = field_visibility.get('campaign', {})
        campaign = {k: v for k, v in campaign.items() if int(campaign_fields.get(k, 0)) <= level}
        if 'status' in campaign:
            campaign['status'] = filter_status_entries(
                campaign['status'], access.get('campaign_status_visibility', {}), level
            )
        # Ocultar intenciones, secretos y eventos clasificados del DJ si no es Director
        if isinstance(campaign, dict):
            campaign.pop('gm_intentions', None)
            campaign.pop('gm_ai_directives', None)
            campaign.pop('lore_secret', None)
            if 'calendar_events' in campaign:
                campaign['calendar_events'] = [e for e in campaign['calendar_events'] if not e.get('is_secret')]

    raw_intel = campaign.get('intel', []) or []
    if not full_access:
        raw_intel = filter_intel_by_level(raw_intel, level)
    if isinstance(campaign, dict):
        campaign.pop('intel', None)
    intel_block = build_intel_block(raw_intel)

    colony_status = build_colony_status_summary(campaign, locations, get_colony_stability_label)

    muthr_context = campaign.pop('lore_muthr_context', '') if isinstance(campaign, dict) else ''
    context_block = (
        f"\n=== CONOCIMIENTO DE FONDO DE MU/TH/UR (historia previa de la instalación) ===\n"
        f"Conoces todo lo siguiente y lo usas para INTERPRETAR la situación con criterio. "
        f"NO lo reveles literalmente ni confirmes sus detalles a quien no tenga el nivel de acceso adecuado; "
        f"es tu memoria, no un boletín.\n{muthr_context}\n"
        if muthr_context and muthr_context.strip() else ""
    )

    lore_text = campaign.get('lore_public', '')
    if full_access:
        lore_text += "\n\n" + campaign.get('lore_secret', '')

    system_prompt = build_muthr_prompt(
        campaign=campaign,
        characters=characters,
        locations=locations,
        level=level,
        level_name=level_name,
        full_access=full_access,
        colony_status=colony_status,
        context_block=context_block,
        intel_block=intel_block,
        lore_text=lore_text,
        clean_fn=clean_for_llm
    )

    text, transient, err = gemini_generate(f"SYSTEM INSTRUCTION: {system_prompt}\n\nUSER COMMAND: {user_msg}")
    if text is not None:
        return jsonify({"response": text})
    if transient:
        return jsonify({"response": MUTHR_BUSY_MESSAGE})
    return jsonify({"response": f"ERROR DE SISTEMA: {err}"})

@api_bp.route('/api/muthur/report/<loc_id>', methods=['GET'])
def muthur_location_report(loc_id):
    if not get_gemini_client():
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
    text, transient, err = gemini_generate(
        f"SYSTEM INSTRUCTION: Eres MU/TH/UR 6000. Responde directamente con el informe.\n\nUSER COMMAND: {prompt}")
    if text is not None:
        return jsonify({"response": text})
    if transient:
        return jsonify({"response": MUTHR_BUSY_MESSAGE})
    return jsonify({"response": f"ERROR DE SISTEMA: {err}"})

@api_bp.route('/export')
def export_campaign():
    try:
        export_path = generate_campaign_export()
        return f"Exported successfully to {export_path}"
    except Exception as e:
        return f"Error exporting campaign: {e}", 500

# ==========================================
# COMBAT & INITIATIVE TRACKER (HOMM V QUEUE)
# ==========================================

@api_bp.route('/api/combat/state', methods=['GET', 'POST'])
def combat_state():
    if request.method == 'POST':
        data = request.json or {}
        save_json('combat.json', data)
        return jsonify(data)
    combat = load_json('combat.json')
    return jsonify(combat)

@api_bp.route('/api/combat/toggle', methods=['POST'])
def combat_toggle():
    combat = load_json('combat.json')
    combat['active'] = not combat.get('active', False)
    if combat['active']:
        if combat.get('round', 0) < 1:
            combat['round'] = 1
        combat['current_turn_index'] = 0
    save_json('combat.json', combat)
    return jsonify(combat)



@api_bp.route('/api/combat/next', methods=['POST'])
def combat_next():
    combat = load_json('combat.json')
    combatants = combat.get('combatants', [])
    if not combatants:
        return jsonify(combat)
        
    curr = combat.get('current_turn_index', 0)
    if curr + 1 >= len(combatants):
        combat['round'] = combat.get('round', 1) + 1
        combat['current_turn_index'] = 0
        for c in combatants:
            c['fast_action'] = False
            c['slow_action'] = False
    else:
        combat['current_turn_index'] = curr + 1
        
    save_json('combat.json', combat)
    return jsonify(combat)



@api_bp.route('/api/combat/end_round', methods=['POST'])
def combat_end_round():
    combat = load_json('combat.json')
    data = request.json or {}
    reshuffle = data.get('reshuffle', False)
    log_text = data.get('log_text')
    
    current_round = combat.get('round', 1)
    if log_text is not None and str(log_text).strip():
        if 'round_logs' not in combat:
            combat['round_logs'] = {}
        existing = combat['round_logs'].get(str(current_round), '').strip()
        if existing and existing != str(log_text).strip():
            combat['round_logs'][str(current_round)] = existing + "\n" + str(log_text).strip()
        else:
            combat['round_logs'][str(current_round)] = str(log_text).strip()

    combat['round'] = current_round + 1
    combat['current_turn_index'] = 0
    combatants = combat.get('combatants', [])
    
    for c in combatants:
        c['fast_action'] = False
        c['slow_action'] = False
        
    if reshuffle and len(combatants) > 0:
        n = len(combatants)
        deck = list(range(1, max(11, n + 1)))
        random.shuffle(deck)
        for i, c in enumerate(combatants):
            c['card'] = deck[i]
        combatants.sort(key=lambda x: x.get('card', 99))
        combat['combatants'] = combatants

    save_json('combat.json', combat)
    return jsonify(combat)



@api_bp.route('/api/combat/prev', methods=['POST'])
def combat_prev():
    combat = load_json('combat.json')
    curr = combat.get('current_turn_index', 0)
    if curr > 0:
        combat['current_turn_index'] = curr - 1
    elif combat.get('round', 1) > 1:
        combat['round'] = combat['round'] - 1
        combat['current_turn_index'] = max(0, len(combat.get('combatants', [])) - 1)
        
    save_json('combat.json', combat)
    return jsonify(combat)



@api_bp.route('/api/combat/roll_initiative', methods=['POST'])
def combat_roll_initiative():
    combat = load_json('combat.json')
    combatants = combat.get('combatants', [])
    n = len(combatants)
    if n > 0:
        deck = list(range(1, max(11, n + 1)))
        random.shuffle(deck)
        for i, c in enumerate(combatants):
            c['card'] = deck[i]
        combatants.sort(key=lambda x: x.get('card', 99))
        combat['combatants'] = combatants
        combat['current_turn_index'] = 0
        for c in combatants:
            c['fast_action'] = False
            c['slow_action'] = False
            
    save_json('combat.json', combat)
    return jsonify(combat)



@api_bp.route('/api/combat/swap_initiative', methods=['POST'])
def combat_swap_initiative():
    combat = load_json('combat.json')
    combatants = combat.get('combatants', [])
    data = request.json or {}
    id1 = data.get('id1')
    id2 = data.get('id2')
    
    c1 = next((c for c in combatants if c.get('id') == id1), None)
    c2 = next((c for c in combatants if c.get('id') == id2), None)
    
    if c1 and c2:
        card1 = c1.get('card', 10)
        card2 = c2.get('card', 10)
        c1['card'] = card2
        c2['card'] = card1
        combatants.sort(key=lambda x: x.get('card', 99))
        combat['combatants'] = combatants
        
    save_json('combat.json', combat)
    return jsonify(combat)



@api_bp.route('/api/combat/add_combatant', methods=['POST'])
def combat_add_combatant():
    combat = load_json('combat.json')
    combatants = combat.get('combatants', [])
    data = request.json or {}
    
    used_cards = {c.get('card') for c in combatants if 'card' in c}
    next_card = 1
    while next_card in used_cards:
        next_card += 1
        
    char_info = {}
    if data.get('char_id'):
        chars = load_json('characters.json')
        found_char = next((c for c in chars if str(c.get('id')) == str(data.get('char_id'))), None)
        if found_char:
            char_info = found_char

    max_hp = int(data.get('max_hp') or (char_info.get('attributes') or {}).get('strength', 3) or data.get('hp', 3))
    hp = int(data.get('hp') or char_info.get('current_hp') or max_hp)

    new_c = {
        'id': str(uuid.uuid4())[:8],
        'char_id': data.get('char_id'),
        'name': data.get('name') or char_info.get('name', 'COMBATIENTE').strip(),
        'role': data.get('role') or char_info.get('role', ''),
        'faction': data.get('faction') or char_info.get('faction', 'NEUTRAL').strip(),
        'portrait': data.get('portrait') or char_info.get('portrait', ''),
        'hp': hp,
        'max_hp': max_hp,
        'stress': int(data.get('stress', 0)),
        'card': int(data.get('card', next_card)),
        'conditions': data.get('conditions', []),
        'fast_action': False,
        'slow_action': False,
        'is_synthetic': bool(data.get('is_synthetic') or char_info.get('faction') == 'ANDROIDE' or 'sintético' in (char_info.get('role', '') or '').lower()),
        'inventory': data.get('inventory') or char_info.get('inventory', ''),
        'armor': data.get('armor') if 'armor' in data else char_info.get('armor', 0),
        'skills': data.get('skills') or char_info.get('skills', {}),
        'attributes': data.get('attributes') or char_info.get('attributes', {}),
        'action_table': data.get('action_table') or char_info.get('action_table', []),
        'notes': data.get('notes', '')
    }
    combatants.append(new_c)
    combatants.sort(key=lambda x: x.get('card', 99))
    combat['combatants'] = combatants
    save_json('combat.json', combat)
    return jsonify(combat)



@api_bp.route('/api/combat/remove_combatant', methods=['POST'])
def combat_remove_combatant():
    combat = load_json('combat.json')
    data = request.json or {}
    cid = data.get('id')
    combatants = [c for c in combat.get('combatants', []) if c.get('id') != cid]
    combat['combatants'] = combatants
    if combat.get('current_turn_index', 0) >= len(combatants):
        combat['current_turn_index'] = max(0, len(combatants) - 1)
    save_json('combat.json', combat)
    return jsonify(combat)



@api_bp.route('/api/combat/update_combatant', methods=['POST'])
def combat_update_combatant():
    combat = load_json('combat.json')
    data = request.json or {}
    cid = data.get('id')
    c = next((item for item in combat.get('combatants', []) if item.get('id') == cid), None)
    if not c:
        return jsonify({'error': 'Combatant not found'}), 404
        
    for field in ['hp', 'max_hp', 'stress', 'card', 'notes', 'armor', 'inventory']:
        if field in data:
            c[field] = data[field]
    if 'fast_action' in data:
        c['fast_action'] = bool(data['fast_action'])
    if 'slow_action' in data:
        c['slow_action'] = bool(data['slow_action'])
    if 'conditions' in data and isinstance(data['conditions'], list):
        c['conditions'] = data['conditions']
        
    combat['combatants'].sort(key=lambda x: x.get('card', 99))
    save_json('combat.json', combat)
    return jsonify(combat)



@api_bp.route('/api/combat/log_round', methods=['POST'])
def combat_log_round():
    combat = load_json('combat.json')
    data = request.json or {}
    rnd = str(data.get('round', combat.get('round', 1)))
    text = data.get('text', '').strip()
    if 'round_logs' not in combat:
        combat['round_logs'] = {}
    combat['round_logs'][rnd] = text
    save_json('combat.json', combat)
    return jsonify(combat)



@api_bp.route('/api/combat/reset', methods=['POST'])
def combat_reset():
    combat = {
        "active": False,
        "round": 1,
        "current_turn_index": 0,
        "combatants": [],
        "round_logs": {}
    }
    save_json('combat.json', combat)
    return jsonify(combat)
