---
name: italia-ui-components
description: Specificare componenti dell'interfaccia per servizi digitali pubblici (funzione, varianti, stati, etichette, focus e tastiera, messaggi e, se richiesto, codice) in un contesto d'uso dichiarato, ispirandosi a Designers Italia, con la specifica come artefatto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; un componente è «del kit» solo se letto in un testo incollato, datato e con la versione, nessun codice dichiarato conforme al kit, nessun giudizio di conformità.
---

# Componenti dell'interfaccia: varianti, stati e comportamento

## Obiettivo
Produrre l'**artefatto** richiesto (specifica dei componenti, inventario dei componenti o codice) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_ui_components.py`:
1. `brief`: il mandato, il contesto d'uso e la libreria tecnica, ciascuno con il suo stato;
2. `scelte`: ogni componente, variante, stato, etichetta, comportamento da tastiera o di focus con la sua **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sull'artefatto prodotto (stati coperti per ogni variante, coerenza con il testo letto, validità del codice, tastiera su una resa prodotta), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede di scegliere, specificare o scrivere il codice di uno o più componenti (pulsanti, campi, fisarmoniche, finestre di dialogo, notifiche, tabelle) per un servizio digitale.

## Cosa non fa
- Non chiama un componente «del kit», «ufficiale» o «di Bootstrap Italia» se l'utente non incolla il testo della documentazione con la data e la versione: senza testo il componente è un adattamento o una proposta.
- Non dichiara il codice conforme al kit, accessibile o «a norma» e non certifica nulla: registra i controlli fatti e da fare e rinvia a `italia-accessibility`.
- Non scrive versioni del kit o della libreria, misure o valori dei token come regole se non letti nel testo incollato.
- Non dà per fatte prove con la tastiera, con lettori di schermo o con utenti: valgono solo con evidenza.
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO e non presenta la specifica come prodotto ufficiale di Designers Italia o di una PA.
- Non inserisce dati personali reali: i contenuti d'esempio dei componenti sono inventati e marcati.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo («lo sviluppatore dice che è il componente del kit») è DICHIARATO con la provenienza, mai VERIFICATO.

In ordine di priorità, e che cosa basta:
1. `mandato`: quali componenti specificare e per quale servizio; basta una frase («la fisarmonica delle domande frequenti del portale tributi»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («componenti per qualsiasi ente»); «tutti i pulsanti del modulo» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `contesto_uso`: dove e con quali contenuti vive il componente; basta la descrizione dell'utente («la pagina delle domande frequenti, da 5 a 20 domande»). Senza contesto la skill non sceglie fra le varianti.

Altri dati del brief: `pubblico`; `formato` (specifica, inventario, codice); `libreria_tecnica` (HTML e CSS, Bootstrap Italia, un framework: DICHIARATO se detta, con la versione solo se detta o letta; NON_APPLICABILE solo per dichiarazione); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (kit, pagina, versione e data: VERIFICATO solo con il testo incollato e datato; DICHIARATO se l'utente nomina una versione; mai a memoria).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo la pagina della fisarmonica, versione 1.4.0, aggiornata il 20 novembre 2026»); «è nel kit», «ti mando il link» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE; testo del kit o della libreria senza versione: DA_CONFERMARE con nota.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia` (documentazione del componente), `libreria_tecnica` (documentazione della libreria di implementazione). Una fonte di queste categorie è VERIFICATO solo con data e versione nel `source_ref`. NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); `libreria_tecnica` è facoltativa: si elenca quando l'utente nomina la libreria o dichiara di non usarne (dato `libreria_tecnica` detto), altrimenti si può omettere.
3. Produrre l'artefatto e registrare in `scelte` le decisioni (`componente`, `variante`, `stato_interattivo`, `proprieta`, `etichetta`, `focus`, `comportamento_tastiera`, `messaggio`, `token`, `identita_visiva`, `altro`). Un componente «del kit» è `letto_in_fonte` VERIFICATO con `testo_letto` e punto; un componente progettato qui è `proposta` o `adattamento_aigconsulting`, mai «del kit»; le richieste dell'utente `richiesta_utente`. Una specifica prodotta registra almeno gli stati interattivi e il comportamento di focus o da tastiera (o li nomina in `not_covered`). Le motivazioni sono neutre (niente «deve»).
4. Registrare in `verifiche` i controlli sull'artefatto prodotto: stati coperti per ogni variante, confronto con il testo letto; per il codice almeno un controllo (validazione dell'HTML, tastiera su una resa prodotta). Prove con lettori di schermo o con utenti: eseguite solo con il resoconto incollato; altrimenti da fare. Contrasti e controlli di accessibilità: rinvio a `italia-accessibility`.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `contesto_uso`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Quale componente deve essere specificato e per quale servizio?» (`resolves`: `mandato`)
   - Domanda: «In quale pagina e con quali contenuti verrà usato il componente?» (`resolves`: `contesto_uso`)
   - Domanda: «Puoi incollare la pagina della documentazione del componente, con versione e data?» (`resolves`: `riferimento_design_system`)
6. Compilare con il [modello](references/ui-components-template.md) (esempio con valori inventati: [example-ui-components.json](references/example-ui-components.json)) e validare dalla cartella della skill con `python3 scripts/validate_ui_components.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (tabella `componente | variante | stato | etichetta | tastiera e focus | origine`, inventario o codice) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con le origini delle scelte (letto nel kit, adattamento, proposta) e i controlli da fare.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE; uno che l'utente dice di aver fatto senza incollarne l'output è DICHIARATO con `eseguito` false.

CONFLITTO_FONTI (forma unica): due testi incollati dicono cose diverse (due versioni della documentazione dello stesso componente); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `contesto_uso` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti (anche la libreria), scelte in conflitto o da confermare, controlli da fare, fonti non incollate o senza versione, artefatto non prodotto, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. COMPLETO significa scheda chiusa con evidenze datate: **non** che il componente sia conforme al kit o accessibile.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- giudizio di conformità del componente
- codice dichiarato conforme al kit
- componente presentato come del kit senza testo datato e con versione
- presentazione della specifica come prodotto ufficiale di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- uso di loghi o brand di terzi senza identità autorizzata dichiarata
- prove con tastiera o lettori di schermo date per eseguite
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: registro dei controlli di accessibilità `italia-accessibility`; token, colori e tipografia `italia-design-system`; etichette e messaggi `italia-content-design`; comportamento ai diversi schermi `italia-responsive-design`; flussi e schermate di un'app `italia-app-designer`; siti e portali `italia-web-designer`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, componenti «del kit» solo letti in un testo datato e con versione, stati e focus registrati per una specifica prodotta, controllo registrato sul codice prodotto, prove date per fatte, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità, di versioni e misure date per ufficiali e di identità non autorizzate. Non valuta la qualità dei componenti, non verifica che i testi incollati dicano quanto riportato né che il codice corrisponda alla libreria e non sostituisce i controlli di accessibilità.

## Fonti di partenza
- [Designers Italia, design system](https://designers.italia.it/design-system/)
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)

Le pagine si citano come punto di partenza: componenti, varianti e versioni si usano come letti solo se l'utente ne incolla il testo con la data e la versione. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
