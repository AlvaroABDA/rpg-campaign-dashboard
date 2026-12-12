import urllib.request
html = urllib.request.urlopen('http://127.0.0.1:5020/editor?edit_char=35').read().decode('utf-8')
lines = html.split('\n')
for i, line in enumerate(lines):
    if 'id="char-type-select"' in line:
        for j in range(i, i+5):
            print(lines[j])
        break
