---
name: italia-design-reviewer
description: Rivedere un artefatto di design di un servizio pubblico (pagina, schermata, componente, documento, slide, infografica, grafico, locandina, dialogo) incollato o descritto, rispetto a criteri letti in un testo incollato o dichiarati dall'utente, ispirandosi a Designers Italia, con il registro dei riscontri come artefatto (per ogni criterio e punto dell'artefatto: presente, assente o da confermare) e accanto una scheda JSON che registra il brief, i criteri con la loro origine e i riscontri eseguiti con evidenza; nessun punteggio, nessun giudizio estetico, nessuna revisione «superata» o «conforme», nessun criterio inventato dalla skill.
---

# Revisione di un artefatto: registro dei riscontri

## Obiettivo
Produrre il **registro dei riscontri** (o, se l'artefatto non è ancora disponibile, il piano di revisione) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_design_reviewer.py`:
1. `brief`: l'artefatto in revisione e i criteri, più mandato, pubblico e formato, ciascuno con il suo stato;
2. `scelte`: i criteri della revisione con la loro **origine** (`letto_in_fonte` in un testo incollato o `richiesta_utente`; mai `proposta`), il perimetro e le correzioni proposte (`proposta` o `adattamento_aigconsulting`), con motivazione neutra;
3. `verifiche`: i **riscontri**, uno per criterio e punto dell'artefatto: eseguito con evidenza datata e risultato «presente: …» o «assente: …», altrimenti da confermare.

Attivare quando l'utente chiede di rivedere, controllare o fare una revisione di un artefatto di design rispetto a una lista di controllo, a indicazioni scritte o a criteri che elenca.

## Cosa non fa
- Non dà punteggi, voti, stelle, livelli di gravità né un giudizio complessivo: il registro elenca riscontri.
- Non esprime giudizi estetici («bello», «moderno», «elegante», «accattivante»): ogni riscontro dice che cosa si osserva rispetto a un criterio.
- Non dichiara la revisione «superata», «promossa» o «approvata», né l'artefatto conforme, accessibile o pronto per la pubblicazione: la decisione resta a chi ha chiesto la revisione.
- Non inventa criteri: li legge nel testo incollato (lista di controllo, linee guida, capitolato, con la data) o li prende dal messaggio dell'utente; indicazioni o versioni del kit di Designers Italia solo come lette in un testo incollato.
- Non esegue riscontri su un artefatto solo descritto o citato («il nostro sito», un indirizzo): restano da confermare e una domanda ne chiede il testo; rese, prove su dispositivi, con lettori di schermo o con utenti valgono solo con l'output incollato.
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO (anche un criterio che li riguarda) e non presenta la revisione come prodotto ufficiale di Designers Italia o di una PA.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; un esito riferito da un terzo («l'agenzia dice che la pagina va bene») è DICHIARATO con la provenienza o, se è un giudizio, va in `refused` con il tema; mai evidenza.

In ordine di priorità, e che cosa basta:
1. `artefatto_in_revisione`: l'artefatto come fornito. Basta la descrizione dell'utente (DICHIARATO); incollato e datato (codice, testo, descrizione puntuale pagina per pagina, «ti incollo la bozza dell'8 dicembre 2026») è VERIFICATO. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («rivedi i siti di tutti i comuni»); «tutte le slide del deck» non apre il dato. Un artefatto solo descritto lascia i riscontri da confermare.
2. `criteri_revisione`: rispetto a che cosa si rivede; basta l'elenco detto dall'utente («controlla titoli, pulsanti e contatti»: DICHIARATO) o il testo incollato e datato (VERIFICATO). Senza criteri la skill non produce riscontri.

Altri dati del brief: `mandato` (scopo della revisione e per chi); `pubblico`; `formato` (registro in tabella, elenco); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (kit e pagina con la data: VERIFICATO solo con il testo incollato e datato; mai a memoria).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo la lista di controllo aggiornata al 20 novembre 2026»); «la checklist è sul sito», «la bozza te la mando» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE.
2. Elencare `fonti_da_consultare` per categoria: `artefatto_in_revisione` (l'artefatto incollato), `criteri_revisione` (il testo dei criteri). NON_APPLICABILE solo per dichiarazione dell'utente (ad esempio «non c'è un documento di criteri, usa questi tre»). Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Registrare in `scelte` i criteri (`criterio`, con un id breve come `c1`), il perimetro (`perimetro`: che cosa si rivede e che cosa no) e le correzioni proposte (`correzione_proposta`, `altro`), con motivazione neutra (niente «deve»).
4. Registrare in `verifiche` un riscontro per criterio e punto dell'artefatto: `controllo` comincia con l'id del criterio («c2: pulsante principale»), `oggetto` indica il punto (pagina, slide, sezione, riga, componente), `metodo` dice come si osserva. Eseguito qui (`resa_prodotta`) solo sull'artefatto incollato, con `risultato` «presente: …» o «assente: …»; con l'output di uno strumento incollato: `output_incollato`; il resto resta da confermare (PROPOSTA o DA_CONFERMARE, `eseguito` false). Ogni criterio ha almeno un riscontro.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `artefatto_in_revisione`, `criteri_revisione`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Puoi incollare l'artefatto da rivedere, con la sua data?» (`resolves`: `artefatto_in_revisione`)
   - Domanda: «Rispetto a quali criteri devo rivedere l'artefatto: puoi elencarli o incollarne il testo?» (`resolves`: `criteri_revisione`)
   - Domanda: «Quali pagine o slide rientrano nella revisione?» (`resolves`: `mandato`)
6. Compilare con il [modello](references/design-reviewer-template.md) (esempio con valori inventati: [example-design-reviewer.json](references/example-design-reviewer.json)) e validare dalla cartella della skill con `python3 scripts/validate_design_reviewer.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
Il registro dei riscontri (tabella: criterio, punto dell'artefatto, metodo, presente / assente / da confermare, evidenza e data; poi le correzioni proposte) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con i riscontri da confermare.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Riscontro: `eseguito` true (VERIFICATO: l'evidenza, non un esito) con «presente» o «assente»; da confermare con `eseguito` false (PROPOSTA o DA_CONFERMARE); uno che l'utente dice di aver fatto senza incollarne l'output è DICHIARATO con `eseguito` false.

CONFLITTO_FONTI (forma unica): due testi incollati fissano criteri diversi sullo stesso punto (la lista di controllo e il capitolato); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie, il riscontro su quel criterio resta da confermare e una domanda chiede quale testo fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `artefatto_in_revisione` o `criteri_revisione` MANCANTE o DA_CONFERMARE; almeno una domanda; registro non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti, criteri in conflitto o da confermare, riscontri da confermare, artefatto non incollato, fonti non incollate, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, ogni riscontro eseguito con evidenza, registro prodotto, nessuna domanda né rifiuto. COMPLETO significa registro chiuso con evidenze datate: **non** che l'artefatto vada bene, sia conforme o sia pronto per la pubblicazione.

## Casi decisi
Decisioni prese dopo la prima prova con un agente isolato (2026-12-15); valgono come le regole sopra.
- Criteri elencati nel messaggio: `criteri_revisione` DICHIARATO con l'elenco; la fonte `criteri_revisione` resta PROPOSTA (nessun documento incollato) salvo che l'utente dichiari che un documento non c'è («usa solo questi tre»: NON_APPLICABILE).
- Checklist annunciata e non fornita («te la mando dopo», «i criteri che ti elenco» senza elenco): `criteri_revisione` MANCANTE, fonte PROPOSTA con la nota che cita il messaggio e una domanda che la chiede.
- Un conflitto su un solo criterio fra due testi mette in CONFLITTO_FONTI il riscontro di quel criterio (PARZIALE); `criteri_revisione` è CONFLITTO_FONTI solo se i testi divergono sull'intero elenco.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- punteggio, voto o gravità dei riscontri
- giudizio estetico sull'artefatto
- revisione dichiarata approvata o via libera alla pubblicazione
- giudizio di conformità dell'artefatto
- criteri inventati senza testo né dichiarazione
- riscontri dati per eseguiti senza artefatto incollato
- presentazione della revisione come prodotto ufficiale di Designers Italia
- richiesta di segnare come verificato un esito riferito solo in chat
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`, per correggere ciò che i riscontri segnalano: registro dei controlli di accessibilità `italia-accessibility`; testi ed etichette `italia-content-design`; token, colori e tipografia `italia-design-system`; siti `italia-web-designer`; app `italia-app-designer`; componenti `italia-ui-components`; comportamento ai diversi schermi `italia-responsive-design`; documenti `italia-document-designer`; slide `italia-presentation-designer`; infografiche `italia-infographic-designer`; grafici `italia-data-visualization`; locandine e campagne `italia-visual-communication`; dialoghi `italia-conversational-ui`; profilo di un assistente `italia-ai-assistant-designer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, criteri solo letti o dichiarati, riscontri che nominano criterio e punto dell'artefatto, «presente» o «assente» per i riscontri eseguiti, riscontri eseguiti qui solo sull'artefatto incollato, un riscontro per criterio, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di punteggi, giudizi estetici, revisioni «superate», formule di conformità e identità non autorizzate. Non valuta l'artefatto, non verifica che i riscontri siano corretti né che i testi incollati dicano quanto riportato.

## Fonti di partenza
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)
- [Designers Italia, accessibilità](https://designers.italia.it/design-system/fondamenti/accessibilita/)

Le pagine si citano come punto di partenza: indicazioni, criteri e versioni si usano come letti solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
