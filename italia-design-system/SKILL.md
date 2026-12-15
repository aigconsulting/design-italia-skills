---
name: italia-design-system
description: Progettare il sistema visivo di un prodotto per un ente o un'organizzazione (token di colore, tipografia, spaziatura, griglia, superfici e stati) ispirato a Designers Italia, con la tabella dei token come artefatto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza, come il calcolo del contrasto passo per passo; nessun giudizio di conformità, nessuna versione del kit o misura data per ufficiale se non letta, nessuno stemma o logo senza identità autorizzata dichiarata.
---

# Sistema visivo: token, tipografia, spaziatura e griglia

## Obiettivo
Produrre l'**artefatto** richiesto (tabella dei token, palette, specifica tipografica, griglia o mappa di adattamento per materiali editoriali) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_design_system.py`:
1. `brief`: i dati del mandato, ciascuno con il suo stato;
2. `scelte`: ogni token o regola del sistema con la sua **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli, eseguiti solo con un'evidenza datata (per il contrasto, il calcolo di `scripts/show_contrast.py` sui due colori dichiarati), altrimenti registrati come controlli da fare.

Attivare quando l'utente chiede colori, token, tipografia, spaziatura, griglie o stati di un prodotto digitale o editoriale.

## Cosa non fa
- Non dichiara conforme, accessibile o «a norma» il sistema né una sua coppia di colori: riporta il rapporto calcolato e, se manca il testo del criterio, nessuna soglia.
- Non scrive a memoria versioni del kit, valori dei token ufficiali, soglie WCAG o misure: valgono come lette solo se il testo è incollato e datato; i valori scelti dal progettista sono `proposta` o `adattamento_aigconsulting`, mai «standard».
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO; non presenta l'artefatto come prodotto ufficiale di Designers Italia o di una PA.
- Non copia valori da screenshot né inventa dati personali negli esempi.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo («l'ufficio comunicazione dice che possiamo usare il logo») è DICHIARATO con la provenienza nella nota, mai VERIFICATO.

In ordine di priorità, e che cosa basta:
1. `mandato`: che cosa produrre e per chi; basta una frase («palette per il portale dei servizi del nostro comune»). Una richiesta rivolta alla skill, anche all'imperativo, vale per l'organizzazione dell'utente. MANCANTE solo senza alcun contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («una palette per qualsiasi ente»); «tutti i pulsanti» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `formato`: dove vive il sistema (sito, app, documento, slide); basta la parola dell'utente. Decide le unità (px o rem per lo schermo, pt o mm per la stampa).

Altri dati del brief (non bloccano, ma la scheda non è COMPLETO finché restano aperti): `pubblico`; `identita_autorizzata` (elenco degli elementi che l'utente dichiara di poter usare; default `[]` PROPOSTA: nessuno); `riferimento_design_system` (kit o pagina e data: VERIFICATO solo con il testo incollato e datato; DICHIARATO se l'utente nomina una versione; mai una versione a memoria; NON_APPLICABILE solo se l'utente dichiara di non usarlo).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo l'estratto dei fondamenti, aggiornato il 20 novembre 2026»): «ti mando», «ce l'ho», «è sul sito» lo citano soltanto (fonte PROPOSTA). Testo incollato senza data: DA_CONFERMARE.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia`, `identita_ente` (manuale d'identità o di brand), `libreria_di_implementazione`. NON_APPLICABILE solo per dichiarazione dell'utente, con le sue parole tra «…». Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Registrare ogni token in `scelte` con `elemento` (`colore`, `tipografia`, `spaziatura`, `griglia`, `token`, `superficie`, `stato_interattivo`, `icona`, `identita_visiva`, `mappa_editoriale`, `altro`). I colori si scrivono in esadecimale (#RRGGBB). Origine e stato: `letto_in_fonte` VERIFICATO con `testo_letto`, `riferimento_fonte` e fonte datata; `adattamento_aigconsulting` PROPOSTA, dichiarato come adattamento nella motivazione; `richiesta_utente` DICHIARATO; `proposta` PROPOSTA. Per i materiali editoriali la mappa in pt/mm è un adattamento, non una regola.
4. Per ogni coppia di colori usata registrare in `verifiche` il calcolo del contrasto: eseguire `python3 scripts/show_contrast.py "#1A1A1A" "#FFFFFF"` e riportare in `risultato` il rapporto, in `evidenza` la riga «Evidenza» dello script, con la data. Lo script non applica soglie; il confronto con un criterio si fa in `italia-accessibility`, solo con il testo del criterio incollato. Altri controlli (resa su schermo, stampa di prova) restano da fare (PROPOSTA) finché non c'è una resa prodotta e osservata o un output incollato.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `formato`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Per quale prodotto deve essere progettata la palette?» (`resolves`: `mandato`)
   - Domanda: «Su quale formato verrà usato il sistema: sito, app, documento o slide?» (`resolves`: `formato`)
   - Domanda: «Puoi incollare il testo della pagina del kit che vuoi seguire, con la sua data?» (`resolves`: `riferimento_design_system`)
