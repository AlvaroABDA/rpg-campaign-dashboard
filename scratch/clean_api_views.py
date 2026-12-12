import re

with open('src/views/api_views.py', 'r', encoding='utf-8') as f:
    text = f.read()

# Remove the alien imports if present at the top
old_imports = """from src.views.context_processors import get_colony_stability_label
from src.views.auth_views import user_can_edit_character, director_required, get_current_user
from src.engines.alien_char_engine import (
    toggle_character_status, award_xp_to_characters, spend_character_xp
)
from src.engines.alien_rpg_rules import (
    CAREERS, GENERAL_TALENTS, SKILLS_INFO, ATTRIBUTES_INFO, DEBRIEFING_QUESTIONS
)"""

clean_imports = """from src.views.context_processors import get_colony_stability_label
from src.views.auth_views import user_can_edit_character, director_required"""

text = text.replace(old_imports, clean_imports)

# Remove all occurrences of the alien routes
pattern = re.compile(
    r"@api_bp\.route\('/api/character/<char_id>/toggle_status'.*?'debriefing_questions': DEBRIEFING_QUESTIONS\s*\}\)\s*",
    re.DOTALL
)

text = pattern.sub('', text)

# Double check if any partial pattern remains
if 'character_toggle_status' in text:
    print("Warning: character_toggle_status still present in text!")
else:
    print("Clean! character_toggle_status completely removed from api_views.py.")

with open('src/views/api_views.py', 'w', encoding='utf-8') as f:
    f.write(text.strip() + "\n")

print("api_views.py saved.")

