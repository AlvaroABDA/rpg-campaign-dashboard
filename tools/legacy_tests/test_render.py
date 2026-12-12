from flask import Flask, render_template
app = Flask(__name__, template_folder='templates')
app.config['SERVER_NAME'] = 'localhost'
@app.route('/')
def dashboard(): pass
@app.route('/locations')
def locations(): pass
@app.route('/location/save')
def location_save(): pass
@app.route('/characters')
def characters(): pass
@app.route('/objects')
def objects(): pass
@app.route('/export')
def export_campaign(): pass
@app.route('/editor')
def editor(): pass

with app.app_context():
    with app.test_request_context('/editor'):
        html = render_template('editor.html', campaign='{}', characters='[]', locations='[]', objects='[]', notes='[]', chars_list=[], edit_char=None, locs_list=[], edit_loc=None, objs_list=[], edit_obj=None, campaign_lore_public='', campaign_lore_secret='', edit_timeline=None)
        open('rendered.html', 'w', encoding='utf-8').write(html)
        print('success')
