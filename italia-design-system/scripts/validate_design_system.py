#!/usr/bin/env python3
"""Validatore della scheda di italia-design-system (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_design_system.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi del sistema visivo (colore, tipografia, spaziatura, griglia,
token, superfici, stati interattivi, icone, identità visiva), artefatti ammessi, fonti per categoria, colori scritti come
esadecimali e, per ogni coppia di colori dichiarata, un controllo di contrasto registrato (eseguito con
scripts/show_contrast.py o da fare). NON valuta la qualità visiva né l'accessibilità del sistema e NON verifica che i
testi incollati dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-design-system"
ESSENZIALI = ("mandato", "formato")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON
ELEMENTI = {"colore", "tipografia", "spaziatura", "griglia", "token", "superficie", "stato_interattivo", "icona",
            "identita_visiva", "mappa_editoriale", "altro"}
ARTEFATTI = {"tabella_token", "palette", "specifica_tipografica", "griglia", "mappa_adattamento_editoriale", "altro"}
FONTI = {"kit_design_italia", "identita_ente", "libreria_di_implementazione"}
HEX_RE = re.compile(r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b")
# Nessuna categoria di criteri fra le fonti: la soglia si affianca al rapporto solo in italia-accessibility.
SOGLIE = ("criteri_di_accessibilita",)
CONTRAST_RE = re.compile(r"\bcontrast\w*", re.I)


def extra(doc, ctx, errs):
    colori = [s for s in doc["scelte"] if isinstance(s, dict) and s.get("elemento") == "colore"]
    for i, s in enumerate(doc["scelte"], 1):
        if isinstance(s, dict) and s.get("elemento") == "colore" and isinstance(s.get("valore"), str) \
                and not HEX_RE.search(s["valore"]):
            errs.append(f"scelta {i}: un colore si scrive come esadecimale (#RRGGBB) per poterne calcolare il contrasto")
    # Tema 10: si contano i colori distinti scritti in tutte le scelte «colore» (anche due in uno stesso valore).
    hexes = {h.upper() for s in colori for h in re.findall(r"#[0-9A-Fa-f]{6}\b", str(s.get("valore") or ""))}
    if len(hexes) >= 2 and not any(isinstance(v, dict) and CONTRAST_RE.search(str(v.get("controllo")))
                                    for v in doc["verifiche"]):
        errs.append("verifiche: con due o più colori distinti registrare il calcolo del contrasto delle coppie usate (eseguito con "
                    "scripts/show_contrast.py o come controllo da fare)")
    for i, v in enumerate(doc["verifiche"], 1):
        if isinstance(v, dict) and v.get("eseguito") is True and "show_contrast" in str(v.get("metodo")) \
                and not vc.RATIO_RE.search(str(v.get("risultato"))):
            errs.append(f"verifica {i}: il risultato di show_contrast.py riporta il rapporto calcolato («N,NN:1»)")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra=extra,
                              threshold_categories=SOGLIE)


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_design_system.py", validate))
