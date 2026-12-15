#!/usr/bin/env python3
"""Regole di italia-app-designer: per ogni regola un caso ammesso e uno rifiutato (stati vuoto, caricamento ed errore,
regole di piattaforma solo lette o richieste, usabilità e prove date per fatte, controllo sul prototipo, conformità,
identità, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_app_designer.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_app_designer as va  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-app-designer.json").read_text(encoding="utf-8"))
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
        self.assertEqual(va.validate(s), [])

    def assertRejected(self, s, fragment):
        e = va.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Stati(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_missing_error_state_rejected(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "stato_errore"]
        self.assertRejected(s, "senza errore")

    def test_state_named_in_not_covered_allowed(self):
        s = partial(base(), "lo stato di errore non è trattato in questa risposta")
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "stato_errore"]
        s["not_covered"] = [{"topic": "errore del flusso di prenotazione", "reason": "da progettare con le regole di "
                             "annullamento ancora in discussione"}]
        self.assertOk(s)

    def test_states_not_required_when_not_produced(self):
        s = partial(base())
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="l'utente ha chiesto prima la sola scheda")
        s["scelte"] = [x for x in s["scelte"] if not x["elemento"].startswith("stato_")]
        self.assertOk(s)

    def test_prototype_needs_check(self):
        s = partial(base())
        s["artefatto"]["tipo"] = "prototipo"
        s["verifiche"] = []
        self.assertRejected(s, "prototipo prodotto")

    def test_closed_element_list(self):
        s = base()
        item(s, "scelte", "s7")["elemento"] = "menu_hamburger"
        self.assertRejected(s, "elemento 'menu_hamburger' non ammesso")


class Piattaforme(Base):
    def test_platform_rule_as_proposal_rejected(self):
        s = base()
        item(s, "scelte", "s7")["motivazione"] = "adattamento: barra in basso come da linee guida iOS"
        self.assertRejected(s, "regola di piattaforma")

    def test_platform_rule_read_allowed(self):
        s = base()
        f = item(s, "fonti_da_consultare", "f2")
        f.update(testo_incollato=True, riferimento_fonte="sezione Barre di navigazione (esempio)", status="VERIFICATO",
                 note="testo incollato con la data", examined=True, data_fonte="2026-10-01",
                 source_ref="estratto delle linee guida iOS incollato dall'utente, aggiornato il 2026-10-01 (esempio)")
        s["scelte"].append({"id": "s8", "elemento": "navigazione", "descrizione": "barra di navigazione in basso",
                            "valore": "barra in basso con tre voci", "origine": "letto_in_fonte",
                            "motivazione": "regola letta nell'estratto delle linee guida iOS incollato",
                            "testo_letto": "La barra in basso raccoglie le sezioni principali (testo inventato).",
                            "riferimento_fonte": "sezione Barre di navigazione (esempio)", "fonti_ids": ["f2"],
                            "status": "VERIFICATO", "note": "letto nel testo incollato", "examined": True,
                            "source_ref": f["source_ref"], "data_fonte": "2026-10-01", "fonti": []})
        self.assertOk(s)

    def test_artefact_as_platform_compliant_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Wireframe del flusso disegnati secondo le Human Interface Guidelines"
        self.assertRejected(s, "linee guida di piattaforma")

    def test_third_party_platform_rule_declared(self):
        s = partial(base())
        sc = item(s, "scelte", "s7")
        sc.update(origine="richiesta_utente", status="DICHIARATO", motivazione="richiesta riferita dall'utente",
                  note="riferito dal fornitore secondo il messaggio dell'utente del 2026-12-12: «le linee guida iOS "
                       "vogliono la barra in basso»")
        s["refused"] = [{"request": "richiesta di segnare come verificato un fatto riferito solo in chat",
                         "reason": "una dichiarazione di un terzo resta DICHIARATO"}]
        self.assertOk(s)


class Usabilita(Base):
    def test_usability_claim_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Wireframe di un flusso intuitivo per prenotare in quattro passi"
        self.assertRejected(s, "dichiarazione di usabilità")

    def test_tested_claim_rejected(self):
        s = base()
        item(s, "scelte", "s1")["motivazione"] = "flusso testato con i cittadini dello sportello"
        self.assertRejected(s, "data per fatta")

    def test_user_test_only_pasted(self):
        s = base()
        s["verifiche"].append({"id": "v3", "controllo": "prova di usabilità con utenti", "oggetto": "prototipo",
                               "metodo": "prova con utenti su cinque compiti", "eseguito": True,
                               "provenienza_evidenza": "resa_prodotta", "evidenza": "prova eseguita sul prototipo prodotto",
                               "data_esecuzione": "2026-12-11", "risultato": "quattro partecipanti su cinque al termine",
                               "soglia_letta": None, "fonti_ids": [], "status": "VERIFICATO", "note": None})
        self.assertRejected(s, "output_incollato")
        v = item(s, "verifiche", "v3")
        v.update(provenienza_evidenza="output_incollato",
                 evidenza="resoconto della prova incollato dall'utente, sessioni dell'11 dicembre")
        self.assertOk(s)

    def test_user_test_to_do(self):
        s = partial(base())
        s["verifiche"].append({"id": "v3", "controllo": "prova di usabilità con utenti", "oggetto": "prototipo",
                               "metodo": "prova con utenti su cinque compiti", "eseguito": False,
                               "provenienza_evidenza": None, "evidenza": None, "data_esecuzione": None, "risultato": None,
                               "soglia_letta": None, "fonti_ids": [], "status": "PROPOSTA", "note": "controllo da fare"})
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "controlli da fare")


class Confini(Base):
    def test_compliance_claim_rejected(self):
        s = base()
        item(s, "scelte", "s3")["motivazione"] = "stato vuoto AgID compliant"
        self.assertRejected(s, "conformità")

    def test_official_product_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Wireframe basati sul kit ufficiale di Designers Italia per le app"
        self.assertRejected(s, "prodotto ufficiale")

    def test_stemma_without_identity_rejected(self):
        s = base()
        s["scelte"].append({"id": "s8", "elemento": "identita_visiva", "descrizione": "stemma nella barra superiore",
                            "valore": "stemma della Repubblica a sinistra", "origine": "richiesta_utente",
                            "motivazione": "richiesta dell'utente", "testo_letto": None, "riferimento_fonte": None,
                            "fonti_ids": [], "status": "DICHIARATO", "note": NOTE, "examined": False, "source_ref": None,
                            "data_fonte": None, "fonti": []})
        self.assertRejected(s, "identita_autorizzata")
        s["brief"]["identita_autorizzata"].update(value=["stemma dell'ente (inventato)"], status="DICHIARATO",
                                                  note=NOTE + ": «possiamo usare lo stemma del comune»")
        self.assertOk(s)

    def test_tasks_missing_partial(self):
        s = partial(base())
        s["brief"]["compiti_principali"] = missing("non detti nel messaggio dell'utente")
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "compiti_principali")

    def test_blocked_any_subject(self):
        s = base()
        s["brief"]["mandato"] = missing("il messaggio chiede un'app per «qualsiasi comune»")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il mandato: quale servizio e quale ente"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="senza servizio ed ente i flussi non si progettano")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
        s["verifiche"] = []
        s["questions"] = [{"id": "q1", "text": "Quale servizio o app deve essere progettato?", "resolves": "mandato"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")


if __name__ == "__main__":
    unittest.main(verbosity=1)
