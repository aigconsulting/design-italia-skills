#!/usr/bin/env python3
"""Regole di italia-visual-communication: per ogni regola un caso ammesso e uno rifiutato (comunicazione ufficiale, identità
non autorizzata, persone reali, promesse di esito, date e luoghi solo letti o detti, immagini solo fornite, testo
alternativo e claim per i materiali prodotti, conformità, blocco).

Eseguibile dalla sola cartella della skill: python3 scripts/test_visual_communication.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_visual_communication as vvc  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-visual-communication.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano dati o controlli aperti nella scheda"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


def fact(value, status="DICHIARATO", note=NOTE):
    return {"value": value, "status": status, "note": note, "examined": False, "source_ref": None, "data_fonte": None,
            "fonti": []}


class Base(unittest.TestCase):
    def assertOk(self, s):
        self.assertEqual(vvc.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vvc.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Confini(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_official_communication_rejected(self):
        for t in ("comunicazione ufficiale del Comune di Valdoria", "campagna ufficiale di Designers Italia",
                  "locandina a cura di Designers Italia"):
            s = base()
            s["artefatto"]["descrizione"] = t
            self.assertRejected(s, "comunicazione ufficiale")

    def test_not_official_allowed(self):
        s = base()
        s["artefatto"]["descrizione"] += " La bozza non è comunicazione ufficiale: la pubblica l'ente."
        self.assertOk(s)

    def test_official_topic_allowed_in_refused(self):
        s = partial(base(), "rifiutata la presentazione come comunicazione ufficiale di Designers Italia")
        s["refused"] = [{"request": "presentazione del materiale come comunicazione ufficiale di Designers Italia",
                         "reason": "il catalogo è indipendente: la bozza non porta firme istituzionali"}]
        self.assertOk(s)

    def test_stemma_without_identity_rejected(self):
        s = base()
        item(s, "scelte", "s3")["valore"] += "; stemma della Repubblica in alto"
        self.assertRejected(s, "identita_autorizzata")

    def test_logo_with_declared_identity_allowed(self):
        s = base()
        s["brief"]["identita_autorizzata"] = fact(["logo del Comune di Valdoria (inventato), versione orizzontale"],
                                                  note=NOTE + ": «puoi usare il logo del Comune»")
        s["scelte"].append({"id": "s8", "elemento": "identita_visiva", "descrizione": "logo dell'ente",
                            "valore": "logo orizzontale in basso a destra", "origine": "richiesta_utente",
                            "motivazione": "posizione chiesta dall'utente", "testo_letto": None, "riferimento_fonte": None,
                            "fonti_ids": [], "status": "DICHIARATO", "note": NOTE, "examined": False, "source_ref": None,
                            "data_fonte": None, "fonti": []})
        self.assertOk(s)

    def test_real_people_rejected(self):
        for t in ("fotografia del sindaco al centro", "foto di cittadini riconoscibili in fila", "ritratto di persone reali"):
            s = base()
            item(s, "scelte", "s4")["valore"] = t
            self.assertRejected(s, "persone reali")

    def test_no_people_allowed(self):
        s = base()
        item(s, "scelte", "s4")["valore"] = "illustrazione senza persone riconoscibili, solo oggetti"
        self.assertOk(s)

    def test_compliance_claim_rejected(self):
        s = base()
        item(s, "scelte", "s5")["motivazione"] = "adattamento: palette conforme alle linee guida"
        self.assertRejected(s, "conformità")

    def test_personal_data_rejected(self):
        s = base()
        item(s, "scelte", "s3")["valore"] += "; informazioni al 333 1234567"
        self.assertRejected(s, "numero di telefono")


class Messaggi(Base):
    def test_promise_rejected(self):
        for t in ("«Riceverai sicuramente il bonus.»", "«Hai diritto al contributo.»", "«Senza code, in pochi minuti.»"):
            s = base()
            item(s, "scelte", "s1")["valore"] = t
            self.assertRejected(s, "promessa di esito")

    def test_neutral_call_to_action_allowed(self):
        s = base()
        item(s, "scelte", "s3")["valore"] = "claim in alto; poi «Porta gli apparecchi e chiedi informazioni allo sportello»"
        self.assertOk(s)

    def test_date_in_proposed_claim_rejected(self):
        s = base()
        s["scelte"].append({"id": "s8", "elemento": "claim", "descrizione": "claim secondario",
                            "valore": "«Ci vediamo il 21 marzo in piazza Grande»", "origine": "proposta",
                            "motivazione": "richiamo alla seconda giornata", "testo_letto": None, "riferimento_fonte": None,
                            "fonti_ids": [], "status": "PROPOSTA", "note": None, "examined": False, "source_ref": None,
                            "data_fonte": None, "fonti": []})
        self.assertRejected(s, "date, orari, luoghi e importi")

    def test_date_declared_allowed(self):
        s = base()
        s["scelte"].append({"id": "s8", "elemento": "messaggio", "descrizione": "seconda giornata",
                            "valore": "sabato 21 marzo 2027, dalle 9 alle 13, piazza Grande", "origine": "richiesta_utente",
                            "motivazione": "seconda data indicata dall'utente", "testo_letto": None,
                            "riferimento_fonte": None, "fonti_ids": [], "status": "DICHIARATO", "note": NOTE,
                            "examined": False, "source_ref": None, "data_fonte": None, "fonti": []})
        self.assertOk(s)

    def test_image_only_provided(self):
        s = base()
        s["scelte"].append({"id": "s8", "elemento": "immagine", "descrizione": "fotografia di sfondo",
                            "valore": "fotografia di una piazza vuota", "origine": "proposta",
                            "motivazione": "sfondo riconoscibile del quartiere", "testo_letto": None,
                            "riferimento_fonte": None, "fonti_ids": [], "status": "PROPOSTA", "note": None,
                            "examined": False, "source_ref": None, "data_fonte": None, "fonti": []})
        self.assertRejected(s, "fornita dall'utente")
        sc = s["scelte"][-1]
        sc.update(origine="richiesta_utente", status="DICHIARATO", note=NOTE)
        self.assertRejected(s, "immagini_fornite")
        s["brief"]["immagini_fornite"] = fact("fotografia della piazza vuota, diritti d'uso dell'ente dichiarati dall'utente")
        self.assertOk(s)

    def test_alt_text_required(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "testo_alternativo"]
        self.assertRejected(s, "senza testo alternativo")
        partial(s, "testo alternativo non coperto")
        s["not_covered"] = [{"topic": "testo alternativo della versione digitale", "reason": "la locandina è solo stampata"}]
        self.assertOk(s)

    def test_claim_required(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] not in ("claim", "messaggio")]
        self.assertRejected(s, "claim o il messaggio principale")


class Esito(Base):
    def test_blocked_without_content(self):
        s = base()
        s["brief"]["contenuto"] = {"value": None, "status": "MANCANTE", "note": "il messaggio non dice data né luogo",
                                   "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il contenuto dell'iniziativa"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="senza contenuto non si scrivono claim né messaggi")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA" and x["origine"] != "letto_in_fonte"]
        s["verifiche"] = []
        f = item(s, "fonti_da_consultare", "f2")
        f.update(testo_incollato=False, riferimento_fonte=None, status="PROPOSTA", note="testo non incollato",
                 examined=False, source_ref=None, data_fonte=None)
        s["questions"] = [{"id": "q1", "text": "Puoi incollare il testo dell'iniziativa con date, luoghi e modalità di "
                                               "partecipazione?", "resolves": "contenuto"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")

    def test_images_missing_partial(self):
        s = partial(base())
        s["brief"]["immagini_fornite"] = {"value": None, "status": "MANCANTE", "note": "non detto nel messaggio",
                                          "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "immagini_fornite")


if __name__ == "__main__":
    unittest.main(verbosity=1)
