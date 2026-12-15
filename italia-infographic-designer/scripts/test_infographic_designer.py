#!/usr/bin/env python3
"""Regole di italia-infographic-designer: per ogni regola un caso ammesso e uno rifiutato (dati solo letti o detti, numeri
come letti, dati d'esempio marcati come inventati e mai COMPLETO, nessun numero inventato nelle scelte del progettista,
testo alternativo e fonte citata, controllo sul file prodotto, conformità, identità, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_infographic_designer.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_infographic_designer as vi  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-infographic-designer.json").read_text(encoding="utf-8"))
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


def choice(iid, elemento, valore, origine="proposta", note=None, descrizione="scelta di prova"):
    st = {"richiesta_utente": "DICHIARATO"}.get(origine, "PROPOSTA")
    return {"id": iid, "elemento": elemento, "descrizione": descrizione, "valore": valore, "origine": origine,
            "motivazione": "scelta di prova" if origine != "adattamento_aigconsulting" else "adattamento di prova",
            "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [], "status": st, "note": note,
            "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}


class Base(unittest.TestCase):
    def assertOk(self, s):
        self.assertEqual(vi.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vi.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Dati(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_invented_number_rejected(self):
        s = base()
        s["scelte"].append(choice("s8", "dato", "il 90% delle famiglie riceve il contributo"))
        self.assertRejected(s, "nessun numero inventato o a memoria")

    def test_adapted_number_rejected(self):
        s = base()
        s["scelte"].append(choice("s8", "dato", "circa 1.200 domande", origine="adattamento_aigconsulting"))
        self.assertRejected(s, "non è un adattamento")

    def test_declared_number_allowed(self):
        s = base()
        s["scelte"].append(choice("s8", "dato", "250 euro di contributo massimo", origine="richiesta_utente",
                                  note=NOTE + ": «il contributo arriva al massimo a 250 euro»"))
        self.assertOk(s)

    def test_declared_number_not_in_message_rejected(self):
        s = base()
        s["scelte"].append(choice("s8", "dato", "300 euro di contributo massimo", origine="richiesta_utente",
                                  note=NOTE + ": «il contributo arriva al massimo a 250 euro»"))
        self.assertRejected(s, "come detti dall'utente")

    def test_rounded_reading_rejected(self):
        s = base()
        item(s, "scelte", "s2")["valore"] = "1.200 domande presentate nel 2025"
        self.assertRejected(s, "come letti in testo_letto")

    def test_same_number_other_format_allowed(self):
        s = base()
        item(s, "scelte", "s2")["valore"] = "1240 domande presentate nel 2025"
        self.assertOk(s)

    def test_invented_example_data_not_complete(self):
        s = base()
        s["scelte"].append(choice("s8", "dato", "35% di domande online (dato inventato per l'esempio)"))
        self.assertRejected(s, "dati d'esempio inventati")
        self.assertOk(partial(s, "l'infografica contiene un dato d'esempio inventato da sostituire"))

    def test_brief_data_proposal_needs_invented_note(self):
        s = partial(base())
        s["brief"]["dati"] = {"value": "numeri d'esempio", "status": "PROPOSTA", "note": "proposti dalla skill",
                              "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        self.assertRejected(s, "i dati non si propongono")
        s["brief"]["dati"]["note"] = "l'utente chiede un modello: dati inventati per l'esempio, da sostituire"
        self.assertOk(s)

    def test_number_in_label_not_from_data_rejected(self):
        s = base()
        s["scelte"].append(choice("s8", "etichetta", "90% delle domande accolte"))
        self.assertRejected(s, "non viene da un dato registrato")

    def test_number_in_label_from_data_allowed(self):
        s = base()
        s["scelte"].append(choice("s8", "etichetta", "1.115 accolte su 1.240 presentate (domande)"))
        self.assertOk(s)


class Artefatto(Base):
    def test_alt_text_mandatory(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "testo_alternativo"]
        self.assertRejected(s, "senza testo alternativo")
        s = partial(s, "testo alternativo non trattato")
        s["not_covered"] = [{"topic": "testo alternativo", "reason": "lo scrive la redazione"}]
        self.assertRejected(s, "senza testo alternativo")

    def test_source_mandatory_with_data(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "fonte_citata"]
        self.assertRejected(s, "fonte citata")

    def test_file_needs_check(self):
        s = partial(base())
        s["verifiche"] = []
        self.assertRejected(s, "almeno un controllo")

    def test_not_produced_no_alt_needed(self):
        s = partial(base(), "infografica non ancora prodotta")
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="l'utente vuole prima approvare il modello")
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] not in ("testo_alternativo", "fonte_citata")]
        self.assertOk(s)


class Confini(Base):
    def test_logo_without_identity_rejected(self):
        s = base()
        item(s, "scelte", "s4")["valore"] = "sequenza di quattro fasi con il logo del comune in alto"
        self.assertRejected(s, "identita_autorizzata")

    def test_official_product_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Infografica approvata da Designers Italia per il contributo dei libri di testo"
        self.assertRejected(s, "prodotto ufficiale")

    def test_conformity_rejected(self):
        s = base()
        item(s, "scelte", "s6")["motivazione"] = "così l'infografica è accessibile"
        self.assertRejected(s, "formula di conformità")

    def test_blocked_without_data(self):
        s = base()
        s["brief"]["dati"] = missing("il messaggio non fornisce i numeri da mostrare")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "mancano i dati da mostrare nell'infografica"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="la skill non inventa i numeri dell'infografica")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
        s["verifiche"] = []
        s["questions"] = [{"id": "q1", "text": "Puoi incollare la tabella dei dati da mostrare, con la data e la fonte?",
                           "resolves": "dati"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")

    def test_container_missing_partial(self):
        s = partial(base())
        s["brief"]["contenitore"] = missing("non detto nel messaggio dell'utente")
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "contenitore")


if __name__ == "__main__":
    unittest.main(verbosity=1)