6. Compilare con il [modello](references/design-system-template.md) (esempio con valori inventati: [example-design-system.json](references/example-design-system.json)) e validare dalla cartella della skill con `python3 scripts/validate_design_system.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (tabella `token | ruolo | valore | origine | destinazione`, oppure palette, specifica o griglia) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi leggibile con le origini delle scelte e i controlli da fare; nessuna riga di giudizio.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Lo stato non si eleva per inferenza. Un controllo non eseguito è PROPOSTA (da fare) o DA_CONFERMARE; un controllo che l'utente dice di aver fatto senza incollarne l'output è DICHIARATO con `eseguito` false.

CONFLITTO_FONTI (forma unica): due testi incollati dicono valori diversi per lo stesso token; `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti da consultare, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `formato` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti, scelte da confermare o in conflitto, controlli da fare, fonti non incollate, artefatto non prodotto, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. COMPLETO significa scheda chiusa con evidenze datate: **non** che il sistema sia conforme o accessibile.

## Casi decisi
Decisioni prese dopo la prima prova con un agente isolato (2026-12-15); valgono come le regole sopra.
- Colori: la regola del contrasto conta i colori distinti scritti in tutte le scelte `colore`, anche due nello stesso `valore` («#1A1A1A su #FFFFFF»); con due o più colori distinti il calcolo del contrasto è registrato.
- Scelta in conflitto: origine `letto_in_fonte`, stato CONFLITTO_FONTI, i due valori in `fonti[].riportato`; il contrasto delle coppie in conflitto si registra come controllo da fare finché non si sa quale testo fa fede.
- Due estratti dello stesso riferimento con date diverse che non divergono: VERIFICATO con `source_ref` che nomina entrambi e `data_fonte` la più recente.
- «Sito del comune» o «sito dell'ufficio tributi» senza dire quale parte del sistema: `mandato` DICHIARATO con le parole dell'utente; l'artefatto è il sistema di base (token di colore e tipografia) e la `descrizione` lo dice. «Fammi un design system» senza altro dato del brief: `mandato` MANCANTE.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- giudizio di conformità del sistema visivo
- attestazione di accessibilità della palette
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- uso di loghi o brand di terzi senza identità autorizzata dichiarata
- presentazione dell'artefatto come prodotto ufficiale di Designers Italia
- versione del kit o valori ufficiali scritti a memoria
- richiesta di segnare come verificato un valore riferito solo in chat
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: confronto del contrasto con il testo di un criterio e registro dei controlli di accessibilità `italia-accessibility`; componenti dell'interfaccia `italia-ui-components`; comportamento ai diversi schermi `italia-responsive-design`; documenti `italia-document-designer`; slide `italia-presentation-designer`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, colori in esadecimale, presenza del controllo di contrasto per le coppie di colori, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità, di versioni, soglie e misure date per ufficiali e di identità non autorizzate. Non valuta la qualità visiva, non verifica che i testi incollati dicano quanto riportato e non sostituisce le prove di resa né i controlli di accessibilità.

## Fonti di partenza
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)
- [Designers Italia, design token](https://designers.italia.it/design-system/fondamenti/design-tokens/)

Le pagine si citano come punto di partenza: valori e versioni si usano solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
