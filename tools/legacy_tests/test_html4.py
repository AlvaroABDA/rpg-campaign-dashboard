import urllib.request
html = urllib.request.urlopen('http://127.0.0.1:5020/editor?edit_char=35').read().decode('utf-8')
idx = html.find('function updateCharacterFields')
if idx != -1:
    before = html[max(0, idx-500):idx]
    print("BEFORE:\n", before)
