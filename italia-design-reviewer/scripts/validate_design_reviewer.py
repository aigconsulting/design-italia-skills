#!/usr/bin/env python3
"""Validatore della scheda di italia-design-reviewer (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_design_reviewer.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: il registro dei riscontri è il prodotto (le verifiche sono i riscontri);
ogni criterio si legge in un testo incollato o lo dichiara l'utente (mai proposto dalla skill); ogni riscontro nomina il
suo criterio («c1: …») e il punto dell'artefatto (pagina, slide, sezione, riga, componente…); un riscontro eseguito dice
«presente» o «assente» con ciò che si osserva, uno non eseguito è da confermare; riscontri eseguiti qui solo sull'artefatto
incollato; ogni criterio ha almeno un riscontro; nessun punteggio, nessun giudizio estetico, nessuna revisione «superata»,
«promossa» o «approvata». NON valuta la qualità dell'artefatto e NON verifica che i testi incollati dicano quanto
riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-design-reviewer"
ESSENZIALI = ("artefatto_in_revisione", "criteri_revisione")  # in ordine di priorità delle domande (SKILL)
BRIEF = vc.BRIEF_COMMON + ("artefatto_in_revisione", "criteri_revisione")
ELEMENTI = {"criterio", "perimetro", "correzione_proposta", "altro"}
ARTEFATTI = {"registro_riscontri", "piano_di_revisione", "altro"}
FONTI = {"artefatto_in_revisione", "criteri_revisione"}
RISCONTRO_RE = re.compile(r"^(presente|assente)\s*[:—–-]\s*\S", re.I)
CRITERIO_REF_RE = re.compile(r"^([\w.-]+):\s+\S")
LOCATOR_RE = re.compile(r"\b(?:pagin\w+|slide|schermat\w+|sezion\w+|rig[ah]\w*|paragraf\w+|component\w+|passo|passi|"
                        r"messaggi?\w*|tabell\w+|figur\w+|colonn\w+|camp[oi]|pulsant\w+|voc[ei]|titol\w+|intestazion\w+|"
                        r"piè|menu|modul\w+|riquadr\w+|blocc\w+|grafic\w+|legend\w+|ass[ei]|post|locandin\w+|punto|"
                        r"element\w+|ramo|rami|capitol\w+|didascali\w+|copertina|schema)\b|\d", re.I)
SCORE_RE = re.compile(r"\bpunteggi\w*|\bvot[oi]\b|\b\d+(?:[.,]\d+)?\s*/\s*(?:5|10|100)\b|\bstell[ae]\b|"
                      r"\b(?:valutazione|giudizio)\s+(?:complessiv\w+|final\w+|global\w+)|\bgravità\b|\bseverità\b", re.I)
AESTHETIC_RE = re.compile(r"\b(?:bell[oaie]|bellissim\w+|brutt\w+|modern[oaie]|elegant\w+|gradevol\w+|accattivant\w+|"
                          r"carin[oaie]|stilos\w+|antiquat\w+|vecchiott\w+|piacevol\w+|armonios\w+|d'impatto)\b", re.I)
PASSED_RE = re.compile(r"\brevisione\s+(?:superata|positiva|negativa|approvata|promossa|passata|riuscita|non\s+superata)|"
                       r"\b(?:promoss\w+|bocciat\w+|idone\w+)\b|\bvia\s+libera\b|\bapprovat\w+\s+(?:per|alla)\s+"
                       r"(?:la\s+)?(?:pubblicazione|consegna)|\bpront\w+\s+(?:per\s+la\s+pubblicazione|alla\s+consegna|"
                       r"da\s+pubblicare)", re.I)


def text_check(path, text):
    if vc.is_topic_path(path):
        return None
    if SCORE_RE.search(text):
        return ("punteggio, voto, gravità o giudizio complessivo: il registro elenca riscontri (presente, assente, da "
                "confermare) rispetto a criteri, senza punteggi")
    if AESTHETIC_RE.search(text):
        return ("giudizio estetico («bello», «moderno», «elegante»): i riscontri dicono che cosa si osserva rispetto a un "
                "criterio letto o dichiarato")
    if PASSED_RE.search(text):
        return ("revisione «superata», «promossa» o «approvata»: la skill registra riscontri, non dà il via libera alla "
                "pubblicazione")
    return None


def extra(doc, ctx, errs):
    crit = {s["id"]: s for s in doc["scelte"] if isinstance(s, dict) and s.get("elemento") == "criterio"
            and isinstance(s.get("id"), str)}
    for i, s in enumerate(doc["scelte"], 1):
        if isinstance(s, dict) and s.get("elemento") == "criterio" \
                and s.get("origine") not in ("letto_in_fonte", "richiesta_utente"):
            errs.append(f"scelta {i}: un criterio si legge in un testo incollato (letto_in_fonte) o lo dichiara l'utente "
                        "(richiesta_utente): la skill non propone criteri propri")
    art_ok = any(f.get("categoria") == "artefatto_in_revisione" and f.get("status") == "VERIFICATO"
                 for f in ctx["fonti"].values())
    covered = set()
    for i, v in enumerate(doc["verifiche"], 1):
        if not isinstance(v, dict):
            continue
        m = CRITERIO_REF_RE.match(str(v.get("controllo") or ""))
        cid = m.group(1) if m else None
        if cid not in crit:
            errs.append(f"verifica {i}: il riscontro nomina il suo criterio all'inizio del controllo («c1: …», con l'id di "
                        "una scelta criterio)")
        covered.add(cid)
        if isinstance(v.get("oggetto"), str) and not LOCATOR_RE.search(v["oggetto"]):
            errs.append(f"verifica {i}: l'oggetto indica il punto dell'artefatto (pagina, slide, sezione, riga, componente…)")
        if v.get("eseguito") is True:
            if not RISCONTRO_RE.match(str(v.get("risultato") or "")):
                errs.append(f"verifica {i}: un riscontro eseguito comincia con «presente:» o «assente:» seguito da ciò che si "
                            "osserva (da confermare: eseguito false)")
            if cid in crit and crit[cid].get("status") not in vc.KNOWN:
                errs.append(f"verifica {i}: riscontro eseguito su un criterio non noto ({crit[cid].get('status')}): resta da "
                            "confermare finché il criterio non è letto o dichiarato")
            if v.get("provenienza_evidenza") == "resa_prodotta" and not art_ok:
                errs.append(f"verifica {i}: riscontro eseguito qui su un artefatto non incollato: serve la fonte "
                            "artefatto_in_revisione VERIFICATO (testo, codice o descrizione puntuale incollati e datati), "
                            "altrimenti il riscontro resta da confermare (o output_incollato)")
    blocked = any(ctx["brief_status"].get(k) in vc.OPEN for k in ESSENZIALI)
    if not blocked:
        if not doc["verifiche"]:
            errs.append("verifiche: il registro dei riscontri è il prodotto della skill: almeno un riscontro (eseguito con "
                        "evidenza o da confermare)")
        for cid, s in crit.items():
            if cid not in covered:
                errs.append(f"scelte: il criterio {cid} non ha riscontri: registrarne almeno uno (anche da confermare)")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(text_check,), extra=extra)


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_design_reviewer.py", validate))
