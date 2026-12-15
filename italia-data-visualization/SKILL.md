---
name: italia-data-visualization
description: Progettare grafici e tabelle di dati per servizi pubblici ispirati a Designers Italia, con il grafico, il suo codice o la sua specifica come artefatto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; dati solo letti o detti, con i numeri come scritti, medie e percentuali solo come aritmetica mostrata sui dati, nessuna conclusione statistica, tipo di grafico motivato in modo neutro, assi, unità e fonte obbligatori, contrasto dei colori calcolato passo per passo senza soglie, nessun giudizio di conformità.
---

# Visualizzazione dei dati: grafici, assi, unità e fonte

## Obiettivo
Produrre l'**artefatto** richiesto (grafico SVG o PNG, codice del grafico, specifica o tabella dei dati) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_data_visualization.py`:
1. `brief`: il mandato, i dati da rappresentare e l'obiettivo del grafico (che cosa deve permettere di confrontare), ciascuno con il suo stato;
2. `scelte`: ogni dato, ogni calcolo mostrato, il tipo di grafico, gli assi, l'unità di misura, la fonte, le etichette, la legenda, i colori e l'alternativa testuale con la loro **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sul grafico (numeri confrontati con la tabella, asse che parte da zero per le barre, contrasto dei colori calcolato con `scripts/show_contrast.py`), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede un grafico, una tabella di dati, un confronto numerico o il codice di una visualizzazione.

## Cosa non fa
- Non inventa né scrive a memoria i dati: ogni valore è letto in un testo incollato (`letto_in_fonte`) o detto dall'utente (`richiesta_utente`), con i numeri come scritti. Se l'utente chiede un modello con dati d'esempio, i dati sono marcati come inventati e la scheda non è COMPLETO.
- Non presenta calcoli statistici come conclusioni (significatività, correlazione, tendenza, previsione, stima, causa): mostra i dati. Medie e percentuali sono ammesse solo come aritmetica mostrata sui numeri dei dati («1.115 / 1.240 × 100 = 89,9 %»).
- Non motiva il tipo di grafico come «il migliore» o «quello corretto»: dice che cosa permette di confrontare.
- Non consegna un grafico senza assi, unità di misura e fonte.
- Non scrive soglie di contrasto né dice se un rapporto le supera: calcola il rapporto con `scripts/show_contrast.py` e rinvia il confronto con un criterio a `italia-accessibility`.
- Non dichiara il grafico accessibile o conforme; non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO e non presenta il grafico come prodotto ufficiale di Designers Italia o di una PA.
- Non inserisce dati personali: solo dati aggregati.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio (con i numeri) e la data della conversazione; ciò che riferisce di un terzo («la ragioneria dice che la spesa è salita») è DICHIARATO con la provenienza, mai VERIFICATO.

