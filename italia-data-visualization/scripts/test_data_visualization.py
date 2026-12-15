#!/usr/bin/env python3
"""Regole di italia-data-visualization: per ogni regola un caso ammesso e uno rifiutato (dati solo letti o detti, numeri
come letti, dati d'esempio marcati come inventati, calcoli mostrati sui dati con l'aritmetica che torna, nessuna
conclusione statistica, tipo di grafico motivato in modo neutro, assi, unità e fonte, colori e contrasto con rinvio ad
accessibility, conformità, identità, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_data_visualization.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_data_visualization as vd  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-data-visualization.json").read_text(encoding="utf-8"))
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


def choice(iid, elemento, valore, origine="proposta", note=None, motivazione="scelta di prova"):
    st = {"richiesta_utente": "DICHIARATO"}.get(origine, "PROPOSTA")
    return {"id": iid, "elemento": elemento, "descrizione": "scelta di prova", "valore": valore, "origine": origine,
            "motivazione": motivazione, "testo_letto": None, "riferimento_fonte": None, "fonti_ids": [], "status": st,
            "note": note, "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}


class Base(unittest.TestCase):
    def assertOk(self, s):
        self.assertEqual(vd.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vd.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Dati(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_invented_number_rejected(self):
        s = base()
        s["scelte"].append(choice("s12", "dato", "2022: 1.150 domande presentate"))
        self.assertRejected(s, "nessun numero inventato o a memoria")

    def test_adapted_number_rejected(self):
        s = base()
        s["scelte"].append(choice("s12", "dato", "2022: 1.150 domande", origine="adattamento_aigconsulting",
                                  motivazione="adattamento di prova"))
        self.assertRejected(s, "non è un adattamento")

    def test_rounded_reading_rejected(self):
        s = base()
        item(s, "scelte", "s2")["valore"] = "circa 1.100 domande accolte nel 2025"
        self.assertRejected(s, "come letti in testo_letto")

    def test_declared_number_allowed(self):
        s = base()
        s["scelte"].append(choice("s12", "dato", "2022: 1.150 domande presentate", origine="richiesta_utente",
                                  note=NOTE + ": «nel 2022 le domande erano 1.150»"))
        self.assertOk(s)

    def test_invented_example_data_not_complete(self):
        s = base()
        s["scelte"].append(choice("s12", "dato", "2022: 1.000 domande (dato inventato per l'esempio)"))
        self.assertRejected(s, "dati d'esempio inventati")
        self.assertOk(partial(s, "il grafico contiene un dato d'esempio inventato"))

    def test_brief_data_proposal_needs_invented_note(self):
        s = partial(base())
        s["brief"]["dati"] = {"value": "valori d'esempio", "status": "PROPOSTA", "note": "proposti dalla skill",
                              "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        self.assertRejected(s, "i dati non si propongono")


class Calcoli(Base):
    def test_wrong_arithmetic_rejected(self):
        s = base()
        item(s, "scelte", "s3")["valore"] = "1.115 / 1.240 × 100 = 92,4 %"
        self.assertRejected(s, "non torna")

    def test_truncation_within_rounding_allowed(self):
        s = base()
        item(s, "scelte", "s3")["valore"] = "1.115 / 1.240 × 100 = 90 %"
        item(s, "scelte", "s8")["valore"] = "valore scritto sopra ogni barra; sotto il grafico: 90% delle domande accolte"
        self.assertOk(s)

    def test_result_without_expression_rejected(self):
        s = base()
        item(s, "scelte", "s3")["valore"] = "89,9 %"
        self.assertRejected(s, "espressione = risultato")

    def test_operand_not_from_data_rejected(self):
        s = base()
        item(s, "scelte", "s3")["valore"] = "1.115 / 1.300 × 100 = 85,8 %"
        self.assertRejected(s, "numeri dei dati registrati")

    def test_mean_with_term_count_allowed(self):
        s = base()
        s["scelte"].append(choice("s12", "calcolo", "(1.198 + 1.305 + 1.240) / 3 = 1.247,7"))
        self.assertOk(s)

    def test_mean_with_wrong_count_rejected(self):
        s = base()
        s["scelte"].append(choice("s12", "calcolo", "(1.198 + 1.305 + 1.240) / 4 = 935,8"))
        self.assertRejected(s, "numeri dei dati registrati")

    def test_percentage_label_not_from_calculation_rejected(self):
        s = base()
        item(s, "scelte", "s8")["valore"] = "sotto il grafico: 92% delle domande accolte"
        self.assertRejected(s, "non viene da un dato registrato o da un calcolo")

    def test_statistical_conclusion_rejected(self):
        s = base()
        item(s, "scelte", "s8")["motivazione"] = "la differenza fra il 2024 e il 2025 è significativa"
        self.assertRejected(s, "conclusione statistica")

    def test_trend_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Grafico a barre SVG con la tendenza delle domande dal 2023 al 2025 (esempio)"
        self.assertRejected(s, "conclusione statistica")


class Grafico(Base):
    def test_chart_type_not_neutral_rejected(self):
        s = base()
        item(s, "scelte", "s4")["motivazione"] = "le barre sono il grafico migliore per questi dati"
        self.assertRejected(s, "modo neutro")

    def test_axes_unit_source_required(self):
        for elemento in ("asse", "unita_misura", "fonte_dati", "tipo_grafico"):
            s = base()
            s["scelte"] = [x for x in s["scelte"] if x["elemento"] != elemento]
            self.assertRejected(s, elemento)

    def test_table_needs_unit_and_source_only(self):
        s = base()
        s["artefatto"]["tipo"] = "tabella_dati"
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] not in ("asse", "tipo_grafico")]
        self.assertOk(s)

    def test_color_not_hex_rejected(self):
        s = base()
        item(s, "scelte", "s9")["valore"] = "blu scuro"
        self.assertRejected(s, "esadecimale")

    def test_two_colors_need_contrast_check(self):
        s = base()
        s["verifiche"] = [x for x in s["verifiche"] if x["id"] != "v1"]
        self.assertRejected(s, "calcolo del contrasto")

    def test_contrast_needs_accessibility_referral(self):
        s = base()
        s["rinvii"] = []
        self.assertRejected(s, "italia-accessibility")

    def test_contrast_result_needs_ratio(self):
        s = base()
        item(s, "verifiche", "v1")["risultato"] = "contrasto calcolato"
        self.assertRejected(s, "rapporto calcolato")

    def test_threshold_rejected(self):
        s = base()
        item(s, "verifiche", "v1")["soglia_letta"] = "4,5:1"
        self.assertRejected(s, "soglia_letta")

    def test_threshold_judgement_rejected(self):
        s = base()
        item(s, "verifiche", "v1")["note"] = "il rapporto supera la soglia"
        self.assertRejected(s, "formula di conformità")


class Confini(Base):
    def test_logo_without_identity_rejected(self):
        s = base()
        item(s, "scelte", "s7")["valore"] = "Fonte: ufficio scuola, con il logo del comune accanto (esempio)"
        self.assertRejected(s, "identita_autorizzata")

    def test_official_product_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Grafico approvato da Designers Italia per le domande del contributo"
        self.assertRejected(s, "prodotto ufficiale")

    def test_blocked_without_data(self):
        s = base()
        s["brief"]["dati"] = missing("il messaggio non fornisce i valori da rappresentare")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "mancano i dati da rappresentare nel grafico"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="la skill non inventa i valori del grafico")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
        s["verifiche"] = []
        s["questions"] = [{"id": "q1", "text": "Puoi incollare la tabella dei dati, con la data e la fonte?",
                           "resolves": "dati"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")

    def test_goal_missing_partial(self):
        s = partial(base())
        s["brief"]["obiettivo_grafico"] = missing("non detto nel messaggio dell'utente")
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "obiettivo_grafico")


if __name__ == "__main__":
    unittest.main(verbosity=1)
