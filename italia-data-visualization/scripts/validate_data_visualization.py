#!/usr/bin/env python3
"""Validatore della scheda di italia-data-visualization (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_data_visualization.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: elementi del grafico (dati, calcoli, tipo di grafico, assi, unità di
misura, fonte dei dati, etichette, legenda, colori, titolo, alternativa testuale, identità visiva), artefatti ammessi
(grafico SVG o PNG, specifica, tabella dei dati, codice del grafico), fonti per categoria, dati e obiettivo del grafico come
dati del brief, ogni dato letto in un testo incollato o detto dall'utente con i numeri come scritti, dati d'esempio solo
se marcati come inventati (e allora la scheda non è COMPLETO), medie e percentuali solo come calcolo mostrato
(«espressione = risultato») sui numeri dei dati e con l'aritmetica che torna, nessun numero nelle scelte del progettista
che non venga dai dati o da un calcolo, nessuna conclusione statistica, tipo di grafico motivato in modo neutro, assi,
unità e fonte registrati per un grafico prodotto, colori in esadecimale con il calcolo del contrasto registrato
(scripts/show_contrast.py) e rinvio a italia-accessibility per il confronto con un criterio. NON valuta la qualità del
grafico, NON verifica che i dati siano veri né che i testi incollati dicano quanto riportato.
"""
import ast, decimal, operator, pathlib, re, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import validator_common as vc

SELF = "italia-data-visualization"
ACCESSIBILITY = "italia-accessibility"
ESSENZIALI = ("mandato", "dati")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("dati", "obiettivo_grafico")
ELEMENTI = {"dato", "calcolo", "tipo_grafico", "asse", "unita_misura", "fonte_dati", "etichetta", "legenda", "colore",
            "titolo", "alternativa_testuale", "identita_visiva", "altro"}
ARTEFATTI = {"grafico_svg", "grafico_png", "specifica_grafico", "tabella_dati", "codice_grafico", "altro"}
FONTI = {"kit_design_italia", "dati"}
GRAFICI = {"grafico_svg", "grafico_png", "specifica_grafico", "codice_grafico"}
FILE = {"grafico_svg", "grafico_png", "codice_grafico"}
NUM_RE = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)*")
DATA_NUM_RE = re.compile(r"\d+(?:[.,]\d+)*\s*(?:%|per\s*cento\b|€|euro\b|milion\w*|miliard\w*|mila\b)|€\s*\d", re.I)
INVENTED_RE = re.compile(r"\binventat\w*", re.I)
HEX_RE = re.compile(r"#[0-9A-Fa-f]{6}\b|#[0-9A-Fa-f]{3}\b")
CONTRAST_RE = re.compile(r"\bcontrast\w*", re.I)
# Conclusioni statistiche: la skill mostra i dati e l'aritmetica, non trae conclusioni.
STAT_RE = re.compile(r"\bstatisticamente\b|\bsignificativ\w+|\bcorrela(?:zion|t)\w*|\bregression\w+|"
                     r"\bintervall\w+\s+di\s+confidenza|\bmargine\s+di\s+errore|\bdeviazione\s+standard|"
                     r"\bcampione\s+rappresentativ\w+|\bprevision\w+|\bproiezion\w+|\bdimostr\w+|\bcausal\w+|"
                     r"\btendenz\w+|\btrend\b|\bstima\b|\bstimat\w+", re.I)
NOT_NEUTRAL_RE = re.compile(r"\bmigliore\b|\bottimal\w+|\bpiù\s+efficace|\bgiust[oa]\b|\bcorrett[oa]\b|\bsempre\b|"
                            r"\bunic[oa]\s+(?:modo|scelta|tipo)", re.I)
OPS = {ast.Add: operator.add, ast.Sub: operator.sub, ast.Mult: operator.mul, ast.Div: operator.truediv}


def norm(n):
    """Numero in forma canonica: «1.240», «1240» e «1240,0» danno «1240»; «40,0» dà «40»."""
    n = n.strip(".,")
    if "," in n:
        n = n.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"\d{1,3}(?:\.\d{3})+", n):
        n = n.replace(".", "")
    try:
        return format(decimal.Decimal(n).normalize(), "f")
    except decimal.InvalidOperation:
        return n


def numbers(text):
    return {norm(m) for m in NUM_RE.findall(text or "")}


