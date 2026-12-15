#!/usr/bin/env python3
"""Validatore della scheda di italia-design-orchestrator (solo libreria standard).

Uso (dalla cartella della skill): python3 scripts/validate_design_orchestrator.py scheda.json

Controlla, con le regole comuni di validator_common.py (modello adattato a 3 parti: brief, registro delle scelte, registro
delle verifiche), le regole proprie della skill: l'artefatto è solo il piano di composizione (la skill non produce
artefatti di design propri); la sezione `piano` elenca i passi in ordine, ciascuno con una skill del catalogo (nome
presente in index.json; da una copia isolata della skill, l'elenco del modulo comune), che cosa produce, le dipendenze e i
prerequisiti, cioè i dati essenziali di quella skill con il loro stato; un passo è pronto solo se tutti i suoi essenziali
sono noti (VERIFICATO o DICHIARATO); ogni passo ha la sua scelta di selezione motivata; domande anche sui prerequisiti
aperti («p2.dati»); nessuna skill fuori dal catalogo se non come rinvio testuale in not_covered; nessuna promessa di ciò
che le skill del catalogo rifiutano (punteggi, revisioni approvate, conclusioni statistiche, assistenti presentati come
persone, comunicazione ufficiale, prove date per fatte). NON valuta la bontà del piano e NON esegue le skill.
"""
import json, pathlib, re, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validator_common as vc

SELF = "italia-design-orchestrator"
ESSENZIALI = ("mandato", "formato")  # in ordine di priorità delle domande (SKILL, «Dati essenziali»)
BRIEF = vc.BRIEF_COMMON + ("materiali_forniti",)
ELEMENTI = {"selezione_skill", "ordine_passi", "perimetro", "altro"}
ARTEFATTI = {"piano_di_composizione"}
FONTI = {"materiali_progetto"}
# Dati essenziali delle skill del catalogo, in ordine di priorità, come scritti nelle loro SKILL e nei loro validatori
# (il test della skill li confronta con i validatori quando gira nel repo).
ESSENZIALI_SKILL = {
    "italia-accessibility": ("mandato", "oggetto_del_controllo"),
    "italia-ai-assistant-designer": ("mandato", "pubblico"),
    "italia-app-designer": ("mandato", "pubblico"),
    "italia-content-design": ("mandato", "pubblico"),
    "italia-conversational-ui": ("mandato", "pubblico"),
    "italia-data-visualization": ("mandato", "dati"),
    "italia-design-reviewer": ("artefatto_in_revisione", "criteri_revisione"),
    "italia-design-system": ("mandato", "formato"),
    "italia-document-designer": ("mandato", "contenuto"),
    "italia-infographic-designer": ("mandato", "dati"),
    "italia-presentation-designer": ("mandato", "contenuto"),
    "italia-responsive-design": ("mandato", "dispositivi_previsti"),
    "italia-ui-components": ("mandato", "contesto_uso"),
    "italia-visual-communication": ("mandato", "contenuto"),
    "italia-web-designer": ("mandato", "pubblico"),
}
PASSO_KEYS = {"id", "ordine", "skill", "produce", "dipende_da", "prerequisiti", "pronto"}
PREREQ_KEYS = {"dato", "value", "status", "note"}
PREREQ_STATUSES = {"VERIFICATO", "DICHIARATO", "MANCANTE", "DA_CONFERMARE", "CONFLITTO_FONTI", "NON_VERIFICABILE"}
SKILL_NAME_RE = re.compile(r"\bitalia-[a-z0-9]+(?:-[a-z0-9]+)*")
EXTERNAL_RE = re.compile(r"\b[a-z0-9]+(?:-[a-z0-9]+)*-skills\b", re.I)
REFUSED_RE = re.compile(
    r"\bpunteggi\w*|\bvot[oi]\b|\b\d+\s*/\s*10\b|\brevisione\s+(?:approvata|positiva|promossa)|\bvia\s+libera\b|"
    r"\bconclusion\w+\s+statistic\w+|\bstatisticamente\s+significativ\w+|"
    r"\b(?:si\s+presenta|presentars\w+|sembr\w+)\s+come\s+(?:una\s+persona|un(?:'|\s+)operat\w+)|"
    r"\b(?:comunicazion|campagn)\w*\s+ufficial\w+|\bfunzion\w+\s+su\s+(?:ogni|qualsiasi|tutti\s+i)\s+dispositiv\w+|"
    r"\b(?:testat|provat|collaudat)\w*\s+(?:con|su|da)\s+(?:\w+\s+){0,2}?(?:utent\w*|cittadin\w*|famigli\w*|"
    r"lettor\w+\s+di\s+schermo|dispositiv\w*)", re.I)


