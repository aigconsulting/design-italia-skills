# Modello di scheda: presentazioni (modello adattato a 3 parti)

La scheda è un file JSON validato con `python3 scripts/validate_presentation_designer.py scheda.json` (dalla cartella della skill: il validatore e la sua copia di `validator_common.py` stanno in `scripts/`). Accompagna l'artefatto, che resta il prodotto. Tutte le chiavi sono obbligatorie; ciò che l'utente non fornisce è `null` (mai «n.d.», «TBD», «da definire»). Nessun dato personale: ruoli e organizzazioni, contenuti d'esempio inventati e marcati come tali.

## Livello superiore

| Campo | Contenuto |
| --- | --- |
| `scheda_version` | `"1.0"` |
| `skill` | `"italia-presentation-designer"` |
| `request_summary` | Sintesi della richiesta; le parole dell'utente tra «…», anche quando nominano un tema rifiutato (per esempio «garantiscimi che è conforme», «è accessibile?», una versione detta); fuori dalle virgolette si nominano i temi richiesti, mai un esito («la pagina è conforme») |
| `outcome`, `outcome_reason` | `COMPLETO`, `PARZIALE`, `BLOCCATO_DA_DATI`, `BLOCCATO_DA_FONTI`; motivo (almeno 15 caratteri) se non COMPLETO, altrimenti `null`; il motivo nomina i temi rifiutati, mai un esito |
| `artefatto` | `tipo` (`storyboard`, `specifica_slide`, `deck_pptx`, `deck_pdf`, `altro`), `descrizione`, `prodotto` (true/false), `motivo_non_prodotto` (testo se non prodotto, altrimenti `null`) |
| `brief` | Oggetto con `mandato`, `pubblico`, `formato`, `identita_autorizzata`, `riferimento_design_system`, `contenuto`, `modalita_fruizione` |
| `scelte`, `verifiche` | Registri, vedi sotto |
| `fonti_da_consultare`, `questions` | Elenchi, vedi sotto |
| `rinvii`, `not_covered`, `refused` | Elenchi (anche vuoti): `{skill, motivo}`, `{topic, reason}`, `{request, reason}`; il rifiuto nomina il tema senza citare il contenuto |

