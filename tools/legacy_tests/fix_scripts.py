import os
import re

directory = 'c:/Users/Velha/PycharmProjects/rpg-campaign-dashboard/templates'

for filename in os.listdir(directory):
    if not filename.endswith('.html'):
        continue
    filepath = os.path.join(directory, filename)
    with open(filepath, 'r', encoding='utf-8') as f:
        content = f.read()

    def script_replacer(match):
        text = match.group(1)
        # 1. Replace top-level let/const with var
        text = re.sub(r'\blet\s+', 'var ', text)
        text = re.sub(r'\bconst\s+', 'var ', text)
        
        # 2. Fix DOMContentLoaded
        text = re.sub(r'document\.addEventListener\([\'"]DOMContentLoaded[\'"],\s*function\s*\(\)\s*\{', 'setTimeout(function() {', text)
        text = re.sub(r'document\.addEventListener\([\'"]DOMContentLoaded[\'"],\s*\(\)\s*=>\s*\{', 'setTimeout(() => {', text)
        
        # Special cases like document.addEventListener("DOMContentLoaded", renderHPBoxes);
        text = re.sub(r'document\.addEventListener\([\'"]DOMContentLoaded[\'"],\s*([a-zA-Z0-9_]+)\);', r'\1();', text)
        
        return '<script>' + text + '</script>'

    new_content = re.sub(r'<script>(.*?)</script>', script_replacer, content, flags=re.DOTALL)
    
    with open(filepath, 'w', encoding='utf-8') as f:
        f.write(new_content)

print("Done")
