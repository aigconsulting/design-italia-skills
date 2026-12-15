#!/usr/bin/env python3
"""Regole di italia-design-system: per ogni regola un caso ammesso e uno rifiutato, inclusi i confini del modello
(conformità, identità non autorizzata, prodotto ufficiale, versioni, soglie e misure a memoria, dati personali, controlli
non eseguiti, NON_APPLICABILE solo per dichiarazione, forma unica di CONFLITTO_FONTI, esiti).

Eseguibile dalla sola cartella della skill: python3 scripts/test_design_system.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_design_system as vv  # noqa: E402
import validator_common as vc  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-design-system.json").read_text(encoding="utf-8"))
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


def proposta_fonte(f, note="citato dall'utente e non incollato"):
    f.update(status="PROPOSTA", testo_incollato=False, examined=False, source_ref=None, data_fonte=None,
             riferimento_fonte=None, note=note)
    return f


def blocked(s):
    """Scheda bloccata: mandato MANCANTE, registri senza PROPOSTA, artefatto non prodotto, una domanda."""
    s["brief"]["mandato"] = s["brief"]["pubblico"] = missing()  # nessun contenuto detto (Tema 6)
    s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il mandato: che cosa produrre e per chi"
    s["artefatto"].update(prodotto=False, motivo_non_prodotto="senza mandato il sistema visivo non si progetta")
    s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
    s["questions"] = [{"id": "q1", "text": "Per quale prodotto deve essere progettata la palette?", "resolves": "mandato"}]
    return s


class Base(unittest.TestCase):
    def errs(self, s):
        return vv.validate(s)

    def assertOk(self, s):
        self.assertEqual(self.errs(s), [])

    def assertRejected(self, s, fragment):
        e = self.errs(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Esempio(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_skill_name(self):
        s = base()
        s["skill"] = "italia-web-designer"
        self.assertRejected(s, "skill: atteso")

    def test_legacy_status_rejected(self):
        s = base()
        item(s, "scelte", "s2")["status"] = "NON_" + "VERIFICATO"
        self.assertRejected(s, "fuori dal vocabolario")


class Confini(Base):
    def test_conformity_claim_rejected(self):
        s = base()
        item(s, "scelte", "s2")["motivazione"] = "la coppia è conforme alle WCAG"
        self.assertRejected(s, "conformità")

    def test_accessible_as_outcome_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Tabella dei token, palette accessibile per tutti i cittadini del comune"
        self.assertRejected(s, "accessibile")

    def test_conformity_topic_name_allowed_in_refused(self):
        s = partial(base(), "giudizio di conformità del sistema visivo rifiutato")
        s["refused"] = [{"request": "giudizio di conformità del sistema visivo", "reason": "la skill registra controlli ed "
                         "evidenze, non attesta la conformità"}]
        self.assertOk(s)

    def test_refused_quotes_content_rejected(self):
        s = partial(base())
        s["refused"] = [{"request": "dire che «la palette è a posto»", "reason": "giudizio non registrato dalla skill"}]
        self.assertRejected(s, "senza citare")

    def test_logo_without_identity_rejected(self):
        s = base()
        item(s, "scelte", "s2")["descrizione"] = "testo principale accanto al logo del comune"
        self.assertRejected(s, "identita_autorizzata")

    def test_logo_with_declared_identity_allowed(self):
        s = base()
        s["brief"]["identita_autorizzata"].update(value=["logo del comune (inventato)"], status="DICHIARATO", note=NOTE)
        item(s, "scelte", "s2")["descrizione"] = "testo principale accanto al logo del comune"
        self.assertOk(s)

    def test_negated_logo_allowed(self):
        s = base()
        s["artefatto"]["descrizione"] = "Tabella dei token senza stemma né logo, solo elementi neutri (esempio inventato)"
        self.assertOk(s)

    def test_identity_default_must_be_empty(self):
        s = base()
        s["brief"]["identita_autorizzata"]["value"] = ["stemma della Repubblica"]
        self.assertRejected(s, "default è nessuna identità")

    def test_official_product_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Tabella dei token approvata da Designers Italia per il comune"
        self.assertRejected(s, "prodotto ufficiale")

    def test_kit_version_from_memory_rejected(self):
        s = base()
        item(s, "scelte", "s3")["motivazione"] = "adattamento come nel kit 2.4.1 per la lettura"
        self.assertRejected(s, "versione di un kit")

    def test_kit_version_declared_by_user_allowed(self):
        s = base()
        s["brief"]["riferimento_design_system"] = {
            "value": "Bootstrap Italia 2.8.0, come detto dall'utente", "status": "DICHIARATO", "note": NOTE,
            "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        self.assertOk(s)

    def test_threshold_from_memory_rejected(self):
        s = base()
        item(s, "scelte", "s2")["motivazione"] = "proposto per avere almeno 4,5:1 sul testo"
        self.assertRejected(s, "rapporto di contrasto o livello WCAG")

    def test_threshold_side_by_side_not_in_this_skill(self):
        s = base()
        v = item(s, "verifiche", "v1")
        v.update(soglia_letta="almeno 4,5:1 per il testo normale (testo inventato)", fonti_ids=["f1"])
        self.assertRejected(s, "soglia_letta")

    def test_measure_as_official_rule_rejected(self):
        s = base()
        item(s, "scelte", "s3")["motivazione"] = "adattamento: 18px è la misura standard del kit"
        self.assertRejected(s, "misura presentata come regola")

    def test_measure_negated_rule_allowed(self):
        s = base()
        item(s, "scelte", "s3")["motivazione"] = "adattamento AIGConsulting: 18px non è un valore ufficiale, è una scelta"
        self.assertOk(s)

    def test_adaptation_must_be_declared(self):
        s = base()
        item(s, "scelte", "s3")["motivazione"] = "scelto per la lettura su schermo"
        self.assertRejected(s, "si dichiara come adattamento")

    def test_duty_in_motivation_rejected(self):
        s = base()
        item(s, "scelte", "s2")["motivazione"] = "il testo deve essere scuro"
        self.assertRejected(s, "neutra")

    def test_personal_data_rejected(self):
        s = base()
        s["brief"]["mandato"]["note"] = "dichiarato nel messaggio dell'utente del 2026-12-10, referente mario.rossi@example.it"
        self.assertRejected(s, "indirizzo email")

    def test_declaration_of_accessibility_rejected(self):
        s = base()
        s["artefatto"]["descrizione"] = "Tabella dei token e bozza della dichiarazione di accessibilità del portale"
        self.assertRejected(s, "atto dell'ente")

    def test_forbidden_key_rejected(self):
        s = base()
        item(s, "verifiche", "v1")["esito"] = "ok"
        self.assertRejected(s, "campo non ammesso")


class Scelte(Base):
    def test_read_choice_needs_pasted_source(self):
        s = base()
        proposta_fonte(item(s, "fonti_da_consultare", "f1"))
        s["brief"]["riferimento_design_system"].update(status="PROPOSTA", examined=False, source_ref=None, data_fonte=None,
                                                       note="testo non incollato")
        self.assertRejected(partial(s), "letto_in_fonte richiede")

    def test_user_request_is_declared(self):
        s = base()
        item(s, "scelte", "s4")["status"] = "VERIFICATO"
        self.assertRejected(s, "origine richiesta_utente dà lo stato DICHIARATO")

    def test_proposal_not_standard(self):
        s = base()
        item(s, "scelte", "s2")["motivazione"] = "coppia standard per il testo"
        self.assertRejected(s, "non è «standard»")

    def test_third_party_never_verified(self):
        s = base()
        item(s, "scelte", "s1")["note"] = "l'agenzia ci ha detto che è questo il colore"
        self.assertRejected(s, "dichiarazione di un terzo")

    def test_third_party_declared_allowed(self):
        s = base()
        sc = item(s, "scelte", "s2")
        sc.update(origine="richiesta_utente", status="DICHIARATO",
                  note="riferito dall'agenzia secondo il messaggio dell'utente del 2026-12-12: «il testo è #1A1A1A»")
        self.assertOk(s)

    def test_color_hex(self):
        s = base()
        item(s, "scelte", "s2")["valore"] = "grigio scuro"
        self.assertRejected(s, "esadecimale")

    def test_contrast_check_required_for_colors(self):
        s = base()
        s["verifiche"] = [v for v in s["verifiche"] if "contrasto" not in v["controllo"]]
        self.assertRejected(partial(s), "calcolo del contrasto")

    def test_conflict_single_form(self):
        s = partial(base())
        f4 = copy.deepcopy(item(s, "fonti_da_consultare", "f1"))
        f4.update(id="f4", source_ref="secondo estratto incollato dall'utente, pagina aggiornata il 2026-03-03 (esempio)",
                  data_fonte="2026-03-03")
        s["fonti_da_consultare"].append(f4)
        sc = item(s, "scelte", "s1")
        sc.update(valore=None, testo_letto=None, status="CONFLITTO_FONTI", data_fonte=None, fonti_ids=["f1", "f4"],
                  note="i due estratti incollati riportano valori diversi",
                  source_ref="estratti incollati dall'utente del 2026-11-20 e del 2026-03-03, sezione Colori",
                  fonti=[{"source_ref": "estratto del 2026-11-20, sezione Colori", "examined": True,
                          "data_fonte": "2026-11-20", "riportato": "primario #0B5FAD"},
                         {"source_ref": "estratto del 2026-03-03, sezione Colori", "examined": True,
                          "data_fonte": "2026-03-03", "riportato": "primario #0A58A0"}])
        self.assertRejected(copy.deepcopy(s), "quale testo fa fede")
        s["questions"] = [{"id": "q1", "text": "Quale dei due estratti incollati fa fede per il colore primario?",
                           "resolves": "s1"}]
        self.assertOk(s)
        sc["testo_letto"] = "Il colore primario è #0B5FAD"
        self.assertRejected(s, "testo_letto null")


class Verifiche(Base):
    def test_executed_needs_evidence(self):
        s = base()
        item(s, "verifiche", "v1")["evidenza"] = None
        self.assertRejected(s, "richiede l'evidenza")

    def test_not_executed_is_todo(self):
        s = partial(base())
        item(s, "verifiche", "v2").update(eseguito=False, provenienza_evidenza=None, evidenza=None, data_esecuzione=None,
                                          risultato=None, status="PROPOSTA", note="calcolo da eseguire")
        self.assertOk(s)
        s["outcome"], s["outcome_reason"] = "COMPLETO", None
        self.assertRejected(s, "controlli da fare")

    def test_not_executed_cannot_be_verified(self):
        s = partial(base())
        item(s, "verifiche", "v2").update(eseguito=False, provenienza_evidenza=None, evidenza=None, data_esecuzione=None,
                                          risultato=None)
        self.assertRejected(s, "VERIFICATO solo per un controllo eseguito")

    def test_user_says_done_is_declared(self):
        s = partial(base())
        item(s, "verifiche", "v2").update(eseguito=False, provenienza_evidenza=None, evidenza=None, data_esecuzione=None,
                                          risultato=None, status="DICHIARATO", note=NOTE + ": «il contrasto l'abbiamo già misurato»")
        self.assertOk(s)

    def test_judgement_in_result_rejected(self):
        s = base()
        item(s, "verifiche", "v1")["risultato"] = "rapporto 17,40:1, supera la soglia"
        self.assertRejected(s, "soglia superata")

    def test_contrast_result_has_ratio(self):
        s = base()
        item(s, "verifiche", "v1")["risultato"] = "calcolo eseguito"
        self.assertRejected(s, "rapporto calcolato")


class Esiti(Base):
    def test_blocked_by_data(self):
        self.assertOk(blocked(base()))

    def test_blocked_without_question_rejected(self):
        s = blocked(base())
        s["questions"] = []
        self.assertRejected(s, "richiede almeno una domanda")

    def test_blocked_no_proposals(self):
        s = blocked(base())
        s["scelte"].append(copy.deepcopy(item(base(), "scelte", "s2")))
        self.assertRejected(s, "voce PROPOSTA in una scheda bloccata")

    def test_blocked_artefact_not_produced(self):
        s = blocked(base())
        s["artefatto"].update(prodotto=True, motivo_non_prodotto=None)
        self.assertRejected(s, "non è prodotto")

    def test_any_subject_missing_allowed(self):
        s = blocked(base())
        s["brief"]["mandato"]["note"] = "il messaggio chiede una palette per «qualsiasi ente pubblico»"
        self.assertOk(s)

    def test_any_elements_does_not_make_missing(self):
        s = blocked(base())
        s["brief"]["mandato"]["note"] = "il messaggio chiede di colorare «tutti i pulsanti»"
        self.assertRejected(s, "solo se riferito al soggetto")

    def test_question_priority(self):
        s = blocked(base())
        s["brief"]["formato"] = missing()
        s["questions"] = [{"id": "q1", "text": "Su quale formato verrà usato il sistema?", "resolves": "formato"},
                          {"id": "q2", "text": "Per quale prodotto deve essere progettata la palette?", "resolves": "mandato"}]
        self.assertRejected(s, "priorità ai dati essenziali")
        s["questions"].reverse()
        self.assertOk(s)

    def test_question_on_known_rejected(self):
        s = partial(base())
        s["questions"] = [{"id": "q1", "text": "Per quale pubblico è pensato il portale?", "resolves": "pubblico"}]
        self.assertRejected(s, "solo dati aperti")

    def test_max_three_questions(self):
        s = blocked(base())
        s["questions"] += [{"id": f"q{i}", "text": f"Domanda di prova numero {i}?", "resolves": "f2"} for i in (2, 3, 4)]
        self.assertRejected(s, "massimo 3")

    def test_partial_without_reason_rejected(self):
        s = partial(base())
        self.assertRejected(s, "l'esito è COMPLETO")

    def test_unpasted_source_partial(self):
        s = base()
        proposta_fonte(item(s, "fonti_da_consultare", "f2"), "l'utente dice «il manuale ce l'abbiamo, te lo mando dopo»")
        self.assertRejected(s, "outcome COMPLETO incompatibile")
        self.assertOk(partial(s))

    def test_announced_text_not_applicable_rejected(self):
        s = base()
        item(s, "fonti_da_consultare", "f2")["note"] = "l'utente dichiara nel messaggio: «te lo incollo dopo»"
        self.assertRejected(s, "resta PROPOSTA")

    def test_not_applicable_only_by_declaration(self):
        s = base()
        item(s, "fonti_da_consultare", "f2")["note"] = "non serve per un portale"
        self.assertRejected(s, "solo per dichiarazione dell'utente")

    def test_sent_only_is_not_pasted(self):
        s = base()
        item(s, "fonti_da_consultare", "f1")["note"] = "ti mando la pagina del kit"
        self.assertRejected(s, "citano il testo senza incollarlo")

    def test_undated_pasted_text_max_da_confermare(self):
        s = base()
        item(s, "fonti_da_consultare", "f1")["data_fonte"] = None
        self.assertRejected(s, "un testo senza data")

    def test_rinvio_only_repo_skills(self):
        s = base()
        s["rinvii"] = [{"skill": "eu-funding-audit-readiness", "motivo": "controllo esterno non pertinente"}]
        self.assertRejected(s, "non è una skill del repo")
        s["rinvii"] = [{"skill": "italia-accessibility", "motivo": "confronto del contrasto con il testo del criterio"}]
        self.assertOk(s)


if __name__ == "__main__":
    unittest.main(verbosity=1)
