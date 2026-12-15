#!/usr/bin/env python3
"""Validatore della scheda di italia-app-designer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_app_designer.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi dell'app (flussi, schermate, navigazione, stati vuoto,
caricamento, errore e successo, azioni, componenti, testi, identità visiva), artefatti ammessi (flussi, mappa delle
schermate, wireframe, specifica degli stati, prototipo), fonti per categoria, compiti principali e piattaforme come dati
del brief, gli stati vuoto, caricamento ed errore registrati per ogni artefatto di flusso prodotto (o nominati fra i temi
non coperti), regole di piattaforma (iOS, Android) solo come lette nel testo incollato o richieste dall'utente,
dichiarazioni di usabilità e prove con utenti o su dispositivi solo come controlli registrati, e almeno un controllo sul
prototipo prodotto. NON valuta la qualità dell'app né la sua usabilità o accessibilità e NON verifica che i testi
incollati dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-app-designer"
ESSENZIALI = ("mandato", "pubblico")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("compiti_principali", "piattaforme")
ELEMENTI = {"flusso", "schermata", "navigazione", "stato_vuoto", "stato_caricamento", "stato_errore", "stato_successo",
            "azione", "componente", "testo", "identita_visiva", "altro"}
ARTEFATTI = {"flussi", "mappa_schermate", "wireframe", "specifica_stati", "prototipo", "altro"}
FONTI = {"kit_design_italia", "linee_guida_piattaforma", "contenuti_servizio"}
# Artefatti che descrivono un flusso: devono portare con sé gli stati vuoto, caricamento ed errore.
ARTEFATTI_DI_FLUSSO = {"flussi", "mappa_schermate", "wireframe", "specifica_stati", "prototipo"}
STATI_RICHIESTI = {"stato_vuoto": "stato vuoto", "stato_caricamento": "caricamento", "stato_errore": "errore"}
PLATFORM_RE = re.compile(
    r"\b(?:human\s+interface\s+guidelines|HIG\b|material\s+(?:design|you)\b|"
    r"(?:linee\s+guida|convenzion\w+|regol\w+|norm\w+|standard|requisit\w+)\s+(?:di\s+|della\s+piattaforma\s+|del\s+sistema\s+)?"
    r"(?:apple|google|ios|ipados|android))", re.I)
USABILITY_RE = re.compile(r"\b(?:usabil[ei]\b|intuitiv\w*|facil[ei]\s+da\s+usare|semplic[ei]\s+da\s+usare|"
                          r"user[\s-]?friendly|a\s+prova\s+di\s+(?:utente|errore))", re.I)
TESTED_RE = re.compile(r"\b(?:testat\w*|provat\w*|collaudat\w*|validat\w*)\s+(?:su|con|da)\s+(?:\w+\s+){0,2}?"
                       r"(?:dispositiv\w*|smartphone|tablet|iphone|android|tastiera|lettor\w*|utent\w*|cittadin\w*|"
                       r"persone|operator\w*)", re.I)


def claim_check(path, text):
    """Usabilità e prove date per fatte: ammesse solo nel registro delle verifiche e come nome di un tema."""
    if re.match(r"/verifiche\[\d+\]/", path) or vc.is_topic_path(path):
        return None
    if USABILITY_RE.search(text):
        return ("dichiarazione di usabilità («usabile», «intuitiva», «facile da usare») senza prova: si registra come "
                "controllo in verifiche, eseguito solo con il resoconto incollato")
    if TESTED_RE.search(text):
        return ("prova con utenti o su dispositivi data per fatta: si registra in verifiche, eseguita solo con evidenza "
                "datata")
    return None


def extra(doc, ctx, errs):
    for i, s in enumerate(doc["scelte"], 1):
        if not isinstance(s, dict) or s.get("origine") in ("letto_in_fonte", "richiesta_utente"):
            continue
        txt = " ".join(str(s.get(k) or "") for k in ("descrizione", "valore", "motivazione", "note"))
        if PLATFORM_RE.search(vc.strip_user_quotes(txt)):
            errs.append(f"scelta {i}: regola di piattaforma (iOS, Android, linee guida dei produttori) solo come letta nel "
                        "testo incollato (letto_in_fonte) o richiesta dall'utente: proposta dalla skill non è ufficiale")
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    if isinstance(art.get("descrizione"), str) and PLATFORM_RE.search(art["descrizione"]):
        errs.append("artefatto: l'artefatto non si presenta come conforme a linee guida di piattaforma: le regole lette "
                    "stanno nelle scelte letto_in_fonte")
    if art.get("prodotto") is True and art.get("tipo") in ARTEFATTI_DI_FLUSSO:
        present = {s.get("elemento") for s in doc["scelte"] if isinstance(s, dict)}
        topics = " ".join(str(n.get("topic") or "") for n in doc["not_covered"] if isinstance(n, dict)).casefold()
        for key, name in STATI_RICHIESTI.items():
            if key not in present and name not in topics:
                errs.append(f"scelte: artefatto di flusso prodotto senza {name}: registrare la scelta {key} (con il percorso "
                            "di recupero) o nominare lo stato in not_covered")
    if art.get("tipo") == "prototipo" and art.get("prodotto") is True and not doc["verifiche"]:
        errs.append("verifiche: prototipo prodotto: registrare almeno un controllo (eseguito con evidenza o da fare)")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(claim_check,), extra=extra,
                              threshold_categories=("criteri_di_accessibilita",))


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_app_designer.py", validate))
