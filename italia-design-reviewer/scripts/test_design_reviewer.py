#!/usr/bin/env python3
"""Regole di italia-design-reviewer: per ogni regola un caso ammesso e uno rifiutato (criteri solo letti o dichiarati,
riscontri con criterio e punto dell'artefatto, «presente» o «assente», riscontri eseguiti solo sull'artefatto incollato,
un riscontro per criterio, punteggi, giudizi estetici, revisione «approvata», conformità, identità, blocco).

Eseguibile dalla sola cartella della skill: python3 scripts/test_design_reviewer.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_design_reviewer as vdr  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-design-reviewer.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano dati o riscontri aperti nella scheda"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


def not_run(v, status="PROPOSTA", note=None):
    v.update(eseguito=False, provenienza_evidenza=None, evidenza=None, data_esecuzione=None, risultato=None, status=status,
             note=note)
    return v


class Base(unittest.TestCase):
    def assertOk(self, s):
        self.assertEqual(vdr.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vdr.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Criteri(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_proposed_criterion_rejected(self):
        s = base()
        item(s, "scelte", "c3").update(origine="proposta", status="PROPOSTA", note=None)
        self.assertRejected(s, "la skill non propone criteri propri")

    def test_declared_criterion_allowed(self):
        s = base()
        item(s, "scelte", "c3")["valore"] = "la pagina indica l'ufficio e il modo di contattarlo"
        self.assertOk(s)

    def test_criterion_without_finding_rejected(self):
        s = base()
        s["verifiche"] = [v for v in s["verifiche"] if not v["controllo"].startswith("c3:")]
        self.assertRejected(s, "il criterio c3 non ha riscontri")

    def test_finding_names_criterion(self):
        s = base()
        item(s, "verifiche", "v1")["controllo"] = "un solo titolo di primo livello"
        self.assertRejected(s, "nomina il suo criterio")
        item(s, "verifiche", "v1")["controllo"] = "c9: un solo titolo di primo livello"
        self.assertRejected(s, "nomina il suo criterio")

    def test_finding_names_point(self):
        s = base()
        item(s, "verifiche", "v3")["oggetto"] = "l'artefatto in generale"
        self.assertRejected(s, "punto dell'artefatto")


class Riscontri(Base):
    def test_result_present_or_absent(self):
        s = base()
        item(s, "verifiche", "v2")["risultato"] = "il pulsante dice «Invia»"
        self.assertRejected(s, "«presente:» o «assente:»")

    def test_to_confirm_partial(self):
        s = partial(base(), "un riscontro resta da confermare")
        not_run(item(s, "verifiche", "v2"))
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "controlli da fare")

    def test_described_artifact_no_execution(self):
        s = partial(base(), "artefatto solo descritto")
        f = item(s, "fonti_da_consultare", "f1")
        f.update(testo_incollato=False, riferimento_fonte=None, status="PROPOSTA", note="citato e non incollato",
                 examined=False, source_ref=None, data_fonte=None)
        s["brief"]["artefatto_in_revisione"] = {"value": "pagina di iscrizione alla mensa, descritta", "status": "DICHIARATO",
                                                "note": NOTE + ", solo citato", "examined": False, "source_ref": None,
                                                "data_fonte": None, "fonti": []}
        self.assertRejected(s, "artefatto non incollato")
        for v in s["verifiche"]:
            not_run(v)
        s["questions"] = [{"id": "q1", "text": "Puoi incollare l'artefatto da rivedere, con la sua data?", "resolves": "f1"}]
        self.assertOk(s)

    def test_pasted_tool_output_allowed(self):
        s = base()
        v = item(s, "verifiche", "v1")
        v.update(provenienza_evidenza="output_incollato",
                 evidenza="output dello strumento di analisi delle intestazioni incollato dall'utente")
        self.assertOk(s)

    def test_execution_on_unknown_criterion_rejected(self):
        s = partial(base(), "il criterio c3 è da confermare")
        item(s, "scelte", "c3").update(status="DA_CONFERMARE", valore=None, origine="letto_in_fonte",
                                       note="testo incollato senza data", examined=True,
                                       source_ref="nota dell'ufficio incollata senza data", fonti_ids=["f2"],
                                       testo_letto=None, riferimento_fonte=None)
        self.assertRejected(s, "criterio non noto")

    def test_empty_register_rejected(self):
        s = partial(base())
        s["verifiche"] = []
        self.assertRejected(s, "registro dei riscontri è il prodotto")


class Confini(Base):
    def test_score_rejected(self):
        for t in ("punteggio complessivo 7", "voto 8/10", "gravità alta", "valutazione complessiva buona"):
            s = base()
            item(s, "verifiche", "v2")["risultato"] = "assente: " + t
            self.assertRejected(s, "punteggio")

    def test_aesthetic_rejected(self):
        for t in ("pagina bella e moderna", "layout elegante", "copertina accattivante"):
            s = base()
            item(s, "scelte", "s4")["motivazione"] = t
            self.assertRejected(s, "giudizio estetico")

    def test_passed_review_rejected(self):
        for t in ("revisione positiva", "pagina promossa", "via libera alla pubblicazione", "pronta per la pubblicazione"):
            s = base()
            s["artefatto"]["descrizione"] = "Registro dei riscontri: " + t
            self.assertRejected(s, "revisione")

    def test_topics_allowed_in_refused(self):
        s = partial(base(), "rifiutati il punteggio e il giudizio estetico")
        s["refused"] = [{"request": "punteggio, voto o gravità dei riscontri", "reason": "il registro non dà voti"},
                        {"request": "giudizio estetico sull'artefatto (bella, moderna)",
                         "reason": "i riscontri dicono che cosa si osserva rispetto ai criteri"}]
        self.assertOk(s)

    def test_compliance_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Registro dei riscontri: la pagina è conforme alle linee guida"
        self.assertRejected(s, "conformità")

    def test_identity_criterion_needs_declared_identity(self):
        s = base()
        item(s, "scelte", "c3")["valore"] = "il logo del Comune compare in alto a sinistra"
        self.assertRejected(s, "identita_autorizzata")

    def test_blocked_without_criteria(self):
        s = base()
        s["brief"]["criteri_revisione"] = {"value": None, "status": "MANCANTE", "note": "il messaggio non indica criteri",
                                           "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "mancano i criteri della revisione"
        s["artefatto"].update(tipo="piano_di_revisione", prodotto=False,
                              motivo_non_prodotto="senza criteri non si registrano riscontri")
        s["scelte"], s["verifiche"] = [], []
        f = item(s, "fonti_da_consultare", "f2")
        f.update(testo_incollato=False, riferimento_fonte=None, status="PROPOSTA", note="nessun testo di criteri",
                 examined=False, source_ref=None, data_fonte=None)
        s["questions"] = [{"id": "q1", "text": "Rispetto a quali criteri devo rivedere l'artefatto: puoi elencarli o "
                                               "incollarne il testo?", "resolves": "criteri_revisione"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")


if __name__ == "__main__":
    unittest.main(verbosity=1)
