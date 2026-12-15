#!/usr/bin/env python3
"""Mostra, passo per passo, il calcolo del rapporto di contrasto fra due colori esadecimali dichiarati (solo libreria
standard).

Uso: python3 scripts/show_contrast.py "#1A1A1A" "#FFFFFF" [--data AAAA-MM-GG]

Formula usata (luminanza relativa sRGB): ogni canale c = valore/255; c lineare = c/12,92 se c <= 0,04045, altrimenti
((c + 0,055)/1,055)^2,4; L = 0,2126 R + 0,7152 G + 0,0722 B; rapporto = (L chiara + 0,05) / (L scura + 0,05).
Alcuni testi usano 0,03928 come soglia di linearizzazione: per colori a 8 bit per canale il risultato non cambia (nessun
valore n/255 cade fra 0,03928 e 0,04045), e lo script lo segnala.

Lo script NON dice se il rapporto supera una soglia e non ne contiene alcuna: la soglia si confronta solo con il testo del
criterio incollato dall'utente, e il confronto lo scrive l'utente (la scheda riporta i due numeri affiancati, senza
giudizio). Il rapporto è mostrato con quattro decimali e, nella riga finale, troncato a due (mai arrotondato per
eccesso). La riga finale è pronta per il campo `evidenza` di un controllo eseguito (provenienza resa_prodotta).

Copia identica in ogni skill che lo usa (sorgente: scripts/show_contrast.py alla radice del repo; allineamento con
scripts/sync_common.py).
"""
import datetime, math, re, sys

HEX_RE = re.compile(r"^#?([0-9a-fA-F]{6}|[0-9a-fA-F]{3})$")


def parse_hex(s):
    m = HEX_RE.match(s.strip())
    if not m:
        raise ValueError(f"colore non valido: {s!r} (atteso #RRGGBB o #RGB)")
    h = m.group(1)
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return "#" + h.upper(), tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def linear(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def luminance(rgb):
    lin = [linear(v / 255) for v in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2], lin


def ratio(a, b):
    la, lb = luminance(a)[0], luminance(b)[0]
    hi, lo = max(la, lb), min(la, lb)
    return (hi + 0.05) / (lo + 0.05)


def fmt(x, n=4):
    return f"{x:.{n}f}".replace(".", ",")


def explain(c1, c2, day=None):
    """Restituisce le righe del calcolo (nessuna soglia, nessun giudizio)."""
    h1, rgb1 = parse_hex(c1)
    h2, rgb2 = parse_hex(c2)
    lines = [f"Colori dichiarati: primo {h1}, secondo {h2}"]
    lums = []
    for name, h, rgb in (("primo", h1, rgb1), ("secondo", h2, rgb2)):
        lum, lin = luminance(rgb)
        lums.append(lum)
        lines.append(f"{name} {h}: R={rgb[0]} G={rgb[1]} B={rgb[2]}")
        for ch, v, l in zip("RGB", rgb, lin):
            c = v / 255
            rule = "c/12,92" if c <= 0.04045 else "((c+0,055)/1,055)^2,4"
            lines.append(f"  {ch}: c = {v}/255 = {fmt(c)}; lineare ({rule}) = {fmt(l, 6)}")
        lines.append(f"  L = 0,2126*{fmt(lin[0], 6)} + 0,7152*{fmt(lin[1], 6)} + 0,0722*{fmt(lin[2], 6)} = {fmt(lum, 6)}")
    hi, lo = max(lums), min(lums)
    r = (hi + 0.05) / (lo + 0.05)
    shown = math.floor(r * 100) / 100  # troncato, mai arrotondato per eccesso
    lines.append(f"Rapporto = (L chiara + 0,05) / (L scura + 0,05) = ({fmt(hi, 6)} + 0,05) / ({fmt(lo, 6)} + 0,05) = {fmt(r, 4)}")
    lines.append("Nota: con soglia di linearizzazione 0,03928 il risultato a 8 bit per canale è identico.")
    lines.append("Nessuna soglia applicata: il confronto si fa solo con il testo del criterio incollato.")
    day = day or datetime.date.today().isoformat()
    lines.append(f"Evidenza: calcolato con show_contrast.py il {day} per {h1} su {h2}: rapporto {fmt(shown, 2)}:1 (troncato a due decimali)")
    return lines


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    day = None
    if "--data" in argv:
        i = argv.index("--data")
        day = argv[i + 1] if i + 1 < len(argv) else None
        args = [a for a in args if a != day]
        try:
            datetime.date.fromisoformat(day or "")
        except ValueError:
            print("--data richiede una data AAAA-MM-GG")
            return 2
    if len(args) != 2:
        print(__doc__)
        return 2
    try:
        print("\n".join(explain(args[0], args[1], day)))
    except ValueError as e:
        print(f"ERRORE {e}")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
