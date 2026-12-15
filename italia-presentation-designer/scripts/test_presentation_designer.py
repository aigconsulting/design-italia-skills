#!/usr/bin/env python3
"""Regole di italia-presentation-designer: per ogni regola un caso ammesso e uno rifiutato (adattamento dichiarato, nessuno
standard per le slide, struttura, gerarchia e note del relatore, testi alternativi, controllo sul file prodotto,
leggibilità in proiezione solo con resoconto incollato, conformità, identità, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_presentation_designer.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_presentation_designer as vp  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-presentation-designer.json").read_text(encoding="utf-8"))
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


def check(iid, controllo, **kw):
    v = {"id": iid, "controllo": controllo, "oggetto": "slide della presentazione", "metodo": "prova in sala con il proiettore",
         "eseguito": False, "provenienza_evidenza": None, "evidenza": None, "data_esecuzione": None, "risultato": None,
         "soglia_letta": None, "fonti_ids": [], "status": "PROPOSTA", "note": "controllo da fare"}
    v.update(kw)
    return v


def choice(iid, elemento, valore):
    return {"id": iid, "elemento": elemento, "descrizione": "scelta di prova", "valore": valore, "origine": "proposta",
            "motivazione": "scelta del progettista", "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [],
            "status": "PROPOSTA", "note": None, "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}


class Base(unittest.TestCase):
    def assertOk(self, s):
        self.assertEqual(vp.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vp.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Adattamento(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_artefact_without_adaptation_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Specifica di otto slide con storyboard e note del relatore (esempio inventato)"
        self.assertRejected(s, "come adattamento")

    def test_slide_standard_rejected(self):
        s = base()
        item(s, "scelte", "s5")["motivazione"] = "adattamento AIGConsulting secondo lo standard per le slide del kit"
        self.assertRejected(s, "standard per le slide")

    def test_layout_by_kit_rejected(self):
        s = base()
        item(s, "scelte", "s2")["motivazione"] = "layout previsto dal kit per le presentazioni"
        self.assertRejected(s, "standard per le slide")

    def test_negated_standard_allowed(self):
        s = base()
        item(s, "scelte", "s5")["motivazione"] = "adattamento AIGConsulting per la lettura a schermo, non uno standard per le slide"
        self.assertOk(s)


class Struttura(Base):
    def test_missing_storyboard_rejected(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "storyboard"]
        self.assertRejected(s, "senza struttura né storyboard")

    def test_missing_hierarchy_rejected(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "gerarchia"]
        self.assertRejected(s, "senza gerarchia")

    def test_missing_notes_rejected(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "note_relatore"]
        self.assertRejected(s, "note del relatore")
        s = partial(s, "note del relatore non richieste in questa risposta")
        s["not_covered"] = [{"topic": "note del relatore", "reason": "le scrive chi presenta"}]
        self.assertOk(s)

    def test_chart_needs_alt_text(self):
        s = base()
        s["scelte"].append(choice("s6", "grafico", "barre con gli istituti coinvolti per anno (dati dal testo incollato)"))
        self.assertRejected(s, "testo alternativo")
        s["scelte"].append(choice("s7", "testo_alternativo", "una frase che riassume il confronto del grafico"))
        self.assertOk(s)


class Proiezione(Base):
    def test_readability_claim_rejected(self):
        s = base()
        item(s, "scelte", "s5")["motivazione"] = "adattamento AIGConsulting: corpo leggibile anche in proiezione"
        self.assertRejected(s, "leggibilità in proiezione data per fatta")

    def test_projection_on_own_render_rejected(self):
        s = base()
        item(s, "verifiche", "v3").update(eseguito=True, provenienza_evidenza="resa_prodotta",
                                          evidenza="slide rese a schermo intero in questa risposta e osservate",
                                          data_esecuzione="2026-12-11", risultato="titoli e punti visibili per intero",
                                          status="VERIFICATO", note=None)
        self.assertRejected(s, "eseguita solo con il resoconto")

    def test_projection_with_pasted_report_allowed(self):
        s = base()
        item(s, "verifiche", "v3").update(eseguito=True, provenienza_evidenza="output_incollato",
                                          evidenza="resoconto della prova in sala incollato dall'utente",
                                          data_esecuzione="2026-12-11",
                                          risultato="dall'ultima fila letti i titoli di tutte le slide; note sulla slide 6",
                                          status="VERIFICATO", note=None)
        self.assertOk(s)

    def test_projection_check_to_do_partial(self):
        s = base()
        s["verifiche"][2] = check("v3", "leggibilità in proiezione")
        self.assertRejected(s, "controlli da fare")
        self.assertOk(partial(s, "la prova in proiezione è da fare"))

    def test_file_needs_check(self):
        s = partial(base())
        s["artefatto"]["tipo"] = "deck_pptx"
        s["verifiche"] = []
        self.assertRejected(s, "almeno un controllo sulla resa")
        s["verifiche"] = [check("v1", "apertura del file nello strumento dell'ente", metodo="apertura del file PPTX")]
        self.assertOk(s)


class Confini(Base):
    def test_logo_without_identity_rejected(self):
        s = base()
        item(s, "scelte", "s3")["valore"] = "formato 16:9 con il logo del comune in alto a destra"
        self.assertRejected(s, "identita_autorizzata")

    def test_logo_with_identity_allowed(self):
        s = base()
        s["brief"]["identita_autorizzata"] = {"value": ["logo del Comune di Valdoria (esempio)"], "status": "DICHIARATO",
                                              "note": NOTE, "examined": False, "source_ref": None, "data_fonte": None,
                                              "fonti": []}
        s["scelte"].append(choice("s6", "identita_visiva", "logo del comune nella prima slide"))
        self.assertOk(s)

    def test_official_product_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Presentazione approvata da Designers Italia: adattamento per il comune"
        self.assertRejected(s, "prodotto ufficiale")

    def test_conformity_rejected(self):
        s = base()
        item(s, "scelte", "s2")["motivazione"] = "così le slide sono accessibili"
        self.assertRejected(s, "formula di conformità")

    def test_blocked_without_content(self):
        s = base()
        s["brief"]["contenuto"] = missing("il messaggio non fornisce il testo della presentazione")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il contenuto della presentazione"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="la skill non scrive il contenuto delle slide")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
        s["verifiche"] = [x for x in s["verifiche"] if x["status"] != "VERIFICATO"]
        s["questions"] = [{"id": "q1", "text": "Puoi incollare il testo da presentare, con la data della versione?",
                           "resolves": "contenuto"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")

    def test_fruition_missing_partial(self):
        s = partial(base())
        s["brief"]["modalita_fruizione"] = missing("non detta nel messaggio dell'utente")
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "modalita_fruizione")


if __name__ == "__main__":
    unittest.main(verbosity=1)
