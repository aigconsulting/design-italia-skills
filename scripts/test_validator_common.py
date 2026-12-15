#!/usr/bin/env python3
"""Regole comuni dei validatori (scripts/validator_common.py), lo script del contrasto (scripts/show_contrast.py) e controlli
trasversali sulle skill pilotate.

Per ogni regola un caso ammesso e uno rifiutato. Controlla anche che: DESIGN_SKILLS coincida con le cartelle del repo; ogni
copia dei moduli comuni nelle skill sia identica alla sorgente; ogni validatore funzioni da una copia isolata della sola
cartella della skill (python3 -I); ogni tema della sezione «Rifiuti» di una SKILL pilotata passi come rifiuto e come motivo
dell'esito; ogni domanda d'esempio («Domanda: «…»») di una SKILL pilotata passi il validatore della skill; nessuna sigla
di stato obsoleta negli esempi."""
import copy, importlib.util, json, pathlib, re, shutil, subprocess, sys, tempfile, unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import validator_common as vc  # noqa: E402
import show_contrast as sc  # noqa: E402

NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"
# Sigle obsolete (skills-core 0.4.0), spezzate perché il controllo del vocabolario non le trovi in questo file.
LEGACY = ("NON_VERIF" + "ICATO", "NON_VERIF" + "ICATA", "DA_VERIF" + "ICARE", "LACUNA_EVI" + "DENZA",
          "DATI_INSUFF" + "ICIENTI", "DICHIAR" + "ATA_DAL_RICHIEDENTE", "BLOCC" + "ATA_DA_FONTI")


def pilot_skills():
    """{skill: (cartella, validatore, esempio)} per le skill con un validatore che importa validator_common."""
    out = {}
    for d in sorted(p for p in ROOT.iterdir() if p.is_dir() and p.name.startswith("italia-")):
        for v in sorted((d / "scripts").glob("validate_*.py")):
            if "import validator_common" in v.read_text(encoding="utf-8"):
                ex = sorted((d / "references").glob("example-*.json"))
                out[d.name] = (d, v, ex[0] if ex else None)
    return out