def _eval(node):
    if isinstance(node, ast.Expression):
        return _eval(node.body)
    if isinstance(node, ast.BinOp) and type(node.op) in OPS:
        return OPS[type(node.op)](_eval(node.left), _eval(node.right))
    if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)):
        return decimal.Decimal(str(node.value))
    raise ValueError("espressione non ammessa")


def check_calcolo(valore, data_numbers):
    """Restituisce (errore o None, numeri del risultato). Forma: «espressione = risultato [unità]»."""
    if "=" not in valore:
        return "il calcolo si scrive come «espressione = risultato» (ad esempio «1.115 / 1.240 × 100 = 89,9 %»)", set()
    left, right = valore.rsplit("=", 1)
    res = NUM_RE.search(right)
    if not res or not re.fullmatch(r"[\d.,\s()+\-*/×÷:x]+", left):
        return "il calcolo si scrive come «espressione = risultato» con soli numeri e operazioni a sinistra", set()
    operands = [norm(m) for m in NUM_RE.findall(left)]
    from_data = [o for o in operands if o in data_numbers]
    others = [o for o in operands if o not in data_numbers and o not in ("100", str(len(from_data)))]
    if not from_data or others:
        return ("il calcolo usa i numeri dei dati registrati (più 100 per una percentuale o il numero dei termini per una "
                "media): nessun numero che non venga dai dati"), set()
    expr = NUM_RE.sub(lambda m: norm(m.group(0)), left).replace("×", "*").replace("x", "*").replace("÷", "/") \
        .replace(":", "/")
    try:
        got = _eval(ast.parse(expr.strip(), mode="eval"))
    except (ValueError, SyntaxError, ZeroDivisionError, decimal.InvalidOperation):
        return "il calcolo non si legge come espressione aritmetica", set()
    shown = decimal.Decimal(norm(res.group(0)))
    places = -shown.as_tuple().exponent if shown.as_tuple().exponent < 0 else 0
    if abs(got - shown) > decimal.Decimal(1).scaleb(-places) / 2 + decimal.Decimal("1e-9"):
        return f"l'aritmetica mostrata non torna (l'espressione dà {got:.6f})", set()
    return None, {norm(res.group(0))}


def text_check(path, text):
    if vc.is_topic_path(path):
        return None
    if STAT_RE.search(text):
        return ("conclusione statistica (significatività, correlazione, tendenza, previsione, causa): il grafico mostra i dati "
                "e l'aritmetica sui dati, senza trarne conclusioni")
    return None


