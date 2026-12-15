#!/usr/bin/env python3
"""Validatore della scheda di italia-content-design (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_content_design.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi del contenuto (titoli, testi, microcopy, etichette di azione,
messaggi di errore, glossario, struttura, tono), artefatti ammessi, fonti per categoria, il contenuto di partenza come
dato del brief, e che date, importi, termini e riferimenti normativi entrino nel testo solo se letti nell'atto incollato o
detti dall'utente (la skill non inventa requisiti né cambia il significato normativo). NON valuta la comprensibilità del
testo e NON verifica che gli atti incollati dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-content-design"
ESSENZIALI = ("mandato", "pubblico")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("contenuto_di_partenza",)
ELEMENTI = {"titolo", "testo", "microcopy", "etichetta_azione", "messaggio_errore", "glossario", "struttura_contenuto",
            "tono", "altro"}
ARTEFATTI = {"testo_riscritto", "testo_nuovo", "microcopy", "glossario", "inventario_contenuti", "guida_di_stile", "altro"}
FONTI = {"linee_guida_contenuti", "atto_di_riferimento", "glossario_ente"}
NORM_RE = re.compile(r"\b(?:art\.?\s*\d|artt\.|articol[oi]\s+\d|d\.\s?lgs|dlgs|decreto\s+(?:legislativo|legge|del)|"
                     r"legge\s+(?:n\.|\d)|l\.\s*n\.|d\.?p\.?r\.|delibera\w*\s+(?:n\.|numero)\s*\d|regolamento\s+(?:n\.|\(ue\)))",
                     re.I)
FACT_RE = re.compile(r"€|\beur(?:o)?\b|\b\d{1,2}(?:°)?\s+(?:gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|"
                     r"settembre|ottobre|novembre|dicembre)\b|\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b|\b\d+\s*(?:giorni|mesi|anni)\b",
                     re.I)


def norm_check(path, text):
    """Riferimenti normativi solo nei campi di fonte, nei valori del brief e nella descrizione di una fonte."""
    if re.fullmatch(r"/brief/\w+/value", path) or re.fullmatch(r"/fonti_da_consultare\[\d+\]/descrizione", path) \
            or vc.is_topic_path(path):
        return None
    if NORM_RE.search(text):
        return ("riferimento normativo fuori posto: articoli, decreti e delibere si riportano solo come letti nell'atto "
                "incollato (testo_letto, riferimento_fonte, source_ref)")
    return None


def extra(doc, ctx, errs):
    for i, s in enumerate(doc["scelte"], 1):
        if not isinstance(s, dict) or s.get("origine") not in ("proposta", "adattamento_aigconsulting"):
            continue
        if isinstance(s.get("valore"), str) and FACT_RE.search(s["valore"]):
            errs.append(f"scelta {i}: date, importi e termini nel testo proposto solo se letti nell'atto incollato "
                        "(letto_in_fonte) o detti dall'utente (richiesta_utente): la skill non inventa requisiti")
    part = doc["brief"].get("contenuto_di_partenza", {})
    if part.get("status") == "MANCANTE" and isinstance(doc.get("artefatto"), dict) \
            and doc["artefatto"].get("tipo") == "testo_riscritto" and doc["artefatto"].get("prodotto") is True:
        errs.append("artefatto: un testo riscritto richiede il contenuto di partenza incollato (o NON_APPLICABILE se "
                    "l'utente dichiara di scrivere da zero)")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(norm_check,), extra=extra,
                              threshold_categories=("criteri_di_accessibilita",))


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_content_design.py", validate))
