#!/usr/bin/env python3
"""Validatore della scheda di italia-visual-communication (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_visual_communication.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi della comunicazione visiva (claim, messaggi, gerarchia,
composizione, tipografia, colore, illustrazioni, icone, immagini, adattamento al canale, testo alternativo, identità
visiva), artefatti ammessi (locandina, post per i social, campagna, specifica visiva), fonti per categoria, contenuto e
canale come dati del brief, date, orari, luoghi e importi nei claim e nei messaggi solo se letti o detti, immagini solo se
fornite dall'utente con i diritti dichiarati, nessuna immagine di persone reali né dato personale, nessuna promessa di
esito al cittadino nei claim, nessuna presentazione del materiale come comunicazione ufficiale di un ente o di Designers
Italia, testo alternativo registrato per locandine, post e campagne prodotti. NON valuta l'efficacia della comunicazione né
la qualità grafica e NON verifica che i testi incollati dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-visual-communication"
ESSENZIALI = ("mandato", "contenuto")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("contenuto", "canale", "immagini_fornite")
ELEMENTI = {"claim", "messaggio", "gerarchia", "composizione", "tipografia", "colore", "illustrazione", "icona", "immagine",
            "formato_canale", "testo_alternativo", "identita_visiva", "altro"}
ARTEFATTI = {"locandina", "post_social", "campagna", "specifica_visiva", "altro"}
FONTI = {"kit_design_italia", "contenuti_iniziativa", "manuale_identita"}
VISIVI = {"locandina", "post_social", "campagna"}
BENEFICI = (r"(?:contribut\w+|rimbors\w+|bonus|agevolazion\w+|esenzion\w+|riduzion\w+|permess\w+|autorizzazion\w+|"
            r"sussidi\w*|indennit\w+|assegn\w+|posto|iscrizion\w+|premi\w*)")
PROMISE_RE = re.compile(
    r"\b(?:sar[àa]|verr[àa]|saranno|verranno)\s+(?:sicuramente\s+|certamente\s+|senz'altro\s+)?"
    r"(?:accolt\w+|approvat\w+|accettat\w+|concess\w+|erogat\w+|rimborsat\w+|liquidat\w+|risolt\w+)\b|"
    r"\b(?:riceverai|otterrai|riceverete|otterrete|avrai|avrete)\s+(?:sicuramente\s+|certamente\s+)?"
    r"(?:il\s+|la\s+|lo\s+|l'|un\s+|una\s+)?" + BENEFICI + r"|\b(?:avrai|hai|avete|avrete)\s+diritto\b|"
    r"\bti\s+spett(?:a|ano)\b|\b(?:sicuramente|certamente|senz'altro|di\s+sicuro)\b|"
    r"\b(?:senza|zero)\s+(?:code|attese|attesa)\b|\bin\s+pochi\s+(?:minuti|clic|click|secondi)\b", re.I)
OFFICIAL_RE = re.compile(r"\bufficial\w*", re.I)
NEGATED_OFFICIAL_RE = re.compile(r"\bnon\s+(?:è\s+|sono\s+|si\s+presenta\s+come\s+)?(?:\w+\s+){0,2}?ufficial\w*", re.I)
SIGNED_RE = re.compile(r"\b(?:a\s+cura\s+d\w*|promoss\w+\s+da\w*|firmat\w+\s+da\w*|in\s+collaborazione\s+con)\s+"
                       r"(?:Designers\s+Italia|AgID|Dipartimento|Ministero|Presidenza)", re.I)
PEOPLE_RE = re.compile(r"\b(?:fotografi\w*|foto|ritratt\w*|immagin\w*|volt[oi])\s+(?:\w+\s+){0,3}?"
                       r"(?:di\s+persone\s+real\w*|del\s+sindac\w*|della\s+sindac\w*|dell'assessor\w*|di\s+dipendent\w*|"
                       r"di\s+cittadin\w*|di\s+bambin\w*|di\s+minor\w*|riconoscibil\w*)|\bpersone\s+(?:real\w+|riconoscibil\w+)|"
                       r"\bvolti\s+real\w*", re.I)
NEGATED_PEOPLE_RE = re.compile(r"\b(?:senza|nessun[oa]?|niente|né|esclus\w*|assenza\s+di|non\s+(?:usa|contiene|mostra|ritrae|include))\s+"
                               r"(?:\w+\s+){0,2}?(?:fotografi\w*|foto|ritratt\w*|immagin\w*|volt[oi]|persone)"
                               r"(?:\s+\w+){0,4}", re.I)
FACT_RE = re.compile(r"\b\d{1,2}\s+(?:gennaio|febbraio|marzo|aprile|maggio|giugno|luglio|agosto|settembre|ottobre|novembre|"
                     r"dicembre)\b|\b\d{1,2}[/.]\d{1,2}(?:[/.]\d{2,4})?\b|\b(?:dalle|alle|ore)\s+\d{1,2}(?:[.:]\d{2})?\b|"
                     r"\d+(?:[.,]\d+)?\s*(?:€|euro\b)|€\s*\d|\b(?:via|piazza|viale|corso|largo)\s+(?-i:[A-ZÀ-Ü])", re.I)


def text_check(path, text):
    if vc.is_topic_path(path):
        return None
    if PROMISE_RE.search(text):
        return ("promessa di esito al cittadino nel claim o nel messaggio («riceverai il contributo», «sicuramente», "
                "«senza code»): la comunicazione dice che cosa fare e dove, senza anticipare l'esito")
    if OFFICIAL_RE.search(NEGATED_OFFICIAL_RE.sub(" ", text)) or SIGNED_RE.search(text):
        return ("il materiale non si presenta come comunicazione ufficiale di un ente o di Designers Italia (né «a cura di» "
                "o «promosso da» un'istituzione): è una proposta grafica")
    if PEOPLE_RE.search(NEGATED_PEOPLE_RE.sub(" ", text)):
        return ("immagini di persone reali o riconoscibili escluse: illustrazioni, icone o composizioni tipografiche, oppure "
                "persone inventate e non riconoscibili")
    return None


def extra(doc, ctx, errs):
    imm = (doc["brief"].get("immagini_fornite") or {}).get("status")
    for i, s in enumerate(doc["scelte"], 1):
        if not isinstance(s, dict):
            continue
        el, orig = s.get("elemento"), s.get("origine")
        if el in ("claim", "messaggio") and orig in ("proposta", "adattamento_aigconsulting") \
                and isinstance(s.get("valore"), str) and FACT_RE.search(s["valore"]):
            errs.append(f"scelta {i}: date, orari, luoghi e importi in un claim o in un messaggio solo come letti nel contenuto "
                        "incollato (letto_in_fonte) o detti dall'utente (richiesta_utente)")
        if el == "immagine":
            if orig != "richiesta_utente":
                errs.append(f"scelta {i}: un'immagine (fotografia o immagine esistente) si usa solo se fornita dall'utente "
                            "(richiesta_utente); la skill propone illustrazioni, icone o composizioni tipografiche")
            if imm not in vc.KNOWN:
                errs.append(f"scelta {i}: immagine senza immagini_fornite DICHIARATO o VERIFICATO nel brief (immagini fornite "
                            "con i diritti d'uso dichiarati dall'utente)")
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    if art.get("prodotto") is True and art.get("tipo") in VISIVI:
        present = {s.get("elemento") for s in doc["scelte"] if isinstance(s, dict)}
        topics = " ".join(str(n.get("topic") or "") for n in doc["not_covered"] if isinstance(n, dict)).casefold()
        if "testo_alternativo" not in present and "testo alternativo" not in topics:
            errs.append("scelte: locandina, post o campagna prodotti senza testo alternativo: registrare la scelta "
                        "testo_alternativo o nominarla in not_covered")
        if "claim" not in present and "messaggio" not in present:
            errs.append("scelte: locandina, post o campagna prodotti: registrare il claim o il messaggio principale")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(text_check,), extra=extra,
                              optional_categories={"manuale_identita": lambda d: vc.identity_authorized(d.get("brief"))})


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_visual_communication.py", validate))