def extra(doc, ctx, errs):
    blockers = []
    dati = doc["brief"].get("dati") or {}
    if dati.get("status") == "PROPOSTA" and not INVENTED_RE.search(str(dati.get("note") or "")):
        errs.append("brief.dati: i dati non si propongono: si leggono in un testo incollato o li dice l'utente; PROPOSTA "
                    "solo per dati d'esempio dichiarati inventati nella nota")
    scelte = [(i, s) for i, s in enumerate(doc["scelte"], 1) if isinstance(s, dict)]
    data_numbers = set()
    for i, s in scelte:
        if s.get("elemento") != "dato":
            continue
        orig, val = s.get("origine"), s.get("valore") if isinstance(s.get("valore"), str) else ""
        data_numbers |= numbers(val)
        if orig == "adattamento_aigconsulting":
            errs.append(f"scelta {i}: un dato non è un adattamento: si legge in un testo incollato (letto_in_fonte) o lo dice "
                        "l'utente (richiesta_utente)")
        elif orig == "proposta":
            if INVENTED_RE.search(val + " " + str(s.get("descrizione") or "")):
                blockers.append("dati d'esempio inventati")
            else:
                errs.append(f"scelta {i}: nessun numero inventato o a memoria: un dato si legge in un testo incollato o lo dice "
                            "l'utente; un dato d'esempio si marca come inventato nel valore")
        elif orig == "letto_in_fonte" and val and not numbers(val) <= numbers(s.get("testo_letto")):
            errs.append(f"scelta {i}: il dato riporta i numeri come letti in testo_letto (nessun arrotondamento o semplificazione "
                        "che ne cambi il valore)")
        elif orig == "richiesta_utente" and val and not numbers(val) <= numbers(s.get("note")):
            errs.append(f"scelta {i}: il dato riporta i numeri come detti dall'utente (la nota cita il messaggio con i numeri)")
    shown = set(data_numbers)
    for i, s in scelte:
        if s.get("elemento") != "calcolo":
            continue
        if s.get("origine") in ("adattamento_aigconsulting", "letto_in_fonte"):
            errs.append(f"scelta {i}: un calcolo è aritmetica mostrata sui dati (proposta o richiesta_utente); un valore già "
                        "calcolato nella fonte si registra come dato letto")
        if isinstance(s.get("valore"), str):
            err, res = check_calcolo(s["valore"], data_numbers)
            if err:
                errs.append(f"scelta {i}: {err}")
            shown |= res
    for i, s in scelte:
        if s.get("elemento") in ("dato", "calcolo") or s.get("origine") not in ("proposta", "adattamento_aigconsulting"):
            continue
        txt = " ".join(str(s.get(k) or "") for k in ("descrizione", "valore"))
        found = set()
        for m in DATA_NUM_RE.finditer(txt):
            found |= numbers(m.group(0))
        if found and not found <= shown:
            errs.append(f"scelta {i}: numero mostrato che non viene da un dato registrato o da un calcolo mostrato: nessun "
                        "numero inventato")
        if re.search(r"\bmedi[ae]\b|\bpercentual\w+", txt, re.I) and NUM_RE.search(txt) and not numbers(txt) & shown:
            errs.append(f"scelta {i}: medie e percentuali solo come calcolo mostrato (elemento calcolo)")
        if s.get("elemento") == "tipo_grafico" and NOT_NEUTRAL_RE.search(str(s.get("motivazione") or "")):
            errs.append(f"scelta {i}: tipo di grafico motivato in modo neutro (che cosa permette di confrontare), senza «il "
                        "migliore», «corretto», «sempre»")
        if s.get("elemento") == "colore" and isinstance(s.get("valore"), str) and not HEX_RE.search(s["valore"]):
            errs.append(f"scelta {i}: un colore si scrive come esadecimale (#RRGGBB) per poterne calcolare il contrasto")
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    present = {s.get("elemento") for _, s in scelte}
    if art.get("prodotto") is True:
        need = ("tipo_grafico", "asse", "unita_misura", "fonte_dati") if art.get("tipo") in GRAFICI else \
            ("unita_misura", "fonte_dati") if art.get("tipo") == "tabella_dati" else ()
        miss = [e for e in need if e not in present]
        if miss:
            errs.append("scelte: grafico prodotto senza " + ", ".join(miss) + " (assi, unità e fonte sono obbligatori; il tipo "
                        "di grafico si motiva)")
    if art.get("prodotto") is True and art.get("tipo") in FILE and not doc["verifiche"]:
        errs.append("verifiche: file o codice del grafico prodotto: registrare almeno un controllo (eseguito con evidenza o "
                    "da fare)")
    colori = [s for _, s in scelte if s.get("elemento") == "colore"]
    contrast = [v for v in doc["verifiche"] if isinstance(v, dict) and CONTRAST_RE.search(str(v.get("controllo")))]
    if len(colori) >= 2 and not contrast:
        errs.append("verifiche: con due o più colori registrare il calcolo del contrasto delle coppie usate (eseguito con "
                    "scripts/show_contrast.py o come controllo da fare)")
    for i, v in enumerate(doc["verifiche"], 1):
        if isinstance(v, dict) and v.get("eseguito") is True and "show_contrast" in str(v.get("metodo")) \
                and not vc.RATIO_RE.search(str(v.get("risultato"))):
            errs.append(f"verifica {i}: il risultato di show_contrast.py riporta il rapporto calcolato («N,NN:1»)")
    if contrast and not any(isinstance(r, dict) and r.get("skill") == ACCESSIBILITY for r in doc["rinvii"]):
        errs.append(f"rinvii: con un controllo del contrasto la soglia si confronta solo in {ACCESSIBILITY} (rinvio "
                    "richiesto; la scheda non affianca soglie)")
    return blockers


def validate(doc):
    """Restituisce l'elenco degli errori (vuoto = scheda valida)."""
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(text_check,), extra=extra,
                              threshold_categories=("criteri_di_accessibilita",),
                              brief_proposals=("dati",))


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_data_visualization.py", validate))
