#!/usr/bin/env python3
"""Validatore della scheda di italia-ui-components (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_ui_components.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi dei componenti (componenti, varianti, stati interattivi,
proprietà, etichette, focus, comportamento da tastiera, messaggi, token, identità visiva), artefatti ammessi (specifica e
inventario dei componenti, codice), fonti per categoria, contesto d'uso e libreria tecnica come dati del brief, un
componente «del kit» (o «ufficiale», «di Bootstrap Italia») solo se letto in un testo incollato, datato e con la versione,
nessun artefatto presentato come componente o codice del kit, stati e focus o tastiera registrati per una specifica
prodotta, almeno un controllo registrato sul codice prodotto, prove con tastiera, lettori di schermo o utenti solo come
controlli registrati. NON valuta la qualità dei componenti né la loro accessibilità e NON verifica che i testi incollati
dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-ui-components"
ESSENZIALI = ("mandato", "contesto_uso")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("contesto_uso", "libreria_tecnica")
ELEMENTI = {"componente", "variante", "stato_interattivo", "proprieta", "etichetta", "focus", "comportamento_tastiera",
            "messaggio", "token", "identita_visiva", "altro"}
ARTEFATTI = {"specifica_componenti", "inventario_componenti", "codice", "altro"}
FONTI = {"kit_design_italia", "libreria_tecnica"}
# Fonti di documentazione: VERIFICATO solo con data (regola comune) e versione nel source_ref.
FONTI_CON_VERSIONE = ("kit_design_italia", "libreria_tecnica")
VERSION_REF_RE = re.compile(r"\bversion[ei]\s+\d+(?:\.\d+)*\b|\bv\.?\s?\d+(?:\.\d+)+\b", re.I)
KIT_CLAIM_RE = re.compile(
    r"\b(?:component\w*|variant\w*|codice|markup|class[ei]|pattern|element\w*)\s+(?:\w+\s+){0,3}?"
    r"(?:del\s+(?:ui[\s-]?)?kit\b|del\s+design\s+system\b|ufficial\w*|di\s+Designers\s+Italia\b|di\s+Bootstrap\s+Italia\b)",
    re.I)
TESTED_RE = re.compile(r"\b(?:testat\w*|provat\w*|collaudat\w*)\s+(?:su|con|da)\s+(?:\w+\s+){0,2}?"
                       r"(?:dispositiv\w*|smartphone|tablet|tastiera|lettor\w*|utent\w*|browser|NVDA|JAWS|VoiceOver)", re.I)


def tested_check(path, text):
    if re.match(r"/verifiche\[\d+\]/", path) or vc.is_topic_path(path):
        return None
    if TESTED_RE.search(text):
        return ("prova con tastiera, lettori di schermo, dispositivi o utenti data per fatta: si registra in verifiche, "
                "eseguita solo con evidenza datata")
    return None


def extra(doc, ctx, errs):
    by_id = ctx["fonti"]
    for i, f in enumerate(doc["fonti_da_consultare"], 1):
        if isinstance(f, dict) and f.get("categoria") in FONTI_CON_VERSIONE and f.get("status") == "VERIFICATO" \
                and not VERSION_REF_RE.search(str(f.get("source_ref") or "")):
            errs.append(f"fonte {i}: documentazione del kit o della libreria VERIFICATO solo con la versione nel source_ref "
                        "(«versione 1.4.0»): senza versione DA_CONFERMARE con nota")
    for i, s in enumerate(doc["scelte"], 1):
        if not isinstance(s, dict):
            continue
        txt = vc.strip_user_quotes(" ".join(str(s.get(k) or "") for k in ("descrizione", "valore", "motivazione", "note")))
        if KIT_CLAIM_RE.search(txt) and not (s.get("origine") == "letto_in_fonte" and s.get("status") == "VERIFICATO"):
            errs.append(f"scelta {i}: componente «del kit» (o «ufficiale», «di Bootstrap Italia») solo come letto_in_fonte "
                        "VERIFICATO in un testo incollato, datato e con versione; altrimenti adattamento o proposta")
        if s.get("origine") == "letto_in_fonte" and s.get("status") == "VERIFICATO":
            for fid in s.get("fonti_ids") or []:
                f = by_id.get(fid) or {}
                if f.get("categoria") in FONTI_CON_VERSIONE and not VERSION_REF_RE.search(str(f.get("source_ref") or "")):
                    errs.append(f"scelta {i}: letta in una documentazione senza versione: DA_CONFERMARE, non VERIFICATO")
                    break
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    if isinstance(art.get("descrizione"), str) and KIT_CLAIM_RE.search(art["descrizione"]):
        errs.append("artefatto: l'artefatto non si presenta come componente o codice del kit: l'origine di ogni componente "
                    "sta nelle scelte (letto_in_fonte con versione, adattamento o proposta)")
    if art.get("prodotto") is True and art.get("tipo") == "specifica_componenti":
        present = {s.get("elemento") for s in doc["scelte"] if isinstance(s, dict)}
        topics = " ".join(str(n.get("topic") or "") for n in doc["not_covered"] if isinstance(n, dict)).casefold()
        if "stato_interattivo" not in present and "stati" not in topics:
            errs.append("scelte: specifica prodotta senza stati interattivi: registrare la scelta stato_interattivo o "
                        "nominare gli stati in not_covered")
        if not present & {"focus", "comportamento_tastiera"} and not re.search(r"tastiera|focus", topics):
            errs.append("scelte: specifica prodotta senza focus né comportamento da tastiera: registrare la scelta o "
                        "nominarla in not_covered")
    if art.get("tipo") == "codice" and art.get("prodotto") is True and not doc["verifiche"]:
        errs.append("verifiche: codice prodotto: registrare almeno un controllo sul codice (eseguito con evidenza o da fare)")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(tested_check,), extra=extra,
                              threshold_categories=("criteri_di_accessibilita",),
                              optional_categories={"libreria_tecnica": vc.brief_said("libreria_tecnica")})


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_ui_components.py", validate))
