import json
from flask import Blueprint, render_template, request, redirect, url_for, session, jsonify
from src.engines.storage_engine import load_json, save_json, save_base64_as_file
from src.views.auth_views import get_current_user
from src.engines.user_engine import (
    get_player_users, is_character_known_by_user,
    filter_characters_for_user, sanitize_character_for_player,
    get_player_characters_with_users
)

character_bp = Blueprint('character', __name__)

@character_bp.route('/characters')
def characters():
    chars = load_json('characters.json')
    locations = load_json('locations.json')
    user = get_current_user()
    is_gm = (user.get('role') == 'director') if user else session.get('is_gm', False)

    # Filtrar personajes si el usuario no es Director (solo PJs y PNJs conocidos)
    if not is_gm:
        chars = filter_characters_for_user(chars, user, is_gm=False)

    registered_players = get_player_users() if is_gm else []
    player_characters = get_player_characters_with_users() if is_gm else []
    return render_template(
        'characters.html',
        characters=chars,
        locations=locations,
        registered_players=registered_players,
        player_characters=player_characters
    )

@character_bp.route('/character/create', methods=['GET', 'POST'])
def character_create():
    user = get_current_user()
    if not user:
        return redirect(url_for('auth.login', next=url_for('character.character_create')))

    from src.engines.alien_rpg_rules import CAREERS, GENERAL_TALENTS, SKILLS_INFO, ATTRIBUTES_INFO
    from src.engines.alien_char_engine import create_alien_character

    if request.method == 'GET':
        chars = load_json('characters.json')
        crew_members = [c for c in chars if c.get('is_pc') or '(PJ)' in str(c.get('role', ''))]
        locations = load_json('locations.json')
        return render_template(
            'character_create.html',
            careers=CAREERS,
            general_talents=GENERAL_TALENTS,
            skills_info=SKILLS_INFO,
            attributes_info=ATTRIBUTES_INFO,
            crew_members=crew_members,
            locations=locations,
            careers_json=json.dumps(CAREERS),
            general_talents_json=json.dumps(GENERAL_TALENTS),
            skills_info_json=json.dumps(SKILLS_INFO)
        )

    # POST (creación de personaje)
    try:
        if request.is_json:
            payload = request.get_json()
        else:
            payload = json.loads(request.form.get('character_json', '{}'))

        new_char = create_alien_character(payload, user=user)

        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({
                'success': True,
                'character_id': new_char['id'],
                'redirect_url': url_for('character.character', char_id=new_char['id']),
                'message': f"¡Personaje '{new_char['name']}' reclutado y activado en la colonia!"
            })
        return redirect(url_for('character.character', char_id=new_char['id']))
    except Exception as e:
        if request.is_json or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return jsonify({'success': False, 'error': str(e)}), 400
        chars = load_json('characters.json')
        crew_members = [c for c in chars if c.get('is_pc') or '(PJ)' in str(c.get('role', ''))]
        locations = load_json('locations.json')
        return render_template(
            'character_create.html',
            error=str(e),
            careers=CAREERS,
            general_talents=GENERAL_TALENTS,
            skills_info=SKILLS_INFO,
            attributes_info=ATTRIBUTES_INFO,
            crew_members=crew_members,
            locations=locations,
            careers_json=json.dumps(CAREERS),
            general_talents_json=json.dumps(GENERAL_TALENTS),
            skills_info_json=json.dumps(SKILLS_INFO)
        ), 400

