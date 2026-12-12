import json
import uuid
from src.engines.storage_engine import load_json, save_json, save_base64_as_file
from src.engines.user_engine import get_user_by_id, update_user
from src.engines.alien_rpg_rules import (
    CAREERS, GENERAL_TALENTS, SKILLS_INFO, ATTRIBUTES_INFO,
    XP_COST_SKILL_UPGRADE, XP_COST_NEW_TALENT, MAX_SKILL_LEVEL,
    MAX_ATTRIBUTE_NORMAL, MAX_ATTRIBUTE_KEY, MIN_ATTRIBUTE,
    TOTAL_ATTRIBUTE_POINTS, TOTAL_SKILL_POINTS,
    MAX_STARTING_CAREER_SKILL, MAX_STARTING_OTHER_SKILL
)

def get_character_by_id(char_id):
    chars = load_json('characters.json')
    return next((c for c in chars if str(c.get('id')) == str(char_id)), None)

def validate_character_creation(data):
    """
    Valida las reglas oficiales de ALIEN RPG para un personaje nuevo.
    Retorna (is_valid, error_message, sanitized_data).
    """
    career_id = data.get('career_id')
    if not career_id or career_id not in CAREERS:
        return False, "Carrera no válida o no seleccionada.", None

    career = CAREERS[career_id]
    name = (data.get('name') or '').strip()
    if not name:
        return False, "El nombre del personaje es obligatorio.", None

    # Atributos
    raw_attrs = data.get('attributes', {})
    attrs = {
        'strength': int(raw_attrs.get('strength', MIN_ATTRIBUTE)),
        'agility': int(raw_attrs.get('agility', MIN_ATTRIBUTE)),
        'knowledge': int(raw_attrs.get('knowledge', MIN_ATTRIBUTE)),
        'empathy': int(raw_attrs.get('empathy', MIN_ATTRIBUTE))
    }

    key_attr = career['key_attribute']
    total_attrs = sum(attrs.values())

    for attr_key, val in attrs.items():
        if val < MIN_ATTRIBUTE:
            return False, f"El atributo {attr_key.upper()} no puede ser menor que {MIN_ATTRIBUTE}.", None
        max_val = MAX_ATTRIBUTE_KEY if attr_key == key_attr else MAX_ATTRIBUTE_NORMAL
        if val > max_val:
            return False, f"El atributo {attr_key.upper()} no puede superar {max_val} para la carrera {career['name']}.", None

    if total_attrs != TOTAL_ATTRIBUTE_POINTS:
        return False, f"Los atributos deben sumar exactamente {TOTAL_ATTRIBUTE_POINTS} puntos (actualmente suman {total_attrs}).", None

    # Habilidades
    raw_skills = data.get('skills', {})
    skills = {}
    career_skills = set(career['career_skills'])
    total_skills = 0

    for s_key in SKILLS_INFO.keys():
        s_val = int(raw_skills.get(s_key, 0))
        if s_val < 0:
            return False, f"La habilidad {s_key} no puede ser negativa.", None
        
        max_start = MAX_STARTING_CAREER_SKILL if s_key in career_skills else MAX_STARTING_OTHER_SKILL
        if s_val > max_start:
            return False, f"La habilidad {s_key} no puede ser mayor que {max_start} al inicio.", None
        
        skills[s_key] = s_val
        total_skills += s_val

    if total_skills != TOTAL_SKILL_POINTS:
        return False, f"Las habilidades deben sumar exactamente {TOTAL_SKILL_POINTS} puntos (actualmente suman {total_skills}).", None

    # Talento inicial
    talent_data = data.get('talent')
    if not talent_data or not isinstance(talent_data, dict):
        return False, "Debes seleccionar un talento inicial para tu personaje.", None

    # Estado
    status = data.get('status', 'ACTIVO').upper()
    if status not in ['ACTIVO', 'INACTIVO']:
        status = 'ACTIVO'

    sanitized = {
        'name': name,
        'career_id': career_id,
        'career_name': career['name'],
        'role': f"{career['name']} (PJ)",
        'attributes': attrs,
        'skills': skills,
        'talent': talent_data,
        'status': status,
        'buddy': data.get('buddy', ''),
        'rival': data.get('rival', ''),
        'personal_agenda': data.get('personal_agenda', ''),
        'signature_item': data.get('signature_item', ''),
        'tiny_items': data.get('tiny_items', ''),
        'inventory': data.get('inventory', career.get('typical_gear', [])),
        'portrait': data.get('portrait', ''),
        'location': data.get('location', 'Talassa')
    }

    return True, None, sanitized

