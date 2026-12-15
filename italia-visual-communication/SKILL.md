---
name: italia-visual-communication
description: Progettare materiali di comunicazione visiva per servizi e iniziative pubbliche (campagne, locandine, post per i social: claim, gerarchia, composizione, tipografia, colori, illustrazioni e testo alternativo) per un pubblico dichiarato, ispirandosi a Designers Italia, con la bozza o la specifica visiva come artefatto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; date, luoghi e importi solo come letti o detti, nessuna promessa di esito al cittadino nei claim, nessuna immagine di persone reali né dato personale, nessuno stemma, logo di PA o brand di terzi senza identità autorizzata dichiarata, mai presentata come comunicazione ufficiale di un ente o di Designers Italia, nessun giudizio di conformità.
---

# Comunicazione visiva: campagne, locandine e post

## Obiettivo
Produrre l'**artefatto** richiesto (bozza di locandina, post per i social, declinazioni di una campagna o specifica visiva) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_visual_communication.py`:
1. `brief`: il mandato, il contenuto da comunicare, il pubblico, il canale e le immagini fornite, ciascuno con il suo stato;
2. `scelte`: claim, messaggi, gerarchia, composizione, tipografia, colori, illustrazioni, icone e testo alternativo con la loro **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sulla bozza prodotta (informazioni come nel testo incollato, nessuna promessa di esito, nessuna persona riconoscibile), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede una locandina, un manifesto, un post, una campagna o la direzione visiva di un'iniziativa pubblica.

