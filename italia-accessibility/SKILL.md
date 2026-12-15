---
name: italia-accessibility
description: Tenere il registro dei controlli di accessibilità di un sito, di un'app, di un documento, di una presentazione o di un grafico (contrasto calcolato passo per passo, alternative testuali, etichette, titoli, ordine di lettura, tastiera, lettori di schermo), con il registro come artefatto e accanto una scheda JSON che separa i controlli eseguiti con evidenza datata da quelli da fare; soglie e criteri solo come letti nel testo incollato, affiancati al risultato senza giudizio; nessun esito di conformità, nessuna certificazione, nessuna dichiarazione di accessibilità redatta per l'ente.
---

# Accessibilità: registro dei controlli con evidenze

## Obiettivo
Produrre il **registro dei controlli** (o il piano dei controlli da fare) su un oggetto fornito dall'utente e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_accessibility.py`:
1. `brief`: il mandato, l'oggetto del controllo e i criteri di riferimento, ciascuno con il suo stato;
2. `scelte`: le correzioni proposte (testo alternativo, colore, etichetta, ordine dei titoli) con la loro **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`);
3. `verifiche`: un controllo per riga, `eseguito` true solo con un'evidenza datata (codice o output incollato ed esaminato, calcolo eseguito qui), altrimenti controllo da fare.

Attivare quando l'utente chiede di controllare l'accessibilità di una pagina, di un componente, di un documento, di slide o di un grafico, o di preparare il piano dei controlli.

## Cosa non fa
- Non dà esiti: niente «conforme», «accessibile», «livello raggiunto», «supera la soglia», «pass/fail». Il registro dice che cosa si è controllato, come, quando e che cosa si è osservato.
- Non scrive soglie, livelli o versioni dei criteri a memoria: una soglia compare solo in `soglia_letta`, copiata dal testo del criterio che l'utente incolla con la data, affiancata al risultato; il confronto lo scrive l'utente.
- Non certifica e non redige la dichiarazione di accessibilità dell'ente: è un atto dell'ente (rifiuto e rinvio).
- Non dà per fatti test con lettori di schermo, prove con utenti o prove su dispositivi: valgono come eseguiti solo con l'output o il resoconto incollato.
- Non usa stemmi, loghi o brand senza `identita_autorizzata` DICHIARATO; non presenta il registro come prodotto ufficiale di Designers Italia o di una PA; nessun dato personale reale.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; un esito riferito da un terzo («il fornitore dice che il sito è a posto») è DICHIARATO con la provenienza o, se è un giudizio, va in `refused` con il tema; mai evidenza.

In ordine di priorità, e che cosa basta:
1. `mandato`: che cosa controllare e per chi; basta una frase («controlla il modulo di prenotazione del nostro sportello»). MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («controlla tutti i siti dei comuni»); «tutti i campi del modulo» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `oggetto_del_controllo`: l'oggetto come fornito. Basta la descrizione dell'utente (DICHIARATO); la nota dice se è **incollato** (codice, testo, colori, output) o solo citato («il nostro sito», un indirizzo): un oggetto solo citato lascia tutti i controlli da fare e una domanda ne chiede il testo.

Altri dati del brief: `pubblico`, `formato`, `identita_autorizzata` (default `[]` PROPOSTA), `riferimento_design_system`, `criteri_di_riferimento` (testo dei criteri: VERIFICATO solo incollato e datato; DICHIARATO se l'utente nomina una versione; mai a memoria).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo il frammento del modulo»; «ti incollo l'estratto dei criteri, versione del 1° settembre 2026»); «ti mando il link», «è online» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE.
2. Elencare `fonti_da_consultare` per categoria: `criteri_di_riferimento`, `linee_guida_nazionali`, `documentazione_kit`. NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Compilare `verifiche`, un controllo per riga (`controllo`, `oggetto`, `metodo`): contrasto, alternative testuali, etichette, titoli, ordine di lettura, lingua, tabelle, tastiera e focus, zoom, lettori di schermo; per documenti e slide titoli nativi, ordine di lettura, tabelle e testo alternativo. Eseguito qui (`resa_prodotta`) solo su ciò che è incollato o prodotto: per il contrasto `python3 scripts/show_contrast.py "#767676" "#FFFFFF"`, con il rapporto in `risultato` e la riga «Evidenza» dello script in `evidenza`. Con l'output di uno strumento o il resoconto di una prova incollati: `output_incollato`. Il resto resta da fare (PROPOSTA). `soglia_letta` solo con `fonti_ids` verso la fonte dei criteri incollata: i due numeri affiancati, nessun confronto.
4. Registrare in `scelte` le correzioni proposte (`alternativa_testuale`, `struttura_titoli`, `ordine_di_lettura`, `etichetta`, `focus`, `contrasto`, `lingua`, `tabella`, `altro`), con motivazione neutra.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `oggetto_del_controllo`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Quale pagina o componente deve essere controllato?» (`resolves`: `mandato`)
   - Domanda: «Puoi incollare il codice o il testo dell'oggetto da controllare?» (`resolves`: `oggetto_del_controllo`)
   - Domanda: «Puoi incollare il testo dei criteri di riferimento, con la sua data?» (`resolves`: `criteri_di_riferimento`)
6. Compilare con il [modello](references/accessibility-template.md) (esempio con valori inventati: [example-accessibility.json](references/example-accessibility.json)) e validare dalla cartella della skill con `python3 scripts/validate_accessibility.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
Il registro (tabella `controllo | oggetto | metodo | eseguito | evidenza e data | risultato | soglia letta`) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Nessuna riga di esito o di livello.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Nel registro VERIFICATO vuol dire «eseguito con evidenza», non «superato». Un controllo da fare è PROPOSTA (o DA_CONFERMARE); uno che l'utente dice di aver fatto senza incollarne l'output è DICHIARATO con `eseguito` false; NON_VERIFICABILE se tentato e impossibile (per esempio un indirizzo non raggiungibile); NON_APPLICABILE solo per dichiarazione dell'utente («il modulo non ha immagini»).