@character_bp.route('/character/<char_id>')
def character(char_id):
    chars = load_json('characters.json')
    char_data = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char_data:
        return "Character not found", 404

    user = get_current_user()
    is_gm = (user.get('role') == 'director') if user else session.get('is_gm', False)

    # Comprobar si el usuario tiene permiso para ver este expediente
    if not is_gm and not is_character_known_by_user(char_data, user, is_gm=False):
        if request.args.get('partial') == '1' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return '<div style="padding: 30px; text-align: center; color: var(--accent-red); font-family: var(--font-mono);">⚠️ ACCESO DENEGADO: EXPEDIENTE CLASIFICADO</div>', 403
        return render_template('error_access.html',
                               title="ACCESO DENEGADO // EXPEDIENTE CLASIFICADO",
                               message="El expediente solicitado se encuentra bajo protocolo corporativo restringido. No figuras en la lista de operativos con conocimiento de este contacto."), 403

    # Si es jugador y es un NPC, sanitizar para ocultar secretos y gm_info
    is_pc = char_data.get('type') == 'pc' or char_data.get('is_pc') is True or '(PJ)' in str(char_data.get('role', ''))
    if not is_gm and not is_pc:
        char_data = sanitize_character_for_player(char_data)
        
    if 'attributes' not in char_data or not isinstance(char_data['attributes'], dict):
        char_data['attributes'] = {'strength': 2, 'agility': 2, 'knowledge': 2, 'empathy': 2}
    else:
        for attr in ['strength', 'agility', 'knowledge', 'empathy']:
            char_data['attributes'].setdefault(attr, 2)
            
    if 'skills' not in char_data or not isinstance(char_data['skills'], dict):
        char_data['skills'] = {}

    # Initialize PC defaults
    char_data['is_pc'] = is_pc
    if is_pc and char_data.get('type') != 'pc':
        char_data['type'] = 'pc'

    char_data.setdefault('stress', 0)
    char_data.setdefault('radiation', 0)
    char_data.setdefault('story_points', 1 if is_pc else 0)
    char_data.setdefault('experience', 0)
    char_data.setdefault('armor', int(char_data.get('armor', 0) or 0))
    char_data.setdefault('conditions', {'starving': False, 'dehydrated': False, 'exhausted': False, 'freezing': False})
    char_data.setdefault('consumables', {'air': 4, 'food': 2, 'power': 3, 'water': 2})
    char_data.setdefault('personal_agenda', '')
    char_data.setdefault('signature_item', '')
    char_data.setdefault('tiny_items', '')
    char_data.setdefault('talents', [])
    char_data.setdefault('critical_injuries', [])
    char_data.setdefault('weapons_equipped', [])

    objs = load_json('objects.json')
    locations = load_json('locations.json')
    registered_players = get_player_users() if is_gm else []

    # Detectar qué usuario jugador tiene asignado este personaje
    assigned_user = next((p for p in registered_players if str(char_data.get('id')) in [str(x) for x in p.get('assigned_character_ids', [])]), None)
    assigned_user_id = assigned_user['id'] if assigned_user else (char_data.get('owner_user_id') or '')

    # Personajes bajo control del usuario actual (para el switcher multi-personaje)
    user_assigned_characters = []
    is_own_character = False
    user_field_notes = ""
    if user:
        user_cids = [str(x) for x in user.get('assigned_character_ids', [])]
        for c in chars:
            cid = str(c.get('id'))
            if c.get('owner_user_id') == user.get('id') and cid not in user_cids:
                user_cids.append(cid)
        user_assigned_characters = [c for c in chars if str(c.get('id')) in user_cids]
        user_assigned_characters.sort(key=lambda c: user_cids.index(str(c.get('id'))) if str(c.get('id')) in user_cids else 999)

        is_own_character = (str(char_data.get('id')) in user_cids) or (char_data.get('owner_user_id') == user.get('id'))
        player_notes_dict = char_data.get('player_notes', {})
        if isinstance(player_notes_dict, dict):
            user_field_notes = player_notes_dict.get(user['id'], '')
        elif isinstance(player_notes_dict, str):
            user_field_notes = player_notes_dict

    can_view_tactical = is_gm or is_own_character

    all_characters = chars if is_gm else filter_characters_for_user(chars, user, is_gm=False)
    player_characters = get_player_characters_with_users() if is_gm else []

    buddy_val = str(char_data.get('buddy') or '').strip().lower()
    rival_val = str(char_data.get('rival') or '').strip().lower()
    buddy_char = next((c for c in chars if c.get('name', '').strip().lower() == buddy_val or str(c.get('id')) == str(char_data.get('buddy'))), None) if buddy_val else None
    rival_char = next((c for c in chars if c.get('name', '').strip().lower() == rival_val or str(c.get('id')) == str(char_data.get('rival'))), None) if rival_val else None

    # Si es jugador, no exponer enlaces a expedientes de personajes clasificados
    if not is_gm:
        if buddy_char and not is_character_known_by_user(buddy_char, user, is_gm=False):
            buddy_char = None
        if rival_char and not is_character_known_by_user(rival_char, user, is_gm=False):
            rival_char = None

    cid_str = str(char_data.get('id'))
    known_npcs = []
    if is_pc:
        known_npcs = [
            c for c in chars 
            if not (c.get('is_pc') or c.get('type') == 'pc' or '(PJ)' in str(c.get('role', '')))
            and (c.get('known_to_all') or cid_str in [str(x) for x in c.get('known_by', [])])
        ]

    template_kwargs = dict(
        character=char_data,
        objects_json=json.dumps(objs),
        objects=objs,
        locations=locations,
        registered_players=registered_players,
        player_characters=player_characters,
        all_characters=all_characters,
        buddy_char=buddy_char,
        rival_char=rival_char,
        known_npcs=known_npcs,
        assigned_user_id=assigned_user_id,
        user_assigned_characters=user_assigned_characters,
        is_own_character=is_own_character,
        can_view_tactical=can_view_tactical,
        user_field_notes=user_field_notes
    )

    if request.args.get('partial') == '1' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render_template('partials/character_sheet.html', **template_kwargs)

    return render_template('character.html', **template_kwargs)

