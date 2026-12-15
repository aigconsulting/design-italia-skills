#!/usr/bin/env python3
"""Regole di italia-document-designer: per ogni regola un caso ammesso e uno rifiutato (adattamento editoriale dichiarato,
nessuno standard per i documenti, titoli nativi e ordine di lettura, intestazioni delle tabelle, testi alternativi,
controllo sul file prodotto, resa data per controllata, «PDF/UA» solo nell'output incollato di uno strumento, conformità,
identità, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_document_designer.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_document_designer as vd  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-document-designer.json").read_text(encoding="utf-8"))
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
    v = {"id": iid, "controllo": controllo, "oggetto": "file PDF esportato", "metodo": "strumento di verifica dei PDF",
         "eseguito": False, "provenienza_evidenza": None, "evidenza": None, "data_esecuzione": None, "risultato": None,
         "soglia_letta": None, "fonti_ids": [], "status": "PROPOSTA", "note": "controllo da fare"}
    v.update(kw)
    return v


def choice(iid, elemento, valore, descrizione="scelta di prova"):
    return {"id": iid, "elemento": elemento, "descrizione": descrizione, "valore": valore, "origine": "proposta",
            "motivazione": "scelta del progettista", "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [],
            "status": "PROPOSTA", "note": None, "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}


class Base(unittest.TestCase):
    def assertOk(self, s):
        self.assertEqual(vd.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vd.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Adattamento(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_artefact_without_adaptation_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "File DOCX della guida di sei pagine con sezioni numerate (esempio inventato)"
        self.assertRejected(s, "adattamento editoriale")

    def test_not_produced_needs_no_adaptation(self):
        s = partial(base(), "file non ancora generato")
        s["artefatto"].update(prodotto=False, descrizione="File DOCX della guida di sei pagine con sezioni numerate",
                              motivo_non_prodotto="l'utente chiede prima di vedere la struttura")
        self.assertOk(s)

    def test_web_kit_as_document_standard_rejected(self):
        s = base()
        item(s, "scelte", "s6")["motivazione"] = "adattamento AIGConsulting secondo lo standard editoriale del kit"
        self.assertRejected(s, "standard per i documenti")

    def test_document_by_guidelines_rejected(self):
        s = base()
        item(s, "scelte", "s1")["motivazione"] = "impaginazione prevista dalle linee guida per chi legge"
        self.assertRejected(s, "standard per i documenti")

    def test_negated_standard_allowed(self):
        s = base()
        item(s, "scelte", "s6")["motivazione"] = "adattamento AIGConsulting per la pagina A4, non uno standard per i documenti"
        self.assertOk(s)


class Struttura(Base):
    def test_missing_headings_rejected(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "titoli"]
        self.assertRejected(s, "sui titoli")

    def test_missing_reading_order_rejected(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "ordine_lettura"]
        self.assertRejected(s, "ordine di lettura")

    def test_headings_as_big_text_rejected(self):
        s = base()
        item(s, "scelte", "s2")["valore"] = "testo in grassetto più grande per le sezioni"
        self.assertRejected(s, "stili nativi")

    def test_table_without_header_rejected(self):
        s = base()
        item(s, "scelte", "s4")["valore"] = "tabella delle tariffe con bordi sottili"
        self.assertRejected(s, "intestazioni")

    def test_image_needs_alt_text(self):
        s = base()
        s["scelte"].append(choice("s8", "immagine", "fotografia della mensa nella prima pagina (esempio)"))
        self.assertRejected(s, "testo alternativo")
        s["scelte"].append(choice("s9", "testo_alternativo", "«Sala della mensa con i tavoli apparecchiati» (esempio)"))
        self.assertOk(s)

    def test_image_alt_in_not_covered(self):
        s = partial(base(), "testi alternativi da scrivere con l'ufficio")
        s["scelte"].append(choice("s8", "immagine", "fotografia della mensa nella prima pagina (esempio)"))
        s["not_covered"] = [{"topic": "testo alternativo della fotografia", "reason": "lo scrive l'ufficio scuola"}]
        self.assertOk(s)


class Resa(Base):
    def test_file_needs_check(self):
        s = partial(base())
        s["verifiche"] = []
        self.assertRejected(s, "controllo sulla resa")
        s["verifiche"] = [check("v1", "apertura del file nello strumento dell'ente")]
        self.assertOk(s)

    def test_render_claim_outside_register_rejected(self):
        s = base()
        item(s, "scelte", "s3")["motivazione"] = "ordine verificato nel PDF esportato"
        self.assertRejected(s, "resa del documento data per controllata")

    def test_pdfua_as_check_name_allowed(self):
        s = partial(base(), "controllo con uno strumento da fare")
        s["verifiche"].append(check("v4", "controllo della struttura PDF/UA con uno strumento"))
        self.assertOk(s)

    def test_pdfua_claim_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "File PDF/UA della guida: adattamento editoriale AIGConsulting di sei pagine"
        self.assertRejected(s, "PDF/UA")

    def test_pdfua_in_pasted_tool_output_allowed(self):
        s = base()
        s["verifiche"].append(check("v4", "struttura del PDF esportato", eseguito=True, provenienza_evidenza="output_incollato",
                                    evidenza="rapporto dello strumento di verifica incollato dall'utente",
                                    data_esecuzione="2026-12-11", risultato="lo strumento elenca 0 errori sui controlli PDF/UA "
                                    "del file esportato", status="VERIFICATO", note=None))
        self.assertOk(s)

    def test_pdfua_in_own_render_rejected(self):
        s = base()
        s["verifiche"].append(check("v4", "struttura del PDF esportato", eseguito=True, provenienza_evidenza="resa_prodotta",
                                    evidenza="PDF esportato e aperto in questa risposta", data_esecuzione="2026-12-11",
                                    risultato="struttura PDF/UA presente", status="VERIFICATO", note=None))
        self.assertRejected(s, "PDF/UA")

    def test_accessible_pdf_rejected(self):
        s = base()
        item(s, "scelte", "s7")["motivazione"] = "così il PDF è accessibile"
        self.assertRejected(s, "formula di conformità")

    def test_render_evidence_names_produced_file(self):
        """Tema 8: l'evidenza di un controllo sul file prodotto dice che il file è stato generato qui."""
        s = base()
        item(s, "verifiche", "v1")["evidenza"] = "file riaperto con uno script: elenco degli stili dei paragrafi"
        self.assertRejected(s, "quale resa è stata prodotta")
        item(s, "verifiche", "v1")["evidenza"] = ("file guida-mensa.docx generato qui e riaperto con uno script: elenco degli "
                                                  "stili dei paragrafi")
        self.assertOk(s)

    def test_question_asking_others_check_output_allowed(self):
        """Tema 8: chiedere l'output di un controllo fatto da altri non dà la resa per controllata."""
        s = partial(base(), "il controllo dell'ufficio non ha output incollato")
        s["verifiche"].append(check("v4", "struttura del PDF esportato", status="DICHIARATO",
                                    note=NOTE + ": «l'ufficio l'ha già controllato»"))
        s["questions"] = [{"id": "q1", "text": "Puoi incollare l'output dello strumento con cui l'ufficio ha controllato il "
                           "PDF?", "resolves": "v4"}]
        self.assertOk(s)
        item(s, "scelte", "s3")["motivazione"] = "ordine controllato nel PDF dall'ufficio"
        self.assertRejected(s, "resa del documento data per controllata")

    def test_user_check_without_output_declared(self):
        s = partial(base(), "il controllo dell'utente non ha output incollato")
        s["verifiche"].append(check("v4", "struttura del PDF esportato", status="DICHIARATO",
                                    note=NOTE + ": «l'ho già controllato con lo strumento»"))
        self.assertOk(s)


class Confini(Base):
    def test_logo_without_identity_rejected(self):
        s = base()
        item(s, "scelte", "s1")["valore"] = "copertina con lo stemma del comune"
        self.assertRejected(s, "identita_autorizzata")

    def test_official_product_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Modello ufficiale di Designers Italia per le guide: adattamento editoriale"
        self.assertRejected(s, "prodotto ufficiale")

    def test_measure_as_rule_rejected(self):
        s = base()
        item(s, "scelte", "s6")["motivazione"] = "adattamento: margini di 20 mm obbligatori per i documenti pubblici"
        self.assertRejected(s, "misura presentata come regola")

    def test_blocked_without_content(self):
        s = base()
        s["brief"]["contenuto"] = missing("il messaggio non fornisce il testo della guida")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il testo della guida da impaginare"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="la skill non scrive il contenuto della guida")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
        s["verifiche"] = []
        s["questions"] = [{"id": "q1", "text": "Puoi incollare il testo della guida, con la data della versione?",
                           "resolves": "contenuto"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")

    def test_tool_missing_partial(self):
        s = partial(base())
        s["brief"]["strumento_resa"] = missing("non detto nel messaggio dell'utente")
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "strumento_resa")


if __name__ == "__main__":
    unittest.main(verbosity=1)
