#!/usr/bin/env python3
"""Regole di italia-content-design: per ogni regola un caso ammesso e uno rifiutato (date, importi e norme solo se letti
o detti, contenuto di partenza, prove con persone solo con resoconto incollato, conformità, identità, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_content_design.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_content_design as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-content-design.json").read_text(encoding="utf-8"))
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


def blocked(s, key="pubblico"):
    s["brief"][key] = missing()
    s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", f"dato essenziale mancante: {key}"
    s["artefatto"].update(prodotto=False, motivo_non_prodotto="senza il pubblico la skill non sceglie registro e lessico")
    s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
    s["questions"] = [{"id": "q1", "text": "Chi leggerà la pagina: famiglie, imprese o personale dell'ente?",
                       "resolves": key}]
    return s


class Base(unittest.TestCase):
    def assertOk(self, s):
        self.assertEqual(vv.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Testo(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_invented_date_in_proposal_rejected(self):
        s = base()
        item(s, "scelte", "s1")["valore"] = "Iscriversi alla mensa entro il 30 settembre"
        self.assertRejected(s, "la skill non inventa requisiti")

    def test_invented_amount_in_proposal_rejected(self):
        s = base()
        item(s, "scelte", "s4")["valore"] = "Il pasto costa 4 euro"
        self.assertRejected(s, "la skill non inventa requisiti")

    def test_date_read_in_act_allowed(self):
        self.assertEqual(item(base(), "scelte", "s2")["origine"], "letto_in_fonte")
        self.assertOk(base())

    def test_amount_said_by_user_allowed(self):
        s = base()
        s["scelte"].append({"id": "s7", "elemento": "testo", "descrizione": "costo del pasto", "valore": "Il pasto costa 4 euro.",
                            "origine": "richiesta_utente", "motivazione": "importo detto dall'utente, da riscontrare",
                            "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [], "status": "DICHIARATO",
                            "note": "riferito dall'ufficio scuola secondo il messaggio dell'utente del 2026-12-12: «4 euro a pasto»",
                            "examined": False, "source_ref": None, "data_fonte": None, "fonti": []})
        self.assertOk(s)

    def test_norm_reference_outside_source_rejected(self):
        s = base()
        item(s, "scelte", "s6")["motivazione"] = "adattamento come richiesto dall'art. 3 del regolamento"
        self.assertRejected(s, "riferimento normativo fuori posto")

    def test_norm_reference_in_source_allowed(self):
        s = base()
        item(s, "scelte", "s2")["riferimento_fonte"] = "art. 3 della delibera (esempio)"
        self.assertOk(s)

    def test_rewrite_needs_starting_text(self):
        s = partial(base())
        s["brief"]["contenuto_di_partenza"] = missing("citato nel messaggio e non incollato")
        self.assertRejected(s, "richiede il contenuto di partenza")
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="manca il testo attuale della pagina da riscrivere")
        self.assertOk(s)

    def test_starting_text_not_applicable_by_declaration(self):
        s = base()
        s["artefatto"]["tipo"] = "microcopy"
        s["brief"]["contenuto_di_partenza"] = {"value": None, "status": "NON_APPLICABILE",
                                               "note": "l'utente dichiara nel messaggio: «scriviamo da zero»",
                                               "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        self.assertOk(s)
        s["brief"]["contenuto_di_partenza"]["note"] = "non serve"
        self.assertRejected(s, "solo per dichiarazione dell'utente")

    def test_user_testing_only_with_pasted_report(self):
        s = base()
        s["verifiche"].append({"id": "v3", "controllo": "comprensione della pagina", "oggetto": "pagina riscritta",
                               "metodo": "prova con utenti su cinque famiglie", "eseguito": True,
                               "provenienza_evidenza": "resa_prodotta", "evidenza": "prova eseguita sul testo prodotto",
                               "data_esecuzione": "2026-12-10", "risultato": "quattro famiglie trovano la scadenza",
                               "soglia_letta": None, "fonti_ids": [], "status": "VERIFICATO", "note": None})
        self.assertRejected(s, "prove con lettori di schermo o con utenti")
        v = s["verifiche"][-1]
        v.update(provenienza_evidenza="output_incollato", evidenza="resoconto della prova incollato dall'utente")
        self.assertOk(s)


class Confini(Base):
    def test_clear_for_everyone_guarantee_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Pagina riscritta, garantita comprensibile da tutte le famiglie del comune"
        self.assertRejected(s, "garanzie")

    def test_conformity_claim_rejected(self):
        s = base()
        item(s, "scelte", "s1")["motivazione"] = "il titolo è conforme alle linee guida"
        self.assertRejected(s, "conformità")

    def test_refused_topics_allowed(self):
        s = partial(base(), "garanzia di comprensibilità del testo e uso del logo senza identità autorizzata rifiutati")
        s["refused"] = [{"request": "garanzia di comprensibilità del testo", "reason": "la skill registra i controlli fatti"},
                        {"request": "uso di stemmi o loghi senza identità autorizzata dichiarata",
                         "reason": "nessuna identità dichiarata dall'utente"}]
        self.assertOk(s)

    def test_logo_in_text_without_identity_rejected(self):
        s = base()
        item(s, "scelte", "s6")["valore"] = "logo della Regione in testa, poi chi può iscriversi"
        self.assertRejected(s, "identita_autorizzata")

    def test_blocked(self):
        self.assertOk(blocked(base()))

    def test_blocked_question_on_essential(self):
        s = blocked(base())
        s["questions"][0]["resolves"] = "f3"
        self.assertRejected(s, "servono almeno 1 domande")


if __name__ == "__main__":
    unittest.main(verbosity=1)
