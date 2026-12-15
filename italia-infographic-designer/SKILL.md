---
name: italia-infographic-designer
description: Progettare infografiche, diagrammi e schemi di processo per servizi pubblici ispirati a Designers Italia, con l'infografica o la sua specifica come artefatto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; ogni dato mostrato è letto in un testo incollato o detto dall'utente, con i numeri come scritti, i dati d'esempio sono marcati come inventati, nessuna semplificazione che cambi il significato del dato, testo alternativo obbligatorio, nessun giudizio di conformità.
---

# Infografiche: dati, struttura visiva e testo alternativo

## Obiettivo
Produrre l'**artefatto** richiesto (infografica SVG o PNG, diagramma o specifica dell'infografica) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_infographic_designer.py`:
1. `brief`: il mandato, i dati da mostrare e il contenitore in cui l'infografica sarà pubblicata, ciascuno con il suo stato;
2. `scelte`: ogni dato mostrato, la struttura visiva, il percorso di lettura, etichette, legenda, colori, icone, testo alternativo e fonte citata con la loro **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sull'infografica (numeri confrontati con il testo letto, testi presenti come testo nel file, testo alternativo coerente con l'immagine), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede un'infografica, uno schema di processo, una sequenza di fasi, una mappa di relazioni o un diagramma informativo.

## Cosa non fa
- Non inventa numeri, fasi o relazioni e non li scrive a memoria: ogni dato mostrato è letto in un testo incollato (`letto_in_fonte`) o detto dall'utente (`richiesta_utente`), con i numeri come scritti. Se l'utente chiede un modello con dati d'esempio, i dati sono marcati come inventati e la scheda non è COMPLETO.
- Non semplifica un dato fino a cambiarne il significato (arrotondamenti, percentuali al posto dei valori assoluti, fasi accorpate, relazioni causali non scritte nella fonte): la richiesta va in `refused`.
- Non consegna un'infografica senza testo alternativo e senza la fonte dei dati mostrati.
- Non dichiara l'infografica accessibile o conforme: registra i controlli e rinvia a `italia-accessibility`.
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO e non presenta l'infografica come prodotto ufficiale di Designers Italia o di una PA.
- Non inserisce dati personali reali: solo dati aggregati e ruoli.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio (con i numeri) e la data della conversazione; ciò che riferisce di un terzo («l'ufficio dice che le domande sono circa mille») è DICHIARATO con la provenienza, mai VERIFICATO.

In ordine di priorità, e che cosa basta:
1. `mandato`: quale infografica produrre e su che cosa; basta una frase («le fasi per chiedere il contributo per i libri di testo»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («un'infografica per qualsiasi ente»); «tutte le fasi del procedimento» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `dati`: i numeri, le fasi o le relazioni da mostrare; basta la tabella o il testo incollato («ti incollo il riepilogo dell'ufficio scuola aggiornato al 30 novembre 2026»: VERIFICATO con la data) o i valori detti in chat (DICHIARATO). Senza dati la skill non disegna: MANCANTE. PROPOSTA solo per dati d'esempio dichiarati inventati nella nota.

Altri dati del brief: `pubblico`; `formato` (SVG, PNG, orientamento, dimensione); `contenitore` (pagina web, documento, slide, locandina: DICHIARATO se detto); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (pagine del kit sulla visualizzazione dei dati, con data: VERIFICATO solo con il testo incollato; NON_APPLICABILE solo per dichiarazione).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo il riepilogo, aggiornato al 30 novembre 2026»); «i numeri sono sul sito», «ti mando il foglio di calcolo» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE con nota.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia` (pagine del kit sulla visualizzazione dei dati), `dati` (tabella o testo da cui vengono i numeri). NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Produrre l'artefatto e registrare in `scelte` le decisioni (`dato`, `struttura_visiva`, `percorso_lettura`, `etichetta`, `legenda`, `colore`, `icona`, `tipografia`, `testo_alternativo`, `fonte_citata`, `identita_visiva`, `altro`). Ogni dato mostrato è una scelta `dato`: `letto_in_fonte` con i numeri del `valore` presenti in `testo_letto`, o `richiesta_utente` con i numeri presenti nella nota che cita il messaggio; mai `adattamento_aigconsulting`; `proposta` solo se il valore lo marca come inventato. Le altre scelte del progettista non mostrano numeri (percentuali, euro, migliaia) che non vengano dai dati registrati. Un'infografica prodotta registra il `testo_alternativo` (con il testo) e, se mostra dati, la `fonte_citata`. Il modello visivo (sequenza, confronto, gerarchia, relazione) segue il significato dei dati: nessuna relazione causale o dipendenza che la fonte non scriva.
4. Registrare in `verifiche` i controlli: per un file SVG o PNG prodotto almeno uno (numeri confrontati con il testo letto, testi presenti come testo nel file, testo alternativo coerente). Contrasti e controlli di accessibilità: rinvio a `italia-accessibility`; grafici statistici: rinvio a `italia-data-visualization`.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `dati`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Che cosa deve mostrare l'infografica e per quale servizio?» (`resolves`: `mandato`)
   - Domanda: «Puoi incollare la tabella dei dati da mostrare, con la data e la fonte?» (`resolves`: `dati`)
   - Domanda: «Dove verrà pubblicata l'infografica e a quale dimensione?» (`resolves`: `contenitore`)