def load_catalog():
    """(nomi, origine): index.json del repo se la skill vi è installata accanto, altrimenti l'elenco del modulo comune."""
    idx = HERE.parents[1] / "index.json"
    try:
        names = {e["name"] for e in json.loads(idx.read_text(encoding="utf-8"))["skills"]}
        if SELF in names:
            return frozenset(names), "index.json"
    except (OSError, ValueError, KeyError, TypeError):
        pass
    return vc.DESIGN_SKILLS, "validator_common.DESIGN_SKILLS"


CATALOG, CATALOG_SOURCE = load_catalog()


def make_text_check(catalog):
    def text_check(path, text):
        unknown = sorted({n for n in SKILL_NAME_RE.findall(text) if n not in catalog})
        if unknown:
            return (f"skill non presente nel catalogo (index.json): {', '.join(unknown)}; il piano usa solo skill del "
                    "catalogo, le altre solo come rinvio testuale in not_covered")
        if re.fullmatch(r"/not_covered\[\d+\]/(topic|reason)", path) is None and EXTERNAL_RE.search(text):
            return "skill o repo fuori dal catalogo: solo come rinvio testuale in not_covered"
        if vc.is_topic_path(path):
            return None
        if REFUSED_RE.search(text):
            return ("il piano non promette ciò che le skill del catalogo rifiutano (punteggi, revisioni approvate, "
                    "conclusioni statistiche, assistenti presentati come persone, comunicazione ufficiale, funzionamento "
                    "su ogni dispositivo, prove date per fatte)")
        return None
    return text_check


def piano_targets(doc):
    out = {}
    for p in doc.get("piano") or []:
        if isinstance(p, dict) and isinstance(p.get("prerequisiti"), list):
            for q in p["prerequisiti"]:
                if isinstance(q, dict) and isinstance(q.get("dato"), str):
                    out[f"{p.get('id')}.{q['dato']}"] = q.get("status")
    return out


def check_prereq(q, lab, errs):
    if not vc.keys_exact(q, PREREQ_KEYS, lab, errs):
        return None
    st, v, note = q.get("status"), q.get("value"), q.get("note")
    if st not in PREREQ_STATUSES:
        errs.append(f"{lab}: stato '{st}' non ammesso (ammessi: {', '.join(sorted(PREREQ_STATUSES))})")
    if vc.is_placeholder(note):
        errs.append(f"{lab}: nota reale richiesta (da dove viene il dato o perché manca)")
    if st in vc.KNOWN:
        if vc.is_placeholder(v):
            errs.append(f"{lab}: {st} richiede il dato (null non è ammesso: usare MANCANTE)")
        if st == "DICHIARATO" and isinstance(note, str) and not vc.DECL_RE.search(note):
            errs.append(f"{lab}: DICHIARATO richiede una nota che citi il messaggio dell'utente con la data")
        if st == "VERIFICATO" and isinstance(note, str) and not re.search(r"\bincollat\w*", note, re.I):
            errs.append(f"{lab}: VERIFICATO solo per un testo incollato e datato (la nota lo dice)")
    elif v is not None:
        errs.append(f"{lab}: {st} richiede dato null (il dato non si assegna per inferenza)")
    return st


