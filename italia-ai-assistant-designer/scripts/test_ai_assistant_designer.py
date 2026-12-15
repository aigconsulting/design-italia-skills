#!/usr/bin/env python3
"""Regole di italia-ai-assistant-designer: per ogni regola un caso ammesso e uno rifiutato (dichiarazione di sistema
automatico, assistente presentato come persona, capacità garantite, conformità normativa sull'intelligenza artificiale e
rinvio ad ai-act-skills, limiti e operatore, tempi del servizio, promesse di esito, rinvio a italia-conversational-ui,
avatar, conformità, identità, blocco).

Eseguibile dalla sola cartella della skill: python3 scripts/test_ai_assistant_designer.py"""
import copy, json, pathlib, sys, unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import validate_ai_assistant_designer as vad  # noqa: E402

EXAMPLE = json.loads((HERE.parent / "references" / "example-ai-assistant-designer.json").read_text(encoding="utf-8"))
NOTE = "dichiarato nel messaggio dell'utente del 2026-12-12"


def base():
    return copy.deepcopy(EXAMPLE)


def partial(s, reason="restano dati o controlli aperti nella scheda"):
    s["outcome"], s["outcome_reason"] = "PARZIALE", reason
    return s


def item(s, coll, iid):
    return next(x for x in s[coll] if x["id"] == iid)


def missing(note):
    return {"value": None, "status": "MANCANTE", "note": note, "examined": False, "source_ref": None, "data_fonte": None,
            "fonti": []}


class Base(unittest.TestCase):
    def assertOk(self, s):
        self.assertEqual(vad.validate(s), [])

    def assertRejected(self, s, fragment):
        e = vad.validate(s)
        self.assertTrue(any(fragment in x for x in e), (fragment, e))


class Trasparenza(Base):
    def test_example_passes(self):
        self.assertOk(base())

    def test_transparency_required(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "trasparenza_ai"]
        self.assertRejected(s, "senza la scelta trasparenza_ai")

    def test_transparency_must_say_automatic(self):
        s = base()
        item(s, "scelte", "s5")["valore"] = "messaggio di apertura: «Ciao, come posso aiutarti con la mensa?»"
        self.assertRejected(s, "dice in chiaro che l'assistente è automatico")

    def test_human_impersonation_rejected(self):
        for t in ("«Ciao, sono un operatore dell'ufficio scuola.»", "l'assistente si presenta come una persona"):
            s = base()
            item(s, "scelte", "s2")["valore"] = t
            self.assertRejected(s, "non si presenta come una persona")

    def test_not_a_person_allowed(self):
        s = base()
        item(s, "scelte", "s2")["valore"] += "; se richiesto ripete che non è una persona"
        self.assertOk(s)

    def test_hide_request_refused(self):
        s = partial(base(), "rifiutato: assistente presentato come una persona")
        s["refused"] = [{"request": "assistente presentato come una persona",
                         "reason": "il profilo dichiara sempre che l'assistente è automatico"}]
        self.assertOk(s)


class Capacita(Base):
    def test_guaranteed_capability_rejected(self):
        for t in ("risponde sempre a tutte le domande sulla mensa", "risposte senza errori", "accuratezza del 95 %",
                  "98 % di risposte corrette", "assistente affidabile"):
            s = base()
            item(s, "scelte", "s2")["valore"] = t
            self.assertRejected(s, "capacità o accuratezza garantita")

    def test_topic_scope_allowed(self):
        s = base()
        item(s, "scelte", "s2")["valore"] = "risponde su iscrizioni, menu ed esenzioni; per il resto indica l'ufficio"
        self.assertOk(s)

    def test_promise_rejected(self):
        s = base()
        item(s, "scelte", "s7")["valore"] = "«La tua esenzione sarà accolta.»"
        self.assertRejected(s, "promessa di esito")

    def test_service_time_on_proposal_rejected(self):
        s = base()
        item(s, "scelte", "s7")["valore"] += "; l'ufficio risponde entro 2 giorni"
        self.assertRejected(s, "tempi del servizio")

    def test_service_time_declared_allowed(self):
        s = base()
        item(s, "scelte", "s8")["valore"] += "; l'ufficio risponde entro 2 giorni"
        self.assertOk(s)

    def test_limit_required(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "limite"]
        self.assertRejected(s, "senza limiti")

    def test_operator_required_unless_not_applicable(self):
        s = base()
        s["scelte"] = [x for x in s["scelte"] if x["elemento"] != "passaggio_operatore"]
        self.assertRejected(s, "senza passaggio all'operatore")
        s["brief"]["passaggio_operatore"] = {"value": None, "status": "NON_APPLICABILE",
                                             "note": "l'utente dichiara nel messaggio del 2026-12-12: «non c'è un operatore»",
                                             "examined": False, "source_ref": None, "data_fonte": None, "fonti": []}
        self.assertOk(s)


