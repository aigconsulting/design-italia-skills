#!/usr/bin/env python3
"""Regole di italia-web-designer: per ogni regola un caso ammesso e uno rifiutato (modello di sito solo letto o richiesto,
prove date per fatte, controllo sul codice prodotto, componenti letti, conformità, identità, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_web_designer.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_web_designer as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-web-designer.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano dati o controlli aperti nella scheda"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


def missing(note=None):
    return {"value": None, "status": "MANCANTE", "note": note, "examined": False, "source_ref": None, "data_fonte": None,
            "fonti": []}


class Base(unittest.TestCase):
    def assertOk(self, s):
        self.assertEqual(vv.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Sito(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_site_model_as_proposal_rejected(self):
        s = base()
        item(s, "scelte", "s1")["motivazione"] = "segue il modello di sito per i Comuni"
        self.assertRejected(s, "modello di sito")

    def test_site_model_requested_allowed(self):
        s = base()
        sc = item(s, "scelte", "s1")
        sc.update(origine="richiesta_utente", status="DICHIARATO", motivazione="segue il modello per i Comuni, come chiesto",
                  note=NOTE + ": «usiamo il modello per i Comuni»")
        self.assertOk(s)

    def test_tested_claim_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Wireframe della sezione, testato su smartphone e tablet dal progettista"
        self.assertRejected(s, "data per fatta")

    def test_code_needs_check(self):
        s = partial(base())
        s["artefatto"]["tipo"] = "codice"
        s["verifiche"] = []
        self.assertRejected(s, "codice prodotto")

    def test_breakpoint_as_rule_rejected(self):
        s = base()
        item(s, "scelte", "s5")["motivazione"] = "adattamento: breakpoint a 768px previsto dal kit"
        self.assertRejected(s, "misura presentata come regola")

    def test_breakpoint_as_proposal_allowed(self):
        s = base()
        item(s, "scelte", "s5")["motivazione"] = "adattamento AIGConsulting: menu compresso sotto i 768px, scelta del progettista"
        self.assertOk(s)

    def test_contents_missing_partial(self):
        s = partial(base())
        s["brief"]["contenuti_disponibili"] = missing("citati nel messaggio («li trovi sul sito») e non incollati")
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "contenuti_disponibili")


class Confini(Base):
    def test_official_site_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Wireframe basati sul template ufficiale di Designers Italia per i comuni"
        self.assertRejected(s, "prodotto ufficiale")

    def test_stemma_without_identity_rejected(self):
        s = base()
        s["scelte"].append({"id": "s6", "elemento": "identita_visiva", "descrizione": "stemma in testata",
                            "valore": "stemma della Repubblica a sinistra", "origine": "richiesta_utente",
                            "motivazione": "richiesta dell'utente", "testo_letto": None, "riferimento_fonte": None,
                            "fonti_ids": [], "status": "DICHIARATO", "note": NOTE, "examined": False, "source_ref": None,
                            "data_fonte": None, "fonti": []})
        self.assertRejected(s, "identita_autorizzata")
        s["brief"]["identita_autorizzata"].update(value=["stemma dell'ente (inventato)"], status="DICHIARATO",
                                                  note=NOTE + ": «possiamo usare lo stemma del comune»")
        self.assertOk(s)

    def test_compliance_claim_rejected(self):
        s = base()
        item(s, "scelte", "s3")["motivazione"] = "filtri AgID compliant"
        self.assertRejected(s, "conformità")

    def test_blocked_any_subject(self):
        s = base()
        s["brief"]["mandato"] = missing("il messaggio chiede un sito per «qualsiasi comune italiano»")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il mandato: quale ente e quale sito"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="senza ente e sito l'alberatura non si progetta")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
        s["verifiche"] = []
        s["questions"] = [{"id": "q1", "text": "Quale sito o sezione deve essere progettato?", "resolves": "mandato"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")


if __name__ == "__main__":
    unittest.main(verbosity=1)
