"""Emit Morrow with more specific selectors for the two One Dark italic user rules."""

import json
from pathlib import Path

# Scope the existing styles to code and markup. No global editor preferences change.
selectors = {
    "variable": ["variable.language.super", "variable.language.this"],
    "keyword": [
        "keyword", "storage.modifier", "storage.type", "keyword.operator",
        "keyword.other.type", "storage.modifier.import", "storage.modifier.package",
        "storage.type.built-in", "storage.type.function.arrow", "storage.type.generic",
        "storage.type.java", "storage.type.primitive",
    ],
    "string": ["string.url"],
    "entity.other.attribute-name": ["entity.other.attribute-name"],
    "markup.underline.link": ["markup.underline.link"],
}

source = Path(__file__).resolve().parents[1] / "vscode-theme.json"
theme = json.loads(source.read_text())
theme["name"] += " · One Dark"
for base, scopes in selectors.items():
    group, = (rule for rule in theme["tokenColors"] if base in rule["scope"])
    group["scope"].extend(f"{root} {scope}" for scope in scopes for root in ("source", "text"))
print(json.dumps(theme, indent=2, ensure_ascii=False))
