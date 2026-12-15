---
name: italia-document-designer
description: Impaginare documenti per servizi pubblici (relazioni, moduli, guide, manuali) come adattamento editoriale dichiarato ispirato a Designers Italia, con struttura a titoli nativi, ordine di lettura, tabelle con intestazioni e testi alternativi, con il documento o la sua specifica come artefatto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; la resa PDF o DOCX conta come controllata solo se prodotta qui o incollata con evidenza, nessuna dichiarazione di PDF accessibile o PDF/UA senza l'output incollato di uno strumento, nessun giudizio di conformità.
---

# Documenti: struttura, impaginazione e resa

## Obiettivo
Produrre l'**artefatto** richiesto (specifica o struttura del documento, file DOCX o PDF) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_document_designer.py`:
1. `brief`: il mandato, il contenuto da impaginare e lo strumento con cui si produce la resa, ciascuno con il suo stato;
2. `scelte`: struttura, titoli, ordine di lettura, tabelle, immagini e testi alternativi, stili, impaginazione e metadati con la loro **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sul documento (livelli dei titoli e ordine di lettura nel file, corrispondenza con il testo fornito, resa delle pagine), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede di impaginare, strutturare o produrre un documento da leggere o stampare (relazione, modulo, guida, manuale, rapporto). Le indicazioni di Designers Italia sono pensate per il web: applicate a un documento sono un **adattamento editoriale dichiarato**, non uno standard ufficiale per i documenti.

