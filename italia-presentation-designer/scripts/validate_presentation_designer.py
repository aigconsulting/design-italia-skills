#!/usr/bin/env python3
"""Validatore della scheda di italia-presentation-designer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_presentation_designer.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi della presentazione (storyboard, struttura, layout delle slide,
gerarchia, titoli, note del relatore, tipografia, colore, grafici, immagini, testi alternativi, identità visiva), artefatti
ammessi (storyboard, specifica delle slide, file PPTX o PDF), fonti per categoria, contenuto e modalità di fruizione come
dati del brief, l'artefatto prodotto dichiarato come adattamento e mai come standard per le slide, struttura, gerarchia e
note del relatore registrate per una presentazione prodotta, testo alternativo per grafici e immagini, almeno un controllo
sul file prodotto, leggibilità in proiezione solo come controllo registrato ed eseguito con il resoconto incollato.
NON valuta la qualità della presentazione né la sua accessibilità e NON verifica che i testi incollati dicano quanto
riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-presentation-designer"
ESSENZIALI = ("mandato", "contenuto")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("contenuto", "modalita_fruizione")
ELEMENTI = {"storyboard", "struttura", "layout_slide", "gerarchia", "titolo", "note_relatore", "tipografia", "colore",
            "grafico", "immagine", "testo_alternativo", "identita_visiva", "altro"}
ARTEFATTI = {"storyboard", "specifica_slide", "deck_pptx", "deck_pdf", "altro"}
FONTI = {"kit_design_italia", "modello_ente"}
PRESENTAZIONI = {"storyboard", "specifica_slide", "deck_pptx", "deck_pdf"}
FILE = {"deck_pptx", "deck_pdf"}
EDITORIAL_STANDARD_RE = re.compile(
    r"\b(?:standard|norm[ae]|prescrizion\w+|regol[ae])\s+(?:\w+\s+){0,2}?(?:editorial\w+|per\s+(?:i\s+|le\s+|la\s+)?"
    r"(?:document\w+|slide|presentazion\w+|pdf|stampa))\b|"
    r"\b(?:slide|presentazion\w+|deck|layout|master)\s+(?:\w+\s+){0,2}?(?:del|secondo\s+il|secondo\s+le|"
    r"previst\w+\s+dal|previst\w+\s+dalle)\s+(?:kit|design\s+system|linee\s+guida)\b", re.I)
PROJECTION_RE = re.compile(r"\bproiezion\w*|\bproiettor\w*|\bin\s+sala\b|\bfondo\s+(?:della\s+)?sala\b|\bschermo\s+grande\b",
                           re.I)
READABLE_CLAIM_RE = re.compile(r"\bleggibil\w+\s+(?:\w+\s+){0,3}?(?:proiezion\w*|proiettor\w*|sala|distanza)\b|"
                               r"\b(?:proiezion\w*|proiettor\w*|sala)\s+(?:\w+\s+){0,3}?leggibil\w+", re.I)
ADAPT_RE = re.compile(r"\badattament\w+", re.I)


def text_check(path, text):
    if vc.is_topic_path(path):
        return None
    if EDITORIAL_STANDARD_RE.search(vc.NEGATED_RULE_RE.sub(" ", text)):
        return ("indicazioni del kit per il web presentate come standard per le slide: la composizione è un adattamento "
                "dichiarato (adattamento_aigconsulting) o letta nel modello incollato dell'ente")
    if not re.match(r"/verifiche\[\d+\]/", path) and READABLE_CLAIM_RE.search(text):
        return ("leggibilità in proiezione data per fatta: si registra in verifiche, eseguita solo con il resoconto di una "
                "prova incollato")
    return None


def extra(doc, ctx, errs):
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    if art.get("prodotto") is True and not ADAPT_RE.search(str(art.get("descrizione") or "")):
        errs.append("artefatto: la descrizione dichiara la composizione delle slide come adattamento (non è uno standard "
                    "ufficiale per le presentazioni)")
    present = {s.get("elemento") for s in doc["scelte"] if isinstance(s, dict)}
    topics = " ".join(str(n.get("topic") or "") for n in doc["not_covered"] if isinstance(n, dict)).casefold()
    if art.get("prodotto") is True and art.get("tipo") in PRESENTAZIONI:
        if not present & {"struttura", "storyboard"}:
            errs.append("scelte: presentazione prodotta senza struttura né storyboard (sequenza delle slide e tesi di ciascuna)")
        if not present & {"gerarchia", "titolo"}:
            errs.append("scelte: presentazione prodotta senza gerarchia: registrare la scelta gerarchia o titolo")
        if "note_relatore" not in present and "note" not in topics:
            errs.append("scelte: presentazione prodotta senza note del relatore: registrare la scelta note_relatore o "
                        "nominarle in not_covered")
    if present & {"grafico", "immagine"} and "testo_alternativo" not in present and "testo alternativo" not in topics \
            and "testi alternativi" not in topics:
        errs.append("scelte: grafici o immagini senza testo alternativo: registrare la scelta testo_alternativo o nominarla "
                    "in not_covered")
    if art.get("prodotto") is True and art.get("tipo") in FILE and not doc["verifiche"]:
        errs.append("verifiche: file PPTX o PDF prodotto: registrare almeno un controllo sulla resa delle slide (eseguito con "
                    "evidenza o da fare)")
    for i, v in enumerate(doc["verifiche"], 1):
        if not isinstance(v, dict) or v.get("eseguito") is not True:
            continue
        txt = " ".join(str(v.get(k) or "") for k in ("controllo", "metodo", "oggetto"))
        if PROJECTION_RE.search(txt) and v.get("provenienza_evidenza") != "output_incollato":
            errs.append(f"verifica {i}: la leggibilità in proiezione si osserva in sala: eseguita solo con il resoconto della "
                        "prova incollato (output_incollato); una resa a schermo prodotta qui non è una proiezione")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(text_check,), extra=extra,
                              threshold_categories=("criteri_di_accessibilita",))


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_presentation_designer.py", validate))
