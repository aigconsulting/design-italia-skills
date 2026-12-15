#!/usr/bin/env python3
"""Controlla indice, frontmatter e struttura minima delle SKILL (solo libreria standard).

Accetta due forme:
- skill non ancora pilotata (voce di index.json con soli name e path): sezioni storiche Scopo, Input, Procedura, Output,
  Esempio, Fonti, Controlli;
- skill pilotata al modello adattato a 3 parti (voce con version e files): sezioni del modello (Obiettivo, Cosa non fa,
  Dati essenziali, Procedura, Output, Stati ed esiti, Rifiuti, Rinvii, Limiti, Fonti di partenza).
Non valida risultati grafici, accessibilità né comportamento degli agenti.
"""
from pathlib import Path
import json
import re
import sys

root = Path(__file__).resolve().parents[1]
OLD = ("Scopo", "Input", "Procedura", "Output", "Esempio", "Fonti", "Controlli")
PILOT = ("Obiettivo", "Cosa non fa", "Dati essenziali", "Procedura", "Output", "Stati ed esiti", "Rifiuti", "Rinvii",
         "Limiti", "Fonti di partenza")

errors = []
entries = json.loads((root / "index.json").read_text(encoding="utf-8"))["skills"]
names = [e["name"] for e in entries]
if len(names) != len(set(names)):
    errors.append("nomi duplicati in index.json")
if {e["path"] for e in entries} != {p.relative_to(root).as_posix() for p in root.glob("*/SKILL.md")}:
    errors.append("index.json non corrisponde alle SKILL.md presenti")
pilots = 0
for e in entries:
    name = e["name"]
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name) or e["path"] != f"{name}/SKILL.md":
        errors.append(f"{name}: nome o path non conforme")
        continue
    content = (root / e["path"]).read_text(encoding="utf-8")
    if not content.startswith(f"---\nname: {name}\ndescription: ") or "\n---\n" not in content:
        errors.append(f"{name}: frontmatter non conforme")
    pilot = "version" in e
    pilots += pilot
    for heading in PILOT if pilot else OLD:
        if f"\n## {heading}\n" not in content:
            errors.append(f"{name}: sezione mancante ## {heading} ({'pilotata' if pilot else 'non pilotata'})")
    if "https://designers.italia.it/" not in content:
        errors.append(f"{name}: manca il riferimento a https://designers.italia.it/")
readme = (root / "README.md").read_text(encoding="utf-8")
pilot_section = readme.split("\n## Skill pilotate\n", 1)[1].split("\n## ", 1)[0] if "\n## Skill pilotate\n" in readme else None
for e in entries:
    if pilot_section is not None and "version" in e and f"[{e['name']}]" not in pilot_section:
        errors.append(f"README: la skill pilotata {e['name']} non è elencata nella sezione «Skill pilotate»")
if errors:
    print("FAIL\n- " + "\n- ".join(errors))
    sys.exit(1)
print(f"OK: {len(entries)} skills ({pilots} pilotate, {len(entries) - pilots} nella forma storica)")
