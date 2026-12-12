import urllib.request
html = urllib.request.urlopen('http://127.0.0.1:5020/editor?edit_char=35').read().decode('utf-8')
print('editorSearch:', html.count('id="editorSearch"'))
print('editor-char-item:', html.count('editor-char-item'))
print('char-type-select:', html.count('id="char-type-select"'))
print('char-human-fields:', html.count('id="char-human-fields"'))
print('char-creature-fields:', html.count('id="char-creature-fields"'))
