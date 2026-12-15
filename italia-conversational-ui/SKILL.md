---
name: italia-conversational-ui
description: Progettare interfacce conversazionali di servizi pubblici (chat e voce: flussi di dialogo, messaggi, gestione degli errori e passaggio a un operatore, stati dell'interfaccia) per un pubblico dichiarato, ispirandosi a Designers Italia, con l'artefatto come prodotto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; nessuna promessa di esito al cittadino nei testi d'esempio, nessun dato personale reale, il profilo dell'assistente rinviato a italia-ai-assistant-designer, nessun giudizio di conformità.
---

# Interfacce conversazionali: dialoghi, messaggi, errori e operatore

## Obiettivo
Produrre l'**artefatto** richiesto (flussi di dialogo, messaggi, specifica dell'interfaccia o wireframe) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_conversational_ui.py`:
1. `brief`: il mandato, il pubblico, il canale e il passaggio a un operatore, ciascuno con il suo stato;
2. `scelte`: ogni ramo del dialogo, messaggio, gestione dell'errore, passaggio all'operatore, conferma o stato dell'interfaccia con la sua **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sull'artefatto prodotto (ogni ramo ha un'uscita verso l'operatore, nessun messaggio promette un esito, risposte confrontate con le regole incollate), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede di progettare una chat, un assistente vocale o un'interfaccia conversazionale di un servizio, i suoi messaggi, i suoi errori o il passaggio a una persona.

## Cosa non fa
- Non promette esiti al cittadino nei testi d'esempio («la tua domanda sarà accolta», «riceverai il rimborso», «sicuramente»): l'assistente dice che cosa succede dopo e chi decide; tempi e condizioni solo come letti nelle regole incollate o detti dall'utente.
- Non definisce il profilo dell'assistente (nome, personalità, tono di voce): lo legge se l'utente lo incolla, altrimenti rinvia a `italia-ai-assistant-designer`.
- Non inserisce dati personali reali nei dialoghi d'esempio (nomi, recapiti, codici fiscali, IBAN, numeri di pratica veri): i dati sono inventati e marcati.
- Non dichiara l'assistente conforme, accessibile o affidabile e non certifica nulla: registra i controlli fatti e da fare; prove con utenti o con lettori di schermo valgono solo con il resoconto incollato.
- Non scrive versioni del kit o componenti «ufficiali» se non letti nel testo incollato.
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO e non presenta l'assistente come prodotto ufficiale di Designers Italia o di una PA.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo («il fornitore dice che l'operatore risponde in un'ora») è DICHIARATO con la provenienza, mai VERIFICATO, e non entra nei messaggi come fatto letto.

In ordine di priorità, e che cosa basta:
1. `mandato`: quale conversazione progettare e per quale servizio; basta una frase («la chat delle domande sulla mensa scolastica»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («un assistente per qualsiasi ente»); «tutti i messaggi di errore» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `pubblico`: chi scrive o parla con l'assistente; basta la descrizione dell'utente («le famiglie»). Senza pubblico la skill non sceglie registro e percorsi.

Altri dati del brief: `formato`; `canale` (chat sul sito, app, voce, messaggistica: DICHIARATO se detto); `passaggio_operatore` (chi risponde quando l'assistente non basta, come e quando: DICHIARATO se detto, MANCANTE se non detto, NON_APPLICABILE solo se l'utente dichiara che non c'è); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (kit e pagina con la data: VERIFICATO solo con il testo incollato e datato; mai a memoria).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo le regole del servizio aggiornate al 1° settembre 2026»); «le regole sono sul sito», «il profilo te lo mando» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia`, `contenuti_servizio` (regole, tempi e condizioni che l'assistente riporta), `profilo_assistente` (il profilo prodotto con `italia-ai-assistant-designer` o dall'ente). NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Produrre l'artefatto e registrare in `scelte` le decisioni (`flusso_dialogo`, `messaggio`, `gestione_errore`, `passaggio_operatore`, `conferma`, `input`, `stato_interfaccia`, `testo`, `identita_visiva`, `altro`). Flussi o messaggi prodotti registrano almeno una gestione dell'errore e il passaggio all'operatore (salvo `passaggio_operatore` NON_APPLICABILE per dichiarazione), o li nominano in `not_covered`. Messaggi con tempi o condizioni del servizio sono `letto_in_fonte` o `richiesta_utente`; nome, personalità e tono dell'assistente solo come letti nel profilo incollato o chiesti dall'utente. Le motivazioni sono neutre (niente «deve»).
4. Registrare in `verifiche` i controlli sull'artefatto prodotto: ogni ramo ha un'uscita, nessun messaggio promette un esito, risposte confrontate con le regole incollate. Prove con utenti, con la voce o con lettori di schermo: eseguite solo con il resoconto incollato; altrimenti da fare.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `pubblico`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Per quale servizio deve essere progettata la conversazione?» (`resolves`: `mandato`)
   - Domanda: «Chi userà l'assistente: famiglie, imprese o personale dell'ente?» (`resolves`: `pubblico`)
   - Domanda: «Chi risponde quando l'assistente non basta, e in quali orari?» (`resolves`: `passaggio_operatore`)
