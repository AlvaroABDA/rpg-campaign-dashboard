import re, subprocess, tempfile, os

import urllib.request
req = urllib.request.urlopen('http://127.0.0.1:5020/editor')
text = req.read().decode('utf-8')

scripts = re.findall(r'<script>(.*?)</script>', text, re.DOTALL)
for i, script in enumerate(scripts):
    fd, path = tempfile.mkstemp(suffix='.js')
    os.write(fd, script.encode('utf-8'))
    os.close(fd)
    result = subprocess.run(['node', '-c', path], capture_output=True, text=True)
    if result.returncode != 0:
        print(f'Script {i} failed syntax check:')
        print(result.stderr)
    os.unlink(path)