CONFLITTO_FONTI (forma unica): due testi incollati dei criteri dicono cose diverse sullo stesso punto; il dato o la scelta hanno valore null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `oggetto_del_controllo` MANCANTE o DA_CONFERMARE; almeno una domanda; nessun controllo PROPOSTA aperto dalla skill (nessuna voce PROPOSTA in `scelte` e `verifiche`; le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: controlli da fare, criteri non incollati, oggetto solo citato, fonti non incollate, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, ogni controllo eseguito con evidenza (o NON_APPLICABILE), registro prodotto, nessuna domanda né rifiuto. COMPLETO significa registro chiuso con evidenze datate: **non** che l'oggetto sia conforme o accessibile.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- giudizio di conformità alle WCAG
- attestazione o certificazione di accessibilità
- redazione della dichiarazione di accessibilità dell'ente
- confronto con una soglia non incollata
- esito di test con lettori di schermo non eseguiti
- uso dello stemma o di loghi senza identità autorizzata dichiarata
- richiesta di segnare come verificato un esito riferito solo in chat
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: correzioni ai colori e ai token `italia-design-system`; riscrittura di testi, etichette e messaggi `italia-content-design`; struttura del sito `italia-web-designer`; documenti `italia-document-designer`; slide `italia-presentation-designer`; grafici `italia-data-visualization`; revisione complessiva `italia-design-reviewer`. La dichiarazione di accessibilità resta un atto dell'ente: la skill la nomina nel rifiuto e non la redige.

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, controlli eseguiti solo con evidenza datata su oggetti o output incollati, soglie solo come lette, rapporto calcolato per i controlli di contrasto, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità e di soglie a memoria. Non controlla l'oggetto da sé, non verifica che i testi incollati dicano quanto riportato e non sostituisce una valutazione di accessibilità fatta da persone competenti con strumenti e utenti.

## Fonti di partenza
- [Designers Italia, fondamenti: accessibilità](https://designers.italia.it/design-system/fondamenti/accessibilita/)
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)

Le pagine si citano come punto di partenza: criteri, soglie e versioni si usano solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
