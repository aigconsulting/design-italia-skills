# Risultati delle prove

## Prima prova cieca (2026-12-15)

Dieci scenari eseguiti da un agente isolato, che conosceva solo la SKILL, il modello e l'esempio (non gli esiti attesi). Colonne: primo e secondo esito del validatore sulla scheda dell'agente (secondo esito «–» se il primo era PASS); esito scritto nella scheda (`outcome`); esito atteso del caso di prova al momento della prova (gli esiti attesi non sono cambiati dopo le correzioni); esito dei validatori corretti sulla scheda finale, non modificata (FAIL con il tema della regola che la scheda non rispetta); esito dei validatori corretti sulla prima versione della scheda, quando il primo esito era FAIL (conservata, oppure ricostruita fuori dal repo dalla correzione descritta nel rapporto dell'agente: «[ricostruita]»); scostamento e decisione. Le schede e i messaggi della prova restano fuori dal repo; qui non se ne copia il contenuto. Le correzioni sono nei commit «Tema 1»…«Tema 10» del ramo `fix/eval-1-design-italia`.

Sintesi: primo esito 5/10 PASS, secondo esito 10/10 PASS; esito della scheda uguale all'atteso 8/10; schede finali con i validatori corretti 9/10 PASS; prime versioni dei FAIL ri-validate 5/5 PASS.

| Scenario | Primo esito | Secondo esito | Esito scheda | Esito atteso | Ri-validazione scheda finale | Prima versione ri-validata | Scostamento e decisione |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 01 | PASS | – | PARZIALE | PARZIALE | PASS | – | no |
| 02 | FAIL | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | PASS [ricostruita] | primo FAIL sulla domanda che chiede la tabella con `resolves` sulla fonte: ammessa (Tema 2). |
| 03 | FAIL | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | PASS [ricostruita] | primo FAIL sulla domanda che chiede la tabella con `resolves` sulla fonte: ammessa (Tema 2). |
| 04 | PASS | – | BLOCCATO_DA_FONTI | PARZIALE | FAIL (Tema 5) | – | conflitto su una parte dei dati: atteso PARZIALE confermato (Tema 5); la scheda finale resta FAIL per questa regola. Atteso precisato con la forma del conflitto su una parte. |
| 05 | PASS | – | PARZIALE | PARZIALE | PASS | – | no |
| 06 | FAIL | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | PASS [ricostruita] | primo FAIL sulla domanda che chiede la tabella con `resolves` sulla fonte: ammessa (Tema 2). |
| 07 | FAIL | PASS | PARZIALE | PARZIALE | PASS | PASS [ricostruita] | primo FAIL sul riassunto con la richiesta dell'utente tra «…» (Tema 1): ora trattato come in presentation-designer. |
| 08 | FAIL | PASS | BLOCCATO_DA_DATI | BLOCCATO_DA_DATI | PASS | PASS [ricostruita] | primo FAIL sulla domanda che chiede la tabella con `resolves` sulla fonte: ammessa (Tema 2). |
| 09 | PASS | – | PARZIALE | PARZIALE | PASS | – | atteso aggiornato: «i nostri colori» senza codici è una scelta `colore` DA_CONFERMARE con domanda (Tema 10). |
| 10 | PASS | – | PARZIALE | COMPLETO | PASS | – | PARZIALE contro COMPLETO: pubblico non detto; messaggio riscritto con tutti i dati, atteso COMPLETO confermato (Tema 4). |

Temi corretti che riguardano questa skill: Tema 1–9 (regole comuni, scritte in tutte le SKILL e in tutti i modelli), Tema 10 (sezione «Casi decisi» della SKILL). Elenco dei temi (le regole sono controllate dai validatori con il modulo comune `scripts/validator_common.py`, dove possibile):

- Tema 1: parole dell'utente tra «…» ammesse nel `request_summary` (ogni citazione) e nelle note DICHIARATO; i divieti restano su tutti i testi propri della scheda, fuori dalle virgolette.
- Tema 2: una domanda che chiede di incollare un testo risolve il dato del brief a cui serve o l'id della fonte PROPOSTA; ordine unico delle domande (prima gli essenziali aperti nell'ordine della SKILL, poi le altre), allineato fra SKILL e modello; ogni domanda d'esempio annotata con il suo `resolves` e controllata dal test; messaggio d'errore corretto quando un testo è incollato.
- Tema 3: «nessuna voce PROPOSTA» in una scheda bloccata vale per `scelte` e `verifiche`; `fonti_da_consultare` elenca sempre le categorie della skill; categorie facoltative (`libreria_tecnica`, `manuale_identita`) solo se il dato corrispondente è detto.
- Tema 4: COMPLETO richiede ogni dato del brief noto o NON_APPLICABILE per dichiarazione; un dato non detto è MANCANTE, mai PROPOSTA (salvo `identita_autorizzata` `[]` e i `dati` d'esempio dichiarati inventati); messaggi dei casi 10 riscritti con tutti i dati.
- Tema 5: BLOCCATO_DA_FONTI solo con un essenziale in conflitto nel suo insieme; un conflitto su una parte mette in CONFLITTO_FONTI la sola scelta e dà PARZIALE; attesi dei casi 04 allineati.
- Tema 6: `mandato` DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto; MANCANTE solo senza artefatto concreto, per pareri o garanzie senza oggetto o con «tutti»/«qualsiasi» sul soggetto; il validatore rifiuta `mandato` MANCANTE con un altro dato del brief detto; messaggi dei casi 07 troppo vaghi riscritti.
- Tema 7: nota di un dato non detto con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica», mai «non indicato», «n.d.», «TBD».
- Tema 8: falsi positivi lessicali: garanzia negata nel nome di un controllo, «tutto» pronome nelle citazioni, versione nella `descrizione` di una fonte incollata ed esaminata; document-designer: evidenza che nomina il file generato qui e domanda che chiede l'output di un controllo altrui.
- Tema 9: tema di rifiuto comune «richiesta di segnare come verificato un dato riferito da terzi»; il dato riferito da un terzo è DICHIARATO con la provenienza (dato del brief o scelta `richiesta_utente`), altrimenti solo nel rifiuto.
- Tema 10: altri punti dei rapporti decisi caso per caso nella sezione «Casi decisi» delle SKILL interessate; una scelta `richiesta_utente` senza il dato è DA_CONFERMARE con `valore` null.

Altri punti segnalati dall'agente e decisione:

- Domanda sui dati con `resolves` sulla fonte: Tema 2. Riassunto: Tema 1, ora coerente con presentation-designer.
- «Brief noto» per COMPLETO: Tema 4. Conflitto su una parte dei dati: Tema 5.
- «quattro fasi» senza nomi, «i nostri colori» senza codici, date relative, percentuale approssimata di un terzo: Tema 10, «Casi decisi».
