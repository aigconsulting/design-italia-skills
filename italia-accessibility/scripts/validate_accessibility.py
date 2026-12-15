#!/usr/bin/env python3
"""Validatore della scheda di italia-accessibility (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_accessibility.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: il registro dei controlli è il prodotto principale (almeno un controllo
registrato nella scheda operativa), ogni controllo eseguito ha evidenza datata su un oggetto incollato o un output
incollato, la soglia si affianca al risultato solo se letta nel testo dei criteri incollato, il calcolo del contrasto si
riporta con il rapporto di scripts/show_contrast.py, lettori di schermo e prove con utenti solo con output incollato.
NON giudica la conformità né l'accessibilità dell'oggetto e NON verifica che i testi incollati dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-accessibility"
ESSENZIALI = ("mandato", "oggetto_del_controllo")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("oggetto_del_controllo", "criteri_di_riferimento")
ELEMENTI = {"alternativa_testuale", "struttura_titoli", "ordine_di_lettura", "etichetta", "focus", "contrasto", "lingua",
            "tabella", "altro"}
ARTEFATTI = {"registro_controlli", "piano_di_controllo", "altro"}
FONTI = {"criteri_di_riferimento", "linee_guida_nazionali", "documentazione_kit"}
SOGLIE = ("criteri_di_riferimento",)
PASTED_OBJECT_RE = re.compile(r"\bincollat\w*", re.I)


def extra(doc, ctx, errs):
    blocked = any(ctx["brief_status"].get(k) in vc.OPEN for k in ESSENZIALI)
    if not blocked and not doc["verifiche"]:
        errs.append("verifiche: il registro dei controlli è il prodotto della skill: almeno un controllo registrato "
                    "(eseguito con evidenza o da fare)")
    obj = doc["brief"].get("oggetto_del_controllo", {})
    pasted = isinstance(obj.get("note"), str) and PASTED_OBJECT_RE.search(obj["note"]) is not None
    for i, v in enumerate(doc["verifiche"], 1):
        if not isinstance(v, dict):
            continue
        if v.get("eseguito") is True and v.get("provenienza_evidenza") == "resa_prodotta" and not pasted:
            errs.append(f"verifica {i}: controllo eseguito qui su un oggetto non incollato: la nota di oggetto_del_controllo "
                        "dice che l'oggetto è incollato, altrimenti il controllo resta da fare (o output_incollato)")
        if v.get("eseguito") is True and "show_contrast" in str(v.get("metodo")) \
                and not vc.RATIO_RE.search(str(v.get("risultato"))):
            errs.append(f"verifica {i}: il risultato di show_contrast.py riporta il rapporto calcolato («N,NN:1»)")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, threshold_categories=SOGLIE, extra=extra)


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_accessibility.py", validate))