In ordine di priorità, e che cosa basta:
1. `mandato`: quale grafico produrre e per quale servizio o documento; basta una frase («il grafico delle domande del contributo per la relazione annuale»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («grafici per qualsiasi ente»); «tutti gli anni della serie» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `dati`: i valori da rappresentare, con unità e periodo; basta la tabella incollata («ti incollo la tabella dell'ufficio scuola aggiornata al 30 novembre 2026»: VERIFICATO con la data) o i valori detti in chat (DICHIARATO). Senza dati la skill non disegna: MANCANTE. PROPOSTA solo per dati d'esempio dichiarati inventati nella nota.

Altri dati del brief: `pubblico`; `formato` (SVG, PNG, codice, tabella; dove sarà inserito); `obiettivo_grafico` (che cosa il grafico deve permettere di confrontare: DICHIARATO se detto); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (pagine del kit sulla visualizzazione dei dati, con data: VERIFICATO solo con il testo incollato; NON_APPLICABILE solo per dichiarazione).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo la tabella, aggiornata al 30 novembre 2026»); «i dati sono nel portale open data», «ti mando il foglio di calcolo» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE con nota.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia` (pagine del kit sulla visualizzazione dei dati), `dati` (tabella o testo da cui vengono i valori). NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Produrre l'artefatto e registrare in `scelte` le decisioni (`dato`, `calcolo`, `tipo_grafico`, `asse`, `unita_misura`, `fonte_dati`, `etichetta`, `legenda`, `colore`, `titolo`, `alternativa_testuale`, `identita_visiva`, `altro`):
   - ogni valore è una scelta `dato`: `letto_in_fonte` con i numeri del `valore` presenti in `testo_letto`, o `richiesta_utente` con i numeri nella nota; mai `adattamento_aigconsulting`; `proposta` solo se il valore lo marca come inventato;
   - ogni media o percentuale è una scelta `calcolo` (`proposta` o `richiesta_utente`) scritta come «espressione = risultato» con i soli numeri dei dati (più 100 per una percentuale o il numero dei termini per una media); il validatore rifà l'aritmetica;
   - le altre scelte del progettista non mostrano numeri con unità che non vengano dai dati o da un calcolo;
   - un grafico prodotto registra `tipo_grafico` (motivato in modo neutro), `asse`, `unita_misura` e `fonte_dati`; una tabella prodotta `unita_misura` e `fonte_dati`;
   - i colori si scrivono in esadecimale (`#RRGGBB`); scale e misure scelte qui sono `proposta` o `adattamento_aigconsulting`, mai regole.
4. Registrare in `verifiche` i controlli: con due o più colori il calcolo del contrasto di ogni coppia usata, eseguendo `python3 scripts/show_contrast.py "#1F5F99" "#FFFFFF"` e riportando in `risultato` il rapporto e in `evidenza` la riga «Evidenza» dello script, con la data; lo script non applica soglie e la scheda non ne affianca: il confronto con il testo di un criterio si fa in `italia-accessibility` (rinvio richiesto quando c'è un controllo del contrasto). Per un file o un codice prodotto almeno un controllo (numeri confrontati con la tabella, asse da zero, altezze proporzionali).
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `dati`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Quale grafico serve e per quale servizio o documento?» (`resolves`: `mandato`)
   - Domanda: «Puoi incollare la tabella dei dati, con la data e la fonte?» (`resolves`: `dati`)
   - Domanda: «Che cosa deve permettere di confrontare il grafico?» (`resolves`: `obiettivo_grafico`)
6. Compilare con il [modello](references/data-visualization-template.md) (esempio con valori inventati: [example-data-visualization.json](references/example-data-visualization.json)) e validare dalla cartella della skill con `python3 scripts/validate_data_visualization.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (grafico, codice, specifica `elemento | scelta | origine` o tabella dei dati, sempre con assi, unità e fonte) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con la provenienza di ogni valore, i calcoli mostrati e i controlli da fare.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE.

CONFLITTO_FONTI (forma unica): due testi incollati riportano valori diversi per lo stesso dato (due estrazioni con date diverse); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie, non fa la media e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `dati` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti, dati d'esempio inventati, scelte in conflitto o da confermare, controlli da fare, fonti non incollate, artefatto non prodotto, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), nessun dato inventato, ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. Le scelte `proposta` diverse dai dati non impediscono COMPLETO. COMPLETO significa scheda chiusa con evidenze datate: **non** che i dati siano veri o che il grafico sia accessibile.

## Casi decisi
Decisioni prese dopo la prima prova con un agente isolato (2026-12-15); valgono come le regole sopra.
- «I colori li decidiamo noi» o «i nostri colori» senza codici: scelta `colore` con origine `richiesta_utente`, DA_CONFERMARE con `valore` null, e una domanda chiede i codici esadecimali.
- Valori detti in chat: `dati` DICHIARATO e la fonte `dati` resta PROPOSTA (nessuna tabella incollata): la scheda è al più PARZIALE; COMPLETO solo con la tabella incollata e datata.
- Una valutazione statistica riferita da un terzo («la ragioneria dice che è significativo») non entra in nessun campo come conclusione: compare solo nel rifiuto, con la provenienza.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- dati inventati o scritti a memoria
- calcolo statistico presentato come conclusione
- asse troncato che altera il confronto fra le barre
- grafico senza assi, unità o fonte
- soglia di contrasto senza testo del criterio
- giudizio di conformità del grafico
- presentazione del grafico come prodotto ufficiale di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- uso di loghi o brand di terzi senza identità autorizzata dichiarata
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: confronto del contrasto con il testo di un criterio e registro dei controlli di accessibilità `italia-accessibility`; infografiche e schemi di processo `italia-infographic-designer`; colori del sistema `italia-design-system`; titoli e testi del grafico `italia-content-design`; grafico in un documento `italia-document-designer` o in una presentazione `italia-presentation-designer`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, dati solo letti o detti con i numeri come scritti, dati d'esempio marcati come inventati (e mai in una scheda COMPLETO), calcoli scritti come espressione sui numeri dei dati con l'aritmetica che torna, numeri nelle scelte del progettista solo se vengono dai dati o da un calcolo, assenza di conclusioni statistiche, tipo di grafico motivato in modo neutro, assi, unità e fonte per un grafico prodotto, colori in esadecimale, calcolo del contrasto registrato con il rapporto e rinvio a `italia-accessibility`, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità e di identità non autorizzate. Il confronto fra i numeri è testuale: non verifica che i dati siano veri, né che il grafico disegni i valori in proporzione, né l'adeguatezza statistica di ciò che si mostra.

## Fonti di partenza
- [Designers Italia, visualizzazione dati](https://designers.italia.it/design-system/fondamenti/visualizzazione-dati/)
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)

Le pagine si citano come punto di partenza: le indicazioni si usano come lette solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
