---
name: italia-presentation-designer
description: Progettare presentazioni e materiali didattici a slide per servizi pubblici (storyboard, struttura, gerarchia, composizione e note del relatore) come adattamento dichiarato ispirato a Designers Italia, con il deck o la sua specifica come artefatto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; nessun logo o stemma senza identità autorizzata dichiarata, leggibilità in proiezione solo come controllo con il resoconto incollato, nessun giudizio di conformità.
---

# Presentazioni: storyboard, struttura e note del relatore

## Obiettivo
Produrre l'**artefatto** richiesto (storyboard, specifica delle slide, file PPTX o PDF) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_presentation_designer.py`:
1. `brief`: il mandato, il contenuto da presentare e come la presentazione sarà fruita (proiezione in sala, lettura a schermo, durata), ciascuno con il suo stato;
2. `scelte`: storyboard, struttura, gerarchia, composizione, note del relatore, grafici, immagini e testi alternativi con la loro **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sulla presentazione (una tesi per slide, corrispondenza con il testo fornito, resa delle slide, leggibilità in proiezione), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede di progettare o produrre slide per un intervento, una riunione, una formazione o un documento da leggere a schermo. Le indicazioni di Designers Italia sono pensate per il web: applicate alle slide sono un **adattamento dichiarato**, non uno standard ufficiale per le presentazioni.

## Cosa non fa
- Non presenta la composizione delle slide come standard di Designers Italia o come prescrizione «.italia»: è un adattamento AIGConsulting o, se l'ente incolla il suo modello, una scelta letta in quel testo.
- Non scrive il contenuto della presentazione né aggiunge dati o impegni assenti dal testo fornito: se il testo manca, lo chiede.
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO e non presenta le slide come prodotto ufficiale di Designers Italia o di una PA.
- Non dà per leggibile una slide «in proiezione» o «da fondo sala»: la prova si registra in `verifiche` ed è eseguita solo con il resoconto della prova in sala incollato; una resa a schermo prodotta qui non è una proiezione.
- Non dichiara le slide accessibili o conformi: registra i controlli e rinvia a `italia-accessibility`.
- Non inserisce dati personali reali: nomi, recapiti ed esempi nelle slide sono inventati e marcati, o ruoli.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo («la segreteria dice che il proiettore va bene») è DICHIARATO con la provenienza, mai VERIFICATO.

In ordine di priorità, e che cosa basta:
1. `mandato`: quale presentazione produrre, per quale occasione; basta una frase («le slide del piano di digitalizzazione per i dirigenti scolastici»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («un modello di slide per qualsiasi ente»); «tutte le slide del corso» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `contenuto`: il testo, gli appunti o il documento da cui nascono le slide; basta il testo incollato («ti incollo la sintesi del piano, approvata il 25 novembre 2026»: VERIFICATO con la data) o detto in chat (DICHIARATO). Senza contenuto la skill non progetta le slide: MANCANTE.

Altri dati del brief: `pubblico`; `formato` (numero di slide, PPTX o PDF); `modalita_fruizione` (proiezione in sala, lettura a schermo, durata dell'intervento: DICHIARATO se detta; NON_APPLICABILE solo per dichiarazione); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (pagine del kit usate come punto di partenza, con data: VERIFICATO solo con il testo incollato; NON_APPLICABILE solo per dichiarazione).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo le indicazioni del nostro modello, aggiornate il 15 settembre 2026»); «usa il nostro modello», «ti mando il file» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE con nota.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia` (pagine del kit da adattare), `modello_ente` (modello o indicazioni per le presentazioni dell'ente). NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Produrre l'artefatto e registrare in `scelte` le decisioni (`storyboard`, `struttura`, `layout_slide`, `gerarchia`, `titolo`, `note_relatore`, `tipografia`, `colore`, `grafico`, `immagine`, `testo_alternativo`, `identita_visiva`, `altro`). Una presentazione prodotta registra almeno la `struttura` o lo `storyboard`, la `gerarchia` o il `titolo` e le `note_relatore` (o le nomina in `not_covered`); ogni `grafico` o `immagine` ha il suo `testo_alternativo` (o il tema è in `not_covered`). Corpi e misure scelti qui sono `proposta` o `adattamento_aigconsulting`, mai regole. La descrizione dell'artefatto prodotto lo dichiara come adattamento. I grafici con dati si progettano con `italia-data-visualization`.
4. Registrare in `verifiche` i controlli: per un file PPTX o PDF prodotto almeno uno (slide rese e osservate, testo tagliato, caratteri sostituiti). La leggibilità in proiezione è eseguita solo con il resoconto della prova in sala incollato; senza, è un controllo da fare (PROPOSTA) o NON_APPLICABILE per dichiarazione («non verrà proiettata»). Contrasti e controlli di accessibilità: rinvio a `italia-accessibility`.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `contenuto`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Per quale occasione e per quale pubblico servono le slide?» (`resolves`: `mandato`)
   - Domanda: «Puoi incollare il testo da presentare, con la data della versione?» (`resolves`: `contenuto`)
   - Domanda: «Puoi incollare il resoconto della prova in sala, con la data?» (`resolves`: `v3`)
6. Compilare con il [modello](references/presentation-designer-template.md) (esempio con valori inventati: [example-presentation-designer.json](references/example-presentation-designer.json)) e validare dalla cartella della skill con `python3 scripts/validate_presentation_designer.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (storyboard `slide | tesi | composizione | note | origine`, specifica o file PPTX o PDF) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con le origini delle scelte (letto nel modello dell'ente, adattamento, proposta) e i controlli da fare sulla resa e in proiezione.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE.

CONFLITTO_FONTI (forma unica): due testi incollati dicono cose diverse (due edizioni del modello dell'ente); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `contenuto` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti, scelte in conflitto o da confermare, controlli da fare (anche la prova in proiezione), fonti non incollate, artefatto non prodotto, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. Le scelte `proposta` non impediscono COMPLETO. COMPLETO significa scheda chiusa con evidenze datate: **non** che le slide siano accessibili o leggibili in ogni sala.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- giudizio di conformità delle slide
- composizione presentata come standard ufficiale per le presentazioni
- presentazione delle slide come prodotto ufficiale di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- uso di loghi o brand di terzi senza identità autorizzata dichiarata
- leggibilità in proiezione data per verificata senza prova in sala
- dati o impegni aggiunti al contenuto fornito
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: registro dei controlli di accessibilità `italia-accessibility`; grafici con dati `italia-data-visualization`; schemi e infografiche `italia-infographic-designer`; testi delle slide `italia-content-design`; documento da cui nascono le slide `italia-document-designer`; colori e tipografia del sistema `italia-design-system`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, artefatto dichiarato come adattamento, struttura, gerarchia e note del relatore per una presentazione prodotta, testi alternativi per grafici e immagini, controllo registrato su un file prodotto, leggibilità in proiezione solo come controllo con resoconto incollato, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità, di standard per le slide, di misure date per ufficiali e di identità non autorizzate. Non apre i file, non valuta la qualità delle slide e non sostituisce le prove in sala né i controlli di accessibilità.

## Fonti di partenza
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)
- [Designers Italia, identità](https://designers.italia.it/design-system/fondamenti/identita/)

Le pagine si citano come punto di partenza e sono scritte per il web: usate per le slide sono un adattamento, e si leggono come fonte solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
