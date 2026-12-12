import re

with open('src/views/api_views.py', 'r', encoding='utf-8') as f:
    text = f.read()

# First, extract the clean 5 endpoints:
start_marker = "@api_bp.route('/api/character/<char_id>/toggle_status', methods=['POST'])"
end_marker = "'debriefing_questions': DEBRIEFING_QUESTIONS\n    })\n"

start_idx = text.find(start_marker)
end_idx = text.find(end_marker) + len(end_marker)
five_endpoints = text[start_idx:end_idx]

print("Extracted endpoints length:", len(five_endpoints))

# Now remove ALL occurrences of this block from text
# Since each block starts with @api_bp.route('/api/character/<char_id>/toggle_status'
# and ends with 'debriefing_questions': DEBRIEFING_QUESTIONS\n    })\n
pattern = re.compile(
    r"@api_bp\.route\('/api/character/<char_id>/toggle_status'.*?'debriefing_questions': DEBRIEFING_QUESTIONS\s*\}\)\s*",
    re.DOTALL
)

clean_text = pattern.sub('', text)

# Now check that no combat functions were harmed:
combat_routes = re.findall(r"@api_bp\.route\('/api/combat/[^']+'", clean_text)
print(f"Found {len(combat_routes)} combat routes in clean_text: {combat_routes}")

# Ensure clean_text ends cleanly, then append five_endpoints once
clean_text = clean_text.rstrip() + "\n\n" + five_endpoints.strip() + "\n"

with open('src/views/api_views.py', 'w', encoding='utf-8') as f:
    f.write(clean_text)

print("api_views.py successfully cleaned and written!")