def create_alien_character(data, user=None):
    """
    Crea un nuevo personaje de ALIEN RPG, lo guarda y lo vincula al usuario si corresponde.
    """
    is_valid, err_msg, sanitized = validate_character_creation(data)
    if not is_valid:
        raise ValueError(err_msg)

    chars = load_json('characters.json')

    # Generar nuevo ID numérico secuencial
    existing_ids = []
    for c in chars:
        try:
            existing_ids.append(int(c.get('id', 0)))
        except (ValueError, TypeError):
            pass
    new_id = str(max(existing_ids, default=0) + 1)

    # Retrato
    raw_portrait = sanitized.get('portrait') or ''
    portrait_path = ''
    if raw_portrait.startswith('data:image'):
        portrait_path = save_base64_as_file(raw_portrait, 'characters', f"char_{new_id}_portrait")
    elif raw_portrait.startswith('/static/'):
        portrait_path = raw_portrait

    # Armadura y salud
    strength_val = sanitized['attributes']['strength']
    max_hp = strength_val
    # Si eligió talento Resilient (+2 HP)
    if sanitized['talent'].get('id') == 'resilient':
        max_hp += 2

    # Construir objeto personaje
    new_char = {
        "id": new_id,
        "name": sanitized['name'],
        "type": "pc",
        "is_pc": True,
        "role": sanitized['role'],
        "career_id": sanitized['career_id'],
        "status": sanitized['status'],
        "faction": "COLONIA-WY",
        "location": sanitized['location'],
        "attributes": sanitized['attributes'],
        "skills": sanitized['skills'],
        "talents": [sanitized['talent']],
        "current_hp": max_hp,
        "stress": 0,
        "radiation": 0,
        "story_points": 1,
        "experience": 0,
        "armor": 0,
        "buddy": sanitized['buddy'],
        "rival": sanitized['rival'],
        "personal_agenda": sanitized['personal_agenda'],
        "signature_item": sanitized['signature_item'],
        "tiny_items": sanitized['tiny_items'],
        "inventory": '\n'.join([f"- {it}" for it in sanitized['inventory']]) if isinstance(sanitized['inventory'], list) else sanitized['inventory'],
        "portrait": portrait_path,
        "portrait_full": portrait_path,
        "conditions": {
            "starving": False,
            "dehydrated": False,
            "exhausted": False,
            "freezing": False
        },
        "consumables": {
            "air": 4,
            "food": 4,
            "power": 4,
            "water": 4
        },
        "public_info": f"Miembro de la expedición en Tau Ceti ({sanitized['career_name']}).",
        "gm_info": f"Ficha generada en Terminal de Reclutamiento W-Y por {user.get('username') if user else 'GM'}.",
        "owner_user_id": user['id'] if user else None,
        "created_by": user['username'] if user else "director",
        "known_to_all": True,
        "known_by": []
    }

    chars.append(new_char)
    save_json('characters.json', chars)

    # Si fue creado por un usuario jugador, vincularlo a su cuenta
    if user and user.get('role') == 'player':
        assigned = list(user.get('assigned_character_ids', []))
        if new_id not in assigned:
            if sanitized['status'] == 'ACTIVO':
                # Poner el activo al frente
                assigned.insert(0, new_id)
            else:
                assigned.append(new_id)
            update_user(user['id'], assigned_character_ids=assigned)

    return new_char

