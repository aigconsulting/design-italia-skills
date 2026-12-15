#!/usr/bin/env python3
"""Regole di italia-conversational-ui: per ogni regola un caso ammesso e uno rifiutato (promesse di esito, tempi del
servizio solo letti o detti, profilo dell'assistente solo letto o richiesto e rinvio, gestione dell'errore e passaggio
all'operatore, dati personali, prove date per fatte, conformità, identità, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_conversational_ui.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_conversational_ui as vcu  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-conversational-ui.json").read_text(encoding="utf-8"))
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


def profile_not_pasted(s):
    f = item(s, "fonti_da_consultare", "f3")
    f.update(testo_incollato=False, riferimento_fonte=None, status="PROPOSTA", note="citato nel messaggio e non incollato",
             examined=False, source_ref=None, data_fonte=None)
    sc = item(s, "scelte", "s2")
    sc.update(origine="proposta", status="PROPOSTA", testo_letto=None, riferimento_fonte=None, fonti_ids=[], note=None,
              examined=False, source_ref=None, data_fonte=None, motivazione="apertura che dice che cosa sa fare l'assistente")
    return partial(s, "il profilo dell'assistente non è incollato")


class Base(unittest.TestCase):
    def assertOk(self, s):
        self.assertEqual(vcu.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vcu.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Promesse(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_outcome_promise_rejected(self):
        for t in ("«La tua domanda sarà accolta entro fine mese.»", "«Riceverai il rimborso sul conto.»",
                  "«Hai diritto all'esenzione.»", "«Sicuramente ti rispondiamo oggi.»"):
            s = base()
            item(s, "scelte", "s5")["valore"] = t
            self.assertRejected(s, "promessa di esito")

    def test_neutral_next_step_allowed(self):
        s = base()
        item(s, "scelte", "s5")["valore"] = "«La domanda la valuta l'ufficio scuola; ti scriviamo quando c'è una decisione.»"
        self.assertOk(s)

    def test_promise_topic_allowed_in_refused(self):
        s = partial(base(), "rifiutata la promessa di esito al cittadino nei messaggi")
        s["refused"] = [{"request": "promessa di esito al cittadino nei messaggi",
                         "reason": "l'esito lo decide l'ufficio: il messaggio dice chi decide e che cosa succede dopo"}]
        self.assertOk(s)

    def test_service_time_on_proposal_rejected(self):
        s = base()
        item(s, "scelte", "s4").update(origine="proposta", status="PROPOSTA", note=None,
                                       motivazione="uscita verso una persona in ogni ramo",
                                       valore="pulsante «Parla con una persona»; l'operatore risponde entro 2 ore")
        self.assertRejected(s, "tempi del servizio")

    def test_service_time_declared_allowed(self):
        s = base()
        item(s, "scelte", "s4")["valore"] = "pulsante «Parla con una persona»; l'operatore risponde entro 2 ore"
        self.assertOk(s)


class Profilo(Base):
    def test_profile_invented_rejected(self):
        s = base()
        item(s, "scelte", "s6")["motivazione"] = "adattamento: personalità allegra dell'assistente, scelta del progettista"
        self.assertRejected(s, "personalità")

    def test_profile_requested_allowed(self):
        s = base()
        s["scelte"].append({"id": "s7", "elemento": "testo", "descrizione": "nome dell'assistente",
                            "valore": "«Assistente mensa»", "origine": "richiesta_utente",
                            "motivazione": "nome scelto dall'utente", "testo_letto": None, "riferimento_fonte": None,
                            "fonti_ids": [], "status": "DICHIARATO", "note": NOTE, "examined": False, "source_ref": None,
                            "data_fonte": None, "fonti": []})
        self.assertOk(s)

    def test_referral_needed_without_profile(self):
        s = profile_not_pasted(base())
        s["questions"] = [{"id": "q1", "text": "Puoi incollare il profilo dell'assistente, con la sua data?", "resolves": "f3"}]
        s["rinvii"] = []
        self.assertRejected(s, "rinvia a italia-ai-assistant-designer")
        s["rinvii"] = [{"skill": "italia-ai-assistant-designer", "motivo": "il profilo dell'assistente non è stato incollato"}]
        self.assertOk(s)

    def test_referral_optional_with_profile(self):
        s = base()
        s["rinvii"] = []
        self.assertOk(s)


class Dialogo(Base):
    def test_missing_error_handling_rejected(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "gestione_errore"]
        self.assertRejected(s, "senza gestione dell'errore")

    def test_missing_operator_rejected(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "passaggio_operatore"]
        self.assertRejected(s, "senza passaggio all'operatore")

    def test_operator_not_applicable_by_declaration(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "passaggio_operatore"]
        s["brief"]["passaggio_operatore"] = {"value": None, "status": "NON_APPLICABILE",
                                             "note": "l'utente dichiara nel messaggio del 2026-12-12: «non c'è un operatore, "
                                                     "solo il modulo di contatto»",
                                             "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        self.assertOk(s)

    def test_operator_missing_partial(self):
        s = partial(base())
        s["brief"]["passaggio_operatore"] = missing("non detto nel messaggio dell'utente")
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "passaggio_operatore")

    def test_tested_claim_rejected(self):
        s = base()
        item(s, "scelte", "s3")["motivazione"] = "riformulazione testata con le famiglie del quartiere"
        self.assertRejected(s, "prova con utenti data per fatta")


class Confini(Base):
    def test_iban_rejected(self):
        s = base()
        item(s, "scelte", "s5")["valore"] = "«Paga sul conto IT60 X054 2811 1010 0000 0123 456.»"
        self.assertRejected(s, "IBAN")

    def test_fiscal_code_rejected(self):
        s = base()
        item(s, "scelte", "s5")["valore"] = "«Scrivi il codice RSSMRA80A01H501U per continuare.»"
        self.assertRejected(s, "codice fiscale")

    def test_compliance_claim_rejected(self):
        s = base()
        item(s, "scelte", "s6")["motivazione"] = "adattamento: input conforme alle linee guida"
        self.assertRejected(s, "conformità")

    def test_stemma_without_identity_rejected(self):
        s = base()
        item(s, "scelte", "s6")["valore"] = "campo di testo con lo stemma della Repubblica accanto"
        self.assertRejected(s, "identita_autorizzata")

    def test_blocked_any_subject(self):
        s = profile_not_pasted(base())
        s["brief"]["mandato"] = missing("il messaggio chiede un chatbot per «qualsiasi comune»")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il mandato: quale servizio e quale ente"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="senza servizio ed ente i dialoghi non si progettano")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
        s["verifiche"] = []
        s["questions"] = [{"id": "q1", "text": "Per quale servizio deve essere progettata la conversazione?",
                           "resolves": "mandato"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")


if __name__ == "__main__":
    unittest.main(verbosity=1)
