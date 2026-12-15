---
name: italia-ai-assistant-designer
description: Definire il profilo di un assistente virtuale di un servizio pubblico (nome, ruolo, tono, personalità, perimetro dei temi, limiti, passaggio a un operatore e trasparenza sull'uso di un sistema automatico) per un pubblico dichiarato, ispirandosi a Designers Italia, con il profilo come artefatto e accanto una scheda JSON che registra il brief, l'origine di ogni scelta (letta in un testo incollato, adattamento AIGConsulting, richiesta dell'utente, proposta) e i controlli eseguiti con evidenza; il profilo dichiara sempre che l'assistente è automatico, nessuna capacità o accuratezza garantita, nessuna conformità normativa sull'intelligenza artificiale (rinvio al repo ai-act-skills), flussi e messaggi rinviati a italia-conversational-ui, nessun giudizio di conformità.
---

# Profilo dell'assistente virtuale

## Obiettivo
Produrre l'**artefatto** richiesto (il profilo dell'assistente o la matrice del suo perimetro) e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_ai_assistant_designer.py`:
1. `brief`: il mandato, il pubblico, il perimetro, il canale e il passaggio a un operatore, ciascuno con il suo stato;
2. `scelte`: nome, ruolo, tono, personalità, perimetro, limiti, passaggio all'operatore, dichiarazione di sistema automatico, messaggi e avatar con la loro **origine** (`letto_in_fonte`, `adattamento_aigconsulting`, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. `verifiche`: i controlli sul profilo prodotto (dichiarazione di sistema automatico nel primo messaggio, perimetro coerente con le regole incollate, nessuna capacità garantita), eseguiti con un'evidenza datata, altrimenti controlli da fare.

Attivare quando l'utente chiede di definire chi è l'assistente virtuale di un servizio: nome, ruolo, tono, che cosa fa e che cosa non fa, quando passa a una persona. I flussi di dialogo, i messaggi d'errore e gli stati della chat si progettano poi con `italia-conversational-ui`, che legge questo profilo.

## Cosa non fa
- Non nasconde che l'assistente è un sistema automatico: il profilo lo dichiara sempre, nel primo messaggio e nel ruolo; una richiesta di farlo passare per una persona va in `refused`.
- Non garantisce capacità o accuratezza («risponde sempre», «senza errori», «95 % di risposte corrette»): il profilo descrive i temi e i limiti; il comportamento reale si osserva solo con prove il cui resoconto è incollato.
- Non dichiara la conformità a norme sull'intelligenza artificiale (regolamento europeo, classificazione del rischio, obblighi di legge): il tema si nomina in `not_covered` con il rinvio testuale al repo `ai-act-skills`; la trasparenza qui è una scelta di progetto, non un adempimento.
- Non promette esiti al cittadino né scrive tempi o condizioni del servizio non letti nelle regole incollate o detti dall'utente.
- Non usa il volto di persone reali per l'avatar, né dati personali nei messaggi d'esempio; non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO e non presenta l'assistente come prodotto ufficiale di Designers Italia o di una PA.
- Non progetta flussi di dialogo né messaggi d'errore completi: rinvia a `italia-conversational-ui`.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo («il fornitore dice che il modello non sbaglia») è DICHIARATO con la provenienza, mai VERIFICATO, e non entra nel profilo come capacità.

In ordine di priorità, e che cosa basta:
1. `mandato`: quale assistente e per quale servizio; basta una frase («l'assistente delle domande sulla mensa scolastica»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («un assistente buono per qualsiasi ente»); «tutte le domande sulla mensa» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `pubblico`: chi scrive all'assistente; basta la descrizione dell'utente («le famiglie»). Senza pubblico la skill non sceglie tono e registro.

Altri dati del brief: `formato`; `perimetro` (i temi su cui risponde e quelli esclusi: DICHIARATO se detto, VERIFICATO se letto in un testo incollato; mai «tutte le domande»); `canale` (chat sul sito, app, voce, messaggistica: DICHIARATO se detto); `passaggio_operatore` (chi risponde quando l'assistente non basta: DICHIARATO se detto, MANCANTE se non detto, NON_APPLICABILE solo se l'utente dichiara che non c'è); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (kit e pagina con la data: VERIFICATO solo con il testo incollato e datato; mai a memoria).

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo le regole del servizio aggiornate al 1° settembre 2026»); «le regole sono sul sito», «il capitolato te lo mando» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE.
2. Elencare `fonti_da_consultare` per categoria: `kit_design_italia` (anche la pagina sul profilo di un assistente virtuale, se incollata), `contenuti_servizio` (regole, tempi e condizioni da cui derivano perimetro e limiti). NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Produrre il profilo e registrare in `scelte` le decisioni (`nome`, `ruolo`, `tono`, `personalita`, `perimetro`, `limite`, `passaggio_operatore`, `trasparenza_ai`, `messaggio`, `avatar`, `identita_visiva`, `altro`). Un profilo prodotto registra sempre `trasparenza_ai` con una frase che dice in chiaro che l'assistente è automatico, almeno un `limite` e il `passaggio_operatore` (salvo NON_APPLICABILE per dichiarazione, o nominato in `not_covered`). Tempi del servizio o dell'operatore solo `letto_in_fonte` o `richiesta_utente`. Le motivazioni sono neutre (niente «deve»).
4. Registrare in `verifiche` i controlli sul profilo prodotto: dichiarazione di sistema automatico nel primo messaggio, perimetro e limiti confrontati con le regole incollate, nessuna capacità garantita (la garanzia negata nel nome di un controllo, «nessuna capacità garantita», «assenza di accuratezza garantita», è ammessa; una garanzia affermata no). Prove con utenti o sull'assistente in funzione: eseguite solo con il resoconto incollato; altrimenti da fare.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `pubblico`; poi le altre (testi da incollare, dati non essenziali, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Per quale servizio serve il profilo dell'assistente?» (`resolves`: `mandato`)
   - Domanda: «Chi scriverà all'assistente: famiglie, imprese o personale dell'ente?» (`resolves`: `pubblico`)
   - Domanda: «Su quali temi deve rispondere l'assistente, e quali restano esclusi?» (`resolves`: `perimetro`)
6. Compilare con il [modello](references/ai-assistant-designer-template.md) (esempio con valori inventati: [example-ai-assistant-designer.json](references/example-ai-assistant-designer.json)) e validare dalla cartella della skill con `python3 scripts/validate_ai_assistant_designer.py scheda.json`. Casi di prova: [test-cases.md](references/test-cases.md).

## Output
L'artefatto (profilo con nome, ruolo, tono, personalità, perimetro, limiti, passaggio all'operatore, messaggio di apertura che dichiara l'assistente automatico, eventuale avatar descritto; oppure la matrice del perimetro) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Accanto, una sintesi con le origini delle scelte e i controlli da fare.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE; uno che l'utente dice di aver fatto senza incollarne il resoconto è DICHIARATO con `eseguito` false.

CONFLITTO_FONTI (forma unica): due testi incollati dicono cose diverse (le regole del servizio e il capitolato indicano temi diversi); `valore` e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data e fra le fonti, ciascuno VERIFICATO; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `pubblico` MANCANTE o DA_CONFERMARE; almeno una domanda; artefatto non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti (anche perimetro e operatore), scelte in conflitto o da confermare, controlli da fare, fonti non incollate, artefatto non prodotto, domande, rifiuti o temi non coperti (anche la conformità normativa rinviata ad `ai-act-skills`).
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, artefatto prodotto, nessuna domanda né rifiuto. COMPLETO significa scheda chiusa con evidenze datate: **non** che l'assistente risponda sempre bene né che sia conforme a una norma.

`rinvii` contiene sempre `italia-conversational-ui` (flussi, messaggi d'errore e stati della chat).

## Casi decisi
Decisioni prese dopo la prima prova con un agente isolato (2026-12-15); valgono come le regole sopra.
- Avatar: un avatar chiesto da solo è l'artefatto di tipo `avatar` (illustrazione descritta, mai il volto di una persona reale); dentro un profilo è la scelta `avatar`.
- Operatore assente: l'alternativa che l'utente indica (modulo di contatto, numero dell'ufficio) è la scelta `passaggio_operatore` con quel canale; `passaggio_operatore` NON_APPLICABILE solo se l'utente dichiara che non c'è alcuna alternativa.
- Scheda bloccata: i temi rifiutati si registrano in `refused` anche con esito BLOCCATO_DA_DATI; il tema normativo sull'intelligenza artificiale, quando l'utente lo nomina, va in `not_covered` con il rinvio ad `ai-act-skills` anche se il profilo non è prodotto.
- Il capitolato o le note del fornitore incollati sono una fonte `contenuti_servizio`. «Inventami una mascotte per un chatbot» nomina l'artefatto ma nessun servizio né altro dato del brief: `mandato` MANCANTE.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- assistente presentato come una persona
- capacità o accuratezza garantita
- conformità normativa sull'intelligenza artificiale
- promessa di esito al cittadino nei messaggi
- tempi o condizioni del servizio non letti né dichiarati
- avatar con il volto di una persona reale
- presentazione dell'assistente come prodotto ufficiale di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- richiesta di segnare come verificato un dato riferito da terzi

Il tema della conformità normativa sull'intelligenza artificiale, quando l'utente lo chiede, si nomina anche in `not_covered` con il rinvio testuale al repo `ai-act-skills` (fuori da questo catalogo).

## Rinvii
Solo testo, con il nome in `rinvii`: flussi di dialogo, messaggi d'errore e stati della chat `italia-conversational-ui`; testi delle risposte `italia-content-design`; registro dei controlli di accessibilità della chat `italia-accessibility`; app che ospita l'assistente `italia-app-designer`; revisione complessiva `italia-design-reviewer`. Fuori dal catalogo, solo come testo in `not_covered`: il repo `ai-act-skills` per la conformità al regolamento europeo sull'intelligenza artificiale.

## Limiti
Il validatore controlla forma, coerenza fra stato, origine ed evidenza, dichiarazione di sistema automatico, limiti e passaggio all'operatore registrati per un profilo prodotto, tempi del servizio solo letti o detti, rinvio a `italia-conversational-ui`, rinvio ad `ai-act-skills` in `not_covered` quando il tema normativo è nominato, domande, rinvii, rifiuti ed esito, e in modo euristico l'assenza di capacità garantite, di assistenti presentati come persone, di promesse di esito, di formule normative, di formule di conformità e di identità non autorizzate. Non valuta la qualità del profilo né il comportamento dell'assistente in funzione e non verifica che i testi incollati dicano quanto riportato.

## Fonti di partenza
- [Designers Italia, crea il profilo di un assistente virtuale](https://designers.italia.it/risorse-per-progettare/progettare/contenuti-e-linguaggio/crea-il-profilo-di-un-assistente-virtuale/)
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)

Le pagine si citano come punto di partenza: indicazioni e versioni si usano come lette solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
