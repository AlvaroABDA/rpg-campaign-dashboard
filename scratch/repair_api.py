with open('src/views/api_views.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Let's find def combat_reset():
reset_idx = text.find('def combat_reset():')
end_of_reset = text.find('return jsonify(combat)', reset_idx) + len('return jsonify(combat)')
clean_base = text[:end_of_reset]
print('Clean base length:', len(clean_base))

new_routes = '''

@api_bp.route('/api/character/<char_id>/toggle_status', methods=['POST'])
def character_toggle_status(char_id):
    user = get_current_user()
    is_gm = session.get('is_gm', False) or (user and user.get('role') == 'director')
    try:
        new_status = toggle_character_status(char_id, user=user, is_gm=is_gm)
        return jsonify({
            'success': True,
            'char_id': char_id,
            'new_status': new_status,
            'message': f"Estado del personaje cambiado a {new_status}."
        })
    except PermissionError as pe:
        return jsonify({'success': False, 'error': str(pe)}), 403
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@api_bp.route('/api/gm/award_xp', methods=['POST'])
@director_required
def gm_award_xp():
    data = request.get_json() or {}
    awards = data.get('awards', [])
    if not awards or not isinstance(awards, list):
        return jsonify({'success': False, 'error': 'No se especificaron asignaciones de experiencia.'}), 400
    try:
        updated = award_xp_to_characters(awards)
        return jsonify({
            'success': True,
            'updated_count': len(updated),
            'records': updated,
            'message': f"¡Se han otorgado PX con éxito a {len(updated)} personaje(s)!"
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 400

@api_bp.route('/api/character/<char_id>/spend_xp', methods=['POST'])
def character_spend_xp(char_id):
    user = get_current_user()
    is_gm = session.get('is_gm', False) or (user and user.get('role') == 'director')
    data = request.get_json() or {}
    action = data.get('action')
    payload = data.get('payload', {})
    try:
        result = spend_character_xp(char_id, action, payload, user=user, is_gm=is_gm)
        return jsonify(result)
    except PermissionError as pe:
        return jsonify({'success': False, 'error': str(pe)}), 403
    except ValueError as ve:
        return jsonify({'success': False, 'error': str(ve)}), 400
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/api/character/<char_id>/available_talents', methods=['GET'])
def character_available_talents(char_id):
    chars = load_json('characters.json')
    char = next((c for c in chars if str(c.get('id')) == str(char_id)), None)
    if not char:
        return jsonify({'error': 'Personaje no encontrado'}), 404

    learned_ids = {t.get('id') for t in char.get('talents', []) if t.get('id')}
    learned_names = {t.get('name', '').lower() for t in char.get('talents', []) if t.get('name')}

    career_id = char.get('career_id')
    available_career = []
    if career_id and career_id in CAREERS:
        for tal in CAREERS[career_id].get('talents', []):
            if tal['id'] not in learned_ids and tal['name'].lower() not in learned_names:
                available_career.append(tal)

    available_general = []
    for tal in GENERAL_TALENTS:
        if tal['id'] not in learned_ids and tal['name'].lower() not in learned_names:
            available_general.append(tal)

    return jsonify({
        'char_id': char_id,
        'career_id': career_id,
        'career_talents': available_career,
        'general_talents': available_general,
        'current_xp': char.get('experience', 0)
    })

@api_bp.route('/api/alien/rules_data', methods=['GET'])
def alien_rules_data():
    return jsonify({
        'careers': CAREERS,
        'general_talents': GENERAL_TALENTS,
        'skills': SKILLS_INFO,
        'attributes': ATTRIBUTES_INFO,
        'debriefing_questions': DEBRIEFING_QUESTIONS
    })
'''

final_text = clean_base + new_routes
with open('src/views/api_views.py', 'w', encoding='utf-8') as f:
    f.write(final_text)
print('api_views.py successfully repaired and written!')

