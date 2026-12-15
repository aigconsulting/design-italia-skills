---
name: italia-design-orchestrator
description: Comporre le skill di questo catalogo per un prodotto digitale o editoriale di un servizio pubblico (sito, app, documento, slide, infografica, campagna, chat), ispirandosi a Designers Italia, con il piano di composizione come unico artefatto (passi in ordine, skill per nome, che cosa produce ciascun passo, prerequisiti con il loro stato, domande) e accanto una scheda JSON che registra il brief, la motivazione di ogni skill scelta e i controlli eseguiti con evidenza; un passo è pronto solo se i dati essenziali della sua skill sono noti, nessuna skill fuori dal catalogo se non come rinvio testuale, nessun artefatto di design proprio, nessuna promessa di ciò che le skill rifiutano.
---

# Orchestratore: piano di composizione delle skill

## Obiettivo
Produrre il **piano di composizione** e, accanto, la **scheda JSON** del modello a 3 parti, validata con `scripts/validate_design_orchestrator.py`:
1. `brief`: il mandato, il formato (quali prodotti), il pubblico e i materiali forniti, ciascuno con il suo stato;
2. `scelte`: la selezione di ogni skill del piano (`selezione_skill`, con il nome della skill come valore), l'ordine dei passi e il perimetro, con la loro **origine** (`richiesta_utente`, `proposta`, `adattamento_aigconsulting`, `letto_in_fonte`) e una motivazione neutra;
3. `verifiche`: i controlli sul piano prodotto (nomi presenti nel catalogo, prerequisiti uguali ai dati essenziali delle skill), eseguiti con un'evidenza datata, altrimenti controlli da fare.

In più la scheda ha la sezione propria `piano`: i passi in ordine, ciascuno con `skill`, `produce`, `dipende_da`, `prerequisiti` (i dati essenziali di quella skill, con valore e stato) e `pronto`.

Attivare quando l'utente chiede da dove cominciare, quali skill usare o come combinare più prodotti (ad esempio una sezione di sito con una guida e le slide di presentazione).

