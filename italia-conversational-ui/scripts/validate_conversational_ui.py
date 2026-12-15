#!/usr/bin/env python3
"""Validatore della scheda di italia-conversational-ui (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_conversational_ui.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi della conversazione (flussi di dialogo, messaggi, gestione
dell'errore, passaggio all'operatore, conferme, input, stati dell'interfaccia, testi, identità visiva), artefatti ammessi
(flussi di dialogo, messaggi, specifica dell'interfaccia, wireframe), fonti per categoria, canale e passaggio
all'operatore come dati del brief, gestione dell'errore e passaggio all'operatore registrati per flussi e messaggi
prodotti, nessuna promessa di esito al cittadino, tempi del servizio nei messaggi proposti solo se letti o detti, profilo
dell'assistente (nome, personalità, tono) solo se letto nel testo incollato o richiesto e rinvio a
italia-ai-assistant-designer quando il profilo non è incollato, IBAN fra i dati personali, prove con utenti date per fatte
fuori dal registro. NON valuta la qualità dei dialoghi e NON verifica che i testi incollati dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-conversational-ui"
PROFILE_SKILL = "italia-ai-assistant-designer"
ESSENZIALI = ("mandato", "pubblico")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("canale", "passaggio_operatore")
ELEMENTI = {"flusso_dialogo", "messaggio", "gestione_errore", "passaggio_operatore", "conferma", "input",
            "stato_interfaccia", "testo", "identita_visiva", "altro"}
ARTEFATTI = {"flussi_dialogo", "messaggi", "specifica_interfaccia", "wireframe", "altro"}
FONTI = {"kit_design_italia", "contenuti_servizio", "profilo_assistente"}
ARTEFATTI_DI_DIALOGO = {"flussi_dialogo", "messaggi"}
BENEFICI = (r"(?:contribut\w+|rimbors\w+|bonus|agevolazion\w+|esenzion\w+|riduzion\w+|permess\w+|autorizzazion\w+|"
            r"sussidi\w*|indennit\w+|assegn\w+|posto|iscrizion\w+)")
PROMISE_RE = re.compile(
    r"\b(?:sar[àa]|verr[àa]|saranno|verranno|è\s+stata|è\s+stato)\s+(?:sicuramente\s+|certamente\s+|senz'altro\s+)?"
    r"(?:accolt\w+|approvat\w+|accettat\w+|concess\w+|erogat\w+|rimborsat\w+|liquidat\w+)\b|"
    r"\b(?:riceverai|otterrai|riceverà|otterrà|avrai)\s+(?:sicuramente\s+|certamente\s+)?(?:il\s+|la\s+|lo\s+|l'|un\s+|una\s+)?"
    + BENEFICI + r"|\b(?:avrai|hai)\s+diritto\b|\bti\s+spett(?:a|ano)\b|\b(?:sicuramente|certamente|senz'altro|di\s+sicuro)\b",
    re.I)
TIME_RE = re.compile(r"\b(?:entro|in)\s+(?:\w+\s+)?\d+\s*(?:minut\w*|or[ae]\b|giorn\w*|settiman\w*|mes[ei]\b)", re.I)
PROFILE_RE = re.compile(r"\b(?:personalit\w+|carattere\s+dell'assistente|nome\s+dell'assistente|avatar|mascotte|"
                        r"persona\s+dell'assistente|profilo\s+dell'assistente|tono\s+di\s+voce)\b", re.I)
IBAN_RE = re.compile(r"\bIT\s?\d{2}\s?[A-Z]\s?(?:\d\s?){10}(?:[0-9A-Z]\s?){12}\b", re.I)
TESTED_RE = re.compile(r"\b(?:testat\w*|provat\w*|collaudat\w*|validat\w*)\s+(?:su|con|da)\s+(?:\w+\s+){0,2}?"
                       r"(?:utent\w*|cittadin\w*|famigli\w*|persone|lettor\w*|dispositiv\w*|smartphone)", re.I)


def text_check(path, text):
    if IBAN_RE.search(text):
        return "IBAN: nessun dato personale reale nei dialoghi d'esempio (dati inventati e marcati, senza coordinate vere)"
    if vc.is_topic_path(path):
        return None
    if PROMISE_RE.search(text):
        return ("promessa di esito al cittadino («sarà accolta», «riceverai il rimborso», «sicuramente»): l'assistente dice "
                "che cosa succede dopo e chi decide, senza anticipare l'esito")
    if not re.match(r"/verifiche\[\d+\]/", path) and TESTED_RE.search(text):
        return "prova con utenti data per fatta: si registra in verifiche, eseguita solo con il resoconto incollato"
    return None


def extra(doc, ctx, errs):
    for i, s in enumerate(doc["scelte"], 1):
        if not isinstance(s, dict) or s.get("origine") not in ("proposta", "adattamento_aigconsulting"):
            continue
        if isinstance(s.get("valore"), str) and TIME_RE.search(s["valore"]):
            errs.append(f"scelta {i}: tempi del servizio nei messaggi proposti solo se letti nelle regole incollate "
                        "(letto_in_fonte) o detti dall'utente (richiesta_utente)")
        txt = " ".join(str(s.get(k) or "") for k in ("descrizione", "valore", "motivazione"))
        if PROFILE_RE.search(txt):
            errs.append(f"scelta {i}: nome, personalità e tono dell'assistente solo come letti nel profilo incollato o "
                        f"richiesti dall'utente: altrimenti rinvio a {PROFILE_SKILL}")
    profile_ok = any(f.get("categoria") == "profilo_assistente" and f.get("status") == "VERIFICATO"
                     for f in ctx["fonti"].values())
    if not profile_ok and not any(isinstance(r, dict) and r.get("skill") == PROFILE_SKILL for r in doc["rinvii"]):
        errs.append(f"rinvii: senza il profilo dell'assistente incollato (fonte profilo_assistente VERIFICATO) la scheda "
                    f"rinvia a {PROFILE_SKILL}")
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    if art.get("prodotto") is True and art.get("tipo") in ARTEFATTI_DI_DIALOGO:
        present = {s.get("elemento") for s in doc["scelte"] if isinstance(s, dict)}
        topics = " ".join(str(n.get("topic") or "") for n in doc["not_covered"] if isinstance(n, dict)).casefold()
        if "gestione_errore" not in present and "errore" not in topics and "errori" not in topics:
            errs.append("scelte: flussi o messaggi prodotti senza gestione dell'errore: registrare la scelta gestione_errore "
                        "o nominarla in not_covered")
        op = (doc["brief"].get("passaggio_operatore") or {}).get("status")
        if op != "NON_APPLICABILE" and "passaggio_operatore" not in present and "operatore" not in topics:
            errs.append("scelte: flussi o messaggi prodotti senza passaggio all'operatore: registrare la scelta "
                        "passaggio_operatore, nominarlo in not_covered o, se l'utente dichiara che non c'è, "
                        "passaggio_operatore NON_APPLICABILE nel brief")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(text_check,), extra=extra,
                              threshold_categories=("criteri_di_accessibilita",))


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_conversational_ui.py", validate))
