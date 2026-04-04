# template

Lightweight template engine with variables, loops, conditionals, and filters.

## Usage

```bash
python3 template.py render page.tmpl -d data.json
python3 template.py render page.tmpl -v name=Rogue -v year=2026
python3 template.py render page.tmpl -d data.json -o output.html
python3 template.py check page.tmpl
```

## Syntax

- `{{ var }}` — variable substitution
- `{{ var | upper }}` — filters (upper, lower, title, length, json, truncate, reverse)
- `{% if cond %}...{% else %}...{% endif %}` — conditionals
- `{% for item in items %}...{% endfor %}` — loops (with loop.index, loop.first, loop.last)
- `{% include "partial.tmpl" %}` — file includes
- Dot notation: `{{ user.name }}`

## Features

- Jinja-like syntax
- 8 built-in filters
- Nested loops and conditionals
- Template analysis and block balance checking
- JSON or CLI variable input
- Zero dependencies