def toggle_character_status(char_id, user=None, is_gm=False):
    """
    Alterna el estado de un personaje entre ACTIVO e INACTIVO.
    """
    chars = load_json('characters.json')
    char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char:
        raise ValueError("Personaje no encontrado.")

    # Verificar permiso
    if not is_gm:
        if not user:
            raise PermissionError("Acceso no autorizado.")
        assigned = [str(x) for x in user.get('assigned_character_ids', [])]
        if str(char_id) not in assigned:
            raise PermissionError("No tienes permiso para modificar este personaje.")

    old_status = char.get('status', 'ACTIVO')
    new_status = 'INACTIVO' if old_status == 'ACTIVO' else 'ACTIVO'
    char['status'] = new_status
    save_json('characters.json', chars)

    # Si se puso en ACTIVO y pertenece al usuario, ponerlo primero en assigned_character_ids
    if user and new_status == 'ACTIVO':
        assigned = [str(x) for x in user.get('assigned_character_ids', [])]
        if str(char_id) in assigned:
            assigned.remove(str(char_id))
            assigned.insert(0, str(char_id))
            update_user(user['id'], assigned_character_ids=assigned)

    return new_status

def award_xp_to_characters(awards_data):
    """
    Otorga PX a una lista de personajes.
    awards_data: lista de dicts [{'char_id': '1', 'xp': 3, 'notes': 'Debriefing sesión 2'}]
    """
    chars = load_json('characters.json')
    chars_dict = {str(c.get('id')): c for c in chars}
    updated_records = []

    for item in awards_data:
        cid = str(item.get('char_id'))
        xp_gain = int(item.get('xp', 0))
        if cid in chars_dict and xp_gain > 0:
            c = chars_dict[cid]
            cur_xp = int(c.get('experience', 0))
            c['experience'] = cur_xp + xp_gain
            updated_records.append({
                'char_id': cid,
                'name': c.get('name'),
                'xp_awarded': xp_gain,
                'total_xp': c['experience']
            })

    save_json('characters.json', chars)
    return updated_records