## Cosa non fa
- Non presenta l'impaginazione come standard di Designers Italia per i documenti né come prescrizione «.italia»: è un adattamento AIGConsulting o, se l'ente incolla le sue linee editoriali, una scelta letta in quel testo.
- Non scrive né cambia il contenuto del documento: impagina il testo fornito; se il testo manca, lo chiede.
- Non dichiara un PDF «accessibile», «PDF/UA» o conforme: «PDF/UA» compare solo come nome di un controllo o nell'output di uno strumento incollato dall'utente; i controlli di accessibilità si registrano e si rinviano a `italia-accessibility`.
- Non dà per controllata la resa (pagine, esportazione, file) se il file non è stato prodotto e osservato qui o se l'utente non ne incolla l'esito.
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO e non presenta il documento come prodotto ufficiale di Designers Italia o di una PA.
- Non inserisce dati personali reali: nomi, recapiti ed esempi nel documento sono inventati e marcati, o ruoli.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo («l'ufficio dice che il modello va bene») è DICHIARATO con la provenienza, mai VERIFICATO.

In ordine di priorità, e che cosa basta:
1. `mandato`: quale documento produrre e per quale servizio; basta una frase («la guida per le famiglie sulla mensa scolastica»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («un modello per qualsiasi ente»); «tutte le sezioni della guida» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `contenuto`: il testo o i materiali da impaginare; basta il testo incollato («ti incollo il testo della guida, approvato il 28 novembre 2026»: VERIFICATO con la data) o detto in chat (DICHIARATO). Senza contenuto la skill non impagina: MANCANTE.

Altri dati del brief: `pubblico`; `formato` (tipo di documento, pagine, DOCX o PDF, stampa o schermo); `strumento_resa` (Word, LibreOffice, un generatore usato qui: DICHIARATO se detto; NON_APPLICABILE solo per dichiarazione, ad esempio se si chiede solo la specifica); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (pagine del kit usate come punto di partenza, con data: VERIFICATO solo con il testo incollato; NON_APPLICABILE solo per dichiarazione).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo le linee editoriali, aggiornate il 5 ottobre 2026»); «è nella intranet», «ti mando il modello» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE con nota.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia` (pagine del kit, ad esempio tipografia, da adattare), `linee_editoriali_ente` (linee editoriali o modello dei documenti dell'ente). NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Produrre l'artefatto e registrare in `scelte` le decisioni (`struttura`, `titoli`, `ordine_lettura`, `tabella`, `immagine`, `testo_alternativo`, `stile_paragrafo`, `impaginazione`, `tipografia`, `colore`, `metadati`, `identita_visiva`, `altro`). Un documento prodotto registra almeno i `titoli` (come stili nativi del formato, non testo ingrandito) e l'`ordine_lettura`; ogni `tabella` dice le sue intestazioni; ogni `immagine` ha il suo `testo_alternativo` (o il tema è in `not_covered`). Margini, corpo e interlinea scelti qui sono `proposta` o `adattamento_aigconsulting`, mai regole. La descrizione dell'artefatto prodotto lo dichiara come adattamento editoriale.
4. Registrare in `verifiche` i controlli: per un file DOCX o PDF prodotto almeno uno (livelli dei titoli letti nel file, ordine dei paragrafi, pagine rese e osservate). L'evidenza di un controllo sul file prodotto nomina il file e dice che è stato generato qui («file guida-mensa.docx generato qui e riaperto con uno script: elenco degli stili»); «file riaperto con uno script» da solo non basta. Una domanda che chiede l'output di un controllo fatto da altri non dà la resa per controllata. Un controllo con uno strumento sui PDF è eseguito solo con il suo output incollato; un controllo che l'utente dice di aver fatto senza incollarlo è DICHIARATO con `eseguito` false. Contrasti e controlli di accessibilità: rinvio a `italia-accessibility`.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `contenuto`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Quale documento serve e per quale servizio?» (`resolves`: `mandato`)
   - Domanda: «Puoi incollare il testo del documento, con la data della versione?» (`resolves`: `contenuto`)
   - Domanda: «Puoi incollare le linee editoriali dell'ente, con la data di aggiornamento?» (`resolves`: `f2`)
6. Compilare con il [modello](references/document-designer-template.md) (esempio con valori inventati: [example-document-designer.json](references/example-document-designer.json)) e validare dalla cartella della skill con `python3 scripts/validate_document_designer.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (specifica `sezione | elemento | scelta | origine`, struttura del documento o file DOCX o PDF) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con le origini delle scelte (letto nelle linee dell'ente, adattamento, proposta) e i controlli da fare sulla resa.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE.

CONFLITTO_FONTI (forma unica): due testi incollati dicono cose diverse (due edizioni delle linee editoriali); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `contenuto` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti, scelte in conflitto o da confermare, controlli da fare, fonti non incollate, artefatto non prodotto, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. Le scelte `proposta` non impediscono COMPLETO. COMPLETO significa scheda chiusa con evidenze datate: **non** che il documento sia accessibile o conforme.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- giudizio di conformità del documento
- dichiarazione di PDF accessibile o PDF/UA senza output di uno strumento
- impaginazione presentata come standard ufficiale per i documenti
- presentazione del documento come prodotto ufficiale di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- uso di loghi o brand di terzi senza identità autorizzata dichiarata
- resa del documento data per controllata senza file prodotto o output
- riscrittura del contenuto fuori dal mandato grafico
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: registro dei controlli di accessibilità `italia-accessibility`; testi e linguaggio `italia-content-design`; grafici nel documento `italia-data-visualization`; schemi e infografiche `italia-infographic-designer`; colori e tipografia del sistema `italia-design-system`; slide tratte dal documento `italia-presentation-designer`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, artefatto dichiarato come adattamento editoriale, titoli nativi e ordine di lettura per un documento prodotto, intestazioni delle tabelle, testi alternativi delle immagini, controllo registrato su un file prodotto, resa data per controllata fuori dal registro, «PDF/UA» solo come nome di un controllo o nell'output incollato, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di formule di conformità, di standard per i documenti, di misure date per ufficiali e di identità non autorizzate. Non apre i file, non valuta la qualità dell'impaginazione e non sostituisce i controlli di accessibilità né gli strumenti di verifica dei PDF.

## Fonti di partenza
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)
- [Designers Italia, tipografia](https://designers.italia.it/design-system/fondamenti/tipografia/)

Le pagine si citano come punto di partenza e sono scritte per il web: usate per un documento sono un adattamento, e si leggono come fonte solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
