---
name: italia-web-designer
description: Progettare siti, portali o sezioni di siti istituzionali orientati ai compiti di un pubblico dichiarato (alberatura, flussi, wireframe, specifica dei componenti e, se richiesto, codice), ispirandosi a Designers Italia, con l'artefatto come prodotto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; modelli di sito, componenti e versioni del kit solo come letti nel testo incollato, prove su dispositivi o con utenti solo con evidenza, nessun giudizio di conformità.
---

# Siti e portali: alberatura, flussi, wireframe e componenti

## Obiettivo
Produrre l'**artefatto** richiesto (alberatura, flussi, wireframe, specifica dei componenti o codice) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_web_designer.py`:
1. `brief`: il mandato, il pubblico e i contenuti disponibili, ciascuno con il suo stato;
2. `scelte`: ogni decisione di struttura, navigazione, pattern o componente con la sua **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sull'artefatto prodotto (contenuti collocati, profondità dei percorsi, validità del codice, navigazione da tastiera su una resa prodotta), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede di progettare o riorganizzare un sito, un portale o una sezione, i suoi percorsi, le sue pagine o il codice di una pagina.

## Cosa non fa
- Non dichiara il sito conforme, accessibile o «a norma» e non certifica nulla: registra i controlli fatti e da fare e rinvia a `italia-accessibility` per il registro dei controlli di accessibilità.
- Non impone un modello di sito (per esempio quello per i Comuni): lo adotta solo se l'utente lo chiede o ne incolla il testo.
- Non scrive versioni del kit, componenti «ufficiali», breakpoint o misure come regole se non letti nel testo incollato; i valori del progettista sono `proposta` o `adattamento_aigconsulting`.
- Non dà per fatte prove su dispositivi, con la tastiera, con lettori di schermo o con utenti: valgono solo con evidenza.
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO e non presenta il sito come prodotto ufficiale di Designers Italia o di una PA.
- Non inventa contenuti reali dell'ente né dati personali: i contenuti d'esempio sono inventati e marcati.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo («l'agenzia dice che il menu va così») è DICHIARATO con la provenienza, mai VERIFICATO.

In ordine di priorità, e che cosa basta:
1. `mandato`: che cosa progettare e per quale ente o servizio; basta una frase («la sezione bandi del nostro portale»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («un sito per qualsiasi comune»); «tutte le pagine della sezione» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `pubblico`: per chi; basta la descrizione dell'utente («le imprese»). Senza pubblico la skill non ordina i percorsi sui compiti.

Altri dati del brief: `formato` (sito nuovo, sezione, pagina, codice); `contenuti_disponibili` (VERIFICATO con un documento incollato e datato, DICHIARATO se descritti o elencati, MANCANTE se non detti o solo citati: vedi «Casi decisi»); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (kit e pagina con la data: VERIFICATO solo con il testo incollato e datato; DICHIARATO se l'utente nomina una versione; mai a memoria).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo l'elenco dei bandi aggiornato al 1° dicembre 2026»); «trovi tutto sul sito», «ti mando il link» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia`, `modello_di_sito`, `contenuti_ente`. NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Produrre l'artefatto e registrare in `scelte` le decisioni (`alberatura`, `pagina`, `componente`, `pattern`, `navigazione`, `testo`, `flusso`, `modulo`, `identita_visiva`, `altro`): componenti e modelli letti nel testo incollato sono `letto_in_fonte` con `testo_letto` e punto; le altre decisioni sono `proposta` o `adattamento_aigconsulting`; le richieste dell'utente `richiesta_utente`. Le motivazioni sono neutre.
4. Registrare in `verifiche` i controlli sull'artefatto prodotto (contenuti collocati, profondità dei percorsi; per il codice validazione dell'HTML e navigazione da tastiera su una resa prodotta); con codice prodotto almeno un controllo. Prove su dispositivi, con lettori di schermo o con utenti: eseguite solo con il resoconto incollato; altrimenti da fare. Contrasti e controlli di accessibilità: rinvio a `italia-accessibility`.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `pubblico`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Quale sito o sezione deve essere progettato?» (`resolves`: `mandato`)
   - Domanda: «Per chi è pensata la sezione: cittadini, imprese o personale dell'ente?» (`resolves`: `pubblico`)
   - Domanda: «Puoi incollare l'elenco dei contenuti che la sezione deve contenere?» (`resolves`: `contenuti_disponibili`)
6. Compilare con il [modello](references/web-designer-template.md) (esempio con valori inventati: [example-web-designer.json](references/example-web-designer.json)) e validare dalla cartella della skill con `python3 scripts/validate_web_designer.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (alberatura, flussi, wireframe, specifica o codice) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con le origini delle scelte e i controlli da fare.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE; uno che l'utente dice di aver fatto senza incollarne l'output è DICHIARATO con `eseguito` false.

CONFLITTO_FONTI (forma unica): due testi incollati dicono cose diverse (due versioni della documentazione di un componente); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `pubblico` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti (anche i contenuti), scelte in conflitto o da confermare, controlli da fare, fonti non incollate, artefatto non prodotto, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. COMPLETO significa scheda chiusa con evidenze datate: **non** che il sito sia conforme o accessibile.

## Casi decisi
Decisioni prese dopo la prima prova con un agente isolato (2026-12-15); valgono come le regole sopra.
- `contenuti_disponibili`: VERIFICATO se è incollato un documento con la sua data (esaminato, come la fonte `contenuti_ente`); DICHIARATO se l'utente descrive o elenca i contenuti nel messaggio, anche con un elenco incollato senza data (come nell'esempio). «I contenuti li trovi sul sito»: MANCANTE, fonte `contenuti_ente` PROPOSTA e una domanda che li chiede; l'alberatura si produce con contenuti d'esempio marcati come inventati (esito PARZIALE).
- Conflitto su un componente fra due testi del kit: CONFLITTO_FONTI nella scelta interessata; `riferimento_design_system` resta VERIFICATO per il resto.
- «Mi serve un sito» senza ente, oggetto né altro dato del brief: `mandato` MANCANTE.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- giudizio di conformità del sito
- garanzia di accessibilità del sito
- presentazione del sito come prodotto ufficiale di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- uso di loghi o brand di terzi senza identità autorizzata dichiarata
- modello di sito imposto senza testo né richiesta
- prove su dispositivi o con utenti date per eseguite
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: registro dei controlli di accessibilità `italia-accessibility`; token, colori e tipografia `italia-design-system`; testi, etichette e messaggi `italia-content-design`; componenti dell'interfaccia `italia-ui-components`; comportamento ai diversi schermi `italia-responsive-design`; app `italia-app-designer`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, modelli di sito solo letti o richiesti, prove date per fatte, controllo registrato sul codice prodotto, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità, di versioni e misure date per ufficiali e di identità non autorizzate. Non valuta la qualità del progetto, non verifica che i testi incollati dicano quanto riportato e non sostituisce le prove con utenti né i controlli di accessibilità.

## Fonti di partenza
- [Designers Italia, UI kit](https://designers.italia.it/kit/ui-kit/)
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)

Le pagine si citano come punto di partenza: componenti, modelli e versioni si usano come letti solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
