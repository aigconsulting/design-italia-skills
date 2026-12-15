---
name: italia-responsive-design
description: Definire il comportamento di pagine e interfacce di servizi pubblici ai diversi schermi (breakpoint, griglie, ordine dei contenuti, tabelle, navigazione e interazioni tattili) per i dispositivi dichiarati, ispirandosi a Designers Italia, con la matrice o le regole di layout come artefatto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; misure solo come proposte o lette, rese su dispositivi solo come controlli con evidenza, nessun giudizio di conformità.
---

# Comportamento ai diversi schermi: breakpoint, griglie e ordine dei contenuti

## Obiettivo
Produrre l'**artefatto** richiesto (matrice dei viewport, regole di layout, wireframe per larghezza o codice) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_responsive_design.py`:
1. `brief`: il mandato, i dispositivi previsti e la libreria tecnica, ciascuno con il suo stato;
2. `scelte`: ogni breakpoint, griglia, spaziatura, ordine dei contenuti o comportamento di un componente con la sua **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sulle rese (larghezze simulate in una resa prodotta, prove su dispositivi reali con il resoconto incollato), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede come una pagina, un modulo o un'interfaccia si comporta su schermi diversi, quali breakpoint e griglie usare o come adattare tabelle, filtri e navigazione.

## Cosa non fa
- Non presenta breakpoint, colonne, margini o misure come regole ufficiali o «standard»: valgono come letti solo nel testo incollato e datato (`letto_in_fonte`, con la misura scritta nel `testo_letto`); i valori del progettista sono `proposta` o `adattamento_aigconsulting`.
- Non dà per fatte rese su dispositivi («funziona su tutti gli smartphone», «testato su tablet»): una resa prodotta qui è una larghezza simulata, una prova su un dispositivo reale vale solo con il resoconto incollato.
- Non dichiara la pagina conforme, accessibile o «a norma» e non certifica nulla: zoom, riflusso e aree di tocco sono controlli da registrare; il registro di accessibilità è di `italia-accessibility`.
- Non scrive versioni del kit o della libreria se non dette o lette.
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO e non presenta l'artefatto come prodotto ufficiale di Designers Italia o di una PA.
- Non inserisce dati personali reali: i contenuti d'esempio sono inventati e marcati.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo («l'agenzia dice che il breakpoint del kit è a 768») è DICHIARATO con la provenienza, mai VERIFICATO.

In ordine di priorità, e che cosa basta:
1. `mandato`: quale pagina o interfaccia adattare e per quale servizio; basta una frase («la pagina elenco dei bandi con i filtri»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («layout per qualsiasi ente»); «tutte le pagine della sezione» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `dispositivi_previsti`: su quali schermi e in quali situazioni si usa; basta la descrizione dell'utente («smartphone dei cittadini e postazioni dello sportello»). Senza dispositivi la skill non sceglie le larghezze da trattare.

Altri dati del brief: `pubblico`; `formato` (matrice, regole, wireframe, codice); `libreria_tecnica` (HTML e CSS, Bootstrap Italia, un framework: DICHIARATO se detta, con la versione solo se detta o letta; NON_APPLICABILE solo per dichiarazione); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (kit, pagina e data: VERIFICATO solo con il testo incollato e datato; mai a memoria).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo la pagina della griglia aggiornata al 20 novembre 2026»); «i breakpoint sono quelli del kit», «ti mando il link» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia` (griglia, spaziature), `libreria_tecnica` (documentazione della libreria di implementazione). NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); `libreria_tecnica` è facoltativa: si elenca quando l'utente nomina la libreria o dichiara di non usarne (dato `libreria_tecnica` detto), altrimenti si può omettere.
3. Produrre l'artefatto e registrare in `scelte` le decisioni (`breakpoint`, `griglia`, `spaziatura`, `ordine_contenuti`, `navigazione`, `tabella`, `immagine`, `tipografia`, `interazione_tattile`, `comportamento_componente`, `altro`). Una misura letta è `letto_in_fonte` VERIFICATO e il `valore` riporta solo misure scritte nel `testo_letto`; le misure scelte qui sono `proposta` o `adattamento_aigconsulting` e lo dicono («scelta del progettista»); le richieste dell'utente `richiesta_utente`. Una matrice o regole di layout prodotte registrano almeno un breakpoint. Le motivazioni sono neutre (niente «deve»).
4. Registrare in `verifiche` i controlli sulle rese: per una resa prodotta qui, larghezze simulate (per esempio in un browser senza interfaccia) con ciò che si osserva (scorrimento orizzontale, ordine, testo troncato); prove su dispositivi reali, con la tastiera virtuale, in orientamento o con lo zoom del dispositivo solo come `output_incollato`; altrimenti da fare. Per il codice almeno un controllo. Controlli di accessibilità: rinvio a `italia-accessibility`.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `dispositivi_previsti`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Quale pagina o interfaccia deve essere adattata ai diversi schermi?» (`resolves`: `mandato`)
   - Domanda: «Su quali dispositivi verrà usata la pagina: smartphone, tablet o postazioni fisse?» (`resolves`: `dispositivi_previsti`)
   - Domanda: «Puoi incollare la pagina della griglia che volete seguire, con la sua data?» (`resolves`: `riferimento_design_system`)
6. Compilare con il [modello](references/responsive-design-template.md) (esempio con valori inventati: [example-responsive-design.json](references/example-responsive-design.json)) e validare dalla cartella della skill con `python3 scripts/validate_responsive_design.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (matrice `larghezza | griglia | ordine | navigazione | tabelle | origine`, regole di layout, wireframe per larghezza o codice) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con le misure lette e quelle proposte e i controlli da fare.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE; uno che l'utente dice di aver fatto senza incollarne il resoconto è DICHIARATO con `eseguito` false.

CONFLITTO_FONTI (forma unica): due testi incollati dicono misure diverse (due versioni della pagina della griglia con breakpoint diversi); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `dispositivi_previsti` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti (anche la libreria), scelte in conflitto o da confermare, controlli da fare (anche le prove su dispositivi reali), fonti non incollate, artefatto non prodotto, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. COMPLETO significa scheda chiusa con evidenze datate: **non** che la pagina funzioni su ogni dispositivo né che sia conforme o accessibile.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- giudizio di conformità del layout
- breakpoint o misure date per ufficiali senza testo
- rese su dispositivi date per eseguite
- garanzia di funzionamento su ogni dispositivo
- presentazione del layout come prodotto ufficiale di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- uso di loghi o brand di terzi senza identità autorizzata dichiarata
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: registro dei controlli di accessibilità (zoom, riflusso, aree di tocco) `italia-accessibility`; token di spaziatura e tipografia `italia-design-system`; componenti e loro varianti `italia-ui-components`; flussi e schermate di un'app `italia-app-designer`; siti e portali `italia-web-designer`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, misure lette riportate come scritte nel testo letto, almeno un breakpoint nelle matrici e regole prodotte, prove su dispositivi reali solo come resoconto incollato, rese date per fatte fuori dal registro, controllo registrato sul codice prodotto, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità, di versioni e misure date per ufficiali e di identità non autorizzate. Non valuta la qualità del layout, non verifica che i testi incollati dicano quanto riportato né che una resa simulata corrisponda a un dispositivo reale.

## Fonti di partenza
- [Designers Italia, fondamenti: spaziature](https://designers.italia.it/design-system/fondamenti/spaziature/)
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)

Le pagine si citano come punto di partenza: griglie, breakpoint e misure si usano come letti solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
