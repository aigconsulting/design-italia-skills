#!/usr/bin/env python3
"""Validatore della scheda di italia-infographic-designer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_infographic_designer.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi dell'infografica (dati, struttura visiva, percorso di lettura,
etichette, legenda, colore, icone, tipografia, testo alternativo, fonte citata, identità visiva), artefatti ammessi
(infografica SVG o PNG, specifica, diagramma), fonti per categoria, dati e contenitore come dati del brief, ogni dato
mostrato letto in un testo incollato (letto_in_fonte) o detto dall'utente (richiesta_utente) con i numeri come letti o
detti, dati d'esempio solo se marcati come inventati (e allora la scheda non è COMPLETO), nessun numero nelle scelte del
progettista che non venga dai dati, testo alternativo e fonte citata per un'infografica prodotta, almeno un controllo sul
file prodotto. NON valuta la qualità dell'infografica, NON verifica che i numeri siano veri né che i testi incollati
dicano quanto riportato.
"""
import decimal, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-infographic-designer"
ESSENZIALI = ("mandato", "dati")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("dati", "contenitore")
ELEMENTI = {"dato", "struttura_visiva", "percorso_lettura", "etichetta", "legenda", "colore", "icona", "tipografia",
            "testo_alternativo", "fonte_citata", "identita_visiva", "altro"}
ARTEFATTI = {"infografica_svg", "infografica_png", "specifica_infografica", "diagramma", "altro"}
FONTI = {"kit_design_italia", "dati"}
FILE = {"infografica_svg", "infografica_png"}
NUM_RE = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)*")
DATA_NUM_RE = re.compile(r"\d+(?:[.,]\d+)*\s*(?:%|per\s*cento\b|€|euro\b|milion\w*|miliard\w*|mila\b)|€\s*\d", re.I)
INVENTED_RE = re.compile(r"\binventat\w*", re.I)


def norm(n):
    """Numero in forma canonica: «1.240», «1240» e «1240,0» danno «1240»; «40,0» dà «40»."""
    n = n.strip(".,")
    if "," in n:
        n = n.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(?:\.\d{3})+", n):
        n = n.replace(".", "")
    try:
        return format(decimal.Decimal(n).normalize(), "f")
    except decimal.InvalidOperation:
        return n


def numbers(text):
    return {norm(m) for m in NUM_RE.findall(text or "")}


def extra(doc, ctx, errs):
    blockers = []
    dati = doc["brief"].get("dati") or {}
    if dati.get("status") == "PROPOSTA" and not INVENTED_RE.search(str(dati.get("note") or "")):
        errs.append("brief.dati: i dati non si propongono: si leggono in un testo incollato o li dice l'utente; PROPOSTA "
                    "solo per dati d'esempio dichiarati inventati nella nota")
    shown = set()
    for i, s in enumerate(doc["scelte"], 1):
        if not isinstance(s, dict) or s.get("elemento") != "dato":
            continue
        orig, val = s.get("origine"), s.get("valore") if isinstance(s.get("valore"), str) else ""
        shown |= numbers(val)
        if orig == "adattamento_aigconsulting":
            errs.append(f"scelta {i}: un dato non è un adattamento: si legge in un testo incollato (letto_in_fonte) o lo dice "
                        "l'utente (richiesta_utente)")
        elif orig == "proposta":
            if INVENTED_RE.search(val + " " + str(s.get("descrizione") or "")):
                blockers.append("dati d'esempio inventati")
            else:
                errs.append(f"scelta {i}: nessun numero inventato o a memoria: un dato si legge in un testo incollato o lo dice "
                            "l'utente; un dato d'esempio si marca come inventato nel valore")
        elif orig == "letto_in_fonte" and val and not numbers(val) <= numbers(s.get("testo_letto")):
            errs.append(f"scelta {i}: il dato riporta i numeri come letti in testo_letto (nessun arrotondamento o semplificazione "
                        "che ne cambi il valore)")
        elif orig == "richiesta_utente" and val and not numbers(val) <= numbers(s.get("note")):
            errs.append(f"scelta {i}: il dato riporta i numeri come detti dall'utente (la nota cita il messaggio con i numeri)")
    for i, s in enumerate(doc["scelte"], 1):
        if not isinstance(s, dict) or s.get("elemento") == "dato" or s.get("origine") not in ("proposta",
                                                                                                "adattamento_aigconsulting"):
            continue
        txt = " ".join(str(s.get(k) or "") for k in ("descrizione", "valore"))
        found = set()
        for m in DATA_NUM_RE.finditer(txt):
            found |= numbers(m.group(0))
        if found and not found <= shown:
            errs.append(f"scelta {i}: numero mostrato che non viene da un dato registrato (elemento dato letto o detto): "
                        "nessun numero inventato")
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    present = {s.get("elemento") for s in doc["scelte"] if isinstance(s, dict)}
    if art.get("prodotto") is True:
        if "testo_alternativo" not in present:
            errs.append("scelte: infografica prodotta senza testo alternativo (obbligatorio: registrare la scelta "
                        "testo_alternativo con il testo)")
        if "dato" in present and "fonte_citata" not in present:
            errs.append("scelte: infografica con dati senza la fonte citata (registrare la scelta fonte_citata)")
    if art.get("prodotto") is True and art.get("tipo") in FILE and not doc["verifiche"]:
        errs.append("verifiche: file SVG o PNG prodotto: registrare almeno un controllo (eseguito con evidenza o da fare)")
    return blockers


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra=extra,
                              threshold_categories=("criteri_di_accessibilita",),
                              brief_proposals=("dati",))


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_infographic_designer.py", validate))
