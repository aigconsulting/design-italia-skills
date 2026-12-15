#!/usr/bin/env python3
"""Regole di italia-design-orchestrator: per ogni regola un caso ammesso e uno rifiutato (skill del catalogo e nomi in
index.json, prerequisiti uguali agli essenziali, passo pronto solo con essenziali noti, selezione motivata per passo,
domande sui prerequisiti, skill esterne solo in not_covered, promesse di ciò che le skill rifiutano, solo il piano come
artefatto, piano vuoto in una scheda bloccata, conformità, identità).

Eseguibile dalla sola cartella della skill: python3 scripts/test_design_orchestrator.py (il confronto con i validatori
delle altre skill gira solo dentro il repo)."""
import ast, copy, json, pathlib, re, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_design_orchestrator as vdo  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-design-orchestrator.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"
REPO = HERE.parents[1]
IN_REPO = (REPO / "index.json").is_file() and (REPO / "scripts" / "validator_common.py").is_file()


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano dati o passi aperti nella scheda"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def passo(s, pid):
    return next(p for p in s["piano"] if p["id"] == pid)


def selection(sid, skill):
    return {"id": sid, "elemento": "selezione_skill", "descrizione": "passo aggiunto", "valore": skill, "origine": "proposta",
            "motivazione": "prodotto richiesto dal formato", "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [],
            "status": "PROPOSTA", "note": None, "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}


def add_dataviz(s, status="MANCANTE"):
    known = status in ("DICHIARATO", "VERIFICATO")
    s["piano"].append({"id": "p5", "ordine": 5, "skill": "italia-data-visualization",
                       "produce": "grafico delle iscrizioni alla mensa per la relazione annuale", "dipende_da": [],
                       "prerequisiti": [{"dato": "mandato", "value": "grafico delle iscrizioni", "status": "DICHIARATO",
                                         "note": NOTE},
                                        {"dato": "dati", "value": "tabella delle iscrizioni" if known else None,
                                         "status": status, "note": NOTE if known else "tabella non ancora fornita"}],
                       "pronto": known})
    s["scelte"].append(selection("s6", "italia-data-visualization"))
    return s


class Base(unittest.TestCase):
    def assertOk(self, s, **kw):
        self.assertEqual(vdo.validate(s, **kw), [])

    def assertRejected(self, s, fragment, **kw):
        e = vdo.validate(s, **kw)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Piano(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_unknown_skill_rejected(self):
        s = base()
        passo(s, "p2")["skill"] = "italia-seo-booster"
        self.assertRejected(s, "non è una skill del catalogo")

    def test_catalog_from_index(self):
        s = base()
        self.assertRejected(s, "non è una skill del catalogo",
                            catalog=vdo.vc.DESIGN_SKILLS - {"italia-content-design"})

    def test_self_not_a_step(self):
        s = base()
        passo(s, "p2")["skill"] = "italia-design-orchestrator"
        self.assertRejected(s, "non è un passo del proprio piano")

    def test_prerequisites_are_essentials(self):
        s = base()
        passo(s, "p3")["prerequisiti"].reverse()
        self.assertRejected(s, "i dati essenziali di italia-document-designer, in ordine")
        s = base()
        passo(s, "p3")["prerequisiti"][1]["dato"] = "pubblico"
        self.assertRejected(s, "i dati essenziali di italia-document-designer")

    def test_ready_only_with_known_essentials(self):
        s = partial(add_dataviz(base()))
        s["questions"] = [{"id": "q1", "text": "Puoi incollare la tabella dei dati per il grafico, con la sua data?",
                           "resolves": "p5.dati"}]
        self.assertOk(s)
        s["piano"][-1]["pronto"] = True
        self.assertRejected(s, "pronto solo se tutti i suoi essenziali sono noti")

    def test_not_ready_blocks_complete(self):
        s = add_dataviz(base())
        self.assertRejected(s, "passo p5 non pronto")

    def test_ready_step_added(self):
        self.assertOk(add_dataviz(base(), "DICHIARATO"))

    def test_prereq_value_and_state(self):
        s = add_dataviz(base(), "DICHIARATO")
        s["piano"][-1]["prerequisiti"][1]["value"] = None
        self.assertRejected(s, "DICHIARATO richiede il dato")
        s = add_dataviz(base(), "DICHIARATO")
        s["piano"][-1]["prerequisiti"][1].update(status="VERIFICATO", note="detto in chat")
        self.assertRejected(s, "VERIFICATO solo per un testo incollato")

    def test_order_and_dependencies(self):
        s = base()
        passo(s, "p2")["ordine"] = 5
        self.assertRejected(s, "i passi sono elencati in ordine")
        s = base()
        passo(s, "p1")["dipende_da"] = ["p4"]
        self.assertRejected(s, "dipende_da elenca id di passi precedenti")

    def test_selection_per_step(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["valore"] != "italia-document-designer"]
        self.assertRejected(s, "non ha la sua scelta selezione_skill")
        s = base()
        s["scelte"].append(selection("s9", "italia-app-designer"))
        self.assertRejected(s, "non corrisponde a un passo del piano")

    def test_question_on_unknown_prerequisite_target(self):
        s = partial(base())
        s["questions"] = [{"id": "q1", "text": "Quali dati servono per il passo nove?", "resolves": "p9.dati"}]
        self.assertRejected(s, "resolves 'p9.dati'")


class Confini(Base):
    def test_only_plan_artifact(self):
        s = base()
        s["artefatto"]["tipo"] = "wireframe"
        self.assertRejected(s, "tipo 'wireframe' non ammesso")

    def test_external_skill_only_in_not_covered(self):
        s = base()
        item = s["scelte"][0]
        item["motivazione"] += "; per le norme si usa ai-act-skills"
        self.assertRejected(s, "solo come rinvio testuale in not_covered")
        s = partial(base(), "la conformità al regolamento europeo sull'intelligenza artificiale non è coperta")
        s["not_covered"] = [{"topic": "regolamento europeo sull'intelligenza artificiale",
                             "reason": "fuori dal catalogo: vedere il repo ai-act-skills"}]
        self.assertOk(s)

    def test_invented_name_in_text_rejected(self):
        s = base()
        s["scelte"][0]["motivazione"] += "; poi italia-seo-booster"
        self.assertRejected(s, "skill non presente nel catalogo")

    def test_refused_promises(self):
        for t in ("la revisione sarà approvata con via libera", "il sito funziona su ogni dispositivo",
                  "testi testati con le famiglie", "campagna ufficiale del Comune", "punteggio finale del sito"):
            s = base()
            passo(s, "p2")["produce"] = "testi delle pagine della sezione; " + t
            self.assertRejected(s, "il piano non promette")

    def test_refused_topic_allowed(self):
        s = partial(base(), "rifiutate le promesse di ciò che le skill del catalogo rifiutano")
        s["refused"] = [{"request": "promesse di ciò che le skill del catalogo rifiutano (revisione approvata, voto)",
                         "reason": "il piano descrive le skill come sono"}]
        self.assertOk(s)

    def test_compliance_rejected(self):
        s = base()
        passo(s, "p4")["produce"] = "registro che rende il sito conforme"
        self.assertRejected(s, "conformità")

    def test_identity_in_step_rejected(self):
        s = base()
        passo(s, "p3")["produce"] = "guida in PDF con lo stemma della Repubblica in copertina"
        self.assertRejected(s, "identita_autorizzata")

    def test_blocked_plan_empty(self):
        s = base()
        s["brief"]["formato"] = {"value": None, "status": "MANCANTE", "note": "il messaggio non dice quali prodotti servono",
                                 "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il formato: quali prodotti servono"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="senza formato non si scelgono le skill del piano")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
        s["verifiche"] = []
        s["questions"] = [{"id": "q1", "text": "Quali prodotti servono: sito, documento, slide, infografica o campagna?",
                           "resolves": "formato"}]
        self.assertRejected(s, "in una scheda bloccata il piano è vuoto")
        s["piano"] = []
        s["scelte"] = []
        self.assertOk(s)


@unittest.skipUnless(IN_REPO, "confronto con le altre skill: solo dentro il repo")
class Catalogo(Base):
    def test_catalog_source_is_index(self):
        self.assertEqual(vdo.CATALOG_SOURCE, "index.json")
        names = {e["name"] for e in json.loads((REPO / "index.json").read_text(encoding="utf-8"))["skills"]}
        self.assertEqual(set(vdo.CATALOG), names)

    def test_essentials_match_validators(self):
        found = {}
        for v in sorted(REPO.glob("italia-*/scripts/validate_*.py")):
            if v.parent.parent.name == vdo.SELF:
                continue
            m = re.search(r"(?m)^ESSENZIALI = (\(.*?\))", v.read_text(encoding="utf-8"))
            found[v.parent.parent.name] = ast.literal_eval(m.group(1))
        self.assertEqual(found, vdo.ESSENZIALI_SKILL)


if __name__ == "__main__":
    unittest.main(verbosity=1)
