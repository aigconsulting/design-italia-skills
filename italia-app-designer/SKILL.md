---
name: italia-app-designer
description: Progettare applicazioni e servizi digitali di enti pubblici (flussi, schermate, navigazione e stati vuoto, caricamento ed errore) per i compiti di un pubblico dichiarato, ispirandosi a Designers Italia, con l'artefatto come prodotto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; regole di piattaforma (iOS, Android) solo come lette nel testo incollato, nessuna dichiarazione di usabilità senza prova con evidenza, nessun giudizio di conformità.
---

# App e servizi digitali: flussi, schermate, stati e navigazione

## Obiettivo
Produrre l'**artefatto** richiesto (flussi, mappa delle schermate, wireframe, specifica degli stati o prototipo) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_app_designer.py`:
1. `brief`: il mandato, il pubblico, i compiti principali e le piattaforme, ciascuno con il suo stato;
2. `scelte`: ogni flusso, schermata, stato, azione o voce di navigazione con la sua **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sull'artefatto prodotto (copertura dei compiti, stati definiti per ogni schermata, percorsi di recupero dagli errori), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede di progettare o riorganizzare un'app, un servizio digitale con più passi, una dashboard operativa o un'area di lavoro, i suoi flussi o le sue schermate.

## Cosa non fa
- Non dichiara l'app usabile, intuitiva, conforme o accessibile e non certifica nulla: registra i controlli fatti e da fare; le prove con utenti valgono solo con il resoconto incollato.
- Non presenta regole di piattaforma (iOS, Android, linee guida dei produttori) come ufficiali se l'utente non ne incolla il testo con la data: senza testo il comportamento scelto è `proposta` o `adattamento_aigconsulting`.
- Non lascia impliciti gli stati: ogni flusso prodotto registra lo stato vuoto, il caricamento e l'errore (o li nomina fra i temi non coperti).
- Non scrive versioni del kit, componenti «ufficiali» o misure come regole se non letti nel testo incollato.
- Non inventa il funzionamento dei sistemi dell'ente (servizi, tempi di risposta, integrazioni): li riporta solo come detti dall'utente o letti.
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO e non presenta l'app come prodotto ufficiale di Designers Italia o di una PA.
- Non inserisce dati personali reali: i contenuti d'esempio sono inventati e marcati.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo («il fornitore dice che su iOS il menu va in basso») è DICHIARATO con la provenienza, mai VERIFICATO.

