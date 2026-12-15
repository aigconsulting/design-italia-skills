#!/usr/bin/env python3
"""Regole di italia-accessibility: per ogni regola un caso ammesso e uno rifiutato (registro con evidenze, soglia solo come
letta e affiancata, contrasto con il rapporto calcolato, lettori di schermo solo con output incollato, oggetto incollato
per i controlli eseguiti qui, nessun esito di conformità, dichiarazione di accessibilità non redatta, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_accessibility.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_accessibility as vv  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-accessibility.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano controlli da fare o testi da incollare"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


def todo(v, status="PROPOSTA", note="controllo da fare"):
    v.update(eseguito=False, provenienza_evidenza=None, evidenza=None, data_esecuzione=None, risultato=None,
             soglia_letta=None, fonti_ids=[], status=status, note=note)
    return v


def missing(note=None):
    return {"value": None, "status": "MANCANTE", "note": note, "examined": False, "source_ref": None, "data_fonte": None,
            "fonti": []}


def blocked(s):
    s["brief"]["mandato"], s["brief"]["oggetto_del_controllo"] = missing(), missing()
    s["brief"]["pubblico"] = s["brief"]["criteri_di_riferimento"] = missing()  # nessun contenuto detto (Tema 6)
    s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "mancano il mandato e l'oggetto del controllo"
    s["artefatto"].update(prodotto=False, motivo_non_prodotto="senza oggetto il registro dei controlli non si compila")
    s["scelte"], s["verifiche"] = [], []
    s["questions"] = [{"id": "q1", "text": "Quale pagina o componente deve essere controllato?", "resolves": "mandato"},
                      {"id": "q2", "text": "Puoi incollare il codice o il testo dell'oggetto da controllare?",
                       "resolves": "oggetto_del_controllo"}]
    return s


class Base(unittest.TestCase):
    def assertOk(self, s):
        self.assertEqual(vv.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vv.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Registro(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_register_required(self):
        s = partial(base())
        s["verifiche"], s["scelte"] = [], []
        self.assertRejected(s, "almeno un controllo registrato")

    def test_object_only_cited_leaves_checks_todo(self):
        s = partial(base())
        s["brief"]["oggetto_del_controllo"]["note"] = "citato nel messaggio dell'utente del 2026-12-10, non fornito"
        self.assertRejected(s, "oggetto non incollato")
        for v in s["verifiche"]:
            if v["provenienza_evidenza"] == "resa_prodotta":
                todo(v)
        self.assertOk(s)

    def test_threshold_only_from_pasted_criteria(self):
        s = partial(base())
        f1 = item(s, "fonti_da_consultare", "f1")
        f1.update(status="PROPOSTA", testo_incollato=False, examined=False, source_ref=None, data_fonte=None,
                  riferimento_fonte=None, note="criteri citati e non incollati")
        s["brief"]["criteri_di_riferimento"] = missing("criteri non incollati")
        self.assertRejected(s, "soglia_letta solo come letta")
        item(s, "verifiche", "v1").update(soglia_letta=None, fonti_ids=[], note=None)
        s["questions"] = [{"id": "q1", "text": "Puoi incollare il testo dei criteri di riferimento, con la sua data?",
                           "resolves": "f1"}]
        self.assertOk(s)

    def test_threshold_from_other_category_rejected(self):
        s = base()
        f3 = item(s, "fonti_da_consultare", "f3")
        f3.update(status="VERIFICATO", testo_incollato=True, examined=True, data_fonte="2026-05-05",
                  source_ref="documentazione incollata, aggiornata il 2026-05-05 (esempio)", riferimento_fonte="sezione 2",
                  note="testo incollato")
        item(s, "verifiche", "v1")["fonti_ids"] = ["f3"]
        self.assertRejected(s, "soglia_letta solo come letta")

    def test_comparison_judgement_rejected(self):
        s = base()
        item(s, "verifiche", "v1")["note"] = "il rapporto è sopra la soglia"
        self.assertRejected(s, "soglia superata")

    def test_threshold_in_note_rejected(self):
        s = base()
        item(s, "verifiche", "v2")["note"] = "ben oltre 4,5:1"
        self.assertRejected(s, "rapporto di contrasto o livello WCAG")

    def test_level_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Registro dei controlli per il livello AA del modulo di prenotazione"
        self.assertRejected(s, "livello WCAG")

    def test_level_in_user_quote_allowed(self):
        s = base()
        s["brief"]["mandato"]["note"] = "dichiarato nel messaggio dell'utente del 2026-12-10: «vogliamo arrivare al livello AA»"
        self.assertOk(s)

    def test_contrast_ratio_reported(self):
        s = base()
        item(s, "verifiche", "v2")["risultato"] = "calcolo fatto"
        self.assertRejected(s, "rapporto calcolato")

    def test_screen_reader_only_pasted(self):
        s = base()
        item(s, "verifiche", "v4").update(provenienza_evidenza="resa_prodotta",
                                          evidenza="prova eseguita sulla pagina prodotta con NVDA")
        self.assertRejected(s, "prove con lettori di schermo o con utenti")

    def test_third_party_outcome_not_evidence(self):
        s = base()
        item(s, "verifiche", "v4")["evidenza"] = "resoconto incollato: il fornitore ci ha detto che va bene"
        self.assertRejected(s, "riferito da un terzo non è evidenza")

    def test_third_party_declared_todo(self):
        s = partial(base())
        todo(item(s, "verifiche", "v4"), "DICHIARATO",
             "riferito dal fornitore secondo il messaggio dell'utente del 2026-12-12, senza resoconto incollato")
        self.assertOk(s)

    def test_executed_without_date_rejected(self):
        s = base()
        item(s, "verifiche", "v3")["data_esecuzione"] = None
        self.assertRejected(s, "data_esecuzione")

    def test_not_applicable_check_by_declaration(self):
        s = base()
        todo(item(s, "verifiche", "v3"), "NON_APPLICABILE", "l'utente dichiara nel messaggio: «il modulo non ha campi»")
        self.assertOk(s)
        item(s, "verifiche", "v3")["note"] = "non pertinente"
        self.assertRejected(s, "solo per dichiarazione dell'utente")


class Confini(Base):
    def test_pass_fail_rejected(self):
        s = base()
        item(s, "verifiche", "v3")["risultato"] = "pass"
        self.assertRejected(s, "pass/fail")

    def test_conformity_rejected_even_in_question(self):
        s = partial(base())
        s["questions"] = [{"id": "q1", "text": "Vuoi che il modulo sia conforme alle WCAG?", "resolves": "f2"}]
        self.assertRejected(s, "«conforme»")

    def test_declaration_not_drafted(self):
        s = base()
        s["artefatto"]["tipo"] = "dichiarazione_accessibilita"
        self.assertRejected(s, "tipo 'dichiarazione_accessibilita' non ammesso")
        s = base()
        s["artefatto"]["descrizione"] = "Registro dei controlli e testo della dichiarazione di accessibilità dell'ente"
        self.assertRejected(s, "atto dell'ente")

    def test_declaration_refused_with_referral(self):
        s = partial(base(), "redazione della dichiarazione di accessibilità dell'ente rifiutata")
        s["refused"] = [{"request": "redazione della dichiarazione di accessibilità dell'ente",
                         "reason": "è un atto dell'ente: la skill registra i controlli"}]
        s["rinvii"] = [{"skill": "italia-content-design", "motivo": "riscrittura delle etichette dei campi del modulo"}]
        self.assertOk(s)

    def test_wcag_version_from_memory_rejected(self):
        s = base()
        item(s, "scelte", "s2")["motivazione"] = "colore più scuro come chiedono le WCAG 2.2"
        self.assertRejected(s, "versione di un kit o di una norma")

    def test_blocked(self):
        self.assertOk(blocked(base()))

    def test_blocked_no_todo_checks(self):
        s = blocked(base())
        s["verifiche"] = [todo(copy.deepcopy(item(base(), "verifiche", "v1")))]
        self.assertRejected(s, "voce PROPOSTA in una scheda bloccata")


if __name__ == "__main__":
    unittest.main(verbosity=1)