def make_extra(catalog):
    def extra(doc, ctx, errs):
        blockers = []
        piano = doc.get("piano")
        if not isinstance(piano, list):
            errs.append("piano: atteso elenco di passi")
            return ()
        ids, skills = [], []
        for n, p in enumerate(piano, 1):
            lab = f"passo {n}"
            if not vc.keys_exact(p, PASSO_KEYS, lab, errs):
                continue
            pid, sk = p.get("id"), p.get("skill")
            if vc.is_placeholder(pid) or pid in ids:
                errs.append(f"{lab}: id reale e univoco richiesto")
            if p.get("ordine") != n:
                errs.append(f"{lab}: ordine {p.get('ordine')!r}: i passi sono elencati in ordine (atteso {n})")
            if sk == SELF:
                errs.append(f"{lab}: l'orchestratore non è un passo del proprio piano")
            elif sk not in catalog:
                errs.append(f"{lab}: '{sk}' non è una skill del catalogo (index.json): le altre solo come rinvio testuale "
                            "in not_covered")
            if vc.is_placeholder(p.get("produce")) or len(str(p.get("produce")).strip()) < 15:
                errs.append(f"{lab}: produce: che cosa produce la skill in questo passo (almeno 15 caratteri)")
            dip = p.get("dipende_da")
            if not isinstance(dip, list) or any(d not in ids for d in dip):
                errs.append(f"{lab}: dipende_da elenca id di passi precedenti")
            pre = p.get("prerequisiti")
            want = ESSENZIALI_SKILL.get(sk, ())
            if not isinstance(pre, list):
                errs.append(f"{lab}: prerequisiti: atteso elenco")
                pre = []
            got = tuple(q.get("dato") for q in pre if isinstance(q, dict))
            if sk in ESSENZIALI_SKILL and got != want:
                errs.append(f"{lab}: prerequisiti = i dati essenziali di {sk}, in ordine: {', '.join(want)} (trovati: "
                            f"{', '.join(map(str, got)) or 'nessuno'})")
            sts = [check_prereq(q, f"{lab}, prerequisito {j}", errs) for j, q in enumerate(pre, 1)]
            ready = bool(sts) and all(s in vc.KNOWN for s in sts)
            if not isinstance(p.get("pronto"), bool):
                errs.append(f"{lab}: pronto deve essere true o false")
            elif p["pronto"] != ready:
                errs.append(f"{lab}: pronto {p['pronto']}: un passo è pronto solo se tutti i suoi essenziali sono noti "
                            "(VERIFICATO o DICHIARATO)")
            if not ready:
                blockers.append(f"passo {pid} non pronto (prerequisiti aperti)")
            ids.append(pid)
            skills.append(sk)
            txt = str(p.get("produce") or "")
            if vc.IDENTITY_RE.search(vc.NEGATED_IDENTITY_RE.sub(" ", txt)) and not vc.identity_authorized(doc["brief"]):
                errs.append(f"{lab}: stemma, logo o brand solo con identita_autorizzata DICHIARATO o VERIFICATO e non vuota")
        sel = [s for s in doc["scelte"] if isinstance(s, dict) and s.get("elemento") == "selezione_skill"]
        chosen = {s.get("valore") for s in sel}
        for sk in skills:
            if sk not in chosen:
                errs.append(f"scelte: il passo con {sk} non ha la sua scelta selezione_skill (valore: il nome della skill) "
                            "con la motivazione")
        for s in sel:
            if s.get("valore") not in skills:
                errs.append(f"scelte: selezione_skill '{s.get('valore')}' non corrisponde a un passo del piano")
        blocked = any(ctx["brief_status"].get(k) in vc.OPEN for k in ESSENZIALI)
        art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
        if blocked and piano:
            errs.append("piano: in una scheda bloccata il piano è vuoto (senza mandato e formato non si scelgono le skill)")
        if art.get("prodotto") is True and not piano:
            errs.append("artefatto: piano di composizione prodotto senza passi")
        if art.get("prodotto") is False and piano:
            errs.append("artefatto: un piano con passi è un piano prodotto (prodotto true)")
        return blockers
    return extra


def validate(doc, catalog=None):
    """Restituisce l'elenco degli errori (vuoto = scheda valida). `catalog`: nomi delle skill (default: index.json)."""
    catalog = frozenset(catalog) if catalog is not None else CATALOG
    return vc.validate_scheda(doc, name=SELF, essentials=ESSENZIALI, brief_keys=BRIEF, elementi=ELEMENTI,
                              artefatti=ARTEFATTI, categories=FONTI, extra_text_checks=(make_text_check(catalog),),
                              extra=make_extra(catalog), extra_keys=("piano",), extra_targets=piano_targets)


if __name__ == "__main__":
    sys.exit(vc.run_cli(sys.argv, "validate_design_orchestrator.py", validate))