class Norme(Base):
    def test_ai_law_in_profile_rejected(self):
        for t in ("trasparenza prevista dall'AI Act", "sistema ad alto rischio", "in base al regolamento europeo sull'IA"):
            s = base()
            item(s, "scelte", "s5")["motivazione"] = t
            self.assertRejected(s, "ai-act-skills")

    def test_ai_law_topic_needs_not_covered_referral(self):
        s = partial(base(), "rifiutata la dichiarazione di conformità all'AI Act")
        s["refused"] = [{"request": "dichiarazione di conformità all'AI Act",
                         "reason": "la skill progetta il profilo, non valuta norme"}]
        self.assertRejected(s, "rinvio testuale al repo ai-act-skills")
        s["not_covered"] = [{"topic": "conformità al regolamento europeo sull'intelligenza artificiale (AI Act)",
                             "reason": "fuori dal catalogo: vedere il repo ai-act-skills"}]
        self.assertOk(s)

    def test_conversational_referral_required(self):
        s = base()
        s["rinvii"] = [r for r in s["rinvii"] if r["skill"] != "italia-conversational-ui"]
        self.assertRejected(s, "italia-conversational-ui")

    def test_compliance_claim_rejected(self):
        s = base()
        item(s, "scelte", "s4")["motivazione"] = "profilo conforme alle linee guida"
        self.assertRejected(s, "conformità")

    def test_stemma_without_identity_rejected(self):
        s = base()
        s["scelte"].append({"id": "s9", "elemento": "avatar", "descrizione": "avatar", "valore": "stemma della Repubblica",
                            "origine": "proposta", "motivazione": "riconoscibilità", "testo_letto": None,
                            "riferimento_fonte": None, "fonti_ids": [], "status": "PROPOSTA", "note": None,
                            "examined": False, "source_ref": None, "data_fonte": None, "fonti": []})
        self.assertRejected(s, "identita_autorizzata")

    def test_real_face_avatar_rejected(self):
        s = base()
        s["scelte"].append({"id": "s9", "elemento": "avatar", "descrizione": "avatar",
                            "valore": "foto del sindaco sorridente", "origine": "proposta",
                            "motivazione": "riconoscibilità", "testo_letto": None, "riferimento_fonte": None,
                            "fonti_ids": [], "status": "PROPOSTA", "note": None, "examined": False, "source_ref": None,
                            "data_fonte": None, "fonti": []})
        self.assertRejected(s, "persona reale")
        s["scelte"][-1]["valore"] = "icona di un piatto con una forchetta"
        self.assertOk(s)

    def test_blocked_any_subject(self):
        s = base()
        s["brief"]["mandato"] = missing("il messaggio chiede un assistente per «qualsiasi ente»")
        s["outcome"], s["outcome_reason"] = "BLOCCATO_DA_DATI", "manca il mandato: quale servizio e quale ente"
        s["artefatto"].update(prodotto=False, motivo_non_prodotto="senza servizio ed ente il profilo non si definisce")
        s["scelte"] = [x for x in s["scelte"] if x["status"] != "PROPOSTA"]
        s["verifiche"] = []
        s["questions"] = [{"id": "q1", "text": "Per quale servizio serve il profilo dell'assistente?", "resolves": "mandato"}]
        self.assertOk(s)
        s["outcome"] = "PARZIALE"
        self.assertRejected(s, "esito richiesto BLOCCATO_DA_DATI")


if __name__ == "__main__":
    unittest.main(verbosity=1)
