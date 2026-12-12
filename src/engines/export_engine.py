import os
import json
from flask import render_template
from src.config import STATIC_DIR, EXPORT_DIR
from src.engines.storage_engine import load_json

def generate_campaign_export():
    """Genera el dossier completo en un único archivo HTML estático e independiente."""
    campaign = load_json('campaign.json')
    characters = load_json('characters.json')
    locations = load_json('locations.json')
    notes = load_json('notes.json')
    maps_data = load_json('maps.json')
    sessions_data = load_json('sessions.json')
    objects_data = load_json('objects.json')

    # Inyección de CSS y JS incrustados
    main_css_path = os.path.join(STATIC_DIR, 'css', 'main.css')
    cyber_css_path = os.path.join(STATIC_DIR, 'css', 'theme-cyber-glass.css')
    app_js_path = os.path.join(STATIC_DIR, 'js', 'app.js')

    css_content = ""
    if os.path.exists(main_css_path):
        with open(main_css_path, 'r', encoding='utf-8') as f:
            css_content += f.read() + "\n"
    if os.path.exists(cyber_css_path):
        with open(cyber_css_path, 'r', encoding='utf-8') as f:
            css_content += f.read() + "\n"

    js_content = ""
    if os.path.exists(app_js_path):
        with open(app_js_path, 'r', encoding='utf-8') as f:
            js_content = f.read()

    html_content = render_template(
        'export.html',
        campaign_json=json.dumps(campaign),
        characters_json=json.dumps(characters),
        locations_json=json.dumps(locations),
        objects_json=json.dumps(objects_data),
        notes_json=json.dumps(notes),
        maps_json=json.dumps(maps_data),
        sessions_json=json.dumps(sessions_data),
        css=css_content,
        js=js_content
    )

    os.makedirs(EXPORT_DIR, exist_ok=True)
    export_path = os.path.join(EXPORT_DIR, 'CAMPAIGN.html')
    with open(export_path, 'w', encoding='utf-8') as f:
        f.write(html_content)

    return export_path
