#!/usr/bin/env python3
"""Copia i moduli comuni nelle skill pilotate (solo libreria standard).

Sorgenti uniche in scripts/ alla radice del repo; ogni skill installata da sola porta una copia identica, così funziona
senza il resto del repo:
- `validator_common.py`: in ogni cartella italia-*/scripts/ che contiene un validate_*.py che importa `validator_common`;
- `show_contrast.py`: in ogni skill pilotata la cui SKILL.md cita `scripts/show_contrast.py` (oggi italia-design-system,
  che dichiara le coppie di colori, italia-accessibility, che registra il calcolo come controllo eseguito, e
  italia-data-visualization, che calcola il contrasto della palette del grafico e rinvia la soglia ad accessibility).

Uso:
  python3 scripts/sync_common.py          copia le sorgenti nelle skill (crea o sovrascrive le copie)
  python3 scripts/sync_common.py --check  non scrive nulla; esce con 1 se una copia manca o differisce
"""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCES = ("validator_common.py", "show_contrast.py")


def pilot_dirs() -> list[Path]:
    out = []
    for skill in sorted(p for p in ROOT.iterdir() if p.is_dir() and p.name.startswith("italia-")):
        validators = sorted((skill / "scripts").glob("validate_*.py"))
        if any("import validator_common" in v.read_text(encoding="utf-8") for v in validators):
            out.append(skill)
    return out


def targets() -> list[tuple[Path, Path]]:
    out = []
    for skill in pilot_dirs():
        out.append((ROOT / "scripts" / "validator_common.py", skill / "scripts" / "validator_common.py"))
        if "scripts/show_contrast.py" in (skill / "SKILL.md").read_text(encoding="utf-8"):
            out.append((ROOT / "scripts" / "show_contrast.py", skill / "scripts" / "show_contrast.py"))
    return out


def main(argv: list[str]) -> int:
    check = argv[1:] == ["--check"]
    if argv[1:] and not check:
        print(__doc__)
        return 2
    bad = []
    for src, dest in targets():
        rel = dest.relative_to(ROOT).as_posix()
        if dest.is_file() and dest.read_bytes() == src.read_bytes():
            print(f"OK   {rel}")
            continue
        if check:
            bad.append(rel)
            print(f"DIFF {rel}" if dest.is_file() else f"MANCA {rel}")
        else:
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(src.read_bytes())
            print(f"COPIATO {rel}")
    # Copie orfane: show_contrast.py in una skill che non lo cita più.
    wanted = {d for _, d in targets()}
    for skill in pilot_dirs():
        for name in SOURCES:
            p = skill / "scripts" / name
            if p.is_file() and p not in wanted:
                bad.append(p.relative_to(ROOT).as_posix())
                print(f"ORFANA {p.relative_to(ROOT).as_posix()} (la SKILL non la cita: rimuoverla)")
    if check and bad:
        print(f"FAIL: {len(bad)} copie non allineate alle sorgenti in scripts/ (eseguire python3 scripts/sync_common.py)")
        return 1
    print("PASS" if check else "fatto")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
