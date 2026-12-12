import json
from flask import Blueprint, render_template, request, redirect, url_for
from src.engines.storage_engine import load_json, save_json

editor_bp = Blueprint('editor', __name__)

@editor_bp.route('/campaign/lore/save', methods=['POST'])
def save_lore():
    campaign = load_json('campaign.json')
    campaign['lore_public'] = request.form.get('lore_public', '')
    campaign['lore_muthr_context'] = request.form.get('lore_muthr_context', '')
    campaign['lore_secret'] = request.form.get('lore_secret', '')
    try:
        intel = json.loads(request.form.get('intel_json', '[]'))
        if isinstance(intel, list):
            campaign['intel'] = intel
    except Exception:
        pass  # Si el JSON de intel viene corrupto, se conserva el existente
    save_json('campaign.json', campaign)
    return redirect(url_for('editor.editor'))

@editor_bp.route('/editor', methods=['GET', 'POST'])
def editor():
    if request.method == 'POST':
        file_type = request.form.get('file_type')
        data_content = request.form.get('data_content')
        try:
            parsed_data = json.loads(data_content)
            save_json(file_type + '.json', parsed_data)
            return redirect(url_for('editor.editor'))
        except Exception as e:
            return f"Error saving JSON: {e}", 400
            
    campaign = json.dumps(load_json('campaign.json'), indent=2, ensure_ascii=False)
    characters_raw = json.dumps(load_json('characters.json'), indent=2, ensure_ascii=False)
    locations = json.dumps(load_json('locations.json'), indent=2, ensure_ascii=False)
    objects_raw = json.dumps(load_json('objects.json'), indent=2, ensure_ascii=False)
    notes = json.dumps(load_json('notes.json'), indent=2, ensure_ascii=False)
    
    chars_list = load_json('characters.json')
    edit_char_id = request.args.get('edit_char')
    edit_char = (
        {'id': 'new', 'name': 'new'} if edit_char_id == 'new' 
        else (next((c for c in chars_list if str(c.get('id')) == str(edit_char_id)), None) if edit_char_id else None)
    )
    
    locs_list = load_json('locations.json')
    edit_loc_id = request.args.get('edit_loc')
    edit_loc = (
        {'id': 'new', 'name': 'new'} if edit_loc_id == 'new' 
        else (next((l for l in locs_list if str(l.get('id')) == str(edit_loc_id)), None) if edit_loc_id else None)
    )

    objs_list = load_json('objects.json')
    edit_obj_id = request.args.get('edit_obj')
    edit_obj = (
        {'id': 'new', 'name': 'new'} if edit_obj_id == 'new' 
        else (next((o for o in objs_list if str(o.get('id')) == str(edit_obj_id)), None) if edit_obj_id else None)
    )
    
    campaign_data = load_json('campaign.json')
    campaign_lore_public = campaign_data.get('lore_public', '')
    campaign_lore_muthr_context = campaign_data.get('lore_muthr_context', '')
    campaign_lore_secret = campaign_data.get('lore_secret', '')
    campaign_intel = campaign_data.get('intel', [])

    edit_timeline = request.args.get('edit_timeline')

    return render_template(
        'editor.html',
        campaign=campaign,
        characters=characters_raw,
        locations=locations,
        objects=objects_raw,
        notes=notes,
        chars_list=chars_list,
        edit_char=edit_char,
        locs_list=locs_list,
        edit_loc=edit_loc,
        objs_list=objs_list,
        edit_obj=edit_obj,
        campaign_lore_public=campaign_lore_public,
        campaign_lore_muthr_context=campaign_lore_muthr_context,
        campaign_lore_secret=campaign_lore_secret,
        campaign_intel=campaign_intel,
        edit_timeline=edit_timeline
    )