@character_bp.route('/character/save', methods=['POST'])
def character_save():
    chars = load_json('characters.json')
    char_id = request.form.get('id')
    
    if not char_id:
        char_id = str(len(chars) + 1)
        char_data = {"id": char_id, "attributes": {}}
        chars.append(char_data)
    else:
        char_data = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
        if not char_data:
            char_data = {"id": char_id, "attributes": {}}
            chars.append(char_data)
            
    if 'attributes' not in char_data:
        char_data['attributes'] = {}
        
    char_data['name'] = request.form.get('name', '')
    char_data['type'] = request.form.get('type', 'character')
    char_data['role'] = request.form.get('role', '')
    char_data['status'] = request.form.get('status', 'ACTIVO')
    char_data['faction'] = request.form.get('faction', '')
    char_data['location'] = request.form.get('location', '')
    char_data['personality'] = request.form.get('personality', '')
    char_data['reaction'] = request.form.get('reaction', '')
    char_data['secrets'] = request.form.get('secrets', '')
    char_data['public_info'] = request.form.get('public_info', '')
    char_data['gm_info'] = request.form.get('gm_info', '')
    char_data['notes'] = request.form.get('notes', '')
    char_data['buddy'] = request.form.get('buddy', '')
    char_data['rival'] = request.form.get('rival', '')
    
    inventory_items = request.form.getlist('inventory')
    if inventory_items:
        char_data['inventory'] = '\n'.join([f"- {item}" for item in inventory_items])
    else:
        char_data['inventory'] = request.form.get('inventory', '')
        
    raw_portrait = request.form.get('portrait', char_data.get('portrait', ''))
    raw_portrait_full = request.form.get('portrait_full', char_data.get('portrait_full', ''))
    char_data['portrait'] = save_base64_as_file(raw_portrait, 'characters', f"char_{char_id}_portrait")
    char_data['portrait_full'] = save_base64_as_file(raw_portrait_full, 'characters', f"char_{char_id}_full")
    char_data['armor'] = int(request.form.get('armor', 0) or 0)
    
    # PC fields
    char_data['is_pc'] = (request.form.get('is_pc') == '1' or request.form.get('type') == 'pc')
    if char_data['is_pc']:
        char_data['type'] = 'pc'
    char_data['stress'] = int(request.form.get('stress', char_data.get('stress', 0)) or 0)
    char_data['radiation'] = int(request.form.get('radiation', char_data.get('radiation', 0)) or 0)
    char_data['story_points'] = int(request.form.get('story_points', char_data.get('story_points', 1)) or 1)
    char_data['experience'] = int(request.form.get('experience', char_data.get('experience', 0)) or 0)
    char_data['personal_agenda'] = request.form.get('personal_agenda', char_data.get('personal_agenda', ''))
    char_data['signature_item'] = request.form.get('signature_item', char_data.get('signature_item', ''))
    char_data['tiny_items'] = request.form.get('tiny_items', char_data.get('tiny_items', ''))
    
    # Creature fields
    char_data['speed'] = request.form.get('speed', '')
    char_data['vitality'] = request.form.get('vitality', '')
    char_data['creature_skills'] = request.form.get('creature_skills', '')
    char_data['creature_attacks'] = request.form.get('creature_attacks', '')
    
    gallery_images_json = request.form.get('gallery_images_json', '[]')
    try:
        raw_gallery = json.loads(gallery_images_json)
        char_data['gallery_images'] = [save_base64_as_file(img, 'characters', f"char_{char_id}_gallery") for img in raw_gallery]
    except Exception:
        char_data['gallery_images'] = []
    
    action_table_json = request.form.get('action_table_json', '[]')
    try:
        char_data['action_table'] = json.loads(action_table_json)
    except Exception:
        char_data['action_table'] = []
    
    try:
        char_data['attributes']['empathy'] = int(request.form.get('attr_empathy', 2))
        char_data['attributes']['strength'] = int(request.form.get('attr_strength', 2))
        char_data['attributes']['knowledge'] = int(request.form.get('attr_knowledge', 2))
        char_data['attributes']['agility'] = int(request.form.get('attr_agility', 2))
    except (ValueError, TypeError):
        pass

    if 'skills' not in char_data:
        char_data['skills'] = {}
        
    skill_names = [
        'close_combat', 'heavy_machinery', 'stamina', 'ranged_combat', 'mobility',
        'piloting', 'observation', 'survival', 'comtech', 'command', 'medical_aid', 'manipulation'
    ]
    for skill in skill_names:
        try:
            char_data['skills'][skill] = int(request.form.get(f'skill_{skill}', char_data['skills'].get(skill, 0)))
        except (ValueError, TypeError):
            char_data['skills'][skill] = 0

    save_json('characters.json', chars)
    return redirect(url_for('editor.editor', edit_char=char_id))