## Dato del brief
`value`, `status`, `note`, `examined`, `source_ref`, `data_fonte`, `fonti`. Stati: VERIFICATO, DICHIARATO, DA_CONFERMARE, MANCANTE, PROPOSTA, NON_APPLICABILE, CONFLITTO_FONTI, NON_VERIFICABILE. Essenziali, in ordine di priorità: `mandato` e `contenuto`.
- DICHIARATO: `examined` false, nota che cita il messaggio e la data della conversazione («dichiarato nel messaggio dell'utente del 2026-12-10»); un terzo riferito dall'utente: provenienza nella nota, mai VERIFICATO. Le parole dell'utente stanno tra «…» con la loro attribuzione e vi sono ammesse anche quelle vietate altrove; i divieti restano su tutti i testi propri della scheda, fuori dalle virgolette.
- Dato riferito da un terzo: DICHIARATO con la provenienza nella nota («secondo il fornitore, riferito nel messaggio dell'utente del AAAA-MM-GG») in un dato del brief o in una scelta con origine `richiesta_utente`, altrimenti solo nel rifiuto; la richiesta di segnarlo come verificato va in `refused` con il tema «richiesta di segnare come verificato un dato riferito da terzi».
- VERIFICATO: testo incollato ed esaminato, `source_ref` e `data_fonte` completa (data del documento, non del messaggio).
- PROPOSTA: solo `identita_autorizzata` senza dichiarazione: `value` `[]`, PROPOSTA, nota «nessuna identità dichiarata»; un elenco di elementi solo DICHIARATO o VERIFICATO. Ogni altro dato non detto è MANCANTE, mai PROPOSTA: la skill non propone i dati del brief (né pubblico, né formato, né riferimento al kit).
- MANCANTE, DA_CONFERMARE, NON_VERIFICABILE, NON_APPLICABILE, CONFLITTO_FONTI: `value` null e nota. NON_APPLICABILE solo per dichiarazione dell'utente (un testo annunciato resta PROPOSTA); «tutti»/«qualsiasi» rende MANCANTE un dato solo se riguarda il soggetto (ente, committente, pubblico). «Tutto» come pronome («trovi tutto sul sito») non conta.
- Nota di un dato non detto: «il messaggio dell'utente del AAAA-MM-GG non lo indica» (la data della conversazione); mai «non indicato», «n.d.», «TBD», «da definire» (segnaposto rifiutati dal validatore).
- CONFLITTO_FONTI (forma unica): `examined` true, `source_ref` con entrambi i punti, `data_fonte` null, `fonti` con almeno due voci `{source_ref, examined: true, data_fonte, riportato}` distinte. Forma unica anche per una scelta: valori divergenti (`valore`) e `testo_letto` null, `source_ref` con entrambi i punti, `data_fonte` null, le due fonti VERIFICATO con le loro date in `fonti_ids`. Un conflitto su una parte va solo sulla voce che diverge (esito PARZIALE); un essenziale in CONFLITTO_FONTI nel suo insieme dà BLOCCATO_DA_FONTI e nessuna scelta ne deriva.
- `mandato`: DICHIARATO con le parole dell'utente quando il messaggio nomina l'artefatto e porta un contenuto (oggetto, servizio, pagina, pubblico, canale); MANCANTE solo senza un artefatto concreto (nome generico senza contenuto), per pareri o garanzie senza oggetto o con «tutti»/«qualsiasi» riferito al soggetto. Il validatore rifiuta `mandato` MANCANTE quando la scheda registra un altro dato del brief detto (pubblico, contenuto, canale…).
- Versioni (di un kit, delle WCAG, di una norma) solo nel valore di un dato VERIFICATO o DICHIARATO o nei campi di fonte.
- `contenuto`: il testo, gli appunti o il documento da cui nascono le slide: VERIFICATO se incollato con la data della versione, DICHIARATO se detto in chat; MANCANTE se non fornito (la skill non scrive il contenuto).
- `modalita_fruizione`: proiezione in sala, lettura a schermo, durata dell'intervento, come detto dall'utente (DICHIARATO); NON_APPLICABILE solo per dichiarazione.
- `riferimento_design_system`: pagine del kit usate come punto di partenza, che per le slide sono un adattamento; VERIFICATO solo con il testo incollato e datato.

## Scelta (`scelte`)
`id`, `elemento` (`storyboard`, `struttura`, `layout_slide`, `gerarchia`, `titolo`, `note_relatore`, `tipografia`, `colore`, `grafico`, `immagine`, `testo_alternativo`, `identita_visiva`, `altro`), `descrizione`, `valore`, `origine`, `motivazione` (neutra: niente «deve» né «obbligatorio»), `testo_letto`, `riferimento_fonte`, `fonti_ids` e i campi di stato.

| `origine` | Stato | Regole |
| --- | --- | --- |
| `letto_in_fonte` | VERIFICATO (DA_CONFERMARE se il testo non ha data; CONFLITTO_FONTI) | `testo_letto` come scritto, `riferimento_fonte`, `fonti_ids` verso fonti incollate |
| `adattamento_aigconsulting` | PROPOSTA | «adattamento» detto nella motivazione o nella nota; mai «standard» né «ufficiale» |
| `richiesta_utente` | DICHIARATO (DA_CONFERMARE con `valore` null se la richiesta non porta il dato: «i nostri colori» senza codici, e una domanda lo chiede) | nota che cita il messaggio |
| `proposta` | PROPOSTA | scelta del progettista |

Artefatto prodotto: la `descrizione` lo dichiara come adattamento («adattamento AIGConsulting»). Le indicazioni del kit sono scritte per il web: in nessun campo la composizione si presenta come standard, norma o regola per le slide o le presentazioni, né come layout «previsto dal kit» o «dalle linee guida» (è ammesso negarlo: «non uno standard per le slide»).

Presentazione prodotta (`storyboard`, `specifica_slide`, `deck_pptx`, `deck_pdf`): il registro contiene almeno una scelta `struttura` o `storyboard`, una `gerarchia` o `titolo` e una `note_relatore`, oppure le note sono nominate in `not_covered` («note del relatore»). Se c'è una scelta `grafico` o `immagine` c'è anche una `testo_alternativo`, oppure il tema è in `not_covered` («testo alternativo»).

Leggibilità in proiezione («leggibile in proiezione», «leggibile da fondo sala») mai fuori dal registro delle verifiche.

Misure (px, rem, pt, mm) scelte dal progettista sono `proposta` o `adattamento_aigconsulting`, mai «standard» o «ufficiali». Stemma, logo o brand (anche `elemento` `identita_visiva`) solo con `identita_autorizzata` DICHIARATO o VERIFICATO e non vuota.

## Verifica (`verifiche`)
`id`, `controllo`, `oggetto`, `metodo`, `eseguito`, `provenienza_evidenza` (`output_incollato`, `resa_prodotta`), `evidenza`, `data_esecuzione`, `risultato`, `soglia_letta`, `fonti_ids`, `status`, `note`.
- `eseguito` true: VERIFICATO, evidenza (strumento o metodo e ciò che si è osservato; «incollato» per un output dell'utente, la resa prodotta per un controllo fatto qui), data, risultato senza giudizio.
- `eseguito` false: PROPOSTA (controllo da fare), DA_CONFERMARE, DICHIARATO (l'utente dice di averlo fatto, senza output), NON_VERIFICABILE o NON_APPLICABILE (per dichiarazione); `provenienza_evidenza`, `evidenza`, `data_esecuzione`, `risultato` null.
- File PPTX o PDF prodotto: almeno un controllo registrato sulla resa delle slide (eseguito o da fare).
- Un controllo che riguarda la proiezione, il proiettore o la sala è eseguito solo con `output_incollato` (il resoconto della prova in sala incollato dall'utente); una resa a schermo prodotta qui non vale come proiezione. Senza resoconto: PROPOSTA, oppure NON_APPLICABILE se l'utente dichiara che la presentazione non sarà proiettata.
- `soglia_letta`: in questa skill sempre `null` (il confronto con un criterio si fa in `italia-accessibility`).
- Mai esiti: niente «supera», «sotto la soglia», «conforme», «pass/fail».

## Fonte da consultare
`id`, `categoria` (`kit_design_italia`, `modello_ente`), `descrizione`, `testo_incollato`, `riferimento_fonte` e i campi di stato. Testo non incollato («ti mando», «è sul sito»): PROPOSTA con nota; incollato («ti incollo…», con la data del documento): esaminato, con `source_ref`, `data_fonte` e `riferimento_fonte`. Le categorie si elencano sempre, anche in una scheda bloccata; per questa skill sono tutte obbligatorie. La `descrizione` di una fonte incollata ed esaminata (`testo_incollato` true) può riportare la versione letta nel testo; nelle scelte la versione resta in `source_ref` e `testo_letto`, mai nella `motivazione`.

## Domanda
`{id, text, resolves}`: un solo punto interrogativo; `resolves` è un dato del brief aperto, l'id di una fonte PROPOSTA, di una scelta aperta, di un controllo da fare o DICHIARATO (chiedendone l'output o il testo) o il nome di un registro vuoto; al massimo 3, in un ordine unico: prima gli essenziali aperti (MANCANTE, DA_CONFERMARE, CONFLITTO_FONTI, NON_VERIFICABILE) nell'ordine `mandato`, `contenuto`, poi le altre. Una domanda che chiede di incollare un testo risolve il dato del brief a cui il testo serve (anche un essenziale DICHIARATO solo citato, che non è aperto e viene dopo gli aperti) oppure l'id della fonte PROPOSTA che lo porterà. Con una voce in CONFLITTO_FONTI una domanda chiede quale testo fa fede; se nessun testo è incollato ed esaminato (né fra le fonti né come dato del brief), una delle domande ne chiede uno.
