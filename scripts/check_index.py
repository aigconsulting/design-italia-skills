#!/usr/bin/env python3
"""Controlla il catalogo di distribuzione `index.json` rispetto alle cartelle delle skill (solo libreria standard).

Verifica:
1. ogni cartella `italia-*` alla radice ha una voce in index.json e ogni voce ha la sua cartella;
2. skill pilotata (voce con `version` e `files`): i file elencati esistono e ogni `SKILL.md`, `references/*` e `scripts/*`
   presente nella cartella è elencato (il catalogo distribuisce il pacchetto intero); `version` è di 12 esadecimali
   minuscoli e coincide con la ricetta qui sotto (nessun valore legacy: le voci sono nuove);
3. skill non ancora pilotata (voce con soli `name` e `path`): la cartella contiene solo SKILL.md.

Ricetta della versione: sha256 su UTF-8 di `name + "\\n"` più, per ogni file nell'ordine elencato,
`percorso + " " + sha256(byte del file) + "\\n"`, più un `"\\n"` finale; primi 12 esadecimali.
Con `--print-recipe` stampa la versione calcolata per ogni skill pilotata, così l'aggiornamento è meccanico.

Non valida i contenuti delle skill né il loro comportamento.
"""
from __future__ import annotations

import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.json"
HEX12 = re.compile(r"[0-9a-f]{12}")
PACKAGE_SUBDIRS = ("references", "scripts")


def recipe_version(name: str, files: list[str]) -> str:
    h = hashlib.sha256()
    h.update((name + "\n").encode("utf-8"))
    for rel in files:
        digest = hashlib.sha256((ROOT / name / rel).read_bytes()).hexdigest()
        h.update((rel + " " + digest + "\n").encode("utf-8"))
    h.update(b"\n")
    return h.hexdigest()[:12]


def package_files(directory: Path) -> list[str]:
    found = []
    if (directory / "SKILL.md").is_file():
        found.append("SKILL.md")
    for sub in PACKAGE_SUBDIRS:
        subpath = directory / sub
        if subpath.is_dir():
            for child in sorted(subpath.iterdir()):
                if child.is_file() and not child.name.startswith(".") and child.suffix != ".pyc":
                    found.append(f"{sub}/{child.name}")
    return found


def main(argv: list[str]) -> int:
    try:
        catalog = json.loads(INDEX.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"FAIL\n- index.json mancante o non valido: {exc}")
        return 1
    entries = catalog.get("skills")
    if not isinstance(entries, list):
        print("FAIL\n- index.json non contiene una lista 'skills'")
        return 1
    if "--print-recipe" in argv:
        for e in entries:
            if isinstance(e.get("files"), list) and (ROOT / e["name"]).is_dir():
                print(f"{e['name']}: {recipe_version(e['name'], e['files'])}")
        return 0
    errors = []
    directories = sorted(p.name for p in ROOT.iterdir() if p.is_dir() and p.name.startswith("italia-"))
    listed = [e.get("name") for e in entries]
    errors += [f"cartella '{d}' assente da index.json" for d in directories if d not in listed]
    errors += [f"voce '{n}' senza cartella" for n in listed if n not in directories]
    pilots = 0
    for e in entries:
        name = e.get("name")
        if name not in directories:
            continue
        if e.get("path") != f"{name}/SKILL.md":
            errors.append(f"'{name}': path atteso {name}/SKILL.md")
        present = package_files(ROOT / name)
        if set(e) == {"name", "path"}:
            if present != ["SKILL.md"]:
                errors.append(f"'{name}': skill con file di pacchetto ({', '.join(present)}) senza version e files")
            continue
        if set(e) != {"name", "path", "version", "files"}:
            errors.append(f"'{name}': chiavi attese name, path, version, files (trovate {', '.join(sorted(e))})")
            continue
        pilots += 1
        files = e["files"]
        if not isinstance(files, list) or not files or any(not isinstance(f, str) for f in files):
            errors.append(f"'{name}': files deve essere un elenco non vuoto di percorsi")
            continue
        for rel in files:
            if rel.startswith("/") or ".." in Path(rel).parts or not (ROOT / name / rel).is_file():
                errors.append(f"'{name}': file elencato non valido o inesistente '{rel}'")
        for extra in sorted(set(present) - set(files)):
            errors.append(f"'{name}': file presente ma assente dal catalogo '{extra}'")
        if files != sorted(files, key=lambda r: (r != "SKILL.md", r)):
            errors.append(f"'{name}': files in ordine (SKILL.md, poi alfabetico)")
        v = e["version"]
        if not isinstance(v, str) or not HEX12.fullmatch(v):
            errors.append(f"'{name}': version di 12 esadecimali minuscoli richiesta: {v!r}")
        elif all((ROOT / name / r).is_file() for r in files) and recipe_version(name, files) != v:
            errors.append(f"'{name}': version {v} diversa dalla ricetta ({recipe_version(name, files)}): "
                          "aggiornare con --print-recipe")
    if errors:
        print("FAIL\n" + "\n".join(f"- {x}" for x in errors))
        return 1
    print(f"PASS: catalogo congruente con {len(directories)} skill ({pilots} pilotate con version e files)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
