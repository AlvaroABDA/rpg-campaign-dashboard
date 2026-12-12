import re
import json
from flask import Blueprint, render_template, request, redirect, url_for
from src.engines.storage_engine import load_json, save_json, save_base64_as_file

object_bp = Blueprint('object', __name__)

@object_bp.route('/objects')
def objects():
    objs = load_json('objects.json')
    return render_template('objects.html', objects=objs)

@object_bp.route('/object/<obj_id>')
def object_view(obj_id):
    objs = load_json('objects.json')
    obj_data = next((o for o in objs if str(o.get('id')) == str(obj_id)), None)
    if not obj_data:
        return "Object not found", 404
    if request.args.get('partial') == '1' or request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return render_template('partials/object_sheet.html', object=obj_data)
    return render_template('object.html', object=obj_data)

@object_bp.route('/object/save', methods=['POST'])
def object_save():
    objs = load_json('objects.json')
    obj_id = request.form.get('id')
    
    if not obj_id:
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
    obj['access_code'] = request.form.get('access_code', '').strip()
    obj['access_level'] = request.form.get('access_level', '').strip()
    raw_img = request.form.get('image', obj.get('image', ''))
    raw_img_full = request.form.get('image_full', obj.get('image_full', ''))
    obj['image'] = save_base64_as_file(raw_img, 'objects', f"obj_{obj_id}")
    obj['image_full'] = save_base64_as_file(raw_img_full, 'objects', f"obj_{obj_id}_full")
    
    # Vehicle Attributes
    obj['hull'] = request.form.get('hull', '')
    obj['armor'] = request.form.get('armor', '')
    obj['speed'] = request.form.get('speed', '')
    obj['passengers'] = request.form.get('passengers', '')
    
    # Gallery Images
    gallery_images_json = request.form.get('gallery_images_json', '[]')
    try:
        raw_gallery = json.loads(gallery_images_json)
        obj['gallery_images'] = [save_base64_as_file(img, 'objects', f"obj_{obj_id}_gallery") for img in raw_gallery]
    except Exception:
        obj['gallery_images'] = []
        
    try:
        obj['main_image_idx'] = int(request.form.get('main_image_idx', 0))
    except (ValueError, TypeError):
        obj['main_image_idx'] = 0

    save_json('objects.json', objs)
    return redirect(url_for('editor.editor', edit_obj=obj_id))