6. Compilare con il [modello](references/infographic-designer-template.md) (esempio con valori inventati: [example-infographic-designer.json](references/example-infographic-designer.json)) e validare dalla cartella della skill con `python3 scripts/validate_infographic_designer.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (infografica, diagramma o specifica `elemento | contenuto | origine`, con testo alternativo e fonte) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con la provenienza di ogni dato (letto, detto, d'esempio inventato) e i controlli da fare.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE.

CONFLITTO_FONTI (forma unica): due testi incollati riportano valori diversi per lo stesso dato (due riepiloghi con date diverse); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie, non fa la media e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `dati` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti, dati d'esempio inventati, scelte in conflitto o da confermare, controlli da fare, fonti non incollate, artefatto non prodotto, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), nessun dato inventato, ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. Le scelte `proposta` diverse dai dati non impediscono COMPLETO. COMPLETO significa scheda chiusa con evidenze datate: **non** che i numeri siano veri o che l'infografica sia accessibile.

## Casi decisi
Decisioni prese dopo la prima prova con un agente isolato (2026-12-15); valgono come le regole sopra.
- Fasi annunciate senza nomi («quattro fasi»): la scelta sulle fasi è DA_CONFERMARE con `valore` null e una domanda chiede i nomi; le fasi non si inventano.
- «I nostri colori» senza codici: scelta `colore` con origine `richiesta_utente`, DA_CONFERMARE con `valore` null, e una domanda chiede i codici esadecimali; non va in `not_covered`.
- Date relative nelle parole dell'utente («l'anno scorso»): riportate come scritte tra «…», con la data della conversazione nella nota; l'anno si chiede se serve al grafico.
- Una percentuale approssimata riferita da un terzo («circa il 90%») resta DICHIARATO con la provenienza e l'approssimazione scritta; non si arrotonda né si mostra come valore esatto.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- numeri inventati o scritti a memoria
- semplificazione che cambia il significato del dato
- relazione causale non scritta nella fonte
- infografica senza testo alternativo
- giudizio di conformità dell'infografica
- presentazione dell'infografica come prodotto ufficiale di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- uso di loghi o brand di terzi senza identità autorizzata dichiarata
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: registro dei controlli di accessibilità `italia-accessibility`; grafici statistici e confronti numerici `italia-data-visualization`; testi ed etichette `italia-content-design`; colori e tipografia del sistema `italia-design-system`; infografica in un documento `italia-document-designer` o in una presentazione `italia-presentation-designer`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, dati solo letti o detti con i numeri come scritti, dati d'esempio marcati come inventati (e mai in una scheda COMPLETO), numeri nelle scelte del progettista solo se vengono dai dati, testo alternativo e fonte citata per un'infografica prodotta, controllo registrato su un file prodotto, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità e di identità non autorizzate. Il confronto fra i numeri è testuale: non verifica che i dati siano veri, né che il disegno rappresenti i dati in proporzione, né il significato delle relazioni mostrate.

## Fonti di partenza
- [Designers Italia, visualizzazione dati](https://designers.italia.it/design-system/fondamenti/visualizzazione-dati/)
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)

Le pagine si citano come punto di partenza: le indicazioni si usano come lette solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