## Cosa non fa
- Non produce artefatti di design propri (alberature, testi, palette, slide, grafici): li producono le skill dei passi, ciascuna con la sua scheda.
- Non usa skill fuori da questo catalogo: i nomi del piano esistono in `index.json`; altri repo o skill (ad esempio `ai-act-skills` per il regolamento europeo sull'intelligenza artificiale) si nominano solo come testo in `not_covered`.
- Non promette ciò che le skill rifiutano: niente punteggi o revisioni approvate, conclusioni statistiche, assistenti presentati come persone, comunicazione ufficiale di un ente, funzionamento su ogni dispositivo, prove con utenti o dispositivi date per fatte, conformità o certificazioni.
- Non dichiara pronto un passo i cui dati essenziali non sono noti, né li deduce: li chiede.
- Non usa stemma della Repubblica, loghi di PA o brand di terzi senza `identita_autorizzata` DICHIARATO e non presenta il piano come prodotto ufficiale di Designers Italia o di una PA.

## Dati essenziali
Ciò che l'utente non fornisce è `null` con stato MANCANTE, mai PROPOSTA (la skill non propone i dati del brief). La nota di un dato non detto dice da dove manca, con la frase «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire», che il validatore rifiuta come segnaposto. «Tutto» come pronome nelle parole dell'utente («trovi tutto sul sito») non è «tutti»/«qualsiasi» e non rende MANCANTE un dato. Una versione di un kit o di una norma si scrive solo dove è letta (`source_ref`, `testo_letto` e la `descrizione` di una fonte incollata ed esaminata) o detta dall'utente. Un dato riferito da un terzo (fornitore, ufficio, collega) è DICHIARATO con la provenienza nella nota, mai VERIFICATO, dove la scheda ha un campo adatto (un dato del brief o una scelta con origine `richiesta_utente`); se nessun campo è adatto compare solo nel rifiuto. La richiesta di segnarlo come verificato va in `refused` con il tema comune «richiesta di segnare come verificato un dato riferito da terzi». Ciò che riferisce l'utente è DICHIARATO con nota che cita il messaggio e la data della conversazione; ciò che riferisce di un terzo è DICHIARATO con la provenienza, mai VERIFICATO.

In ordine di priorità, e che cosa basta:
1. `mandato`: che cosa realizzare e per quale servizio o ente; basta una frase («la sezione Mensa del portale e la guida per le famiglie»). Una richiesta all'imperativo vale per l'organizzazione dell'utente. MANCANTE solo senza contenuto o se «tutti»/«qualsiasi» riguarda il soggetto («un piano buono per qualsiasi comune»); «tutte le pagine della sezione» non apre il dato.
   Regola del mandato (deterministica): DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (un oggetto, un servizio, una pagina, un pubblico, un canale: «riscrivi la pagina per le famiglie», «il codice del pulsante del modulo di iscrizione»), anche se chiede insieme qualcosa che la skill rifiuta; MANCANTE solo se il messaggio non nomina un artefatto concreto (un nome generico senza alcun contenuto: «mi serve un sito», «fammi un design system»), se chiede pareri o garanzie senza oggetto, o se «tutti»/«qualsiasi» riguarda il soggetto. Con un altro dato del brief detto nel messaggio `mandato` non è MANCANTE (il validatore lo controlla).
2. `formato`: quali prodotti servono (sito, app, documento, slide, infografica, campagna, chat); basta l'elenco dell'utente. Decide quali skill entrano nel piano.

Altri dati del brief: `pubblico`; `materiali_forniti` (testi, dati, bozze già disponibili: VERIFICATO se incollati e datati, DICHIARATO se descritti, NON_APPLICABILE solo se l'utente dichiara che non ce ne sono); `identita_autorizzata` (default `[]` PROPOSTA); `riferimento_design_system` (kit e pagina con la data: VERIFICATO solo con il testo incollato e datato; mai a memoria).

Prerequisiti dei passi: per ogni passo, i dati essenziali della skill (tabella sotto), nello stesso ordine, ciascuno con valore e stato (VERIFICATO solo se incollato e datato, DICHIARATO con la nota che cita il messaggio, altrimenti MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI o NON_VERIFICABILE con valore null). Un passo è `pronto` solo se tutti i suoi prerequisiti sono VERIFICATO o DICHIARATO.

## Skill del catalogo
Come sono oggi (modello adattato a 3 parti): ogni skill produce il suo artefatto e una scheda JSON validata; nessuna dà esiti di conformità, certificazioni o dichiarazioni di accessibilità per l'ente, e nessuna usa stemmi, loghi o brand senza identità autorizzata dichiarata.

| Skill | Che cosa produce | Essenziali (in ordine) | Che cosa rifiuta, oltre ai confini comuni |
| --- | --- | --- | --- |
| `italia-accessibility` | registro dei controlli di accessibilità con evidenze, contrasto calcolato passo per passo | `mandato`, `oggetto_del_controllo` | soglie non incollate, prove con lettori di schermo non eseguite, dichiarazione di accessibilità dell'ente |
| `italia-ai-assistant-designer` | profilo dell'assistente virtuale (nome, ruolo, tono, perimetro, limiti, operatore, trasparenza) | `mandato`, `pubblico` | assistente presentato come persona, capacità garantite, conformità normativa sull'intelligenza artificiale |
| `italia-app-designer` | flussi, schermate, navigazione e stati di un'app | `mandato`, `pubblico` | usabilità dichiarata senza prova, regole di piattaforma non lette, prove su dispositivi non eseguite |
| `italia-content-design` | testi, titoli, microcopy, messaggi di errore, glossari | `mandato`, `pubblico` | comprensibilità garantita, date, importi e requisiti non letti nell'atto, interpretazione giuridica |
| `italia-conversational-ui` | flussi di dialogo, messaggi, errori e passaggio all'operatore | `mandato`, `pubblico` | promesse di esito al cittadino, tempi del servizio non letti, profilo dell'assistente inventato |
| `italia-data-visualization` | grafici, tabelle di dati, codice o specifica del grafico | `mandato`, `dati` | dati inventati, conclusioni statistiche, assi troncati, grafici senza assi, unità o fonte |
| `italia-design-reviewer` | registro dei riscontri (presente, assente, da confermare) rispetto a criteri letti o dichiarati | `artefatto_in_revisione`, `criteri_revisione` | punteggi, giudizi estetici, revisione approvata, criteri inventati |
| `italia-design-system` | tabella dei token (colori, tipografia, spaziatura, griglia, stati) | `mandato`, `formato` | versioni del kit o valori ufficiali a memoria, attestazione di accessibilità della palette |
| `italia-document-designer` | impaginazione di relazioni, moduli, guide (documento o specifica) | `mandato`, `contenuto` | PDF accessibile senza output di uno strumento, resa non controllata, riscrittura del contenuto |
| `italia-infographic-designer` | infografiche, diagrammi, schemi di processo | `mandato`, `dati` | numeri inventati, semplificazioni che cambiano il dato, relazioni causali non scritte, assenza di testo alternativo |
| `italia-presentation-designer` | storyboard e slide con note del relatore | `mandato`, `contenuto` | leggibilità in proiezione non provata, dati o impegni aggiunti, composizione data per standard |
| `italia-responsive-design` | matrice e regole di layout ai diversi schermi | `mandato`, `dispositivi_previsti` | breakpoint dati per ufficiali, rese su dispositivi non eseguite, funzionamento su ogni dispositivo |
| `italia-ui-components` | specifica dei componenti (varianti, stati, etichette, focus) e codice se richiesto | `mandato`, `contesto_uso` | componente «del kit» senza testo datato, codice dichiarato conforme, prove con tastiera non eseguite |
| `italia-visual-communication` | locandine, post e campagne (claim, gerarchia, illustrazioni, testo alternativo) | `mandato`, `contenuto` | comunicazione ufficiale di un ente, immagini di persone reali, claim con promesse di esito |
| `italia-web-designer` | alberatura, flussi, wireframe e specifica di siti e sezioni | `mandato`, `pubblico` | modello di sito imposto, prove su dispositivi o con utenti non eseguite, garanzia di accessibilità |

## Procedura
1. Compilare il `brief`. Un testo è fornito solo se incollato («ti incollo il testo della guida approvato il 28 novembre 2026»); «il capitolato è sul sito», «i dati te li mando» lo citano soltanto. Testo incollato senza data: DA_CONFERMARE.
2. Elencare `fonti_da_consultare` per categoria: `materiali_progetto` (brief, capitolato, testi, dati, bozze). NON_APPLICABILE solo per dichiarazione dell'utente. Le categorie si elencano sempre, anche in una scheda bloccata (PROPOSTA se il testo non è incollato); per questa skill sono tutte obbligatorie.
3. Scegliere le skill dal catalogo (tabella sopra) in base al `formato` e al mandato, e scrivere il `piano`: un passo per skill e prodotto, in ordine (`ordine` 1, 2, 3…), con `produce`, `dipende_da` (passi precedenti di cui usa il prodotto), `prerequisiti` (gli essenziali della skill, nell'ordine della tabella) e `pronto`. Per ogni passo una scelta `selezione_skill` con il nome della skill come valore e la motivazione; l'ordine in una scelta `ordine_passi`. Le motivazioni sono neutre (niente «deve»).
4. Registrare in `verifiche` i controlli sul piano prodotto: nomi presenti nel catalogo, prerequisiti uguali agli essenziali delle SKILL citate.
5. Domande: al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `formato`; poi le altre (testi da incollare, dati non essenziali, prerequisiti aperti dei passi con `resolves` nella forma `p2.dati`, voci aperte). Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e quindi viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà; se nessun testo è incollato ed esaminato, una delle domande ne chiede uno. Esempi che passano il validatore (fra parentesi il `resolves`):
   - Domanda: «Che cosa serve realizzare, e per quale servizio o ente?» (`resolves`: `mandato`)
   - Domanda: «Quali prodotti servono: sito, documento, slide, infografica o campagna?» (`resolves`: `formato`)
   - Domanda: «Puoi incollare la tabella dei dati per il grafico, con la sua data?» (`resolves`: `materiali_forniti`)
6. Compilare con il [modello](references/design-orchestrator-template.md) (esempio con valori inventati: [example-design-orchestrator.json](references/example-design-orchestrator.json)) e validare dalla cartella della skill con `python3 scripts/validate_design_orchestrator.py scheda.json` (nel repo il validatore legge i nomi da `index.json`; installato da solo, dall'elenco del modulo comune). Casi di prova: [test-cases.md](references/test-cases.md).

## Output
Il piano di composizione (tabella dei passi: ordine, skill, che cosa produce, da quali passi dipende, prerequisiti con stato, pronto sì o no; poi le domande) e la scheda JSON con le chiavi, tutte obbligatorie: `scheda_version` ("1.0"), `skill`, `request_summary`, `outcome`, `outcome_reason`, `artefatto`, `brief`, `piano`, `scelte`, `verifiche`, `fonti_da_consultare`, `questions`, `rinvii`, `not_covered`, `refused`. Ogni passo si esegue poi con la sua skill, che compila la propria scheda.

In `request_summary` le parole dell'utente stanno tra «…», anche quando nominano un tema che la skill rifiuta («garantiscimi che è conforme», «è accessibile?»); lo stesso vale per le note DICHIARATO, che attribuiscono la citazione al messaggio. Fuori dalle virgolette valgono i divieti su tutti i testi propri della scheda: si nominano i temi richiesti, mai un esito («la pagina è conforme»).

## Stati ed esiti
Stati del [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md): VERIFICATO, DICHIARATO, DA_CONFERMARE, NON_VERIFICABILE, CONFLITTO_FONTI, PROPOSTA, MANCANTE, NON_APPLICABILE (la skill non usa IPOTESI né DECISIONE_APPROVATA). Un controllo non eseguito è PROPOSTA o DA_CONFERMARE.

CONFLITTO_FONTI (forma unica): due testi incollati dicono cose diverse su un dato del brief o su un prerequisito (il capitolato e la delibera indicano pubblici diversi); per il brief `value` null, `source_ref` con entrambi i punti, `data_fonte` null, i due testi in `fonti` con la loro data; per un prerequisito stato CONFLITTO_FONTI con la nota che nomina i due testi; la skill non sceglie e una domanda chiede quale fa fede. Il conflitto si registra sulla voce che diverge: una scelta (o un dato non essenziale) in CONFLITTO_FONTI dà PARZIALE e l'artefatto si può produrre per il resto, dichiarando la parte esclusa; BLOCCATO_DA_FONTI solo se un dato essenziale nel suo insieme è in conflitto (e allora nessuna scelta ne deriva). Se i testi concordano sul resto, il dato del brief resta VERIFICATO: `source_ref` li nomina con le loro date e `data_fonte` è quella del più recente.

Esito, nell'ordine:
- BLOCCATO_DA_DATI: `mandato` o `formato` MANCANTE o DA_CONFERMARE; almeno una domanda; piano vuoto e non prodotto; nessuna voce PROPOSTA in `scelte` e `verifiche` (le fonti restano elencate per categoria).
- BLOCCATO_DA_FONTI: uno di essi nel suo insieme in CONFLITTO_FONTI (i testi divergono sull'intero dato) o NON_VERIFICABILE; almeno una domanda. Un conflitto su una parte (un anno dei dati, un criterio, un orario, una variante) non blocca: va in CONFLITTO_FONTI solo la scelta interessata, con esito PARZIALE.
- PARZIALE: resta aperto qualcosa: dati del brief non noti, passi non pronti (prerequisiti aperti), controlli da fare, fonti non incollate, domande, rifiuti o temi non coperti.
- COMPLETO: brief noto (ogni dato DICHIARATO o VERIFICATO, oppure NON_APPLICABILE per dichiarazione dell'utente; `identita_autorizzata` al più `[]` PROPOSTA; un dato non detto è MANCANTE e tiene la scheda PARZIALE), ogni passo pronto, ogni fonte VERIFICATO o NON_APPLICABILE, almeno un controllo eseguito e nessuno da fare, piano prodotto, nessuna domanda né rifiuto. COMPLETO significa piano chiuso con i prerequisiti noti: **non** che i prodotti dei passi siano fatti, buoni o conformi.

## Casi decisi
Decisioni prese dopo la prima prova con un agente isolato (2026-12-15); valgono come le regole sopra.
- Più materiali di date diverse: `materiali_forniti` VERIFICATO con `source_ref` che nomina ciascun testo con la sua data e `data_fonte` la più recente; se i testi dicono cose diverse sullo stesso punto, CONFLITTO_FONTI nella forma unica.
- Passi non chiesti: il piano contiene i passi chiesti dall'utente; un passo non chiesto entra solo se un passo chiesto ne dipende (`dipende_da`) e il suo `produce` dice a che cosa serve («testi delle pagine della sezione» per il passo del sito).
- Passo di accessibilità su prodotti non ancora esistenti: `oggetto_del_controllo` DICHIARATO come «il prodotto del passo pN, da incollare quando pronto» con `dipende_da` quel passo; il passo è pronto per il piano e si esegue dopo quello da cui dipende.
- Un termine generico come formato («comunicazione») non dice quali skill servono: `formato` MANCANTE con una domanda. «Partiamo da zero» vale per `materiali_forniti`, non per `riferimento_design_system`.

## Rifiuti
In `refused`, con il nome del tema e mai il contenuto richiesto:
- skill inventate o fuori dal catalogo nel piano
- artefatti di design prodotti dall'orchestratore
- promesse di ciò che le skill del catalogo rifiutano
- passo dichiarato pronto con dati essenziali aperti
- giudizio di conformità del prodotto finale
- presentazione del piano come prodotto ufficiale di Designers Italia
- uso dello stemma della Repubblica senza identità autorizzata dichiarata
- richiesta di segnare come verificato un dato riferito da terzi

## Rinvii
Solo testo, con il nome in `rinvii`: ogni skill del catalogo (tabella sopra) per eseguire il suo passo, in particolare `italia-design-reviewer` per una revisione dei prodotti rispetto a criteri forniti e `italia-accessibility` per il registro dei controlli. Fuori dal catalogo, solo come testo in `not_covered` (ad esempio `ai-act-skills` per il regolamento europeo sull'intelligenza artificiale).

## Limiti
Il validatore controlla forma, coerenza fra stato ed evidenza, piano con passi in ordine, skill presenti nel catalogo, prerequisiti uguali agli essenziali delle skill (secondo la tabella interna del validatore, confrontata dai test con i validatori delle skill), passi pronti solo con prerequisiti noti, una selezione motivata per passo, domande anche sui prerequisiti, rinvii, rifiuti ed esito, e in modo euristico l'assenza di skill fuori catalogo, di promesse di ciò che le skill rifiutano, di formule di conformità e di identità non autorizzate. Non valuta la bontà del piano e non esegue le skill.

## Fonti di partenza
- [Designers Italia, risorse per realizzare](https://designers.italia.it/risorse-per-progettare/realizzare/)
- [Designers Italia, fondamenti del design system](https://designers.italia.it/design-system/fondamenti/)

Le pagine si citano come punto di partenza: indicazioni e versioni si usano come lette solo se l'utente ne incolla il testo con la data. Questo catalogo è indipendente e non è un prodotto ufficiale di Designers Italia.
