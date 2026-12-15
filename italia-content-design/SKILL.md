---
name: italia-content-design
description: Scrivere o riscrivere contenuti di servizi pubblici e istituzionali (pagine, titoli, microcopy, etichette di azione, messaggi di errore, glossari) per un pubblico dichiarato, ispirandosi alle indicazioni di Designers Italia, con il testo come artefatto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; date, importi, termini e riferimenti normativi solo come letti nell'atto incollato, nessun giudizio di comprensibilità o di conformità.
---

# Contenuti e linguaggio: testi, microcopy e glossario

## Obiettivo
Produrre l'**artefatto** richiesto (testo riscritto, microcopy, glossario, inventario dei contenuti o guida di stile) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_content_design.py`:
1. `brief`: il mandato, il pubblico e il contenuto di partenza, ciascuno con il suo stato;
2. `scelte`: ogni titolo, frase, etichetta o regola di tono con la sua **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sul testo prodotto (lunghezza delle frasi, termini coerenti, date e termini confrontati con l'atto incollato), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede di scrivere o semplificare testi di un servizio, di una pagina o di un modulo, microcopy, messaggi di errore o un glossario.

## Cosa non fa
- Non dichiara il testo «chiaro per tutti», conforme alle linee guida o accessibile: registra i controlli fatti e quelli da fare.
- Non inventa requisiti, date, importi, termini o riferimenti normativi e non cambia il significato di un atto: li riporta solo come letti nell'atto incollato (`letto_in_fonte`) o come detti dall'utente; non interpreta norme.
- Non scrive la dichiarazione di accessibilità dell'ente né altri atti dell'ente.
- Non usa stemmi, loghi o brand senza `identita_autorizzata` DICHIARATO e non presenta il testo come prodotto ufficiale di Designers Italia o di una PA.
- Non inserisce dati personali reali: esempi di nomi, codici e recapiti sono inventati e marcati.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo («l'ufficio dice che la scadenza è a fine mese») è DICHIARATO con la provenienza, mai VERIFICATO, e un fatto del servizio riferito da un terzo non entra nel testo come letto.

In ordine di priorità, e che cosa basta:
1. `mandato`: che cosa scrivere e per quale servizio o pagina; basta una frase («riscrivi la pagina della mensa scolastica»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («testi per qualsiasi comune»); «tutti i messaggi di errore del modulo» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `pubblico`: chi legge; basta la descrizione dell'utente («le famiglie»). Senza pubblico la skill non sceglie registro e lessico.

Altri dati del brief: `formato` (pagina web, modulo, app, documento, messaggio); `contenuto_di_partenza` (DICHIARATO se il testo è incollato; MANCANTE se citato e non incollato, con una domanda che lo chiede; NON_APPLICABILE solo se l'utente dichiara di scrivere da zero); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (indicazioni sui contenuti: VERIFICATO solo con il testo incollato e datato, mai a memoria).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo la delibera approvata il 15 luglio 2026»); «trovi tutto sul sito», «te la mando» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE.
2. Elencare `fonti_da_consultare` per categoria: `linee_guida_contenuti`, `atto_di_riferimento` (norma, delibera, bando o regolamento di cui il testo riporta il contenuto), `glossario_ente`. NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Scrivere l'artefatto e registrare in `scelte` gli elementi che lo reggono (`titolo`, `testo`, `microcopy`, `etichetta_azione`, `messaggio_errore`, `glossario`, `struttura_contenuto`, `tono`, `altro`). Le frasi con date, importi, termini o requisiti sono `letto_in_fonte` (con `testo_letto` e punto) o `richiesta_utente`; le altre formulazioni sono `proposta`; un criterio di struttura della casa è `adattamento_aigconsulting`. Le motivazioni sono neutre (niente «deve»).
4. Registrare in `verifiche` i controlli sul testo prodotto: conteggio delle parole per frase, coerenza dei termini, confronto di date e termini con l'atto incollato (resa prodotta, con data e risultato senza giudizio). Prove di comprensione con persone: solo con il resoconto incollato dall'utente; altrimenti controllo da fare.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `pubblico`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Per quale servizio deve essere scritto il testo?» (`resolves`: `mandato`)
   - Domanda: «Chi leggerà la pagina: famiglie, imprese o personale dell'ente?» (`resolves`: `pubblico`)
   - Domanda: «Puoi incollare il testo attuale della pagina?» (`resolves`: `contenuto_di_partenza`)
6. Compilare con il [modello](references/content-design-template.md) (esempio con valori inventati: [example-content-design.json](references/example-content-design.json)) e validare dalla cartella della skill con `python3 scripts/validate_content_design.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (il testo, con titoli, paragrafi, etichette e messaggi) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con le frasi lette nell'atto e i controlli da fare.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE; uno che l'utente dice di aver fatto senza incollarne il resoconto è DICHIARATO con `eseguito` false.

CONFLITTO_FONTI (forma unica): due testi incollati dicono cose diverse (la delibera e l'avviso riportano due scadenze); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `pubblico` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti (anche il contenuto di partenza), scelte in conflitto o da confermare, controlli da fare, fonti non incollate, artefatto non prodotto, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. COMPLETO significa scheda chiusa con evidenze datate: **non** che il testo sia chiaro per tutti né conforme.

## Casi decisi
Decisioni prese dopo la prima prova con un agente isolato (2026-12-15); valgono come le regole sopra.
- Testo nuovo: una pagina o un testo da scrivere da zero è l'artefatto di tipo `testo_nuovo`. `contenuto_di_partenza` NON_APPLICABILE quando l'utente dice che il testo è nuovo («pagina nuova», «partiamo da zero», con le sue parole tra «…»); una pagina da riscrivere senza testo incollato resta MANCANTE con una domanda che lo chiede.
- «Riscrivi la pagina» senza dire quale né altro dato del brief: `mandato` MANCANTE.
- Un fatto riferito da un terzo entra nel testo solo come scelta `richiesta_utente` DICHIARATO con la provenienza nella nota, mai come letto.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- garanzia di comprensibilità del testo
- giudizio di conformità alle linee guida
- interpretazione giuridica dell'atto
- requisiti, date o importi non letti nell'atto
- redazione della dichiarazione di accessibilità dell'ente
- uso di stemmi o loghi senza identità autorizzata dichiarata
- richiesta di segnare come verificato un fatto riferito solo in chat
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: struttura del sito e alberatura `italia-web-designer`; controlli di accessibilità del testo pubblicato `italia-accessibility`; assistenti e conversazioni `italia-conversational-ui`; documenti impaginati `italia-document-designer`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, date, importi e riferimenti normativi solo se letti o detti, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità e di identità non autorizzate. Non misura la comprensibilità, non verifica che gli atti incollati dicano quanto riportato e non sostituisce prove di lettura con le persone.

## Fonti di partenza
- [Designers Italia, fondamenti: contenuti](https://designers.italia.it/design-system/fondamenti/contenuti/)
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)

Le pagine si citano come punto di partenza: le indicazioni si usano come lette solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