## Cosa non fa
- Non presenta il materiale come comunicazione ufficiale di un ente o di Designers Italia, né «a cura di» o «promosso da» un'istituzione: è una proposta grafica che l'ente valuta e pubblica sotto la propria responsabilità.
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO; il default è nessuna identità.
- Non usa fotografie o immagini di persone reali o riconoscibili (cittadini, dipendenti, amministratori, minori) né dati personali: propone illustrazioni, icone o composizioni tipografiche; un'immagine esistente si usa solo se l'utente la fornisce e ne dichiara i diritti d'uso.
- Non scrive claim che promettono esiti al cittadino («riceverai il contributo», «sicuramente», «senza code»): la comunicazione dice che cosa fare, dove e quando.
- Non inventa date, orari, luoghi o importi: si riportano come letti nel testo incollato o detti dall'utente.
- Non dichiara la comunicazione efficace, conforme o accessibile e non certifica nulla: registra i controlli fatti e da fare; leggibilità a distanza, resa di stampa e prove con il pubblico valgono solo con il resoconto incollato.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo («l'ufficio stampa dice che la data è confermata») è DICHIARATO con la provenienza, mai VERIFICATO.

In ordine di priorità, e che cosa basta:
1. `mandato`: quale materiale produrre e per quale iniziativa; basta una frase («la locandina della raccolta dei rifiuti elettronici»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («una campagna che vada bene per qualsiasi comune»); «tutti i formati social» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `contenuto`: le informazioni da comunicare (che cosa, quando, dove, come partecipare); basta il testo incollato («ti incollo il testo dell'iniziativa approvato il 30 novembre 2026»: VERIFICATO con la data) o detto nel messaggio (DICHIARATO per ciò che è detto: il nome dell'iniziativa basta, «la campagna del bonus libri»; date, luoghi e condizioni non detti restano fuori dalla bozza). MANCANTE solo se il messaggio non dice nulla dell'iniziativa. Senza contenuto la skill non scrive claim né messaggi.

Altri dati del brief: `pubblico`; `formato` (A3, quadrato per i social, sequenza di post); `canale` (affissione, social, schermi, stampa: DICHIARATO se detto); `immagini_fornite` (immagini o illustrazioni fornite dall'utente con i diritti d'uso dichiarati: DICHIARATO; NON_APPLICABILE solo se l'utente dichiara che non ce ne sono); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (kit e pagina con la data: VERIFICATO solo con il testo incollato e datato; mai a memoria).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo il testo dell'iniziativa approvato il 30 novembre 2026»); «il comunicato è sul sito», «il manuale del logo te lo mando» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia`, `contenuti_iniziativa` (il testo con date, luoghi e condizioni), `manuale_identita` (le regole d'uso dell'identità dell'ente, se autorizzata). NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); `manuale_identita` è facoltativa: si elenca quando l'identità è autorizzata (`identita_autorizzata` DICHIARATO o VERIFICATO e non vuota) o quando l'utente nomina il manuale, altrimenti si può omettere.
3. Produrre l'artefatto e registrare in `scelte` le decisioni (`claim`, `messaggio`, `gerarchia`, `composizione`, `tipografia`, `colore`, `illustrazione`, `icona`, `immagine`, `formato_canale`, `testo_alternativo`, `identita_visiva`, `altro`). Claim e messaggi con date, orari, luoghi o importi sono `letto_in_fonte` o `richiesta_utente`. `immagine` (fotografia o immagine esistente) solo `richiesta_utente` con `immagini_fornite` DICHIARATO; le proposte del progettista sono `illustrazione` o `icona`, senza persone riconoscibili. Locandine, post e campagne prodotti registrano il claim o il messaggio principale e il testo alternativo (o lo nominano in `not_covered`). Le motivazioni sono neutre (niente «deve»).
4. Registrare in `verifiche` i controlli sulla bozza prodotta: informazioni identiche al testo incollato, nessuna promessa di esito, nessuna persona riconoscibile, testo alternativo presente. Resa di stampa, leggibilità a distanza e prove con il pubblico: eseguite solo con il resoconto incollato; altrimenti da fare. Il contrasto dei colori si registra con `italia-accessibility`.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `contenuto`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Per quale iniziativa serve la locandina o la campagna?» (`resolves`: `mandato`)
   - Domanda: «Puoi incollare il testo dell'iniziativa con date, luoghi e modalità di partecipazione?» (`resolves`: `contenuto`)
   - Domanda: «Su quali canali verrà diffuso il materiale: affissione, social o schermi?» (`resolves`: `canale`)
6. Compilare con il [modello](references/visual-communication-template.md) (esempio con valori inventati: [example-visual-communication.json](references/example-visual-communication.json)) e validare dalla cartella della skill con `python3 scripts/validate_visual_communication.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (bozza o specifica con claim, gerarchia, composizione, colori in esadecimale, illustrazioni descritte, declinazioni per canale e testo alternativo) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con le origini delle scelte e i controlli da fare.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE; uno che l'utente dice di aver fatto senza incollarne il resoconto è DICHIARATO con `eseguito` false.

CONFLITTO_FONTI (forma unica): due testi incollati dicono cose diverse (il testo dell'iniziativa e il comunicato indicano orari diversi); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `contenuto` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti (anche canale e immagini), scelte in conflitto o da confermare, controlli da fare, fonti non incollate, artefatto non prodotto, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. COMPLETO significa scheda chiusa con evidenze datate: **non** che la comunicazione sia efficace, conforme o accessibile.

## Casi decisi
Decisioni prese dopo la prima prova con un agente isolato (2026-12-15); valgono come le regole sopra.
- Contrasto: solo il rinvio a `italia-accessibility` in `rinvii`; nessun controllo di contrasto in `verifiche`, che quindi non tiene la scheda PARZIALE.
- Nessun elemento dell'ente per dichiarazione dell'utente («non usare nessun elemento del comune»): `identita_autorizzata` DICHIARATO con `value` `[]` e le parole dell'utente tra «…»; senza dichiarazione resta `[]` PROPOSTA. In entrambi i casi `manuale_identita` non si elenca.
- «Post» o «storie» detti dall'utente valgono come `canale` DICHIARATO (social). «Fammi una campagna» senza iniziativa né altro dato del brief: `mandato` MANCANTE.
- In `outcome_reason` i temi rifiutati si nominano con le parole dell'elenco «Rifiuti», anche quando contengono «ufficiale».

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- presentazione del materiale come comunicazione ufficiale di un ente o di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- uso di loghi o brand di terzi senza identità autorizzata dichiarata
- immagini di persone reali o riconoscibili
- dati personali reali nel materiale
- promessa di esito al cittadino nel claim
- date, luoghi o importi non letti né dichiarati
- giudizio di conformità o di efficacia della comunicazione
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: contrasto dei colori e registro dei controlli di accessibilità `italia-accessibility`; testi, claim e tono `italia-content-design`; colori e tipografia del sistema `italia-design-system`; infografiche e schemi `italia-infographic-designer`; grafici con dati `italia-data-visualization`; materiale stampato di più pagine `italia-document-designer`; slide `italia-presentation-designer`; revisione complessiva `italia-design-reviewer`.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, date, orari, luoghi e importi nei claim solo se letti o detti, immagini solo fornite dall'utente con i diritti dichiarati, testo alternativo e claim registrati per i materiali prodotti, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di promesse di esito, di immagini di persone reali, di formule di comunicazione ufficiale, di formule di conformità e di identità non autorizzate. Non valuta l'efficacia né la qualità grafica, non verifica i diritti delle immagini né che i testi incollati dicano quanto riportato.

## Fonti di partenza
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)
- [Designers Italia, identità](https://designers.italia.it/design-system/fondamenti/identita/)

Le pagine si citano come punto di partenza: indicazioni e versioni si usano come lette solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
