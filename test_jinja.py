import jinja2
t=jinja2.Template('{{ edit_loc.get("main_env_idx", 0) if edit_loc else 0 }}')
print(t.render(edit_loc='new'))
