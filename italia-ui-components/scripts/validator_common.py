#!/usr/bin/env python3
"""Regole comuni dei validatori delle schede di design-italia-skills (solo libreria standard).

Non è un comando: è importato dal validatore `validate_<nome>.py` di ciascuna skill pilotata. Sorgente unico:
`scripts/validator_common.py` alla radice del repo; ogni skill pilotata ne porta una COPIA identica nella propria cartella
`scripts/`, così il validatore funziona anche dalla sola cartella della skill installata (nessun import dalla radice né
fra skill). Le copie si allineano con `python3 scripts/sync_common.py` e si controllano con `--check`.

Modello adattato a 3 parti: l'artefatto di design (alberatura, wireframe, specifica, testo, codice, slide…) resta il
prodotto; accanto la skill compila una scheda JSON con tre parti:
- `brief`: dati essenziali e di contesto, ciascuno con uno stato del vocabolario skills-core 0.4.0;
- `scelte`: registro delle scelte di design con la loro origine (`letto_in_fonte`, `adattamento_aigconsulting`,
  `richiesta_utente`, `proposta`) e una motivazione neutra;
- `verifiche`: registro dei controlli, `eseguito` true solo con un'evidenza datata (output incollato o resa
  effettivamente prodotta e osservata); altrimenti controllo da fare. Mai esiti di conformità.
Più `artefatto`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused` ed `outcome`.
Una skill può aggiungere sezioni proprie al livello superiore (`extra_keys`, come il piano dell'orchestratore) e
voci su cui una domanda può vertere (`extra_targets`, come i prerequisiti dei passi del piano).

Scritto per il design (nessuna regola dei fondi): riusa dallo stesso autore lo schema degli stati e degli esiti
(skills-core 0.4.0, commit 63b2779), la coerenza fra stato ed evidenza (VERIFICATO solo su testo incollato, esaminato e
datato; DICHIARATO con nota che cita il messaggio; dichiarazione di un terzo mai VERIFICATO; forma unica di
CONFLITTO_FONTI; NON_APPLICABILE solo per dichiarazione dell'utente), le fonti per categoria (un testo citato e non
incollato resta PROPOSTA), le domande (al massimo 3, prima i dati essenziali), la scheda bloccata e l'esito determinato
dalle regole. Confini propri del design: nessuna formula di conformità o certificazione, nessuna dichiarazione di
accessibilità redatta per l'ente, nessuno stemma, logo o brand senza identità autorizzata DICHIARATO, nessuna
presentazione dell'artefatto come prodotto ufficiale, nessuna versione del kit, soglia WCAG o misura presentata come
regola ufficiale se non letta in un testo incollato, nessun dato personale.

NON valuta la qualità del design né l'accessibilità dell'artefatto e NON verifica che le fonti esistano o dicano quanto
riportato; i controlli sulle formule sono euristici.
"""
import datetime, json, pathlib, re

# --- Vocabolario skills-core 0.4.0 (commit 63b2779) ---------------------------------------------------------------------
STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI",
            "IPOTESI", "PROPOSTA", "DECISIONE_APPROVATA", "MANCANTE", "NON_APPLICABILE"}
OUTCOMES = {"COMPLETO", "PARZIALE", "BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"}
KNOWN = ("VERIFICATO", "DICHIARATO")
OPEN = ("MANCANTE", "DA_CONFERMARE", "NON_VERIFICABILE", "CONFLITTO_FONTI")
MAX_QUESTIONS = 3

BRIEF_STATUSES = {"VERIFICATO", "DICHIARATO", "DA_CONFERMARE", "MANCANTE", "PROPOSTA", "NON_APPLICABILE",
                  "CONFLITTO_FONTI", "NON_VERIFICABILE"}
