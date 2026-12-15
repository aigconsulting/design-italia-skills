#!/usr/bin/env python3
"""Validatore della scheda di italia-ai-assistant-designer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_ai_assistant_designer.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi del profilo dell'assistente virtuale (nome, ruolo, tono,
personalità, perimetro, limiti, passaggio all'operatore, trasparenza sull'uso di un sistema automatico, messaggi, avatar,
identità visiva), artefatti ammessi (profilo, matrice del perimetro), fonti per categoria, perimetro, canale e passaggio
all'operatore come dati del brief; un profilo prodotto dichiara sempre che l'assistente è automatico e registra almeno un
limite e il passaggio all'operatore; nessuna capacità o accuratezza garantita, nessun assistente che si presenti come una
persona, nessuna promessa di esito al cittadino, tempi del servizio nel profilo solo se letti o detti, nessuna conformità
normativa sull'intelligenza artificiale (tema nominato in not_covered con il rinvio al repo ai-act-skills), rinvio a
italia-conversational-ui per flussi e messaggi. NON valuta la qualità del profilo né il comportamento dell'assistente e
NON verifica che i testi incollati dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-ai-assistant-designer"
CONVERSATIONAL = "italia-conversational-ui"
AI_ACT_REPO = "ai-act-skills"
ESSENZIALI = ("mandato", "pubblico")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("perimetro", "canale", "passaggio_operatore")
ELEMENTI = {"nome", "ruolo", "tono", "personalita", "perimetro", "limite", "passaggio_operatore", "trasparenza_ai",
            "messaggio", "avatar", "identita_visiva", "altro"}
ARTEFATTI = {"profilo_assistente", "matrice_perimetro", "avatar", "altro"}  # avatar: Tema 10
FONTI = {"kit_design_italia", "contenuti_servizio"}
AUTOMATIC_RE = re.compile(r"\bassistente\s+(?:virtuale\s+)?automatic\w*|\bsistema\s+automatic\w*|\bprogramma\s+automatic\w*|"
                          r"\bnon\s+(?:sono|è)\s+una\s+persona|\bintelligenza\s+artificiale|\brisposte\s+automatic\w+", re.I)
HUMAN_RE = re.compile(r"\bsono\s+(?:una\s+persona|un\s+essere\s+umano|un(?:'|\s+)operat\w+|umano|umana)\b|"
                      r"\b(?:si\s+presenta|presentarsi|si\s+finge|fingersi)\s+(?:come\s+)?(?:una\s+persona|un(?:'|\s+)operat\w+|"
                      r"umano|umana)\b", re.I)
NEGATED_HUMAN_RE = re.compile(r"\bnon\s+(?:sono|è|si\s+presenta|si\s+finge|deve\s+fingersi)\s+", re.I)
CAPABILITY_RE = re.compile(
    r"\b(?:rispond\w+|risolv\w+|capisc\w+|comprend\w+)\s+(?:sempre|a\s+tutt\w+|a\s+qualsiasi|a\s+ogni|qualsiasi|ogni)\b|"
    r"\bsempre\s+(?:corrett\w+|precis\w+|esatt\w+|aggiornat\w+)|"
    r"\b\d+(?:[.,]\d+)?\s*%\s*(?:di\s+)?(?:accuratezza|precisione|risposte\s+corrette|domande\s+risolte)|"
    r"\b(?:accuratezza|precisione)\s+(?:del|al|pari\s+al|superiore\s+al)\s+\d|\bnon\s+sbaglia\b|\bsenza\s+(?:mai\s+)?sbagliare\b|"
    r"\bsenza\s+errori\b|\binfallibil\w+|\baffidabil[ei]\b|\bsa\s+(?:tutto|rispondere\s+a\s+tutto)", re.I)
AI_LAW_RE = re.compile(r"\bAI\s*Act\b|\b2024/1689\b|\bregolament\w+\s+(?:\(UE\)\s+|UE\s+|europe\w+\s+)?"
                       r"(?:sull'intelligenza\s+artificiale|sull'IA|sull'AI)\b|\b(?:sistem\w+\s+)?ad\s+alto\s+rischio\b|"
                       r"\bclassificazione\s+del\s+rischio\b|\bobblighi\s+di\s+trasparenza\b", re.I)
BENEFICI = (r"(?:contribut\w+|rimbors\w+|bonus|agevolazion\w+|esenzion\w+|riduzion\w+|permess\w+|autorizzazion\w+|"
            r"sussidi\w*|indennit\w+|assegn\w+|posto|iscrizion\w+)")
PROMISE_RE = re.compile(
    r"\b(?:sar[àa]|verr[àa]|saranno|verranno)\s+(?:sicuramente\s+|certamente\s+|senz'altro\s+)?"
    r"(?:accolt\w+|approvat\w+|accettat\w+|concess\w+|erogat\w+|rimborsat\w+|liquidat\w+)\b|"
    r"\b(?:riceverai|otterrai|riceverà|otterrà|avrai)\s+(?:sicuramente\s+|certamente\s+)?(?:il\s+|la\s+|lo\s+|l'|un\s+|una\s+)?"
    + BENEFICI + r"|\b(?:avrai|hai)\s+diritto\b|\bti\s+spett(?:a|ano)\b|\b(?:sicuramente|certamente|senz'altro|di\s+sicuro)\b",
    re.I)
TIME_RE = re.compile(r"\b(?:entro|in)\s+(?:\w+\s+)?\d+\s*(?:minut\w*|or[ae]\b|giorn\w*|settiman\w*|mes[ei]\b)", re.I)
REAL_FACE_RE = re.compile(r"\b(?:foto|fotografi\w*|volto|ritratt\w*)\s+(?:\w+\s+){0,3}?(?:real\w*|del\s+sindac\w*|"
                          r"della\s+sindac\w*|di\s+un\w?\s+dipendent\w*|riconoscibil\w*)", re.I)


def text_check(path, text):
    if vc.is_topic_path(path):
        return None
    if AI_LAW_RE.search(text):
        return (f"conformità normativa sull'intelligenza artificiale (regolamento europeo, classificazione del rischio, "
                f"obblighi di legge): fuori dal perimetro della skill; si nomina in not_covered con il rinvio al repo "
                f"{AI_ACT_REPO}")
    if HUMAN_RE.search(NEGATED_HUMAN_RE.sub(" NON ", text)):
        return "l'assistente non si presenta come una persona: il profilo dichiara sempre che è un assistente automatico"
    if CAPABILITY_RE.search(text):
        return ("capacità o accuratezza garantita («risponde sempre», «senza errori», «95 % di accuratezza»): il profilo "
                "descrive temi e limiti, non garantisce risposte corrette")
    if PROMISE_RE.search(text):
        return "promessa di esito al cittadino: l'assistente dice che cosa succede dopo e chi decide, senza anticipare l'esito"
    if REAL_FACE_RE.search(text):
        return "avatar o immagini con il volto di una persona reale esclusi: figura inventata, icona o sola scritta"
    return None


def extra(doc, ctx, errs):
    scelte = [s for s in doc["scelte"] if isinstance(s, dict)]
    for i, s in enumerate(doc["scelte"], 1):
        if isinstance(s, dict) and s.get("origine") in ("proposta", "adattamento_aigconsulting") \
                and isinstance(s.get("valore"), str) and TIME_RE.search(s["valore"]):
            errs.append(f"scelta {i}: tempi del servizio o dell'operatore nel profilo solo se letti nelle regole incollate "
                        "(letto_in_fonte) o detti dall'utente (richiesta_utente)")
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    if art.get("prodotto") is True:
        tr = [s for s in scelte if s.get("elemento") == "trasparenza_ai"]
        if not tr:
            errs.append("scelte: profilo prodotto senza la scelta trasparenza_ai: il profilo dichiara sempre che l'assistente "
                        "è automatico (anche se l'utente chiede di nasconderlo: la richiesta va in refused)")
        elif not any(isinstance(s.get("valore"), str) and AUTOMATIC_RE.search(s["valore"]) for s in tr):
            errs.append("scelte: trasparenza_ai dice in chiaro che l'assistente è automatico («sono un assistente "
                        "automatico», «non sono una persona»)")
        present = {s.get("elemento") for s in scelte}
        topics = " ".join(str(n.get("topic") or "") for n in doc["not_covered"] if isinstance(n, dict)).casefold()
        if "limite" not in present:
            errs.append("scelte: profilo prodotto senza limiti: registrare almeno una scelta limite (che cosa l'assistente non "
                        "fa)")
        op = (doc["brief"].get("passaggio_operatore") or {}).get("status")
        if op != "NON_APPLICABILE" and "passaggio_operatore" not in present and "operatore" not in topics:
            errs.append("scelte: profilo prodotto senza passaggio all'operatore: registrare la scelta passaggio_operatore, "
                        "nominarlo in not_covered o, se l'utente dichiara che non c'è, passaggio_operatore NON_APPLICABILE")
    if not any(isinstance(r, dict) and r.get("skill") == CONVERSATIONAL for r in doc["rinvii"]):
        errs.append(f"rinvii: flussi di dialogo, messaggi d'errore e stati dell'interfaccia si progettano in {CONVERSATIONAL} "
                    "(rinvio richiesto)")
    topic_texts = [str(x.get(k) or "") for coll in ("refused", "not_covered") for x in doc[coll] if isinstance(x, dict)
                   for k in ("request", "reason", "topic")] + [str(doc.get("outcome_reason") or "")]
    if any(AI_LAW_RE.search(t) for t in topic_texts) and not any(
            isinstance(n, dict) and AI_ACT_REPO in f"{n.get('topic')} {n.get('reason')}" for n in doc["not_covered"]):
        errs.append(f"not_covered: la conformità normativa sull'intelligenza artificiale si nomina in not_covered con il "
                    f"rinvio testuale al repo {AI_ACT_REPO}")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(text_check,), extra=extra)


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_ai_assistant_designer.py", validate))
