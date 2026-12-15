#!/usr/bin/env python3
"""Validatore della scheda di italia-responsive-design (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_responsive_design.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi del layout (breakpoint, griglie, spaziature, ordine dei
contenuti, navigazione, tabelle, immagini, tipografia, interazioni tattili, comportamento dei componenti), artefatti
ammessi (matrice dei viewport, regole di layout, wireframe, codice), fonti per categoria, dispositivi previsti e libreria
tecnica come dati del brief, misure lette riportate solo come scritte nel testo letto, almeno un breakpoint nelle matrici
e regole prodotte, prove su dispositivi reali solo come resoconto incollato (una resa prodotta qui è una larghezza
simulata), rese su dispositivi date per fatte fuori dal registro, e almeno un controllo registrato sul codice prodotto.
NON valuta la qualità del layout né la sua accessibilità e NON verifica che i testi incollati dicano quanto riportato.
"""
import pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-responsive-design"
ESSENZIALI = ("mandato", "dispositivi_previsti")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("dispositivi_previsti", "libreria_tecnica")
ELEMENTI = {"breakpoint", "griglia", "spaziatura", "ordine_contenuti", "navigazione", "tabella", "immagine", "tipografia",
            "interazione_tattile", "comportamento_componente", "altro"}
ARTEFATTI = {"matrice_viewport", "regole_layout", "wireframe", "codice", "altro"}
FONTI = {"kit_design_italia", "libreria_tecnica"}
MEASURE_TOKEN_RE = re.compile(r"\d+(?:[.,]\d+)?\s*(?:px|rem|em|pt|mm|dp|sp|vw|vh|%)(?![\w])", re.I)
DEVICE_RE = re.compile(r"\b(?:dispositiv\w+\s+real\w*|smartphone|tablet|iphone|ipad|telefon\w+|cellular\w+|android|"
                       r"tastiera\s+virtuale|orientament\w+|zoom\s+del\s+dispositivo)\b", re.I)
RENDER_CLAIM_RE = re.compile(
    r"\b(?:testat\w*|provat\w*|collaudat\w*|verificat\w*)\s+(?:su|con|da)\s+(?:\w+\s+){0,2}?"
    r"(?:dispositiv\w*|smartphone|tablet|iphone|ipad|android|telefon\w*|browser|utent\w*)|"
    r"\bfunzion\w*\s+(?:bene\s+)?su\s+(?:tutt\w+\s+|ogni\s+|qualsiasi\s+)(?:\w+\s+)?(?:dispositiv\w*|schermi?|smartphone|"
    r"tablet|browser)|\bsi\s+vede\s+bene\s+su\b", re.I)


def render_check(path, text):
    if re.match(r"/verifiche\[\d+\]/", path) or vc.is_topic_path(path):
        return None
    if RENDER_CLAIM_RE.search(text):
        return ("resa su dispositivi data per fatta: si registra in verifiche (larghezza simulata in una resa prodotta, "
                "dispositivo reale solo con il resoconto incollato)")
    return None


def _measures(s):
    return {re.sub(r"\s+", "", m).replace(",", ".").casefold() for m in MEASURE_TOKEN_RE.findall(s or "")}


def extra(doc, ctx, errs):
    for i, s in enumerate(doc["scelte"], 1):
        if not isinstance(s, dict) or s.get("origine") != "letto_in_fonte" or s.get("status") != "VERIFICATO":
            continue
        extra_m = _measures(s.get("valore")) - _measures(s.get("testo_letto"))
        if extra_m:
            errs.append(f"scelta {i}: misure lette ({', '.join(sorted(extra_m))}) non scritte nel testo_letto: una misura "
                        "letta si riporta come scritta; le altre sono proposta o adattamento_aigconsulting")
    for i, v in enumerate(doc["verifiche"], 1):
        if isinstance(v, dict) and v.get("eseguito") is True and v.get("provenienza_evidenza") == "resa_prodotta" \
                and DEVICE_RE.search(" ".join(str(v.get(k) or "") for k in ("controllo", "metodo"))):
            errs.append(f"verifica {i}: prova su un dispositivo reale (smartphone, tablet, tastiera virtuale, orientamento): "
                        "eseguita solo con il resoconto incollato (output_incollato); una resa prodotta qui è una larghezza "
                        "simulata e lo dice nel metodo")
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    if art.get("prodotto") is True and art.get("tipo") in ("matrice_viewport", "regole_layout") \
            and not any(isinstance(s, dict) and s.get("elemento") == "breakpoint" for s in doc["scelte"]):
        errs.append("scelte: matrice o regole di layout prodotte senza breakpoint: registrare almeno una scelta breakpoint "
                    "(letta, richiesta o proposta)")
    if art.get("tipo") == "codice" and art.get("prodotto") is True and not doc["verifiche"]:
        errs.append("verifiche: codice prodotto: registrare almeno un controllo sul codice (eseguito con evidenza o da fare)")
    return ()


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(render_check,), extra=extra,
                              threshold_categories=("criteri_di_accessibilita",),
                              optional_categories={"libreria_tecnica": vc.brief_said("libreria_tecnica")})


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_responsive_design.py", validate))