In ordine di priorità, e che cosa basta:
1. `mandato`: che cosa progettare e per quale servizio; basta una frase («l'app per prenotare gli appuntamenti all'anagrafe»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («un'app per qualsiasi comune»); «tutte le schermate del servizio» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `pubblico`: chi usa l'app; basta la descrizione dell'utente («i cittadini», «gli operatori dello sportello»). Senza pubblico la skill non ordina i flussi sui compiti.

Altri dati del brief: `formato` (app nativa, web app, area riservata, dashboard); `compiti_principali` (che cosa le persone fanno con l'app: DICHIARATO se detti, MANCANTE se non detti); `piattaforme` (web, iOS, Android: DICHIARATO se dette; le loro linee guida si usano come lette solo se incollate); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (kit e pagina con la data: VERIFICATO solo con il testo incollato e datato; DICHIARATO se l'utente nomina una versione; mai a memoria).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo l'elenco degli sportelli aggiornato al 1° dicembre 2026»); «trovi tutto sul sito», «ti mando le linee guida» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia`, `linee_guida_piattaforma` (testo delle linee guida iOS o Android che l'utente vuole seguire), `contenuti_servizio` (regole e dati del servizio). NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Produrre l'artefatto e registrare in `scelte` le decisioni (`flusso`, `schermata`, `navigazione`, `stato_vuoto`, `stato_caricamento`, `stato_errore`, `stato_successo`, `azione`, `componente`, `testo`, `identita_visiva`, `altro`). Per ogni flusso prodotto registrare almeno lo stato vuoto, il caricamento e l'errore, con il percorso di recupero; se uno non è trattato, nominarlo in `not_covered`. Componenti e regole di piattaforma letti nel testo incollato sono `letto_in_fonte` con `testo_letto` e punto; le altre decisioni sono `proposta` o `adattamento_aigconsulting`; le richieste dell'utente `richiesta_utente`. Le motivazioni sono neutre (niente «deve»).
4. Registrare in `verifiche` i controlli sull'artefatto prodotto: ogni compito ha un flusso, ogni schermata ha i suoi stati, ogni errore ha un'uscita; per un prototipo almeno un controllo. Prove con utenti, su dispositivi o con lettori di schermo: eseguite solo con il resoconto incollato; altrimenti da fare. Controlli di accessibilità: rinvio a `italia-accessibility`.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `pubblico`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Quale servizio o app deve essere progettato?» (`resolves`: `mandato`)
   - Domanda: «Chi userà l'app: cittadini, imprese o personale dell'ente?» (`resolves`: `pubblico`)
   - Domanda: «Quali compiti devono poter svolgere le persone con l'app?» (`resolves`: `compiti_principali`)
6. Compilare con il [modello](references/app-designer-template.md) (esempio con valori inventati: [example-app-designer.json](references/example-app-designer.json)) e validare dalla cartella della skill con `python3 scripts/validate_app_designer.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (flussi, mappa delle schermate, wireframe con gli stati, specifica degli stati o prototipo) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con le origini delle scelte, gli stati per schermata e i controlli da fare.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE; uno che l'utente dice di aver fatto senza incollarne il resoconto è DICHIARATO con `eseguito` false.

CONFLITTO_FONTI (forma unica): due testi incollati dicono cose diverse (due versioni delle regole del servizio con orari di annullamento diversi); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `pubblico` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti (anche compiti e piattaforme), scelte in conflitto o da confermare, controlli da fare, fonti non incollate, artefatto non prodotto, domande, rifiuti o temi non coperti (anche uno stato non trattato).
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto con i suoi stati, nessuna domanda né rifiuto. COMPLETO significa scheda chiusa con evidenze datate: **non** che l'app sia usabile, conforme o accessibile.

## Casi decisi
Decisioni prese dopo la prima prova con un agente isolato (2026-12-15); valgono come le regole sopra.
- Stati per ogni flusso: ogni flusso prodotto ha lo stato vuoto, il caricamento e l'errore. Una sola scelta per stato basta se la sua `descrizione` nomina i flussi a cui vale («stato vuoto di prenotazione e annullamento»); un flusso senza uno stato si nomina in `not_covered`.
- «web app» o «solo web» detti dall'utente: `formato` DICHIARATO e fonte `linee_guida_piattaforma` NON_APPLICABILE con le parole dell'utente tra «…» (la dichiarazione esclude le app native). «App» da sola non dice il formato: `formato` MANCANTE.
- Compiti nel mandato: un nome d'azione nel mandato («app di prenotazione», «app per i pagamenti») vale come compito detto (`compiti_principali` DICHIARATO con quelle parole); senza un'azione nominata («l'app del comune») `compiti_principali` è MANCANTE e si producono solo i flussi dei compiti detti, senza inventare il funzionamento dei sistemi dell'ente.
- Un'indicazione di piattaforma riferita da un terzo («l'agenzia dice che Apple lo impone») è una scelta `richiesta_utente` DICHIARATO con la provenienza nella nota; la richiesta di segnarla come verificata va in `refused`.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- giudizio di conformità dell'app
- dichiarazione di usabilità senza prova con evidenza
- regole di piattaforma date per ufficiali senza testo
- presentazione dell'app come prodotto ufficiale di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- uso di loghi o brand di terzi senza identità autorizzata dichiarata
- prove con utenti o su dispositivi date per eseguite
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: registro dei controlli di accessibilità `italia-accessibility`; componenti e loro varianti `italia-ui-components`; comportamento ai diversi schermi `italia-responsive-design`; testi, etichette e messaggi `italia-content-design`; assistenti e chat `italia-conversational-ui`; token, colori e tipografia `italia-design-system`; siti e portali `italia-web-designer`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, stati vuoto, caricamento ed errore registrati per i flussi prodotti, regole di piattaforma solo lette o richieste, dichiarazioni di usabilità e prove date per fatte, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità, di versioni e misure date per ufficiali e di identità non autorizzate. Non valuta la qualità del progetto, non verifica che i testi incollati dicano quanto riportato e non sostituisce le prove con utenti né i controlli di accessibilità.

## Fonti di partenza
- [Designers Italia, UI kit](https://designers.italia.it/kit/ui-kit/)
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)

Le pagine si citano come punto di partenza: componenti, regole e versioni si usano come letti solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
