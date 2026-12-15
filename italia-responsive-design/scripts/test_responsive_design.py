#!/usr/bin/env python3
"""Regole di italia-responsive-design: per ogni regola un caso ammesso e uno rifiutato (misure lette come scritte, misure
proposte mai ufficiali, breakpoint nella matrice, dispositivi reali solo come resoconto incollato, rese date per fatte,
controllo sul codice prodotto, conformità, identità, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_responsive_design.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_responsive_design as vr  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-responsive-design.json").read_text(encoding="utf-8"))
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
        self.assertEqual(vr.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vr.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Misure(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_read_measure_not_in_text_rejected(self):
        s = base()
        item(s, "scelte", "s1")["valore"] = "12 colonne; colonne impilate sotto 600 px"
        self.assertRejected(s, "non scritte nel testo_letto")

    def test_read_measure_spacing_normalised(self):
        s = base()
        item(s, "scelte", "s1")["valore"] = "12 colonne; colonne impilate sotto 576px"
        self.assertOk(s)

    def test_breakpoint_as_official_rejected(self):
        s = base()
        item(s, "scelte", "s2")["motivazione"] = "breakpoint standard a 768 px"
        self.assertRejected(s, "misura presentata come regola")

    def test_breakpoint_from_kit_on_proposal_rejected(self):
        s = base()
        item(s, "scelte", "s2")["motivazione"] = "cambio a 768 px previsto dal kit"
        self.assertRejected(s, "misura presentata come regola")

    def test_matrix_needs_breakpoint(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "breakpoint"]
        self.assertRejected(s, "senza breakpoint")
        s["artefatto"]["tipo"] = "wireframe"
        self.assertOk(s)

    def test_code_needs_check(self):
        s = partial(base())
        s["artefatto"]["tipo"] = "codice"
        s["verifiche"] = []
        self.assertRejected(s, "codice prodotto")

    def test_closed_element_list(self):
        s = base()
        item(s, "scelte", "s5")["elemento"] = "media_query"
        self.assertRejected(s, "elemento 'media_query' non ammesso")


class Dispositivi(Base):
    def test_real_device_as_render_rejected(self):
        s = base()
        v = item(s, "verifiche", "v2")
        v.update(provenienza_evidenza="resa_prodotta", evidenza="resa prodotta e osservata sullo smartphone")
        self.assertRejected(s, "dispositivo reale")

    def test_simulated_width_render_allowed(self):
        s = base()
        self.assertEqual(item(s, "verifiche", "v1")["provenienza_evidenza"], "resa_prodotta")
        self.assertOk(s)

    def test_real_device_to_do(self):
        s = partial(base())
        v = item(s, "verifiche", "v2")
        v.update(eseguito=False, provenienza_evidenza=None, evidenza=None, data_esecuzione=None, risultato=None,
                 status="PROPOSTA", note="controllo da fare su un dispositivo reale")
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "controlli da fare")

    def test_third_party_device_test_declared(self):
        s = partial(base())
        v = item(s, "verifiche", "v2")
        v.update(eseguito=False, provenienza_evidenza=None, evidenza=None, data_esecuzione=None, risultato=None,
                 status="DICHIARATO", note="riferito dall'agenzia secondo il messaggio dell'utente del 2026-12-12")
        self.assertOk(s)

    def test_render_claim_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Matrice di tre larghezze, testata su smartphone e tablet"
        self.assertRejected(s, "resa su dispositivi data per fatta")

    def test_works_everywhere_rejected(self):
        s = base()
        item(s, "scelte", "s3")["motivazione"] = "così la tabella funziona su tutti i dispositivi"
        self.assertRejected(s, "resa su dispositivi data per fatta")


class Confini(Base):
    def test_compliance_claim_rejected(self):
        s = base()
        item(s, "scelte", "s3")["motivazione"] = "schede a norma per gli schermi stretti"
        self.assertRejected(s, "«a norma»")

    def test_stemma_without_identity_rejected(self):
        s = base()
        item(s, "scelte", "s4")["valore"] = "scadenza prima del titolo, stemma della Repubblica in testata"
        self.assertRejected(s, "identita_autorizzata")

    def test_version_from_memory_rejected(self):
        s = base()
        item(s, "scelte", "s2")["motivazione"] = "scelta del progettista come in Bootstrap Italia 2.8.0"
        self.assertRejected(s, "versione di un kit")

    def test_blocked_without_devices(self):
        s = base()
        s["brief"]["dispositivi_previsti"] = missing("il messaggio non dice su quali schermi si usa la pagina")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "mancano i dispositivi previsti"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="senza dispositivi le larghezze non si scelgono")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
        s["verifiche"] = []
        s["questions"] = [{"id": "q1", "text": "Su quali dispositivi verrà usata la pagina: smartphone, tablet o "
                           "postazioni fisse?", "resolves": "dispositivi_previsti"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")


if __name__ == "__main__":
    unittest.main(verbosity=1)
