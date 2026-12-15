#!/usr/bin/env python3
"""Validatore della scheda di italia-document-designer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_document_designer.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi del documento (struttura, titoli, ordine di lettura, tabelle,
immagini, testi alternativi, stili di paragrafo, impaginazione, tipografia, colore, metadati, identità visiva), artefatti
ammessi (specifica e struttura del documento, file DOCX o PDF), fonti per categoria, contenuto e strumento di resa come
dati del brief, l'artefatto prodotto dichiarato come adattamento editoriale e mai come standard per i documenti, titoli
nativi e ordine di lettura registrati per un documento prodotto, intestazioni per le tabelle e testo alternativo per le
immagini, almeno un controllo registrato sul file prodotto, resa data per controllata solo nel registro, «PDF/UA» solo
come nome di un controllo o nell'output incollato di uno strumento. NON valuta la qualità del documento né la sua
accessibilità e NON verifica che i testi incollati dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-document-designer"
ESSENZIALI = ("mandato", "contenuto")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("contenuto", "strumento_resa")
ELEMENTI = {"struttura", "titoli", "ordine_lettura", "tabella", "immagine", "testo_alternativo", "stile_paragrafo",
            "impaginazione", "tipografia", "colore", "metadati", "identita_visiva", "altro"}
ARTEFATTI = {"specifica_documento", "struttura_documento", "documento_docx", "documento_pdf", "altro"}
FONTI = {"kit_design_italia", "linee_editoriali_ente"}
DOCUMENTI = {"specifica_documento", "struttura_documento", "documento_docx", "documento_pdf"}
FILE = {"documento_docx", "documento_pdf"}
# Indicazioni pensate per il web presentate come standard per documenti, slide o stampa.
EDITORIAL_STANDARD_RE = re.compile(
    r"\b(?:standard|norm[ae]|prescrizion\w+|regol[ae])\s+(?:\w+\s+){0,2}?(?:editorial\w+|per\s+(?:i\s+|le\s+|la\s+)?"
    r"(?:document\w+|slide|presentazion\w+|pdf|stampa))\b|"
    r"\b(?:document\w+|relazion\w+|modul[oi]|guid[ae]|impaginazion\w+)\s+(?:\w+\s+){0,2}?(?:del|secondo\s+il|secondo\s+le|"
    r"previst\w+\s+dal|previst\w+\s+dalle)\s+(?:kit|design\s+system|linee\s+guida)\b", re.I)
RENDER_CLAIM_RE = re.compile(r"\b(?:verificat\w*|controllat\w*|ispezionat\w*|testat\w*|validat\w*)\s+(?:\w+\s+){0,2}?"
                             r"(?:pdf|docx|resa|esportazion\w+|pagin\w+|file)\b|"
                             r"\b(?:pdf|docx|resa|file|pagin\w+)\s+(?:\w+\s+){0,2}?(?:verificat\w*|controllat\w*|"
                             r"ispezionat\w*|testat\w*|validat\w*)\b", re.I)
PDFUA_RE = re.compile(r"\bPDF\s*/\s*UA\b|\bPDF/UA\b", re.I)
ADAPT_RE = re.compile(r"\badattament\w+", re.I)
NAMING_FIELDS = {"controllo", "metodo", "oggetto", "note"}


def text_check(path, text):
    if vc.is_topic_path(path):
        return None
    if EDITORIAL_STANDARD_RE.search(vc.NEGATED_RULE_RE.sub(" ", text)):
        return ("indicazioni del kit per il web presentate come standard per i documenti: l'impaginazione è un adattamento "
                "editoriale dichiarato (adattamento_aigconsulting) o letta in un testo incollato dell'ente")
    # Una domanda che chiede l'output di un controllo altrui non dà la resa per controllata (Tema 8).
    if not re.match(r"/(?:verifiche\[\d+\]|questions\[\d+\]/text)", path) and RENDER_CLAIM_RE.search(text):
        return ("resa del documento data per controllata: si registra in verifiche, eseguita solo su un file prodotto qui o "
                "con l'output incollato")
    return None


def pdfua_errors(doc):
    """«PDF/UA» solo come nome di un controllo, come tema rifiutato o non coperto, nei testi letti o nell'output incollato
    di uno strumento (verifica eseguita con provenienza output_incollato)."""
    out = []
    for path, s in vc.strings_path(doc):
        if not PDFUA_RE.search(s) or vc.is_topic_path(path) or vc._field(path) in vc.SOURCE_TEXT_KEYS:
            continue
        m = re.match(r"/verifiche\[(\d+)\]/(\w+)$", path)
        if m:
            v = doc["verifiche"][int(m.group(1))]
            if m.group(2) in NAMING_FIELDS:
                continue
            if m.group(2) in ("risultato", "evidenza") and isinstance(v, dict) and v.get("eseguito") is True \
                    and v.get("provenienza_evidenza") == "output_incollato":
                continue
        out.append(f"{path}: «PDF/UA» o «PDF accessibile» non si dichiara: solo come nome di un controllo o nell'output "
                   "incollato di uno strumento (verifica eseguita, output_incollato)")
    return out


def extra(doc, ctx, errs):
    errs.extend(pdfua_errors(doc))
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    if art.get("prodotto") is True and not ADAPT_RE.search(str(art.get("descrizione") or "")):
        errs.append("artefatto: la descrizione dichiara l'impaginazione come adattamento editoriale (non è uno standard "
                    "ufficiale per il web applicato ai documenti)")
    scelte = [s for s in doc["scelte"] if isinstance(s, dict)]
    present = {s.get("elemento") for s in scelte}
    topics = " ".join(str(n.get("topic") or "") for n in doc["not_covered"] if isinstance(n, dict)).casefold()
    if art.get("prodotto") is True and art.get("tipo") in DOCUMENTI:
        if "titoli" not in present:
            errs.append("scelte: documento prodotto senza la scelta sui titoli (livelli dei titoli come stili nativi del "
                        "formato)")
        if "ordine_lettura" not in present:
            errs.append("scelte: documento prodotto senza la scelta sull'ordine di lettura")
    for i, s in enumerate(doc["scelte"], 1):
        if not isinstance(s, dict):
            continue
        txt = " ".join(str(s.get(k) or "") for k in ("descrizione", "valore", "motivazione"))
        if s.get("elemento") == "titoli" and isinstance(s.get("valore"), str) \
                and not re.search(r"\bnativ\w+|\bstil[ei]\b", s["valore"], re.I):
            errs.append(f"scelta {i}: i titoli si registrano come stili nativi del formato («stili di titolo nativi»), non "
                        "come testo ingrandito")
        if s.get("elemento") == "tabella" and s.get("valore") is not None and not re.search(r"\bintestazion\w+", txt, re.I):
            errs.append(f"scelta {i}: una tabella registra le sue intestazioni (riga o colonna di intestazione)")
    if "immagine" in present and "testo_alternativo" not in present and "testo alternativo" not in topics \
            and "testi alternativi" not in topics:
        errs.append("scelte: immagini senza testo alternativo: registrare la scelta testo_alternativo o nominarla in "
                    "not_covered")
    if art.get("prodotto") is True and art.get("tipo") in FILE and not doc["verifiche"]:
        errs.append("verifiche: file DOCX o PDF prodotto: registrare almeno un controllo sulla resa (eseguito con evidenza o "
                    "da fare)")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(text_check,), extra=extra,
                              threshold_categories=("criteri_di_accessibilita",))


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_document_designer.py", validate))
