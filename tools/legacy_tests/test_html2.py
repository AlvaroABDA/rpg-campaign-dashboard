import urllib.request
html = urllib.request.urlopen('http://127.0.0.1:5020/editor?edit_char=35').read().decode('utf-8')
print('NEW JS:', 'updateCharacterFields logic running' in html)
print('LOC SEARCH BAR:', 'id="editorLocSearch"' in html)
