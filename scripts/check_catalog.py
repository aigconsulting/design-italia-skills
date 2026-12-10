from pathlib import Path
import json
import re

root = Path(__file__).resolve().parents[1]
entries = json.loads((root / "index.json").read_text(encoding="utf-8"))["skills"]
names = [e["name"] for e in entries]
assert len(names) == len(set(names)), "Duplicate names"
assert {e["path"] for e in entries} == {str(p.relative_to(root)) for p in root.glob("*/SKILL.md")}, "Index mismatch"
for e in entries:
    name = e["name"]
    assert re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name)
    assert e["path"] == f"{name}/SKILL.md"
    content = (root / e["path"]).read_text(encoding="utf-8")
    assert content.startswith(f"---\nname: {name}\ndescription: ")
    assert "\n---\n" in content
    for heading in ("Scopo", "Input", "Procedura", "Output", "Esempio", "Fonti", "Controlli"):
        assert f"\n## {heading}\n" in content, (name, heading)
    assert "https://designers.italia.it/" in content
print(f"OK: {len(entries)} skills")
