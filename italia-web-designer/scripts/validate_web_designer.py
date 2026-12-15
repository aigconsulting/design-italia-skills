#!/usr/bin/env python3
"""Validatore della scheda di italia-web-designer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_web_designer.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi del sito (alberatura, pagine, componenti, pattern, navigazione,
testi, flussi, moduli, identità visiva), artefatti ammessi (alberatura, wireframe, flussi, specifica dei componenti,
codice), fonti per categoria, i contenuti disponibili come dato del brief, un modello di sito adottato solo se letto o
richiesto, prove su dispositivi, tastiera o utenti solo come controlli registrati, e almeno un controllo registrato sul
codice prodotto. NON valuta la qualità del sito né la sua accessibilità e NON verifica che i testi incollati dicano quanto
riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-web-designer"
ESSENZIALI = ("mandato", "pubblico")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("contenuti_disponibili",)
ELEMENTI = {"alberatura", "pagina", "componente", "pattern", "navigazione", "testo", "flusso", "modulo",
            "identita_visiva", "altro"}
ARTEFATTI = {"alberatura", "wireframe", "flussi", "specifica_componenti", "codice", "altro"}
FONTI = {"kit_design_italia", "modello_di_sito", "contenuti_ente"}
MODEL_RE = re.compile(r"\bmodell\w*\s+(?:di\s+sito\s+)?(?:(?:per|dei|delle|del)\s+(?:i\s+|le\s+|gli\s+)?)?"
                      r"(?:comun\w*|scuol\w*|asl\b|aziend\w+\s+sanitari\w*|ent\w+\s+local\w*)", re.I)
TESTED_RE = re.compile(r"\b(?:testat\w*|provat\w*|collaudat\w*)\s+(?:su|con|da)\s+(?:\w+\s+){0,2}?"
                       r"(?:dispositiv\w*|mobile|smartphone|tablet|tastiera|lettor\w*|utent\w*|browser)", re.I)


def tested_check(path, text):
    if re.match(r"/verifiche\[\d+\]/", path) or vc.is_topic_path(path):
        return None
    if TESTED_RE.search(text):
        return ("prova su dispositivi, tastiera, lettori di schermo o utenti data per fatta: si registra in verifiche, "
                "eseguita solo con evidenza datata")
    return None


def extra(doc, ctx, errs):
    for i, s in enumerate(doc["scelte"], 1):
        if not isinstance(s, dict) or s.get("origine") in ("letto_in_fonte", "richiesta_utente"):
            continue
        txt = " ".join(str(s.get(k) or "") for k in ("descrizione", "valore", "motivazione"))
        if MODEL_RE.search(txt):
            errs.append(f"scelta {i}: un modello di sito (per esempio per i Comuni) si adotta solo come letto nel testo "
                        "incollato o richiesto dall'utente, non come proposta")
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    if art.get("tipo") == "codice" and art.get("prodotto") is True and not doc["verifiche"]:
        errs.append("verifiche: codice prodotto: registrare almeno un controllo sul codice (eseguito con evidenza o da fare)")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(tested_check,), extra=extra,
                              threshold_categories=("criteri_di_accessibilita",))


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_web_designer.py", validate))
