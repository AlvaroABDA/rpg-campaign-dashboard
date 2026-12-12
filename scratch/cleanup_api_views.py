import re

with open('src/views/api_views.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Pattern for the injected block:
pattern = r"@api_bp\.route\('/api/character/<char_id>/toggle_status'.*?@api_bp\.route\('/api/alien/rules_data'.*?return jsonify\(.*?\}\)\n"

# Find all occurrences of this pattern
matches = list(re.finditer(pattern, text, flags=re.DOTALL))
print(f"Found {len(matches)} occurrences of injected block.")

if len(matches) > 1:
    # We want to remove the first len(matches) - 1 occurrences!
    # Let's do it from back to front so offsets don't change
    for m in reversed(matches[:-1]):
        start, end = m.span()
        text = text[:start] + text[end:]

with open('src/views/api_views.py', 'w', encoding='utf-8') as f:
    f.write(text)

print("Cleaned up! Re-checking remaining occurrences...")
with open('src/views/api_views.py', 'r', encoding='utf-8') as f:
    new_text = f.read()
new_matches = list(re.finditer(pattern, new_text, flags=re.DOTALL))
print(f"Remaining occurrences: {len(new_matches)}")