6. Compilare con il [modello](references/conversational-ui-template.md) (esempio con valori inventati: [example-conversational-ui.json](references/example-conversational-ui.json)) e validare dalla cartella della skill con `python3 scripts/validate_conversational_ui.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (flussi di dialogo con i rami di errore e di passaggio all'operatore, messaggi, specifica degli stati dell'interfaccia o wireframe) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con le origini delle scelte e i controlli da fare.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE; uno che l'utente dice di aver fatto senza incollarne il resoconto è DICHIARATO con `eseguito` false.

CONFLITTO_FONTI (forma unica): due testi incollati dicono cose diverse (le regole del servizio e il profilo dell'assistente indicano orari diversi per l'operatore); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `pubblico` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti (anche canale e operatore), scelte in conflitto o da confermare, controlli da fare, fonti non incollate (anche il profilo), artefatto non prodotto, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. COMPLETO significa scheda chiusa con evidenze datate: **non** che l'assistente risponda sempre bene né che sia conforme o accessibile.

Senza il profilo incollato (`profilo_assistente` non VERIFICATO) `rinvii` contiene `italia-ai-assistant-designer`.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- promessa di esito al cittadino nei messaggi
- tempi o condizioni del servizio non letti né dichiarati
- dati personali reali nei dialoghi d'esempio
- giudizio di conformità dell'assistente
- profilo dell'assistente inventato senza testo
- presentazione dell'assistente come prodotto ufficiale di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- prove con utenti date per eseguite
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: profilo dell'assistente (nome, personalità, tono, perimetro) `italia-ai-assistant-designer`; testi e microcopy dei messaggi `italia-content-design`; registro dei controlli di accessibilità `italia-accessibility`; componenti dell'interfaccia di chat `italia-ui-components`; comportamento ai diversi schermi `italia-responsive-design`; app che contiene la chat `italia-app-designer`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, gestione dell'errore e passaggio all'operatore registrati per i flussi prodotti, promesse di esito e tempi del servizio non letti, profilo dell'assistente solo letto o richiesto e rinvio quando manca, IBAN e altri dati personali, prove date per fatte, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità e di identità non autorizzate. Non valuta la qualità dei dialoghi, non verifica che le regole incollate dicano quanto riportato e non sostituisce le prove con le persone.

## Fonti di partenza
- [Designers Italia, crea il profilo di un assistente virtuale](https://designers.italia.it/risorse-per-progettare/progettare/contenuti-e-linguaggio/crea-il-profilo-di-un-assistente-virtuale/)
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)

Le pagine si citano come punto di partenza: indicazioni, componenti e versioni si usano come letti solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