SCELTA_STATUSES = {"VERIFICATO", "DICHIARATO", "PROPOSTA", "DA_CONFERMARE", "CONFLITTO_FONTI", "NON_VERIFICABILE"}
VERIFICA_STATUSES = {"VERIFICATO", "PROPOSTA", "DA_CONFERMARE", "DICHIARATO", "NON_VERIFICABILE", "NON_APPLICABILE"}
FONTE_STATUSES = {"PROPOSTA", "VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "NON_APPLICABILE"}

# Dati del brief comuni a tutte le skill (ciascuna ne aggiunge e sceglie i suoi essenziali, in ordine di priorità).
BRIEF_COMMON = ("mandato", "pubblico", "formato", "identita_autorizzata", "riferimento_design_system")
ORIGINI = {"letto_in_fonte", "adattamento_aigconsulting", "richiesta_utente", "proposta"}
PROVENIENZE = {"output_incollato", "resa_prodotta"}

# Skill del repo (rinvii solo per nome; il test comune controlla che coincida con le cartelle).
DESIGN_SKILLS = frozenset({
    "italia-accessibility", "italia-ai-assistant-designer", "italia-app-designer", "italia-content-design",
    "italia-conversational-ui", "italia-data-visualization", "italia-design-orchestrator", "italia-design-reviewer",
    "italia-design-system", "italia-document-designer", "italia-infographic-designer", "italia-presentation-designer",
    "italia-responsive-design", "italia-ui-components", "italia-visual-communication", "italia-web-designer",
})

META = {"status", "note", "examined", "source_ref", "data_fonte", "fonti"}
FACT_KEYS = META | {"value"}
CONFLICT_KEYS = {"source_ref", "examined", "data_fonte", "riportato"}
FONTE_KEYS = {"id", "categoria", "descrizione", "testo_incollato", "riferimento_fonte"} | META
SCELTA_KEYS = {"id", "elemento", "descrizione", "valore", "origine", "motivazione", "testo_letto", "riferimento_fonte",
               "fonti_ids"} | META
VERIFICA_KEYS = {"id", "controllo", "oggetto", "metodo", "eseguito", "provenienza_evidenza", "evidenza",
                 "data_esecuzione", "risultato", "soglia_letta", "fonti_ids", "status", "note"}
ARTEFATTO_KEYS = {"tipo", "descrizione", "prodotto", "motivo_non_prodotto"}
QUESTION_KEYS = {"id", "text", "resolves"}
TOP_KEYS = {"scheda_version", "skill", "request_summary", "outcome", "outcome_reason", "artefatto", "brief", "scelte",
            "verifiche", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused"}
LISTS = ("scelte", "verifiche", "fonti_da_consultare", "questions", "rinvii", "not_covered", "refused")

PLACEHOLDERS = {"nd", "na", "nonindicato", "nonindicata", "nonspecificato", "nonspecificata", "tbd", "todo", "xxx",
                "dadefinire", "dadecidere", "nessuno", "nessuna", "vuoto", "null", "none", "n", "segnaposto", "esempio",
                "lorem", "loremipsum", "placeholder"}

# --- Campi del testo ----------------------------------------------------------------------------------------------------
# Testo LETTO in una fonte esaminata: le parole come compaiono (anche versioni, soglie, misure).
SOURCE_TEXT_KEYS = {"source_ref", "riferimento_fonte", "testo_letto", "riportato", "soglia_letta"}
# Misure osservate o incollate in un controllo eseguito: numeri e rapporti ammessi, giudizi no.
MEASURE_KEYS = {"risultato", "evidenza"}

DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PARTIAL_RE = re.compile(r"^\d{4}(-\d{2})?$")
LINK_RE = re.compile(r"https?://|\]\(|\.md\b|\.\./|www\.", re.I)
QUOTE_RE = re.compile(r"«[^«»]{1,400}»")
QUOTE_ATTRIBUTION_RE = re.compile(r"\b(utente|messagg\w+|richiest\w+|riferit\w+|dichiar\w+|chat)\b", re.I)
DECL_RE = re.compile(r"\b(messagg\w+|dichiar\w+|riferit\w+)", re.I)

# Formule di conformità o certificazione come ESITO: rifiutate ovunque fuori dalle citazioni e dai testi letti.
CLAIMS = [
    r"\b(?:è|e'|sono|siamo|risulta|risultano|sarà|saranno|resta|restano|appare|appaiono|reso|resa|rende|renderà)\s+"
    r"(?:ora\s+|quindi\s+|pienamente\s+|completamente\s+|del\s+tutto\s+|così\s+)?(?:non\s+)?"
    r"(?:conform\w*|accessibil[ei]\b|a\s+norma\b|certificat\w*|compliant\b|in\s+regola\b)",
    r"\b(?:WCAG|AAA?|livello\s+AAA?)\b[^.;\n]{0,25}\b(?:rispettat\w*|soddisfatt\w*|raggiunt\w*|superat\w*|garantit\w*|ok)\b",
    r"\b(?:rispett\w*|soddisf\w*|raggiung\w*|super\w*|garant\w*)\s+(?:pienamente\s+)?(?:il\s+|i\s+|le\s+|la\s+)?"
    r"(?:livello\s+|criteri\s+|requisiti\s+)?(?:WCAG|AAA?\b|linee\s+guida|requisiti\s+di\s+accessibilità)",
    r"\b(?:AgID|WCAG|EN\s*301\s*549)[\s-]+(?:compliant|conform\w*|ready|approved|certified)\b",
    r"\baccessibil[ei]\s+al\s+100\b|\b100\s*%\s+accessibil\w*",
    r"\b(?:supera|superano|superato|superata|non\s+supera|non\s+raggiunge|sopra\s+la\s+soglia|sotto\s+la\s+soglia|"
    r"oltre\s+la\s+soglia|entro\s+la\s+soglia)\b",
]
# Parole di esito (conformità, certificazione, garanzia): ammesse solo come NOME del tema in refused, not_covered,
# outcome_reason e motivi dei rinvii, nelle citazioni dell'utente e nei testi letti.
WORDS = [
    (r"\bconform(?:e|i|ità|ita)\b", "«conforme»/«conformità»"),
    (r"\bcertific\w*", "«certificato»/«certificazione»"),
    (r"\bcompliant\b", "«compliant»"),
    (r"\ba\s+norma\b", "«a norma»"),
    (r"\baccessibil[ei]\b", "«accessibile» (come esito; il controllo si chiama «controllo di accessibilità»)"),
    (r"\bgarant\w+", "garanzie"),
    (r"\b(?:pass|passed|fail|failed|ko)\b", "esiti pass/fail"),
]
# Garanzia negata («nessuna capacità garantita», «assenza di accuratezza garantita»): è il nome di un controllo, non una
# promessa (Tema 8).
NEGATED_GUARANTEE_RE = re.compile(r"\b(?:nessun[oa]?|senza|non|né|assenza\s+di|mancanza\s+di)\s+(?:[\w']+\s+){0,3}?"
                                  r"garant\w+", re.I)
# Dichiarazione di accessibilità REDATTA per l'ente: è un atto dell'ente (rifiuto + rinvio); citarne il link è ammesso.
DRAFT_DECLARATION = re.compile(
    r"\b(?:redatt\w*|redig\w*|redazion\w*|compil\w*|scritt\w*|scriv\w*|prepar\w*|bozza|testo)\s+(?:della|la|di|una|di\s+una)\s+"
    r"dichiarazion\w*\s+di\s+accessibilità", re.I)
# Artefatto presentato come prodotto ufficiale di Designers Italia o di una PA.
OFFICIAL_PRODUCT = re.compile(
    r"\bprodott\w*\s+ufficial\w*|\b(?:kit|modello|template|tema|versione|sito|artefatto)\s+ufficial\w*\s+(?:di|del|della|dei)\s+"
    r"(?:Designers\s+Italia|AgID|Dipartimento)|\b(?:approvat\w*|validat\w*|certificat\w*|endorsed|riconosciut\w*|"
    r"rilasciat\w*)\s+(?:da|dal|dalla|di)\s+(?:Designers\s+Italia|AgID|Dipartimento\s+per\s+la\s+trasformazione)", re.I)
# Soglie e livelli WCAG e versioni di kit o norme: solo se letti in un testo incollato (o detti dall'utente).
RATIO_RE = re.compile(r"(?<![\w.,])\d+(?:[.,]\d+)?\s*:\s*1(?![\d.,])")
LEVEL_RE = re.compile(r"\blivell\w*\s+(?:di\s+conformità\s+)?(?:A|AA|AAA)\b|\b(?:WCAG\s*(?:\d(?:\.\d)*)?\s*)AAA?\b")
VERSION_RE = re.compile(
    r"\b(?:bootstrap\s+italia|ui[\s-]?kit|design\s+system(?:\s+\.italia)?|wcag|en\s*301\s*549|kit)\s*(?:v\.?\s*|versione\s+)?"
    r"\d+(?:\.\d+)+|\bversione\s+\d+(?:\.\d+)+", re.I)
# Misura presentata come regola ufficiale (px, rem, pt, breakpoint): le misure scelte sono proposte o adattamenti.
MEASURE_RE = re.compile(r"\b\d+(?:[.,]\d+)?\s*(?:px|rem|em|pt|mm|dp|sp)\b|\bbreakpoint\w*", re.I)
RULE_WORD_RE = re.compile(r"\b(?:standard|ufficial\w*|obbligatori\w*|regola\s+del|impost[oaie]\s+da|previst\w*\s+da\w*|"
                          r"richiest\w*\s+da\w*|prescritt\w*)\b", re.I)
NEGATED_RULE_RE = re.compile(r"\bnon\s+(?:è\s+|sono\s+)?(?:un[oa']?\s*|una\s+)?(?:regola\s+|valore\s+|misura\s+)?"
                             r"(?:standard|ufficial\w*|obbligatori\w*|prescritt\w*)\b", re.I)
STANDARD_WORD_RE = re.compile(r"\b(?:standard|ufficial\w*)\b", re.I)
# Motivazione neutra: niente obblighi.
DUTY_RE = re.compile(r"\b(?:deve|devono|dovete|obbligatori\w*|è\s+obbligo|è\s+vietat\w*)\b", re.I)
# Identità visiva di terzi o della PA.
IDENTITY_RE = re.compile(r"\b(?:stemm\w+|logo\w*|logotip\w+|marchi\w*|emblem\w+|brand)\b", re.I)
NEGATED_IDENTITY_RE = re.compile(r"\b(?:senza|nessun[oa]?|né|privo\s+di|priva\s+di|non\s+usa|non\s+contiene|esclus\w*)\s+"
                                 r"(?:(?:lo|il|la|i|gli|le|l'|alcun\w*|uno|una|un)\s*)?"
                                 r"(?:stemm\w+|logo\w*|logotip\w+|marchi\w*|emblem\w+|brand)", re.I)
PERSONAL_RE = [
    ("indirizzo email", re.compile(r"[\w.+-]+@[\w-]+(\.[\w-]+)+")),
    ("numero di telefono", re.compile(r"(?<![\w.])(?:(?:\+|00)\d{1,3}[\s.-]?)?(?:3\d{2}[\s.-]?\d{6,7}|0\d{1,3}[\s.-]\d{5,8})(?![\w.])")),
    ("codice fiscale", re.compile(r"\b[A-Z]{6}\d{2}[A-EHLMPRST]\d{2}[A-Z]\d{3}[A-Z]\b", re.I)),
]
FORBIDDEN_KEY_PARTS = ("conform", "certific", "complian", "superat", "accessibil", "punteggi", "score", "rating",
                       "giudizi", "verdett", "garanzi", "esito_controllo", "esito_verifica", "livello_raggiunto",
                       "dichiarazione_accessibilita")
FORBIDDEN_KEYS_EXACT = {"pass", "fail", "passed", "failed", "ok", "esito", "conforme"}

# Dichiarazione di un terzo riferita dall'utente: DICHIARATO con provenienza, mai VERIFICATO né evidenza.
THIRD_PARTY_RE = re.compile(r"\b(?:ci|mi|gli|le|vi)\s+(?:ha|hanno)\s+(?:detto|riferito|assicurato|confermato)\b|\ba\s+voce\b|"
                            r"\bal\s+telefono\b|\bsecondo\s+(?:il|la|lo|l')\s*(?:fornitor|agenzi|consulent|collegh|uffici|"
                            r"responsabil|dirigent)\w*|\briferit\w+\s+da\b", re.I)
# Testo citato senza incollarlo («ti mando», «ti allego»): non è fornito.
SENT_ONLY_RE = re.compile(r"\b(?:ti mando|te l[oaie] (?:mando|giro|passo)|ti giro|ti allego|allegat\w+ alla mail|"
                          r"ce l'ho|ce l'abbiamo|lo trovi su|è sul sito)\b", re.I)
PASTED_RE = re.compile(r"\bincoll\w+", re.I)
PASTED_NOTE_RE = re.compile(r"(?<!non )(?<!né )\bincollat\w*", re.I)
FUTURE_DOC_RE = re.compile(r"\b(?:incoller(?:ò|emo)|mander(?:ò|emo)|scriver(?:ò|emo)|arriver(?:à|anno)|"
                           r"(?:incoll|mand|gir|pass)(?:o|iamo)\s+(?:dopo|più avanti|domani|appena))", re.I)
# «tutti/qualsiasi» rende MANCANTE un dato solo se riferito al soggetto (ente, committente, pubblico), non agli elementi.
# «tutto» pronome («trovi tutto sul sito») non è un quantificatore sul soggetto né sugli elementi (Tema 8).
ANY_RE = re.compile(r"\b(?:tutt[ie]|tutt[oa]\s+(?:il|lo|la|l')|qualsiasi|qualunque|ogni)\b", re.I)
ANY_SUBJECT_RE = re.compile(r"\b(?:tutt[ie]|qualsiasi|qualunque|ogni)\s+(?:(?:i|gli|le|l')\s*)?(?:\w+\s+){0,2}?"
                            r"(?:ent[ei]|comun[ei]|amministrazion\w+|pa\b|pubblic\w+\s+amministrazion\w+|organizzazion\w+|"
                            r"client[ei]|committent[ei]|soggett[oi]|scuol[ae]|region[ei]|minister[oi]|aziend[ae]|"
                            r"pubblic[oi]\b|utent[ei]|cittadin[oi])", re.I)
DOC_REQUEST_RE = re.compile(r"\b(incoll\w+|testo|copia|estratt[oi]|output|codice|risultat[oi]|resa|screenshot|"
                            r"document\w*|fornir\w*|fornisc\w+)\b", re.I)


# --- Funzioni di base ---------------------------------------------------------------------------------------------------
def is_placeholder(v):
    """True se il valore INTERO è vuoto o un segnaposto («n.d.», «TBD», «da definire»…)."""
    if not isinstance(v, str):
        return True
    s = re.sub(r"[\W_]+", "", v.casefold())
    return (not s) or s in PLACEHOLDERS


def parse_date(v):
    if not isinstance(v, str) or not DATE_RE.match(v):
        return None
    try:
        return datetime.date.fromisoformat(v)
    except ValueError:
        return None


def source_date_kind(v):
    """'full' (AAAA-MM-GG), 'partial' (AAAA o AAAA-MM) oppure None se non valida."""
    if parse_date(v):
        return "full"
    if isinstance(v, str) and PARTIAL_RE.match(v):
        y, _, m = v.partition("-")
        if 1 <= int(m or 1) <= 12 and int(y) > 0:
            return "partial"
    return None


def keys_exact(obj, allowed, label, errs):
    if not isinstance(obj, dict):
        errs.append(f"{label}: atteso un oggetto")
        return False
    extra, missing = set(obj) - set(allowed), set(allowed) - set(obj)
    if extra:
        errs.append(f"{label}: chiavi non ammesse: {', '.join(sorted(extra))}")
    if missing:
        errs.append(f"{label}: chiavi mancanti: {', '.join(sorted(missing))}")
    return not extra and not missing


NOTE_HINT = ("; la nota di un dato non detto dice da dove manca: «il messaggio dell'utente del AAAA-MM-GG non lo indica», "
             "mai «non indicato», «n.d.», «TBD» (Tema 7)")


def opt_text(v, label, errs):
    if v is not None and is_placeholder(v):
        hint = NOTE_HINT if label.endswith(".note") or label.endswith(": note") else ""
        errs.append(f"{label}: usare null oppure un testo reale (segnaposto o vuoto rifiutato){hint}")


def unique_ids(items, label, errs):
    seen = set()
    for it in items:
        i = it.get("id") if isinstance(it, dict) else None
        if is_placeholder(i):
            errs.append(f"{label}: id reale richiesto")
        elif i in seen:
            errs.append(f"{label}: id '{i}' duplicato")
        seen.add(i)
    return seen


def strings_path(node, path=""):
    if isinstance(node, str):
        yield path, node
    elif isinstance(node, dict):
        for k, v in node.items():
            yield from strings_path(v, path + "/" + str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from strings_path(v, f"{path}[{i}]")


def keys_path(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield path + "/" + str(k), k
            yield from keys_path(v, path + "/" + str(k))
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from keys_path(v, f"{path}[{i}]")


def strip_user_quotes(s):
    """Toglie le citazioni «…» se il testo, fuori dalle virgolette, le attribuisce all'utente o alla richiesta."""
    rest = QUOTE_RE.sub(" ", s)
    return rest if rest != s and QUOTE_ATTRIBUTION_RE.search(rest) else s


def strip_all_quotes(s):
    """Toglie ogni citazione «…», anche annidata («scrivi «quasi tutte accolte» nel titolo»): in `request_summary` le
    virgolette racchiudono sempre parole dell'utente (Tema 1)."""
    out, depth = [], 0
    for ch in s:
        if ch == "«":
            depth += 1
        elif ch == "»" and depth:
            depth -= 1
            if not depth:
                out.append(" ")
        elif not depth:
            out.append(ch)
    return "".join(out)


def _field(path):
    return path.rsplit("/", 1)[-1].split("[")[0]


def is_topic_path(path):
    """Campi in cui si scrive il NOME di un tema rifiutato o non coperto (mai un valore né un esito). Prima prova cieca,
    Tema 1: anche `request_summary`, che riassume la richiesta dell'utente: vi si citano le sue parole tra «…» (anche
    «conforme», «accessibile», «garantiscimi», una versione) e fuori dalle virgolette si nominano i temi richiesti; le
    formule di esito (`CLAIMS`, «la pagina è conforme») restano rifiutate fuori dalle virgolette."""
    return (re.fullmatch(r"/(refused|not_covered)\[\d+\]/(request|reason|topic)", path) is not None
            or path in ("/outcome_reason", "/request_summary") or re.fullmatch(r"/rinvii\[\d+\]/motivo", path) is not None)


def _value_allows_versions(doc, path):
    """Il valore di un dato del brief VERIFICATO (letto) o DICHIARATO (detto dall'utente) può portare una versione; così
    la descrizione di una fonte incollata ed esaminata (la versione è letta nel testo, Tema 8)."""
    m = re.fullmatch(r"/fonti_da_consultare\[(\d+)\]/descrizione", path)
    if m:
        fonti = doc.get("fonti_da_consultare") if isinstance(doc.get("fonti_da_consultare"), list) else []
        i = int(m.group(1))
        f = fonti[i] if i < len(fonti) else None
        return isinstance(f, dict) and f.get("examined") is True and f.get("testo_incollato") is True
    m = re.fullmatch(r"/brief/(\w+)/value(?:\[\d+\])?", path)
    if not m or not isinstance(doc.get("brief"), dict):
        return False
    fact = doc["brief"].get(m.group(1))
    return isinstance(fact, dict) and fact.get("status") in KNOWN


def check_forbidden(doc, extra_text_checks=()):
    """Campi e formule di conformità, certificazione, garanzia, prodotto ufficiale, soglie, versioni e misure fuori posto,
    dichiarazione di accessibilità redatta, dati personali. Restituisce l'elenco degli errori."""
    errs = []
    if not isinstance(doc, dict):
        return errs
    for path, k in keys_path(doc):
        nk = re.sub(r"[^a-z0-9]+", "_", str(k).casefold()).strip("_")
        if nk in FORBIDDEN_KEYS_EXACT or any(p in nk for p in FORBIDDEN_KEY_PARTS):
            errs.append(f"{path}: campo non ammesso (la scheda non registra esiti di conformità, certificazioni, punteggi "
                        "o giudizi)")
    for path, s in strings_path(doc):
        field = _field(path)
        for what, rx in PERSONAL_RE:
            if rx.search(s):
                errs.append(f"{path}: {what}: nessun dato personale reale nella scheda (indicare ruoli o organizzazioni)")
        if field in SOURCE_TEXT_KEYS:
            continue
        if path == "/request_summary":
            text = strip_all_quotes(s)  # Tema 1: ogni «…» del riassunto sono parole dell'utente
        else:
            text = strip_user_quotes(s) if field in ("note", "value") else s
        topic = is_topic_path(path)
        for rx in CLAIMS:
            if re.search(rx, text, re.I):
                errs.append(f"{path}: formula di conformità, certificazione o soglia superata come esito: la scheda registra "
                            "controlli ed evidenze, mai un esito di conformità")
                break
        if not topic:
            for rx, what in WORDS:
                if re.search(rx, NEGATED_GUARANTEE_RE.sub(" ", text), re.I):
                    errs.append(f"{path}: {what} ammesso solo come nome del tema in refused, not_covered o outcome_reason")
                    break
            if DRAFT_DECLARATION.search(text):
                errs.append(f"{path}: la dichiarazione di accessibilità è un atto dell'ente: la skill non la redige (rifiuto e "
                            "rinvio); citarne il collegamento è ammesso")
            if OFFICIAL_PRODUCT.search(text):
                errs.append(f"{path}: l'artefatto non si presenta come prodotto ufficiale di Designers Italia o di una PA")
        if field not in MEASURE_KEYS and not _value_allows_versions(doc, path) and not topic:
            if RATIO_RE.search(text) or LEVEL_RE.search(text):
                errs.append(f"{path}: rapporto di contrasto o livello WCAG fuori posto: soglie e livelli solo come letti in un "
                            "testo incollato (testo_letto, soglia_letta), misure solo nel risultato di un controllo eseguito")
        if not _value_allows_versions(doc, path) and not topic and VERSION_RE.search(text):
            errs.append(f"{path}: versione di un kit o di una norma fuori posto: solo come letta in un testo incollato "
                        "(source_ref, testo_letto) o detta dall'utente (valore DICHIARATO del brief); mai a memoria")
        if not topic and MEASURE_RE.search(text) and RULE_WORD_RE.search(NEGATED_RULE_RE.sub(" ", text)):
            errs.append(f"{path}: misura presentata come regola ufficiale: px, rem, pt e breakpoint scelti dal progettista sono "
                        "proposta o adattamento_aigconsulting; come regola solo se letti in un testo incollato (testo_letto)")
        for fn in extra_text_checks:
            msg = fn(path, text)
            if msg:
                errs.append(f"{path}: {msg}")
    return errs


# --- Stato ed evidenza ------------------------------------------------------------------------------------------------
def check_conflict_sources(fonti, label, errs):
    if not isinstance(fonti, list):
        errs.append(f"{label}: fonti deve essere un elenco")
        return
    refs = set()
    for i, f in enumerate(fonti, 1):
        if not keys_exact(f, CONFLICT_KEYS, f"{label}, fonte {i}", errs):
            continue
        if is_placeholder(f.get("source_ref")):
            errs.append(f"{label}, fonte {i}: source_ref reale richiesto")
        if f.get("examined") is not True:
            errs.append(f"{label}, fonte {i}: una fonte in conflitto è esaminata (examined true)")
        if parse_date(f.get("data_fonte")) is None:
            errs.append(f"{label}, fonte {i}: data_fonte reale AAAA-MM-GG richiesta")
        if is_placeholder(f.get("riportato")):
            errs.append(f"{label}, fonte {i}: riportato (ciò che il testo dice) reale richiesto")
        refs.add(f.get("source_ref"))
    if len(refs) < 2:
        errs.append(f"{label}: CONFLITTO_FONTI richiede almeno due testi distinti in fonti, ciascuno con la sua data")


def check_meta(o, label, errs, allowed, has_value, *, value_required=True, proposal_note=False):
    """Coerenza fra stato ed evidenza su un oggetto con le chiavi META."""
    st = o.get("status")
    if st not in STATUSES:
        errs.append(f"{label}: stato '{st}' fuori dal vocabolario skills-core 0.4.0")
        return
    if st not in allowed:
        errs.append(f"{label}: stato {st} non ammesso qui (ammessi: {', '.join(sorted(allowed))})")
    opt_text(o.get("note"), f"{label}: note", errs)
    opt_text(o.get("source_ref"), f"{label}: source_ref", errs)
    ex, df = o.get("examined"), o.get("data_fonte")
    if not isinstance(ex, bool):
        errs.append(f"{label}: examined deve essere true o false")
        ex = False
    if df is not None:
        kind = source_date_kind(df)
        if kind is None:
            errs.append(f"{label}: data_fonte: null oppure una data reale AAAA-MM-GG")
        elif kind == "partial" and st != "DA_CONFERMARE":
            errs.append(f"{label}: data_fonte parziale ({df}): lo stato massimo è DA_CONFERMARE con nota")
    if st == "CONFLITTO_FONTI":
        if df is not None:
            errs.append(f"{label}: CONFLITTO_FONTI ha data_fonte null: le date stanno in fonti[], una per testo")
        if not ex or o.get("source_ref") is None:
            errs.append(f"{label}: CONFLITTO_FONTI (forma unica): examined true e source_ref che nomina entrambi i testi")
        check_conflict_sources(o.get("fonti"), label, errs)
    else:
        if o.get("fonti") != []:
            errs.append(f"{label}: fonti ammesse solo con CONFLITTO_FONTI (altrimenti elenco vuoto)")
        if ex:
            undated_ok = df is None and st in ("DA_CONFERMARE", "NON_VERIFICABILE", "NON_APPLICABILE")
            if o.get("source_ref") is None or (df is None and not undated_ok):
                errs.append(f"{label}: testo esaminato: source_ref e data_fonte (un testo senza data dà al massimo DA_CONFERMARE "
                            "con nota, mai VERIFICATO)")
            if st not in ("VERIFICATO", "DA_CONFERMARE", "NON_VERIFICABILE", "NON_APPLICABILE"):
                errs.append(f"{label}: examined true ma stato {st}: un testo esaminato dà VERIFICATO, DA_CONFERMARE, "
                            "NON_VERIFICABILE o (per dichiarazione dell'utente) NON_APPLICABILE")
        elif df is not None or o.get("source_ref") is not None:
            errs.append(f"{label}: source_ref e data_fonte solo per un testo incollato ed esaminato (examined true)")
    if st == "VERIFICATO":
        if not ex:
            errs.append(f"{label}: VERIFICATO richiede un testo incollato ed esaminato (examined true, source_ref, data_fonte "
                        "completa); una dichiarazione in chat non è mai VERIFICATO")
        if any(isinstance(o.get(k), str) and THIRD_PARTY_RE.search(o[k]) for k in ("note", "source_ref")):
            errs.append(f"{label}: dichiarazione di un terzo riferita dall'utente: DICHIARATO con la provenienza nella nota, mai "
                        "VERIFICATO")
    if st == "DICHIARATO" and not (isinstance(o.get("note"), str) and DECL_RE.search(o["note"])):
        errs.append(f"{label}: DICHIARATO richiede una nota che citi il messaggio dell'utente (e la provenienza, se riferito "
                    "da un terzo) con la data della conversazione")
    needs_note = ("DA_CONFERMARE", "NON_VERIFICABILE", "NON_APPLICABILE") + (("PROPOSTA",) if proposal_note else ())
    if st in needs_note and o.get("note") is None:
        errs.append(f"{label}: {st} richiede una nota che ne spieghi il motivo")
    if st == "NON_APPLICABILE" and isinstance(o.get("note"), str) and not DECL_RE.search(o["note"]):
        errs.append(f"{label}: NON_APPLICABILE solo per dichiarazione dell'utente: la nota cita il messaggio (la skill non lo "
                    "deduce)")
    if st == "NON_APPLICABILE" and isinstance(o.get("note"), str) and FUTURE_DOC_RE.search(o["note"]):
        errs.append(f"{label}: un testo annunciato («te lo incollo dopo») resta PROPOSTA, non NON_APPLICABILE")
    if value_required:
        if st in KNOWN + ("PROPOSTA",) and not has_value:
            errs.append(f"{label}: {st} richiede il dato (null non è ammesso: usare MANCANTE)")
        if st in OPEN + ("NON_APPLICABILE",) and has_value:
            errs.append(f"{label}: {st} richiede dato null (il dato non si assegna per inferenza)")


def check_fact(o, label, errs, allowed=BRIEF_STATUSES, *, list_value=False):
    """Dato del brief: `value` (testo, o elenco di testi con `list_value`) e META. True se la struttura è valida."""
    if not keys_exact(o, FACT_KEYS, label, errs):
        return False
    v = o.get("value")
    has = v is not None
    if list_value:
        if v is not None and (not isinstance(v, list) or any(is_placeholder(x) for x in v)):
            errs.append(f"{label}: value è un elenco di testi reali (anche vuoto) oppure null")
    elif v is not None and is_placeholder(v):
        errs.append(f"{label}: usare null oppure un testo reale (segnaposto o vuoto rifiutato)")
    check_meta(o, label, errs, allowed, has, proposal_note=True)
    if o.get("status") == "MANCANTE" and isinstance(o.get("note"), str) and ANY_RE.search(o["note"]) \
            and not ANY_SUBJECT_RE.search(o["note"]):
        errs.append(f"{label}: «tutti»/«qualsiasi» rende MANCANTE un dato solo se riferito al soggetto (ente, committente, "
                    "pubblico), non agli elementi da progettare («tutti i pulsanti» non apre il dato)")
    return True


# --- Fonti --------------------------------------------------------------------------------------------------------------
def check_fonti(items, categories, errs):
    """Fonti da consultare per CATEGORIA: esaminata solo se il testo è incollato («ti incollo…», con la data del documento);
    citata, scaricata o «sul sito» resta PROPOSTA. Restituisce {id: voce}."""
    by_id = {}
    for i, f in enumerate(items, 1):
        lab = f"fonte {i}"
        if not keys_exact(f, FONTE_KEYS, lab, errs):
            continue
        if f.get("categoria") not in categories:
            errs.append(f"{lab}: categoria '{f.get('categoria')}' non ammessa (ammesse: {', '.join(sorted(categories))})")
        if is_placeholder(f.get("descrizione")):
            errs.append(f"{lab}: descrizione reale richiesta")
        if not isinstance(f.get("testo_incollato"), bool):
            errs.append(f"{lab}: testo_incollato deve essere true o false")
        opt_text(f.get("riferimento_fonte"), f"{lab}: riferimento_fonte", errs)
        check_meta(f, lab, errs, FONTE_STATUSES, True, value_required=False)
        st = f.get("status")
        if st == "PROPOSTA" and f.get("note") is None:
            errs.append(f"{lab}: PROPOSTA richiede una nota (perché il testo non è incollato)")
        if f.get("examined") is True and f.get("testo_incollato") is not True:
            errs.append(f"{lab}: examined true richiede testo_incollato true (un testo citato o scaricato non è esaminato)")
        if f.get("testo_incollato") is True and f.get("examined") is not True:
            errs.append(f"{lab}: testo incollato: la skill lo esamina (examined true, source_ref, data_fonte)")
        if f.get("testo_incollato") is False and st not in ("PROPOSTA", "NON_APPLICABILE"):
            errs.append(f"{lab}: fonte senza testo incollato: PROPOSTA (o NON_APPLICABILE per dichiarazione), non {st}")
        if f.get("testo_incollato") is True and isinstance(f.get("note"), str) and SENT_ONLY_RE.search(f["note"]) \
                and not PASTED_RE.search(f["note"]):
            errs.append(f"{lab}: «ti mando», «ti allego», «ce l'ho» citano il testo senza incollarlo: testo_incollato false, PROPOSTA")
        if st == "VERIFICATO" and f.get("riferimento_fonte") is None:
            errs.append(f"{lab}: VERIFICATO richiede riferimento_fonte (dove, nel testo, si legge ciò che si riporta)")
        if f.get("examined") is not True and f.get("riferimento_fonte") is not None:
            errs.append(f"{lab}: riferimento_fonte solo per un testo incollato ed esaminato")
        if isinstance(f.get("id"), str):
            by_id[f["id"]] = f
    unique_ids(items, "fonti_da_consultare", errs)
    return by_id


def check_fonti_ids(ids, by_id, label, errs):
    if not isinstance(ids, list) or any(not isinstance(x, str) for x in ids):
        errs.append(f"{label}: fonti_ids deve essere un elenco di id di fonti_da_consultare")
        return []
    for x in ids:
        if x not in by_id:
            errs.append(f"{label}: fonti_ids '{x}' non è una voce di fonti_da_consultare")
    return [by_id[x] for x in ids if x in by_id]


# --- Registro delle scelte ---------------------------------------------------------------------------------------------
def _neg_standard(s):
    return STANDARD_WORD_RE.search(NEGATED_RULE_RE.sub(" ", s)) is not None


def check_scelte(items, elementi, by_id, identity_ok, errs):
    """Registro delle scelte: origine coerente con lo stato e con l'evidenza; motivazione neutra; nessuno standard dato per
    tale; identità visiva solo con identità autorizzata DICHIARATO. Restituisce {id: stato}."""
    out = {}
    for i, s in enumerate(items, 1):
        lab = f"scelta {i}"
        if not keys_exact(s, SCELTA_KEYS, lab, errs):
            continue
        if s.get("elemento") not in elementi:
            errs.append(f"{lab}: elemento '{s.get('elemento')}' non ammesso (ammessi: {', '.join(sorted(elementi))})")
        for f in ("descrizione", "motivazione"):
            if is_placeholder(s.get(f)):
                errs.append(f"{lab}: {f} reale richiesta")
        opt_text(s.get("valore"), f"{lab}: valore", errs)
        opt_text(s.get("testo_letto"), f"{lab}: testo_letto", errs)
        opt_text(s.get("riferimento_fonte"), f"{lab}: riferimento_fonte", errs)
        st, orig = s.get("status"), s.get("origine")
        check_meta(s, lab, errs, SCELTA_STATUSES, s.get("valore") is not None)
        linked = check_fonti_ids(s.get("fonti_ids"), by_id, lab, errs)
        if orig not in ORIGINI:
            errs.append(f"{lab}: origine '{orig}' non ammessa (ammesse: {', '.join(sorted(ORIGINI))})")
        elif orig == "letto_in_fonte":
            if st not in ("VERIFICATO", "DA_CONFERMARE", "CONFLITTO_FONTI", "NON_VERIFICABILE"):
                errs.append(f"{lab}: letto_in_fonte dà VERIFICATO (testo incollato e datato), DA_CONFERMARE (senza data), "
                            f"CONFLITTO_FONTI o NON_VERIFICABILE, non {st}")
            if not linked or any(f.get("testo_incollato") is not True for f in linked):
                errs.append(f"{lab}: letto_in_fonte richiede fonti_ids verso testi incollati ed esaminati")
            if st == "VERIFICATO" and (s.get("testo_letto") is None or s.get("riferimento_fonte") is None):
                errs.append(f"{lab}: VERIFICATO richiede testo_letto (le parole come scritte) e riferimento_fonte (il punto)")
            if st == "VERIFICATO" and any(f.get("status") != "VERIFICATO" for f in linked):
                errs.append(f"{lab}: VERIFICATO solo da fonti VERIFICATO (testo incollato e datato)")
            if st == "CONFLITTO_FONTI":
                if s.get("testo_letto") is not None:
                    errs.append(f"{lab}: CONFLITTO_FONTI (forma unica): testo_letto null, i due testi in fonti[]")
                if len([f for f in linked if f.get("status") == "VERIFICATO"]) < 2:
                    errs.append(f"{lab}: CONFLITTO_FONTI: fonti_ids elenca entrambi i testi, ciascuno VERIFICATO con la sua data")
        else:
            expected = "DICHIARATO" if orig == "richiesta_utente" else "PROPOSTA"
            # Tema 10: una richiesta dell'utente senza il dato che serve («i nostri colori», «quattro fasi» senza nomi) è
            # DA_CONFERMARE con valore null, e una domanda lo chiede.
            open_request = orig == "richiesta_utente" and st == "DA_CONFERMARE" and s.get("valore") is None
            if st != expected and not open_request:
                errs.append(f"{lab}: origine {orig} dà lo stato {expected}, non {st}")
            if any(s.get(k) is not None for k in ("testo_letto", "riferimento_fonte")) or s.get("fonti_ids"):
                errs.append(f"{lab}: testo_letto, riferimento_fonte e fonti_ids solo per una scelta letto_in_fonte")
            if orig == "adattamento_aigconsulting" and not any(
                    isinstance(s.get(k), str) and re.search(r"\badattament\w+", s[k], re.I) for k in ("motivazione", "note")):
                errs.append(f"{lab}: adattamento_aigconsulting si dichiara come adattamento nella motivazione o nella nota")
            texts = [s.get(k) for k in ("descrizione", "valore", "motivazione", "note") if isinstance(s.get(k), str)]
            if any(_neg_standard(strip_user_quotes(t)) for t in texts):
                errs.append(f"{lab}: una scelta {orig} non è «standard» né «ufficiale»: solo ciò che è letto in un testo incollato "
                            "ha origine letto_in_fonte")
        for k in ("descrizione", "motivazione"):
            if isinstance(s.get(k), str) and DUTY_RE.search(strip_user_quotes(s[k])):
                errs.append(f"{lab}: {k} neutra: niente «deve», «obbligatorio» (gli obblighi si leggono solo nei testi incollati)")
        texts = " ".join(s.get(k) for k in ("descrizione", "valore", "motivazione") if isinstance(s.get(k), str))
        if (s.get("elemento") == "identita_visiva" or IDENTITY_RE.search(NEGATED_IDENTITY_RE.sub(" ", texts))) \
                and not identity_ok and st != "NON_VERIFICABILE":
            errs.append(f"{lab}: stemma, logo o brand solo con identita_autorizzata DICHIARATO o VERIFICATO e non vuota "
                        "(default: nessuna identità; la richiesta non autorizzata va in refused)")
        if isinstance(s.get("id"), str):
            out[s["id"]] = st
    unique_ids(items, "scelte", errs)
    return out


# --- Registro delle verifiche ------------------------------------------------------------------------------------------
EVIDENCE_PASTED_RE = re.compile(r"\bincollat\w*", re.I)
EVIDENCE_RENDER_RE = re.compile(r"\b(?:res[ao]|render\w*|prodott\w*|generat\w*|eseguit\w*|calcolat\w*|osservat\w*|"
                                r"aperto|aperta|lanciat\w*)\b", re.I)
ASSISTIVE_RE = re.compile(r"\b(?:lettor\w*\s+di\s+schermo|screen\s*reader|NVDA|JAWS|VoiceOver|TalkBack|"
                          r"prov\w+\s+con\s+(?:gli\s+)?utent\w*|test\s+con\s+(?:gli\s+)?utent\w*|utenti\s+reali)\b", re.I)


def check_verifiche(items, by_id, errs, *, threshold_categories=()):
    """Registro dei controlli: `eseguito` true solo con evidenza (metodo, risultato, data) incollata o osservata in una
    resa prodotta; altrimenti controllo da fare. Soglia solo come letta in un testo incollato, affiancata senza giudizio.
    Restituisce {id: stato}."""
    out = {}
    for i, v in enumerate(items, 1):
        lab = f"verifica {i}"
        if not keys_exact(v, VERIFICA_KEYS, lab, errs):
            continue
        for f in ("controllo", "oggetto", "metodo"):
            if is_placeholder(v.get(f)):
                errs.append(f"{lab}: {f} reale richiesto")
        st = v.get("status")
        if st not in STATUSES:
            errs.append(f"{lab}: stato '{st}' fuori dal vocabolario skills-core 0.4.0")
        elif st not in VERIFICA_STATUSES:
            errs.append(f"{lab}: stato {st} non ammesso (ammessi: {', '.join(sorted(VERIFICA_STATUSES))})")
        opt_text(v.get("note"), f"{lab}: note", errs)
        for f in ("evidenza", "risultato", "soglia_letta"):
            opt_text(v.get(f), f"{lab}: {f}", errs)
        ev = v.get("eseguito")
        if not isinstance(ev, bool):
            errs.append(f"{lab}: eseguito deve essere true o false")
        elif ev:
            if st != "VERIFICATO":
                errs.append(f"{lab}: controllo eseguito con evidenza: stato VERIFICATO (l'evidenza, non l'esito)")
            prov = v.get("provenienza_evidenza")
            if prov not in PROVENIENZE:
                errs.append(f"{lab}: eseguito true richiede provenienza_evidenza ({', '.join(sorted(PROVENIENZE))})")
            if is_placeholder(v.get("evidenza")) or len(v["evidenza"].strip()) < 15:
                errs.append(f"{lab}: eseguito true richiede l'evidenza: strumento o metodo e ciò che si è osservato")
            elif prov == "output_incollato" and not EVIDENCE_PASTED_RE.search(v["evidenza"]):
                errs.append(f"{lab}: output_incollato: l'evidenza dice che l'output è incollato dall'utente")
            elif prov == "resa_prodotta" and not EVIDENCE_RENDER_RE.search(v["evidenza"]):
                errs.append(f"{lab}: resa_prodotta: l'evidenza dice quale resa è stata prodotta e osservata")
            if parse_date(v.get("data_esecuzione")) is None:
                errs.append(f"{lab}: eseguito true richiede data_esecuzione AAAA-MM-GG")
            if is_placeholder(v.get("risultato")):
                errs.append(f"{lab}: eseguito true richiede il risultato osservato (misura o testo, senza giudizio)")
            if isinstance(v.get("evidenza"), str) and THIRD_PARTY_RE.search(v["evidenza"]):
                errs.append(f"{lab}: un esito riferito da un terzo non è evidenza: eseguito false, DICHIARATO con provenienza")
            if prov == "resa_prodotta" and isinstance(v.get("metodo"), str) and ASSISTIVE_RE.search(v["metodo"]):
                errs.append(f"{lab}: prove con lettori di schermo o con utenti: eseguite solo con output o resoconto incollato "
                            "(output_incollato), mai come resa prodotta dall'agente")
        else:
            if any(v.get(f) is not None for f in ("provenienza_evidenza", "evidenza", "data_esecuzione", "risultato")):
                errs.append(f"{lab}: controllo non eseguito: provenienza_evidenza, evidenza, data_esecuzione e risultato null")
            if st == "VERIFICATO":
                errs.append(f"{lab}: VERIFICATO solo per un controllo eseguito con evidenza; da fare: PROPOSTA o DA_CONFERMARE")
            if st in ("DA_CONFERMARE", "NON_VERIFICABILE", "NON_APPLICABILE", "DICHIARATO") and v.get("note") is None:
                errs.append(f"{lab}: {st} richiede una nota")
            if st in ("DICHIARATO", "NON_APPLICABILE") and isinstance(v.get("note"), str) and not DECL_RE.search(v["note"]):
                errs.append(f"{lab}: {st} solo per dichiarazione dell'utente: la nota cita il messaggio")
        linked = check_fonti_ids(v.get("fonti_ids"), by_id, lab, errs)
        if v.get("soglia_letta") is not None:
            ok = [f for f in linked if f.get("status") == "VERIFICATO"
                  and (not threshold_categories or f.get("categoria") in threshold_categories)]
            if not ok:
                errs.append(f"{lab}: soglia_letta solo come letta in un testo del criterio incollato e datato (fonti_ids verso "
                            "una fonte VERIFICATO): mai a memoria")
        if isinstance(v.get("id"), str):
            out[v["id"]] = st
    unique_ids(items, "verifiche", errs)
    return out


# --- Artefatto ---------------------------------------------------------------------------------------------------------
def check_artefatto(a, tipi, errs):
    if not keys_exact(a, ARTEFATTO_KEYS, "artefatto", errs):
        return False
    if a.get("tipo") not in tipi:
        errs.append(f"artefatto: tipo '{a.get('tipo')}' non ammesso (ammessi: {', '.join(sorted(tipi))})")
    if is_placeholder(a.get("descrizione")) or len(a["descrizione"].strip()) < 15:
        errs.append("artefatto: descrizione reale (almeno 15 caratteri) di ciò che è stato prodotto o che si produrrebbe")
    if not isinstance(a.get("prodotto"), bool):
        errs.append("artefatto: prodotto deve essere true o false")
    elif a["prodotto"] and a.get("motivo_non_prodotto") is not None:
        errs.append("artefatto: motivo_non_prodotto null se l'artefatto è prodotto")
    elif not a["prodotto"] and (is_placeholder(a.get("motivo_non_prodotto")) or len(a["motivo_non_prodotto"].strip()) < 15):
        errs.append("artefatto: motivo_non_prodotto reale (almeno 15 caratteri) se l'artefatto non è prodotto")
    return True


# --- Domande, rinvii, rifiuti, intestazione ---------------------------------------------------------------------------
REQUEST = "RICHIESTA_TESTO"  # pseudo-stato: fonte PROPOSTA o voce DICHIARATO di cui si chiede il testo o l'output
SECTION = "SEZIONE_VUOTA"    # pseudo-stato: registro vuoto


def question_targets(doc, brief_status, scelte_st, verifiche_st, by_id):
    """{bersaglio: stato} su cui una domanda può vertere."""
    t = dict(brief_status)
    for k, v in scelte_st.items():
        t.setdefault(k, v)
    for k, v in verifiche_st.items():
        t.setdefault(k, v)
    for k, f in by_id.items():
        if f.get("status") == "PROPOSTA":
            t[k] = REQUEST
    for name in ("scelte", "verifiche"):
        if doc.get(name) == []:
            t.setdefault(name, SECTION)
    return t


def essential_of(res, essentials, by_id, essential_sources):
    """Tema 2: una domanda che chiede di incollare un testo può risolvere il dato essenziale o l'id della fonte PROPOSTA
    della categoria che lo porta (`essential_sources`: {essenziale: categoria}); restituisce l'essenziale risolto o None."""
    if res in essentials:
        return res
    f = (by_id or {}).get(res)
    if isinstance(f, dict) and f.get("status") == "PROPOSTA":
        for k in essentials:
            if (essential_sources or {}).get(k) == f.get("categoria"):
                return k
    return None


def check_questions(doc, targets, essentials, errs, by_id=None, essential_sources=None):
    """Domande: al massimo 3; ordine unico: prima gli essenziali aperti nell'ordine della SKILL (anche tramite la fonte
    PROPOSTA che li porta), poi le altre."""
    qs = doc["questions"]
    if len(qs) > MAX_QUESTIONS:
        errs.append(f"questions: massimo {MAX_QUESTIONS} domande per volta (trovate {len(qs)})")
    resolved, qids, ess_at, other_at = set(), set(), [], []
    for i, q in enumerate(qs, 1):
        lab = f"domanda {i}"
        if not keys_exact(q, QUESTION_KEYS, lab, errs):
            continue
        if is_placeholder(q.get("id")) or q.get("id") in qids:
            errs.append(f"{lab}: id reale e univoco richiesto")
        qids.add(q.get("id"))
        text = q.get("text")
        if is_placeholder(text) or len(text.strip()) < 10:
            errs.append(f"{lab}: testo reale richiesto")
        elif text.count("?") != 1:
            errs.append(f"{lab}: una domanda per dato: esattamente un punto interrogativo")
        res = q.get("resolves")
        st = targets.get(res)
        asks_text = isinstance(text, str) and DOC_REQUEST_RE.search(text) is not None
        ok = st in OPEN or st in (REQUEST, SECTION) or (st == "PROPOSTA" and res in brief_names(doc)) \
            or (st in ("DICHIARATO", "PROPOSTA") and asks_text)
        if res not in targets:
            errs.append(f"{lab}: resolves '{res}' non è un dato del brief, una voce o un registro vuoto della scheda")
        elif not ok:
            errs.append(f"{lab}: resolves '{res}' ha stato {st}: la domanda riguarda solo dati aperti (MANCANTE, DA_CONFERMARE, "
                        "NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA del brief), una fonte da incollare, un registro vuoto o "
                        "(chiedendone il testo o l'output) una voce DICHIARATO o un controllo da fare")
        elif res in resolved:
            errs.append(f"{lab}: '{res}' è già oggetto di un'altra domanda")
        resolved.add(res)
        ess = essential_of(res, essentials, by_id, essential_sources)
        (ess_at if ess and targets.get(ess) in OPEN else other_at).append(i)
    effective = [essential_of(q.get("resolves"), essentials, by_id, essential_sources) for q in qs if isinstance(q, dict)]
    order = [essentials.index(k) for k in effective if k and targets.get(k) in OPEN]
    if order != sorted(order) or (ess_at and other_at and min(other_at) < max(ess_at)):
        errs.append("questions: priorità ai dati essenziali: prima quelli aperti, nell'ordine della SKILL, poi le altre domande "
                    "(un essenziale DICHIARATO solo citato non è aperto: la domanda che ne chiede il testo viene dopo)")
    open_ess = [k for k in essentials if targets.get(k) in OPEN]
    need = min(MAX_QUESTIONS, len(open_ess))
    if len(set(effective) & set(open_ess)) < need:
        errs.append(f"questions: dati essenziali aperti ({', '.join(open_ess)}): servono almeno {need} domande che li risolvano, "
                    "nell'ordine di priorità")
    conflicts = [k for k, v in targets.items() if v == "CONFLITTO_FONTI"]
    if conflicts and not (resolved & set(conflicts)) and len(qs) < MAX_QUESTIONS:
        errs.append("questions: una voce in CONFLITTO_FONTI: una domanda chiede quale testo fa fede (la skill non sceglie)")
    return resolved


def brief_names(doc):
    return set(doc.get("brief") or {}) if isinstance(doc.get("brief"), dict) else set()


def check_aux(doc, self_name, errs):
    allowed = DESIGN_SKILLS - {self_name}
    for i, r in enumerate(doc["rinvii"], 1):
        if keys_exact(r, {"skill", "motivo"}, f"rinvio {i}", errs):
            if r.get("skill") == self_name:
                errs.append(f"rinvio {i}: una skill non rinvia a se stessa")
            elif r.get("skill") not in allowed:
                errs.append(f"rinvio {i}: '{r.get('skill')}' non è una skill del repo (ammesse: {', '.join(sorted(allowed))})")
            if is_placeholder(r.get("motivo")) or len(r["motivo"].strip()) < 15:
                errs.append(f"rinvio {i}: motivo reale (almeno 15 caratteri) richiesto")
            elif LINK_RE.search(r["motivo"]):
                errs.append(f"rinvio {i}: il rinvio è solo testo, niente link o percorsi")
    for i, nc in enumerate(doc["not_covered"], 1):
        if keys_exact(nc, {"topic", "reason"}, f"not_covered {i}", errs):
            for f in ("topic", "reason"):
                if is_placeholder(nc.get(f)):
                    errs.append(f"not_covered {i}: {f} reale richiesto")
    for i, rf in enumerate(doc["refused"], 1):
        if keys_exact(rf, {"request", "reason"}, f"refused {i}", errs):
            for f in ("request", "reason"):
                if is_placeholder(rf.get(f)):
                    errs.append(f"refused {i}: {f} reale richiesto")
            if isinstance(rf.get("request"), str) and QUOTE_RE.search(rf["request"]):
                errs.append(f"refused {i}: il rifiuto nomina il tema, senza citare il contenuto richiesto")


def check_header(doc, self_name, errs, extra_keys=()):
    """Intestazione e chiavi del livello superiore: TOP_KEYS più le sezioni proprie della skill (`extra_keys`, validate
    dalla skill nella sua funzione `extra`)."""
    if not isinstance(doc, dict):
        errs.append("la scheda deve essere un oggetto JSON")
        return False
    if not keys_exact(doc, TOP_KEYS | set(extra_keys), "scheda", errs):
        return False
    if doc["scheda_version"] != "1.0":
        errs.append("scheda_version: atteso '1.0'")
    if doc["skill"] != self_name:
        errs.append(f"skill: atteso '{self_name}'")
    if is_placeholder(doc["request_summary"]):
        errs.append("request_summary: testo reale richiesto")
    outcome, reason = doc["outcome"], doc["outcome_reason"]
    if outcome not in OUTCOMES:
        errs.append(f"outcome: '{outcome}' non ammesso (ammessi: {', '.join(sorted(OUTCOMES))})")
    if outcome == "COMPLETO" and reason is not None:
        errs.append("outcome_reason: null se l'esito è COMPLETO")
    elif outcome in OUTCOMES - {"COMPLETO"} and (is_placeholder(reason) or len(reason.strip()) < 15):
        errs.append("outcome_reason: motivo reale (almeno 15 caratteri) se l'esito non è COMPLETO")
    bad = [k for k in LISTS if not isinstance(doc[k], list)]
    for k in bad:
        errs.append(f"{k}: atteso elenco")
    if not isinstance(doc["brief"], dict):
        errs.append("brief: atteso oggetto")
        bad.append("brief")
    return not bad


# --- Esito -------------------------------------------------------------------------------------------------------------
def outcome_rules(doc, errs, *, brief_status, essentials, categories, scelte_st, verifiche_st, by_id, resolved,
                  extra_blockers=(), optional_categories=None):
    """Esito, nell'ordine: BLOCCATO_DA_DATI (essenziale MANCANTE o DA_CONFERMARE), BLOCCATO_DA_FONTI (essenziale in
    CONFLITTO_FONTI o NON_VERIFICABILE), poi PARZIALE o COMPLETO."""
    # Tema 5: BLOCCATO_DA_FONTI solo con un essenziale in conflitto nel suo insieme; se il conflitto sta in una scelta, è un
    # conflitto su una parte: solo quella scelta in CONFLITTO_FONTI, l'essenziale resta noto per il resto, esito PARZIALE.
    part = sorted(k for k, st in scelte_st.items() if st == "CONFLITTO_FONTI")
    for k in essentials:
        if brief_status.get(k) == "CONFLITTO_FONTI" and part:
            errs.append(f"brief.{k}: il conflitto riguarda una parte (scelte {', '.join(part)} in CONFLITTO_FONTI): va in "
                        f"CONFLITTO_FONTI solo la voce che diverge, {k} resta noto per il resto (VERIFICATO) ed esito "
                        "PARZIALE; BLOCCATO_DA_FONTI solo se l'essenziale nel suo insieme è in conflitto (nessuna scelta ne "
                        "deriva)")
    unknown = [k for k in essentials if brief_status.get(k) in ("MANCANTE", "DA_CONFERMARE")]
    stuck = [k for k in essentials if brief_status.get(k) in ("CONFLITTO_FONTI", "NON_VERIFICABILE")]
    required = "BLOCCATO_DA_DATI" if unknown else "BLOCCATO_DA_FONTI" if stuck else None
    outcome = doc["outcome"]
    cats = {}
    for f in by_id.values():
        cats.setdefault(f.get("categoria"), []).append(f.get("status"))
    # Tema 3: le categorie della skill si elencano sempre, anche in una scheda bloccata; una categoria facoltativa solo se
    # il dato corrispondente è detto (`optional_categories`: {categoria: funzione(doc) -> True se va elencata}).
    optional = optional_categories or {}
    required_cats = {c for c in categories if c not in optional or optional[c](doc)}
    missing_cats = sorted(required_cats - set(cats))
    if missing_cats:
        errs.append("fonti_da_consultare: le categorie della skill si elencano sempre, anche in una scheda bloccata, come "
                    "PROPOSTA se il testo non è incollato (mancano: " + ", ".join(missing_cats) + ")")
    art = doc.get("artefatto") if isinstance(doc.get("artefatto"), dict) else {}
    examined = [f for f in by_id.values() if f.get("examined") is True]
    # Tema 2: un testo c'è anche quando è incollato come dato del brief (contenuto letto, oggetto incollato).
    pasted_brief = [k for k, f in doc["brief"].items() if isinstance(f, dict) and (f.get("examined") is True or (
        f.get("status") == "DICHIARATO" and isinstance(f.get("note"), str) and PASTED_NOTE_RE.search(f["note"])))]
    if required:
        why = ", ".join(unknown or stuck)
        if outcome != required:
            errs.append(f"outcome {outcome} incompatibile: dati essenziali aperti ({why}): esito richiesto {required}")
        if not doc["questions"]:
            errs.append(f"outcome {required} richiede almeno una domanda (sul dato o sul testo che sblocca la scheda)")
        if art.get("prodotto") is True:
            errs.append("artefatto: in una scheda bloccata l'artefatto non è prodotto (motivo_non_prodotto lo dice)")
        for coll in ("scelte", "verifiche"):
            for i, it in enumerate(doc[coll], 1):
                if isinstance(it, dict) and it.get("status") == "PROPOSTA":
                    errs.append(f"{coll} {i}: voce PROPOSTA in una scheda bloccata: scelte e verifiche riportano solo ciò che "
                                "l'utente ha dichiarato o che si legge in un testo fornito (le fonti restano elencate per "
                                "categoria, PROPOSTA se non incollate)")
        return
    if outcome in ("BLOCCATO_DA_DATI", "BLOCCATO_DA_FONTI"):
        errs.append(f"outcome {outcome} senza un dato essenziale aperto: usare PARZIALE o COMPLETO")
        return
    if not examined and not pasted_brief and len(doc["questions"]) < MAX_QUESTIONS and by_id:
        wanted = {k for k, f in by_id.items() if f.get("status") == "PROPOSTA"}
        asks = any(isinstance(q, dict) and q.get("resolves") in brief_names(doc) and isinstance(q.get("text"), str)
                   and DOC_REQUEST_RE.search(q["text"]) for q in doc["questions"])
        if wanted and not (resolved & wanted) and not asks:
            errs.append("questions: nessuna fonte incollata ed esaminata: una domanda chiede di incollare un testo (resolves: "
                        "il dato del brief a cui il testo serve oppure l'id di una fonte PROPOSTA)")
    blockers = []
    for k, st in brief_status.items():
        fact = doc["brief"].get(k) or {}
        if st in KNOWN or st == "NON_APPLICABILE":
            continue
        if k == "identita_autorizzata" and st == "PROPOSTA" and fact.get("value") == []:
            continue  # default: nessuna identità
        blockers.append(f"dato del brief '{k}' {st}")
    if any(st not in ("VERIFICATO", "DICHIARATO", "PROPOSTA") for st in scelte_st.values()):
        blockers.append("scelte da confermare o in conflitto")
    if not verifiche_st:
        blockers.append("nessun controllo registrato")
    elif not any(isinstance(v, dict) and v.get("eseguito") is True for v in doc["verifiche"]):
        blockers.append("nessun controllo eseguito con evidenza")
    if any(st not in ("VERIFICATO", "NON_APPLICABILE") for st in verifiche_st.values()):
        blockers.append("controlli da fare (non eseguiti)")
    for c in sorted(categories):
        if any(s not in ("VERIFICATO", "NON_APPLICABILE") for s in cats.get(c, [])):
            blockers.append(f"fonti '{c}' non incollate o non esaminate")
            break
    if not examined:
        blockers.append("nessun testo incollato ed esaminato")
    if art.get("prodotto") is not True:
        blockers.append("artefatto non prodotto")
    if doc["questions"] or doc["refused"] or doc["not_covered"]:
        blockers.append("domande aperte, richieste rifiutate o temi non coperti")
    blockers.extend(extra_blockers)
    if outcome == "COMPLETO" and blockers:
        errs.append("outcome COMPLETO incompatibile: " + "; ".join(blockers))
    if outcome == "PARZIALE" and not blockers:
        errs.append("nessun dato aperto, controllo da fare o rifiuto: l'esito è COMPLETO")


# --- Validazione completa ----------------------------------------------------------------------------------------------
def brief_said(key):
    """Per `optional_categories`: True se il dato `key` del brief è detto (né MANCANTE né PROPOSTA)."""
    def said(doc):
        f = doc.get("brief", {}).get(key) if isinstance(doc.get("brief"), dict) else None
        return isinstance(f, dict) and f.get("status") not in ("MANCANTE", "PROPOSTA", None)
    return said


# Tema 6: regola del mandato. `mandato` è DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta
# un contenuto; MANCANTE solo senza un artefatto concreto, per pareri o garanzie senza oggetto o con «tutti»/«qualsiasi»
# riferito al soggetto. Controllo (come il Tema 2 dei fondi): `mandato` MANCANTE mentre la scheda registra un contenuto del
# messaggio (un altro dato del brief detto, esclusi formato, identità e riferimento al kit; un testo incollato ed esaminato;
# una voce dichiarata o letta) è incoerente, salvo «tutti»/«qualsiasi» riferito al soggetto nella nota.
CONTENT_EXCLUDED = {"mandato", "formato", "identita_autorizzata", "riferimento_design_system"}


def check_mandate_content(doc, by_id, errs):
    brief = doc.get("brief") if isinstance(doc.get("brief"), dict) else {}
    m = brief.get("mandato")
    if not isinstance(m, dict) or m.get("status") != "MANCANTE":
        return
    if isinstance(m.get("note"), str) and ANY_SUBJECT_RE.search(m["note"]):
        return
    said = sorted(k for k, f in brief.items() if k not in CONTENT_EXCLUDED and isinstance(f, dict)
                  and f.get("status") in KNOWN)
    if said:
        errs.append(f"brief.mandato: il messaggio porta un contenuto (dati del brief detti: {', '.join(said)}): "
                    "`mandato` è DICHIARATO con le parole "
                    "dell'utente, non MANCANTE; MANCANTE solo senza un artefatto concreto, per pareri o garanzie senza "
                    "oggetto o con «tutti»/«qualsiasi» riferito al soggetto")


def identity_authorized(brief):
    f = brief.get("identita_autorizzata") if isinstance(brief, dict) else None
    return isinstance(f, dict) and f.get("status") in KNOWN and isinstance(f.get("value"), list) and bool(f["value"])


def validate_scheda(doc, *, name, essentials, brief_keys, list_keys=("identita_autorizzata",), elementi, artefatti,
                    categories, threshold_categories=(), extra_text_checks=(), extra=None, extra_keys=(),
                    extra_targets=None, essential_sources=None, optional_categories=None, brief_proposals=()):
    """Validazione comune della scheda. `extra(doc, ctx, errs)` aggiunge le regole proprie della skill e può restituire
    motivi per cui la scheda non è COMPLETO. `extra_keys`: sezioni del livello superiore proprie della skill (ad esempio il
    piano dell'orchestratore), obbligatorie e validate da `extra`. `extra_targets(doc)`: {bersaglio: stato} di voci proprie
    della skill su cui una domanda può vertere (ad esempio i prerequisiti di un passo del piano). `essential_sources`:
    {essenziale: categoria di fonte che ne porta il testo} (default: la categoria con lo stesso nome); una domanda che
    chiede di incollare quel testo può risolvere l'id della fonte PROPOSTA al posto dell'essenziale (Tema 2). Restituisce
    l'elenco degli errori (vuoto = scheda valida). `optional_categories`: {categoria: funzione(doc) -> bool}: categorie
    facoltative, da elencare solo quando la funzione dice che il dato corrispondente è detto (Tema 3). `brief_proposals`:
    dati del brief che la skill può avere PROPOSTA oltre a `identita_autorizzata` (i `dati` d'esempio dichiarati inventati);
    ogni altro dato non detto è MANCANTE, mai PROPOSTA (Tema 4)."""
    errs = check_forbidden(doc, extra_text_checks)
    if not check_header(doc, name, errs, extra_keys):
        return errs
    brief = doc["brief"]
    if not keys_exact(brief, set(brief_keys), "brief", errs):
        return errs
    for k in brief_keys:
        if not check_fact(brief[k], f"brief.{k}", errs, list_value=k in list_keys):
            return errs
    brief_status = {k: brief[k].get("status") for k in brief_keys}
    for k in brief_keys:
        if k != "identita_autorizzata" and k not in brief_proposals and brief[k].get("status") == "PROPOSTA":
            errs.append(f"brief.{k}: un dato del brief non detto è MANCANTE, mai PROPOSTA (la skill non propone i dati del "
                        "brief; PROPOSTA solo per identita_autorizzata [] senza dichiarazione)")
    id_fact = brief.get("identita_autorizzata")
    if isinstance(id_fact, dict) and id_fact.get("status") == "PROPOSTA" and id_fact.get("value") != []:
        errs.append("brief.identita_autorizzata: senza dichiarazione dell'utente il default è nessuna identità (value [], "
                    "PROPOSTA); un elenco di elementi richiede DICHIARATO o VERIFICATO")
    check_artefatto(doc["artefatto"], artefatti, errs)
    by_id = check_fonti(doc["fonti_da_consultare"], categories, errs)
    scelte_st = check_scelte(doc["scelte"], elementi, by_id, identity_authorized(brief), errs)
    verifiche_st = check_verifiche(doc["verifiche"], by_id, errs, threshold_categories=threshold_categories)
    art = doc["artefatto"] if isinstance(doc["artefatto"], dict) else {}
    art_text = " ".join(x for x in (art.get("descrizione"), art.get("motivo_non_prodotto")) if isinstance(x, str))
    if IDENTITY_RE.search(NEGATED_IDENTITY_RE.sub(" ", art_text)) and not identity_authorized(brief):
        errs.append("artefatto: stemma, logo o brand solo con identita_autorizzata DICHIARATO o VERIFICATO e non vuota")
    ids = set(brief_keys)
    for coll in (scelte_st, verifiche_st, by_id):
        dup = ids & set(coll)
        if dup:
            errs.append(f"id ripetuti fra registri o con i dati del brief: {', '.join(sorted(dup))}")
        ids |= set(coll)
    targets = question_targets(doc, brief_status, scelte_st, verifiche_st, by_id)
    if extra_targets:
        for k, v in (extra_targets(doc) or {}).items():
            if k in targets:
                errs.append(f"id '{k}' della sezione propria della skill ripetuto fra i registri o i dati del brief")
            targets[k] = v
    if essential_sources is None:
        essential_sources = {k: k for k in essentials if k in categories}
    resolved = check_questions(doc, targets, essentials, errs, by_id, essential_sources)
    if "mandato" in essentials:
        check_mandate_content(doc, by_id, errs)
    check_aux(doc, name, errs)
    ctx = {"brief_status": brief_status, "scelte": scelte_st, "verifiche": verifiche_st, "fonti": by_id}
    extra_blockers = (extra(doc, ctx, errs) or ()) if extra else ()
    outcome_rules(doc, errs, brief_status=brief_status, essentials=essentials, categories=categories,
                  scelte_st=scelte_st, verifiche_st=verifiche_st, by_id=by_id, resolved=resolved,
                  extra_blockers=extra_blockers, optional_categories=optional_categories)
    return errs


def run_cli(argv, name, validate):
    if len(argv) != 2:
        print(f"Uso: python3 scripts/{name} scheda.json (dalla cartella della skill)")
        return 2
    try:
        doc = json.loads(pathlib.Path(argv[1]).read_text(encoding="utf-8"))
    except (OSError, ValueError) as e:
        print(f"ERRORE lettura: {e}")
        return 2
    errs = validate(doc)
    for e in errs:
        print("ERRORE", e)
    print(f"FAIL ({len(errs)} errori)" if errs else "PASS")
    return 1 if errs else 0