def spend_character_xp(char_id, action, payload, user=None, is_gm=False):
    """
    Aplica el gasto de 5 PX para subir una habilidad o aprender un talento.
    """
    chars = load_json('characters.json')
    char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char:
        raise ValueError("Personaje no encontrado.")

    if not is_gm:
        if not user:
            raise PermissionError("Acceso no autorizado.")
        assigned = [str(x) for x in user.get('assigned_character_ids', [])]
        if str(char_id) not in assigned:
            raise PermissionError("No tienes permiso para gestionar la experiencia de este personaje.")

    cur_xp = int(char.get('experience', 0))

    if action == 'upgrade_skill':
        skill_name = payload.get('skill_name')
        if not skill_name or skill_name not in SKILLS_INFO:
            raise ValueError(f"Habilidad '{skill_name}' no válida.")

        if cur_xp < XP_COST_SKILL_UPGRADE:
            raise ValueError(f"Se requieren al menos {XP_COST_SKILL_UPGRADE} PX para mejorar una habilidad (tienes {cur_xp} PX).")

        skills = char.setdefault('skills', {})
        cur_lvl = int(skills.get(skill_name, 0))
        if cur_lvl >= MAX_SKILL_LEVEL:
            raise ValueError(f"La habilidad {SKILLS_INFO[skill_name]['name']} ya ha alcanzado el nivel máximo ({MAX_SKILL_LEVEL}).")

        new_lvl = cur_lvl + 1
        skills[skill_name] = new_lvl
        char['experience'] = cur_xp - XP_COST_SKILL_UPGRADE
        save_json('characters.json', chars)

        return {
            "success": True,
            "action": "upgrade_skill",
            "skill_name": skill_name,
            "skill_label": SKILLS_INFO[skill_name]['name'],
            "new_level": new_lvl,
            "remaining_xp": char['experience'],
            "message": f"¡Entrenamiento completado! {SKILLS_INFO[skill_name]['name']} ha subido al nivel {new_lvl}."
        }

    elif action == 'learn_talent':
        talent = payload.get('talent')
        if not talent or not isinstance(talent, dict) or not talent.get('name'):
            raise ValueError("Datos del talento no válidos.")

        if cur_xp < XP_COST_NEW_TALENT:
            raise ValueError(f"Se requieren al menos {XP_COST_NEW_TALENT} PX para aprender un talento nuevo (tienes {cur_xp} PX).")

        talents = char.setdefault('talents', [])
        # Comprobar que no lo tenga ya aprendido
        for t in talents:
            if t.get('name', '').lower() == talent.get('name', '').lower() or (t.get('id') and t.get('id') == talent.get('id')):
                raise ValueError(f"El personaje ya conoce el talento '{talent.get('name')}'.")

        talents.append({
            "id": talent.get('id', str(uuid.uuid4().hex[:6])),
            "name": talent.get('name'),
            "description": talent.get('description', '')
        })
        char['experience'] = cur_xp - XP_COST_NEW_TALENT

        # Si el talento es Resilient (+2 HP)
        if talent.get('id') == 'resilient':
            char['current_hp'] = int(char.get('current_hp', 2)) + 2

        save_json('characters.json', chars)

        return {
            "success": True,
            "action": "learn_talent",
            "talent_name": talent.get('name'),
            "remaining_xp": char['experience'],
            "message": f"¡Nuevo talento asimilado! '{talent.get('name')}' ha sido añadido a tu expediente."
        }

    else:
        raise ValueError(f"Acción de gasto de PX '{action}' no reconocida.")

def assign_character_to_user(char_id, user_id):
    """
    Asigna un personaje a un usuario jugador específico o lo libera si user_id está vacío.
    Gestiona la desvinculación previa si ya estaba asignado a otro jugador.
    """
    from src.engines.user_engine import get_all_users, get_user_by_id, update_user
    chars = load_json('characters.json')
    char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char:
        raise ValueError("Personaje no encontrado.")

    cid_str = str(char_id)
    all_users = get_all_users()

    # Desvincular de cualquier usuario que lo tuviera previamente
    for u in all_users:
        assigned = [str(x) for x in u.get('assigned_character_ids', [])]
        if cid_str in assigned:
            assigned = [x for x in assigned if x != cid_str]
            update_user(u['id'], assigned_character_ids=assigned)

    target_user = None
    if user_id and str(user_id).strip():
        target_user = get_user_by_id(str(user_id).strip())
        if not target_user:
            raise ValueError(f"Usuario con ID '{user_id}' no encontrado.")

        # Añadir al nuevo usuario (en primera posición si no tiene ninguno o si está activo)
        u_assigned = [str(x) for x in target_user.get('assigned_character_ids', [])]
        if cid_str not in u_assigned:
            u_assigned.insert(0, cid_str)
            update_user(target_user['id'], assigned_character_ids=u_assigned)

        char['owner_user_id'] = target_user['id']
        char['created_by'] = target_user['username']
        char['is_pc'] = True
        char['type'] = 'pc'
        char.setdefault('status', 'ACTIVO')
        if '(PJ)' not in str(char.get('role', '')):
            char['role'] = f"{char.get('role', '')} (PJ)".strip()
    else:
        char['owner_user_id'] = None

    save_json('characters.json', chars)

    return {
        "success": True,
        "char_id": cid_str,
        "assigned_user_id": target_user['id'] if target_user else None,
        "assigned_user_name": target_user.get('display_name') or target_user.get('username') if target_user else "Nadie",
        "message": f"Personaje vinculado correctamente a {target_user.get('display_name') or target_user.get('username')}" if target_user else "Personaje desvinculado (sin jugador asignado)."
    }