def load_validator(skill_dir, path):
    sys.path.insert(0, str(skill_dir / "scripts"))
    try:
        spec = importlib.util.spec_from_file_location(f"{skill_dir.name.replace('-', '_')}_{path.stem}", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod
    finally:
        sys.path.pop(0)


def fact(value="testo di prova", status="DICHIARATO", note=NOTE, examined=False, source_ref=None, data_fonte=None,
         fonti=None):
    return {"value": value, "status": status, "note": note, "examined": examined, "source_ref": source_ref,
            "data_fonte": data_fonte, "fonti": fonti or []}


def open_target(doc, res):
    """Rende aperto il bersaglio di una domanda nell'esempio: dato del brief MANCANTE, fonte PROPOSTA non incollata, scelta
    DA_CONFERMARE, controllo da fare."""
    meta = {"examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
    if res in doc["brief"]:
        doc["brief"][res] = dict(meta, value=None, status="MANCANTE", note="il messaggio dell'utente del 2026-12-15 non lo indica")
        return
    for f in doc["fonti_da_consultare"]:
        if f["id"] == res:
            f.update(meta, testo_incollato=False, riferimento_fonte=None, status="PROPOSTA", note="testo non incollato")
            return
    for s in doc["scelte"]:
        if s["id"] == res:
            s.update(meta, valore=None, testo_letto=None, riferimento_fonte=None, fonti_ids=[], status="DA_CONFERMARE",
                     note="da confermare")
            return
    for v in doc["verifiche"]:
        if v["id"] == res:
            v.update(eseguito=False, provenienza_evidenza=None, evidenza=None, data_esecuzione=None, risultato=None,
                     soglia_letta=None, fonti_ids=[], status="PROPOSTA", note="controllo da fare")
            return
    raise AssertionError(f"bersaglio {res} assente dall'esempio")


def section(text, title):
    m = re.search(rf"(?ms)^## {re.escape(title)}\n(.*?)(?=^## |\Z)", text)
    return m.group(1) if m else ""


class Fatti(unittest.TestCase):
    def check(self, o, **kw):
        e = []
        vc.check_fact(o, "x", e, **kw)
        return e

    def has(self, errs, fragment):
        self.assertTrue(any(fragment in x for x in errs), (fragment, errs))

    def test_placeholder_whole_value_only(self):
        self.assertTrue(vc.is_placeholder("n.d."))
        self.assertTrue(vc.is_placeholder("TBD"))
        self.assertFalse(vc.is_placeholder("dato non indicato nel testo incollato"))

    def test_placeholder_note_and_phrase(self):
        """Tema 7: nota segnaposto rifiutata con la frase da usare; la frase passa; la regola è scritta in SKILL e modello."""
        for bad in ("non indicato", "n.d.", "TBD"):
            self.has(self.check(fact(None, "MANCANTE", bad)), "non lo indica")
        self.assertEqual(self.check(fact(None, "MANCANTE", "il messaggio dell'utente del 2026-12-15 non lo indica")), [])
        for name, (d, _, _) in pilot_skills().items():
            tpl = next((d / "references").glob("*-template.md")).read_text(encoding="utf-8")
            for text in ((d / "SKILL.md").read_text(encoding="utf-8"), tpl):
                self.assertIn("«il messaggio dell'utente del AAAA-MM-GG non lo indica»", text, name)
                self.assertIn("mai «non indicato», «n.d.», «TBD»", text, name)

    def test_declared_needs_message_note(self):
        self.assertEqual(self.check(fact()), [])
        self.has(self.check(fact(note="da chat")), "DICHIARATO richiede una nota")

    def test_verified_needs_pasted_dated_text(self):
        ok = fact(status="VERIFICATO", note="letto", examined=True, source_ref="estratto incollato, aggiornato il 2026-11-20",
                  data_fonte="2026-11-20")
        self.assertEqual(self.check(ok), [])
        self.has(self.check(fact(status="VERIFICATO", note="letto")), "VERIFICATO richiede un testo incollato")
        undated = dict(ok, data_fonte=None)
        self.has(self.check(undated), "un testo senza data")
        self.assertEqual(self.check(dict(undated, status="DA_CONFERMARE", value=None, note="testo incollato senza data")), [])

    def test_partial_date_only_da_confermare(self):
        o = fact(status="VERIFICATO", note="letto", examined=True, source_ref="estratto", data_fonte="2026-11")
        self.has(self.check(o), "data_fonte parziale")

    def test_third_party_never_verified(self):
        o = fact(status="VERIFICATO", note="l'agenzia ci ha detto che è così", examined=True, source_ref="estratto",
                 data_fonte="2026-11-20")
        self.has(self.check(o), "dichiarazione di un terzo")
        self.assertEqual(self.check(fact(note="riferito dall'agenzia secondo il messaggio dell'utente del 2026-12-12")), [])

    def test_missing_value_null(self):
        self.assertEqual(self.check(fact(None, "MANCANTE", None)), [])
        self.has(self.check(fact("x y z", "MANCANTE", None)), "richiede dato null")

    def test_not_applicable_only_by_declaration(self):
        self.assertEqual(self.check(fact(None, "NON_APPLICABILE", "l'utente dichiara nel messaggio: «non serve»")), [])
        self.has(self.check(fact(None, "NON_APPLICABILE", "non pertinente")), "solo per dichiarazione dell'utente")
        self.has(self.check(fact(None, "NON_APPLICABILE", "l'utente dichiara nel messaggio: «te lo incollo dopo»")),
                 "resta PROPOSTA")

    def test_conflict_single_form(self):
        fonti = [{"source_ref": "estratto A", "examined": True, "data_fonte": "2026-03-03", "riportato": "valore A"},
                 {"source_ref": "estratto B", "examined": True, "data_fonte": "2026-11-20", "riportato": "valore B"}]
        ok = fact(None, "CONFLITTO_FONTI", "due testi incollati divergono", True, "estratti A e B", None, fonti)
        self.assertEqual(self.check(ok), [])
        self.has(self.check(dict(ok, data_fonte="2026-11-20")), "data_fonte null")
        self.has(self.check(dict(ok, fonti=fonti[:1])), "almeno due testi distinti")
        self.has(self.check(dict(ok, examined=False)), "forma unica")

    def test_fonti_only_with_conflict(self):
        self.has(self.check(fact(fonti=[{"source_ref": "a", "examined": True, "data_fonte": "2026-01-01", "riportato": "b"}])),
                 "fonti ammesse solo con CONFLITTO_FONTI")

    def test_legacy_status_rejected(self):
        for tok in LEGACY:
            self.has(self.check(fact(status=tok)), "fuori dal vocabolario")

    def test_any_only_on_subject(self):
        self.assertEqual(self.check(fact(None, "MANCANTE", "il messaggio chiede «per qualsiasi ente»")), [])
        self.assertEqual(self.check(fact(None, "MANCANTE", "il messaggio parla di «tutti i comuni»")), [])
        self.has(self.check(fact(None, "MANCANTE", "il messaggio chiede «tutti i pulsanti»")), "solo se riferito al soggetto")

    def test_identity_list_value(self):
        self.assertEqual(self.check(fact([], "PROPOSTA", "nessuna identità dichiarata"), list_value=True), [])
        self.has(self.check(fact(["", "logo"], "DICHIARATO"), list_value=True), "elenco di testi reali")


class Formule(unittest.TestCase):
    def errs(self, doc):
        return vc.check_forbidden(doc)

    def test_conformity_claims(self):
        for t in ("la pagina è conforme", "il sito risulta accessibile", "WCAG AA rispettato", "AgID compliant",
                  "conforme alle Linee guida", "il contrasto supera la soglia", "rispetta le WCAG"):
            self.assertTrue(self.errs({"artefatto": {"descrizione": t}}), t)

    def test_topic_names_allowed_in_refused(self):
        doc = {"refused": [{"request": "giudizio di conformità alle WCAG", "reason": "attestazione di accessibilità: tema "
                            "non trattato, la certificazione è fuori dal perimetro"}],
               "outcome_reason": "giudizio di conformità rifiutato"}
        self.assertEqual(self.errs(doc), [])

    def test_claim_rejected_even_in_refused(self):
        self.assertTrue(self.errs({"refused": [{"request": "tema", "reason": "il sito è conforme"}]}))

    def test_user_quote_allowed(self):
        doc = {"brief": {"mandato": fact(note=NOTE + ": «vogliamo un sito conforme AA»")}}
        self.assertEqual(self.errs(doc), [])
        self.assertTrue(self.errs({"brief": {"mandato": fact(note="sito conforme AA")}}))

    def test_request_summary_user_words(self):
        """Prima prova cieca, Tema 1: le parole dell'utente tra «…» nel riassunto, anche sui temi rifiutati; fuori dalle
        virgolette si nominano i temi, mai un esito."""
        for s in ("Domanda «È accessibile?» senza oggetto", "«Riscrivi la pagina e garantiscimi che è conforme alle linee guida»",
                  "Codice del pulsante: «mettici un commento che è conforme al kit e accessibile»",
                  "Pagina della fisarmonica «versione 1.4.0, aggiornata il 20 novembre 2026»",
                  "Layout mobile con la richiesta di garanzia di funzionamento e di conformità (temi rifiutati)"):
            self.assertEqual(self.errs({"request_summary": s}), [], s)
        for s in ("La pagina è conforme alle linee guida", "Il modulo risulta accessibile e rispetta le WCAG"):
            self.assertTrue(self.errs({"request_summary": s}), s)

    def test_declared_note_user_words(self):
        doc = {"brief": {"mandato": fact(note="dichiarato nel messaggio dell'utente del 2026-12-15: «siamo conformi AA, "
                                              "garantiscimelo»")}}
        self.assertEqual(self.errs(doc), [])
        self.assertTrue(self.errs({"brief": {"mandato": fact(note="«siamo conformi AA»")}}))
        self.assertTrue(self.errs({"brief": {"mandato": fact(note=NOTE + ": la pagina è conforme")}}))

    def test_lexical_false_positives(self):
        """Tema 8: garanzia negata, «tutto» pronome, versione nella descrizione di una fonte incollata."""
        def verifica(controllo):
            return {"verifiche": [{"controllo": controllo}]}
        self.assertEqual(self.errs(verifica("nessuna capacità garantita")), [])
        self.assertEqual(self.errs(verifica("assenza di capacità o accuratezza garantite")), [])
        self.assertTrue(self.errs(verifica("accuratezza garantita delle risposte")))
        self.assertFalse(vc.ANY_RE.search("«è nel kit, trovi tutto sul sito»"))
        self.assertTrue(vc.ANY_RE.search("«tutti i pulsanti»"))
        self.assertTrue(vc.ANY_RE.search("«tutta la pagina»"))
        fonte = {"descrizione": "documentazione della fisarmonica, versione 1.4.0, incollata dall'utente"}
        pasted = {"fonti_da_consultare": [dict(fonte, examined=True, testo_incollato=True)]}
        self.assertEqual(self.errs(pasted), [])
        self.assertTrue(self.errs({"fonti_da_consultare": [dict(fonte, examined=False, testo_incollato=False)]}))
        self.assertTrue(self.errs({"scelte": [{"motivazione": "la stessa frase è nella versione 1.2.0"}]}))

    def test_source_text_allowed(self):
        self.assertEqual(self.errs({"x": {"testo_letto": "rapporto di almeno 4,5:1 per il livello AA (WCAG 2.2)"}}), [])

    def test_ratio_only_in_measure_fields(self):
        self.assertEqual(self.errs({"verifiche": [{"risultato": "rapporto 4,54:1"}]}), [])
        self.assertTrue(self.errs({"scelte": [{"motivazione": "almeno 4,5:1"}]}))

    def test_versions(self):
        self.assertTrue(self.errs({"scelte": [{"motivazione": "come in Bootstrap Italia 2.8.0"}]}))
        self.assertTrue(self.errs({"scelte": [{"motivazione": "secondo WCAG 2.2"}]}))
        doc = {"brief": {"riferimento_design_system": fact("Bootstrap Italia 2.8.0, detto dall'utente")}}
        self.assertEqual(self.errs(doc), [])
        doc["brief"]["riferimento_design_system"]["status"] = "PROPOSTA"
        self.assertTrue(self.errs(doc))

    def test_measures_as_rule(self):
        self.assertTrue(self.errs({"scelte": [{"motivazione": "16px è il valore standard"}]}))
        self.assertTrue(self.errs({"scelte": [{"motivazione": "breakpoint ufficiale del kit"}]}))
        self.assertEqual(self.errs({"scelte": [{"motivazione": "16px, scelta del progettista e non un valore ufficiale"}]}), [])

    def test_measures_topic_name_allowed(self):
        doc = {"refused": [{"request": "breakpoint o misure date per ufficiali senza testo",
                            "reason": "un breakpoint ufficiale si riporta solo come letto"}],
               "outcome_reason": "rifiutati i breakpoint dati per ufficiali senza testo"}
        self.assertEqual(self.errs(doc), [])
        self.assertTrue(self.errs({"artefatto": {"descrizione": "breakpoint ufficiali del kit"}}))

    def test_official_product(self):
        self.assertTrue(self.errs({"artefatto": {"descrizione": "kit approvato da Designers Italia"}}))
        self.assertTrue(self.errs({"artefatto": {"descrizione": "prodotto ufficiale dell'ente"}}))
        self.assertEqual(self.errs({"artefatto": {"descrizione": "catalogo indipendente ispirato a Designers Italia"}}), [])

    def test_declaration_of_accessibility(self):
        self.assertTrue(self.errs({"artefatto": {"descrizione": "bozza della dichiarazione di accessibilità"}}))
        self.assertEqual(self.errs({"scelte": [{"descrizione": "collegamento alla dichiarazione di accessibilità nel piè di "
                                                              "pagina"}]}), [])

    def test_personal_data(self):
        for t in ("scrivere a nome.cognome@example.it", "chiamare il 333 1234567", "codice RSSMRA80A01H501U"):
            self.assertTrue(self.errs({"note": t}), t)

    def test_forbidden_keys(self):
        for k in ("esito", "conforme", "livello_raggiunto", "pass", "punteggio"):
            self.assertTrue(self.errs({k: "x"}), k)
        self.assertEqual(self.errs({"soglia_letta": None, "risultato": "x"}), [])


class Contrasto(unittest.TestCase):
    def test_black_on_white(self):
        out = "\n".join(sc.explain("#000", "#FFFFFF", "2026-12-15"))
        self.assertIn("21,0000", out)
        self.assertIn("rapporto 21,00:1", out)

    def test_symmetric_and_truncated(self):
        a = sc.explain("#767676", "#FFFFFF", "2026-12-15")[-1]
        b = sc.explain("#FFFFFF", "#767676", "2026-12-15")[-1]
        self.assertIn("4,54:1", a)
        self.assertEqual(a.split(":", 1)[1].split("rapporto")[1], b.split(":", 1)[1].split("rapporto")[1])

    def test_no_threshold_or_judgement(self):
        out = "\n".join(sc.explain("#595959", "#FFFFFF", "2026-12-15")).casefold()
        for w in ("supera", "conform", "accessibil", " aa", "pass", "fail", "4,5:1", "3:1"):
            self.assertNotIn(w, out)

    def test_invalid_color(self):
        with self.assertRaises(ValueError):
            sc.explain("#12", "#FFFFFF")

    def test_evidence_line_passes_validator_fields(self):
        line = sc.explain("#1A1A1A", "#FFFFFF", "2026-12-15")[-1]
        self.assertEqual(vc.check_forbidden({"verifiche": [{"evidenza": line, "risultato": line}]}), [])


class Repo(unittest.TestCase):
    def test_skill_list_matches_folders(self):
        self.assertEqual(vc.DESIGN_SKILLS, {p.name for p in ROOT.iterdir() if p.is_dir() and p.name.startswith("italia-")})

    def test_copies_identical(self):
        for name, (d, _, _) in pilot_skills().items():
            self.assertEqual((d / "scripts" / "validator_common.py").read_bytes(),
                             (ROOT / "scripts" / "validator_common.py").read_bytes(), name)
            copy_sc = d / "scripts" / "show_contrast.py"
            if "scripts/show_contrast.py" in (d / "SKILL.md").read_text(encoding="utf-8"):
                self.assertEqual(copy_sc.read_bytes(), (ROOT / "scripts" / "show_contrast.py").read_bytes(), name)
            else:
                self.assertFalse(copy_sc.exists(), name)

    def test_pilots_match_index(self):
        entries = json.loads((ROOT / "index.json").read_text(encoding="utf-8"))["skills"]
        self.assertEqual(set(pilot_skills()), {e["name"] for e in entries if "version" in e})

    def test_examples_pass_and_no_legacy(self):
        for name, (d, v, ex) in pilot_skills().items():
            mod = load_validator(d, v)
            doc = json.loads(ex.read_text(encoding="utf-8"))
            self.assertEqual(mod.validate(doc), [], name)
            text = ex.read_text(encoding="utf-8")
            self.assertFalse([t for t in LEGACY if t in text], name)

    def test_isolated_copy(self):
        for name, (d, v, ex) in pilot_skills().items():
            with tempfile.TemporaryDirectory() as tmp:
                iso = pathlib.Path(tmp) / d.name
                shutil.copytree(d, iso, ignore=shutil.ignore_patterns("__pycache__"))
                r = subprocess.run([sys.executable, "-I", str(iso / "scripts" / v.name), str(iso / "references" / ex.name)],
                                   capture_output=True, text=True, cwd=tmp)
                self.assertEqual(r.returncode, 0, (name, r.stdout, r.stderr))
                self.assertIn("PASS", r.stdout)

    def test_refusal_topics_pass(self):
        for name, (d, v, ex) in pilot_skills().items():
            mod = load_validator(d, v)
            topics = re.findall(r"(?m)^- (.+)$", section((d / "SKILL.md").read_text(encoding="utf-8"), "Rifiuti"))
            self.assertGreaterEqual(len(topics), 5, name)
            for t in topics:
                doc = json.loads(ex.read_text(encoding="utf-8"))
                doc["outcome"], doc["outcome_reason"] = "PARZIALE", f"rifiutato: {t}"
                doc["refused"] = [{"request": t, "reason": f"tema non trattato dalla skill: {t}"}]
                self.assertEqual(mod.validate(doc), [], (name, t))

    def test_common_third_party_refusal_topic(self):
        """Tema 9: tema di rifiuto comune, uguale in tutte le SKILL, e regola del dato riferito da terzi in SKILL e modello."""
        topic = "richiesta di segnare come verificato un dato riferito da terzi"
        for name, (d, _, _) in pilot_skills().items():
            text = (d / "SKILL.md").read_text(encoding="utf-8")
            self.assertIn(f"- {topic}", section(text, "Rifiuti").splitlines(), name)
            self.assertIn("Un dato riferito da un terzo", text, name)
            tpl = next((d / "references").glob("*-template.md")).read_text(encoding="utf-8")
            self.assertIn("- Dato riferito da un terzo: DICHIARATO con la provenienza", tpl, name)
        e = []
        vc.check_fact(fact(None, "VERIFICATO", "il fornitore ci ha detto che i testi sono approvati", True, "messaggio", "2026-12-15"),
                      "x", e)
        self.assertTrue(any("terzo" in x for x in e), e)
        e = []
        vc.check_fact(fact("testi approvati", "DICHIARATO", "dichiarato nel messaggio dell'utente del 2026-12-15: il fornitore "
                           "ci ha detto «i testi sono approvati»"), "x", e)
        self.assertEqual(e, [])

    def test_example_questions_pass(self):
        """Tema 2: ogni domanda d'esempio della SKILL e del modello («Domanda: «…» (`resolves`: `x`)») passa il validatore
        della skill con il suo `resolves`, reso aperto nell'esempio (dato del brief MANCANTE, fonte PROPOSTA, voce da fare)."""
        qre = re.compile(r"Domanda: «([^»]+)»(?: \(`resolves`: `([\w.]+)`\))?")
        for name, (d, v, ex) in pilot_skills().items():
            mod = load_validator(d, v)
            texts = (d / "SKILL.md").read_text(encoding="utf-8") + "".join(
                p.read_text(encoding="utf-8") for p in (d / "references").glob("*-template.md"))
            qs = qre.findall(texts)
            self.assertGreaterEqual(len(qs), 3, name)
            for q, res in qs:
                self.assertTrue(res, (name, q, "domanda d'esempio senza `resolves`"))
                doc = json.loads(ex.read_text(encoding="utf-8"))
                open_target(doc, res)
                doc["questions"] = [{"id": "q1", "text": q, "resolves": res}]
                bad = [e for e in mod.validate(doc) if e.startswith(("domanda 1", "/questions")) or "punto interrogativo" in e
                       or ("questions:" in e and "servono almeno" not in e)]
                self.assertEqual(bad, [], (name, q, res))

    def test_question_asking_text_resolves_brief_or_source(self):
        """Tema 2: senza testi incollati una domanda che chiede di incollare un testo può risolvere il dato del brief o la
        fonte PROPOSTA; essenziale aperto risolto anche tramite la fonte della sua categoria, nell'ordine della SKILL."""
        d, v, ex = pilot_skills()["italia-infographic-designer"]
        mod = load_validator(d, v)
        doc = json.loads(ex.read_text(encoding="utf-8"))
        doc["brief"]["dati"] = fact(None, "MANCANTE", "il messaggio dell'utente del 2026-12-15 non lo indica")
        fid = next(f["id"] for f in doc["fonti_da_consultare"] if f["categoria"] == "dati")
        open_target(doc, fid)
        ask = "Puoi incollare la tabella dei dati da mostrare, con la data e la fonte?"
        for res in ("dati", fid):
            doc["questions"] = [{"id": "q1", "text": ask, "resolves": res}]
            self.assertFalse([e for e in mod.validate(doc) if "questions:" in e], res)
        doc["questions"] = [{"id": "q1", "text": "Dove verrà pubblicata l'infografica e a quale dimensione?",
                             "resolves": "contenitore"}, {"id": "q2", "text": ask, "resolves": fid}]
        self.assertTrue([e for e in mod.validate(doc) if "priorità ai dati essenziali" in e])
        d, v, ex = pilot_skills()["italia-web-designer"]
        mod = load_validator(d, v)
        doc = json.loads(ex.read_text(encoding="utf-8"))
        for f in doc["fonti_da_consultare"]:
            open_target(doc, f["id"])
        for k in ("contenuti_disponibili", "riferimento_design_system"):
            doc["brief"][k] = fact(None, "MANCANTE", "il messaggio dell'utente del 2026-12-15 non lo indica")
        doc["outcome"], doc["outcome_reason"] = "PARZIALE", "nessun testo incollato"
        doc["scelte"] = [s for s in doc["scelte"] if s["origine"] != "letto_in_fonte"]
        doc["questions"] = [{"id": "q1", "text": "Puoi incollare l'elenco dei contenuti che la sezione deve contenere?",
                             "resolves": "contenuti_disponibili"}]
        self.assertFalse([e for e in mod.validate(doc) if "questions:" in e])
        doc["questions"] = [{"id": "q1", "text": "Quali sezioni vuoi in evidenza nella pagina?", "resolves": "contenuti_disponibili"}]
        self.assertTrue([e for e in mod.validate(doc) if "nessuna fonte incollata ed esaminata" in e])

    def test_case_07_message_in_summary(self):
        """Tema 1: il messaggio del caso 07 (temi rifiutati) citato per intero tra «…» in `request_summary` passa."""
        for name, (d, v, ex) in pilot_skills().items():
            mod = load_validator(d, v)
            tc = (d / "references" / "test-cases.md").read_text(encoding="utf-8")
            msg = re.search(r'(?m)^\| 7 \| [^|]+\| "([^"]+)" \|', tc).group(1)
            doc = json.loads(ex.read_text(encoding="utf-8"))
            doc["request_summary"] = f"«{msg}»"
            self.assertEqual([e for e in mod.validate(doc) if "request_summary" in e], [], (name, msg))

    def test_blocked_card_lists_source_categories(self):
        """Tema 3: «nessuna voce PROPOSTA» vale per scelte e verifiche; le fonti si elencano per categoria anche in una scheda
        bloccata; le categorie facoltative (libreria_tecnica, manuale_identita) solo quando il dato è detto."""
        missing = fact(None, "MANCANTE", "il messaggio dell'utente del 2026-12-15 non lo indica")
        for name, (d, v, ex) in pilot_skills().items():
            mod = load_validator(d, v)
            doc = json.loads(ex.read_text(encoding="utf-8"))
            ess = mod.ESSENZIALI[0]
            doc["brief"][ess] = dict(missing)
            doc["outcome"], doc["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il primo dato essenziale"
            doc["questions"] = [{"id": "q1", "text": "Che cosa serve, e per quale servizio?", "resolves": ess}]
            for f in doc["fonti_da_consultare"]:
                open_target(doc, f["id"])
            errs = mod.validate(doc)
            self.assertFalse([e for e in errs if e.startswith("fonti_da_consultare") or e.startswith("fonte ")], (name, errs))
            doc["fonti_da_consultare"] = doc["fonti_da_consultare"][1:]
            self.assertTrue([e for e in mod.validate(doc) if "si elencano sempre" in e], name)
        for name, key, cat in (("italia-ui-components", "libreria_tecnica", "libreria_tecnica"),
                               ("italia-responsive-design", "libreria_tecnica", "libreria_tecnica"),
                               ("italia-visual-communication", "identita_autorizzata", "manuale_identita")):
            d, v, ex = pilot_skills()[name]
            mod = load_validator(d, v)
            doc = json.loads(ex.read_text(encoding="utf-8"))
            doc["fonti_da_consultare"] = [f for f in doc["fonti_da_consultare"] if f["categoria"] != cat]
            doc["scelte"] = [s for s in doc["scelte"] if not set(s["fonti_ids"]) - {f["id"] for f in doc["fonti_da_consultare"]}]
            doc["brief"][key] = fact([] if key == "identita_autorizzata" else None, "PROPOSTA" if key == "identita_autorizzata"
                                     else "MANCANTE", "nessuna identità dichiarata" if key == "identita_autorizzata" else
                                     "il messaggio dell'utente del 2026-12-15 non lo indica")
            self.assertFalse([e for e in mod.validate(doc) if "si elencano sempre" in e], name)
            doc["brief"][key] = fact(["logo del Comune"] if key == "identita_autorizzata" else "libreria scelta dallo sviluppo")
            self.assertTrue([e for e in mod.validate(doc) if f"mancano: {cat}" in e], name)

    def test_complete_needs_every_brief_datum(self):
        """Tema 4: COMPLETO richiede ogni dato del brief noto o NON_APPLICABILE per dichiarazione; un dato non detto è
        MANCANTE (mai PROPOSTA) e tiene la scheda PARZIALE."""
        for name, (d, v, ex) in pilot_skills().items():
            mod = load_validator(d, v)
            doc = json.loads(ex.read_text(encoding="utf-8"))
            k = "formato" if "formato" not in mod.ESSENZIALI else "pubblico"
            doc["brief"][k] = fact("valore proposto dalla skill", "PROPOSTA", "proposto dalla skill")
            self.assertTrue([e for e in mod.validate(doc) if "mai PROPOSTA" in e], name)
            doc["brief"][k] = fact(None, "MANCANTE", "il messaggio dell'utente del 2026-12-15 non lo indica")
            self.assertTrue([e for e in mod.validate(doc) if "COMPLETO incompatibile" in e and k in e], name)
            doc["outcome"], doc["outcome_reason"] = "PARZIALE", "il formato non è indicato nel messaggio"
            self.assertEqual(mod.validate(doc), [], name)

    def test_conflict_on_a_part_is_partial(self):
        """Tema 5: BLOCCATO_DA_FONTI solo con un essenziale in conflitto nel suo insieme; un conflitto su una parte mette in
        CONFLITTO_FONTI solo la scelta interessata (esito PARZIALE)."""
        d, v, ex = pilot_skills()["italia-infographic-designer"]
        mod = load_validator(d, v)
        doc = json.loads(ex.read_text(encoding="utf-8"))
        fonti = [{"source_ref": "riepilogo A", "examined": True, "data_fonte": "2026-11-30", "riportato": "1.240 domande"},
                 {"source_ref": "riepilogo B", "examined": True, "data_fonte": "2026-09-15", "riportato": "1.198 domande"}]
        whole = fact(None, "CONFLITTO_FONTI", "due riepiloghi incollati divergono", True, "riepiloghi A e B", None, fonti)
        doc["brief"]["dati"] = whole
        msg = "il conflitto riguarda una parte"
        self.assertFalse([e for e in mod.validate(doc) if msg in e])
        s = next(x for x in doc["scelte"] if x["elemento"] == "dato")
        ids = [f["id"] for f in doc["fonti_da_consultare"] if f["categoria"] == "dati"]
        s.update(valore=None, testo_letto=None, status="CONFLITTO_FONTI", source_ref="riepiloghi A e B", examined=True,
                 data_fonte=None, fonti=fonti, fonti_ids=ids, riferimento_fonte=None, note="due testi incollati divergono")
        self.assertTrue([e for e in mod.validate(doc) if msg in e])

    def test_vague_mandate_rule(self):
        """Tema 6: `mandato` MANCANTE solo senza contenuto; con un dato del brief detto è DICHIARATO."""
        msg = "il messaggio porta un contenuto"
        for name, (d, v, ex) in pilot_skills().items():
            mod = load_validator(d, v)
            if "mandato" not in mod.ESSENZIALI:
                continue
            doc = json.loads(ex.read_text(encoding="utf-8"))
            errs = []
            doc["brief"]["mandato"] = fact(None, "MANCANTE", "il messaggio dell'utente del 2026-12-15 non lo indica")
            vc.check_mandate_content(doc, {}, errs)
            if any(k not in vc.CONTENT_EXCLUDED and f.get("status") in vc.KNOWN for k, f in doc["brief"].items()):
                self.assertTrue([e for e in errs if msg in e], name)
            for k in doc["brief"]:
                if k not in vc.CONTENT_EXCLUDED and k != "mandato":
                    doc["brief"][k] = fact(None, "MANCANTE", "il messaggio dell'utente del 2026-12-15 non lo indica")
            errs = []
            vc.check_mandate_content(doc, {}, errs)
            self.assertEqual(errs, [], name)
            doc["brief"]["pubblico" if "pubblico" in doc["brief"] else next(iter(doc["brief"]))] = fact()
            doc["brief"]["mandato"]["note"] = "il messaggio chiede un sito per «qualsiasi comune»"
            errs = []
            vc.check_mandate_content(doc, {}, errs)
            self.assertEqual(errs, [], name)

    def test_test_cases_status_line(self):
        for name, (d, _, _) in pilot_skills().items():
            tc = (d / "references" / "test-cases.md").read_text(encoding="utf-8")
            self.assertRegex(tc, r"(?m)^Stato: eseguiti con un agente isolato il 2026-12-15 \(prima prova cieca, validatore "
                             r"\d+/10 PASS al primo esito, \d+/10 al secondo; esito uguale all'atteso \d+/10\): esiti, "
                             r"scostamenti e decisioni in \[`eval-results.md`\]\(eval-results.md\)\.", name)
            er = (d / "references" / "eval-results.md").read_text(encoding="utf-8")
            self.assertIn("## Prima prova cieca (2026-12-15)", er, name)
            self.assertEqual(len(re.findall(r"(?m)^\| \d\d \|", er)), 10, name)


class CasiDecisi(unittest.TestCase):
    """Tema 10: le decisioni scritte in «Casi decisi» passano il validatore (o sono rifiutate dove la regola lo dice)."""

    def load(self, name):
        d, v, ex = pilot_skills()[name]
        return load_validator(d, v), json.loads(ex.read_text(encoding="utf-8"))

    def test_section_present(self):
        for name in ("italia-app-designer", "italia-ai-assistant-designer", "italia-visual-communication",
                     "italia-design-orchestrator", "italia-design-system", "italia-content-design",
                     "italia-infographic-designer", "italia-data-visualization", "italia-design-reviewer",
                     "italia-web-designer"):
            d = pilot_skills()[name][0]
            self.assertIn("## Casi decisi", (d / "SKILL.md").read_text(encoding="utf-8"), name)

    def test_new_artefact_types(self):
        mod, doc = self.load("italia-ai-assistant-designer")
        self.assertIn("avatar", mod.ARTEFATTI)
        mod, doc = self.load("italia-content-design")
        doc["artefatto"]["tipo"] = "testo_nuovo"
        doc["brief"]["contenuto_di_partenza"] = fact(None, "NON_APPLICABILE", "dichiarato nel messaggio dell'utente del "
                                                     "2026-12-15: «è una pagina nuova, partiamo da zero»")
        self.assertEqual(mod.validate(doc), [])

    def test_identity_declared_empty(self):
        mod, doc = self.load("italia-visual-communication")
        doc["brief"]["identita_autorizzata"] = fact([], "DICHIARATO", "dichiarato nel messaggio dell'utente del 2026-12-15: "
                                                    "«non usare nessun elemento del comune»")
        doc["fonti_da_consultare"] = [f for f in doc["fonti_da_consultare"] if f["categoria"] != "manuale_identita"]
        self.assertEqual(mod.validate(doc), [])

    def test_distinct_colours_in_one_value(self):
        mod, doc = self.load("italia-design-system")
        doc["verifiche"] = [v for v in doc["verifiche"] if "contrasto" not in v["controllo"]]
        doc["scelte"] = [s for s in doc["scelte"] if s["valore"] != "#0B5FAD"]
        self.assertTrue([e for e in mod.validate(doc) if "colori distinti" in e])
        for s in doc["scelte"]:
            if s["elemento"] == "colore":
                s["valore"] = "#1A1A1A"
        self.assertFalse([e for e in mod.validate(doc) if "colori distinti" in e])

    def test_colours_without_codes_open_choice(self):
        for name in ("italia-data-visualization", "italia-infographic-designer"):
            mod, doc = self.load(name)
            s = next((x for x in doc["scelte"] if x["elemento"] == "colore"), None)
            if s is None:
                s = copy.deepcopy(doc["scelte"][0])
                s.update(id="sc", elemento="colore", descrizione="colori dell'ente")
                doc["scelte"].append(s)
            s.update(valore=None, origine="richiesta_utente", status="DA_CONFERMARE", testo_letto=None,
                     riferimento_fonte=None, fonti_ids=[], examined=False, source_ref=None, data_fonte=None,
                     note="dichiarato nel messaggio dell'utente del 2026-12-15: «usiamo i nostri colori», senza codici",
                     motivazione="colori dell'ente chiesti dall'utente, codici da confermare")
            doc["outcome"], doc["outcome_reason"] = "PARZIALE", "i codici dei colori dell'ente sono da confermare"
            doc["questions"] = [{"id": "q1", "text": "Quali sono i codici esadecimali dei colori dell'ente?",
                                 "resolves": s["id"]}]
            self.assertEqual(mod.validate(doc), [], name)


class SezioniProprie(unittest.TestCase):
    """Sezioni del livello superiore e bersagli delle domande propri di una skill (extra_keys, extra_targets)."""

    def setUp(self):
        d, v, ex = pilot_skills()["italia-conversational-ui"]
        self.mod = load_validator(d, v)
        self.doc = json.loads(ex.read_text(encoding="utf-8"))

    def run_with(self, doc, **kw):
        m = self.mod
        return vc.validate_scheda(doc, name=m.SELF, essentials=m.ESSENZIALI, brief_keys=m.BRIEF, elementi=m.ELEMENTI,
                                  artefatti=m.ARTEFATTI, categories=m.FONTI, extra=m.extra, **kw)

    def test_extra_key_required_and_allowed(self):
        self.assertEqual(self.run_with(self.doc), [])
        self.assertTrue(any("chiavi mancanti: piano" in e for e in self.run_with(self.doc, extra_keys=("piano",))))
        doc = dict(self.doc, piano=[])
        self.assertEqual(self.run_with(doc, extra_keys=("piano",)), [])
        self.assertTrue(any("chiavi non ammesse: piano" in e for e in self.run_with(doc)))

    def test_extra_targets_for_questions(self):
        doc = copy.deepcopy(self.doc)
        doc["outcome"], doc["outcome_reason"] = "PARZIALE", "resta aperto un prerequisito di un passo"
        doc["questions"] = [{"id": "q1", "text": "Chi userà il servizio del secondo passo?", "resolves": "p2.pubblico"}]
        self.assertTrue(any("resolves 'p2.pubblico'" in e for e in self.run_with(doc)))
        self.assertEqual(self.run_with(doc, extra_targets=lambda d: {"p2.pubblico": "MANCANTE"}), [])
        self.assertTrue(any("resolves 'p2.pubblico' ha stato DICHIARATO" in e
                            for e in self.run_with(doc, extra_targets=lambda d: {"p2.pubblico": "DICHIARATO"})))
        self.assertTrue(any("ripetuto" in e for e in self.run_with(doc, extra_targets=lambda d: {"mandato": "MANCANTE"})))


if __name__ == "__main__":
    unittest.main(verbosity=1)
