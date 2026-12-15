#!/usr/bin/env python3
"""Regole di italia-ui-components: per ogni regola un caso ammesso e uno rifiutato (componente «del kit» solo letto con data
e versione, artefatto mai presentato come codice del kit, stati e focus nella specifica, controllo sul codice prodotto,
prove date per fatte, conformità, identità, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_ui_components.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_ui_components as vu  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-ui-components.json").read_text(encoding="utf-8"))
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
        self.assertEqual(vu.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vu.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Kit(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_kit_claim_on_proposal_rejected(self):
        s = base()
        item(s, "scelte", "s2")["motivazione"] = "variante del kit per le domande frequenti"
        self.assertRejected(s, "componente «del kit»")

    def test_bootstrap_claim_on_adaptation_rejected(self):
        s = base()
        item(s, "scelte", "s4")["motivazione"] = "adattamento: comportamento del componente di Bootstrap Italia"
        self.assertRejected(s, "componente «del kit»")

    def test_kit_source_without_version(self):
        s = base()
        f = item(s, "fonti_da_consultare", "f1")
        f["source_ref"] = "pagina Fisarmonica incollata dall'utente, aggiornata il 2026-11-20 (esempio)"
        self.assertRejected(s, "senza versione DA_CONFERMARE")
        f.update(status="DA_CONFERMARE", note="testo incollato con la data ma senza versione")
        sc = item(s, "scelte", "s1")
        sc.update(status="DA_CONFERMARE", valore=None, note="letto in un testo senza versione", source_ref=f["source_ref"])
        s = partial(s, "la documentazione incollata non riporta la versione")
        s["questions"] = [{"id": "q1", "text": "Puoi incollare la pagina della documentazione del componente, con versione "
                           "e data?", "resolves": "s1"}]
        self.assertOk(s)

    def test_verified_choice_from_unversioned_source_rejected(self):
        s = base()
        item(s, "fonti_da_consultare", "f1").update(status="DA_CONFERMARE", note="testo senza versione",
                                                     source_ref="pagina incollata, aggiornata il 2026-11-20")
        self.assertRejected(s, "senza versione")

    def test_artefact_as_kit_code_rejected(self):
        s = partial(base())
        s["artefatto"].update(tipo="codice", descrizione="Codice HTML della fisarmonica con le classi del kit")
        self.assertRejected(s, "non si presenta come componente o codice del kit")

    def test_code_conform_to_kit_rejected(self):
        s = partial(base())
        s["artefatto"].update(tipo="codice", descrizione="Codice HTML della fisarmonica, conforme al kit")
        self.assertRejected(s, "«conforme»")

    def test_code_needs_check(self):
        s = partial(base())
        s["artefatto"].update(tipo="codice", descrizione="Codice HTML della fisarmonica progettata qui (esempio)")
        s["verifiche"] = []
        self.assertRejected(s, "codice prodotto")
        s["verifiche"] = [{"id": "v1", "controllo": "validazione dell'HTML", "oggetto": "codice prodotto",
                           "metodo": "validatore HTML sul file prodotto", "eseguito": False, "provenienza_evidenza": None,
                           "evidenza": None, "data_esecuzione": None, "risultato": None, "soglia_letta": None,
                           "fonti_ids": [], "status": "PROPOSTA", "note": "controllo da fare"}]
        self.assertOk(s)


class Specifica(Base):
    def test_spec_without_states_rejected(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "stato_interattivo"]
        self.assertRejected(s, "senza stati interattivi")

    def test_spec_without_keyboard_rejected(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] not in ("focus", "comportamento_tastiera")]
        self.assertRejected(s, "senza focus")
        s = partial(s, "focus e tastiera non trattati in questa risposta")
        s["not_covered"] = [{"topic": "focus e comportamento da tastiera", "reason": "da definire con lo sviluppo"}]
        self.assertOk(s)

    def test_tested_claim_rejected(self):
        s = base()
        item(s, "scelte", "s4")["motivazione"] = "adattamento AIGConsulting, provato con la tastiera dal progettista"
        self.assertRejected(s, "data per fatta")

    def test_screen_reader_render_rejected(self):
        s = base()
        s["verifiche"].append({"id": "v3", "controllo": "annuncio dello stato", "oggetto": "specifica",
                               "metodo": "prova con lettore di schermo NVDA", "eseguito": True,
                               "provenienza_evidenza": "resa_prodotta", "evidenza": "prova eseguita sulla resa prodotta",
                               "data_esecuzione": "2026-12-11", "risultato": "lo stato aperto viene annunciato",
                               "soglia_letta": None, "fonti_ids": [], "status": "VERIFICATO", "note": None})
        self.assertRejected(s, "output_incollato")

    def test_measure_as_rule_rejected(self):
        s = base()
        item(s, "scelte", "s5")["motivazione"] = "contorno di 2px previsto dal kit"
        self.assertRejected(s, "misura presentata come regola")


class Confini(Base):
    def test_official_product_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Specifica approvata da Designers Italia per la fisarmonica"
        self.assertRejected(s, "prodotto ufficiale")

    def test_logo_without_identity_rejected(self):
        s = base()
        item(s, "scelte", "s6")["valore"] = "intestazioni con il logo della Regione accanto"
        self.assertRejected(s, "identita_autorizzata")

    def test_library_missing_partial(self):
        s = partial(base())
        s["brief"]["libreria_tecnica"] = missing("non detta nel messaggio dell'utente")
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "libreria_tecnica")

    def test_blocked_without_context(self):
        s = base()
        s["brief"]["contesto_uso"] = missing("il messaggio non dice dove si usa il componente")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il contesto d'uso del componente"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="senza contesto d'uso le varianti non si scelgono")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
        s["verifiche"] = []
        s["questions"] = [{"id": "q1", "text": "In quale pagina e con quali contenuti verrà usato il componente?",
                           "resolves": "contesto_uso"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")


if __name__ == "__main__":
    unittest.main(verbosity=1)
