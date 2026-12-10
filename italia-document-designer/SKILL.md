---
name: italia-document-designer
description: Impagina documenti, report, manuali e PDF con adattamento editoriale .italia.
---

# italia-document-designer

## Scopo
Impagina documenti, report, manuali e PDF con adattamento editoriale .italia.

## Input
Mandato, pubblico, contenuto o artefatto, formato, vincoli tecnici, identità autorizzata, fonti e versione disponibile. Se mancano dati essenziali, dichiarare ipotesi o limiti.

## Procedura
Conserva testo e significato se il mandato è grafico. Definisci formato pagina, margini, stili nativi, copertina sobria, indice se utile, intestazioni e numerazione. Alterna testo, tabelle, diagrammi e callout solo per funzione. Usa gerarchia stabile, controlla righe orfane, tabelle multipagina, contrasto, testo selezionabile, ordine di lettura e metadati. Esporta e ispeziona tutte le pagine; non inventare conformità PDF/UA.

## Specifica editoriale operativa (adattamento AIGConsulting)
- Definire una scheda di stile prima della generazione: formato, margini, griglia, font disponibili, palette semantica, stili nativi, numerazione e trattamento delle fonti. Per A4 usare come punto di partenza margini 20–25 mm, corpo 11–12 pt, interlinea 1,2–1,4, titoli 18–24 pt e didascalie 9–10 pt; adattare a pubblico, font e leggibilità. Non presentare questi valori come prescrizioni .italia.
- Scegliere una composizione per funzione: copertina tipografica con titolo e sottotitolo, sintesi iniziale con messaggi chiave, capitolo narrativo, scheda comparativa, pagina dati, diagramma di processo, appendice. Non trasformare sistematicamente paragrafi in riquadri.
- Usare una griglia a colonna principale per testo lungo; due colonne solo per blocchi brevi e indipendenti; mantenere ordine di lettura. Allineare elementi, titoli, figure e didascalie alla stessa griglia.
- Per una relazione tecnica usare copertina con titolo dominante e metadati essenziali, sommario navigabile se necessario, sezioni numerate, tabelle native con intestazioni ripetute e fonti prossime ai dati. Evitare pagine semivuote generate da interruzioni arbitrarie.
- Scegliere grafici e infografiche per spiegare relazioni reali; incaricare italia-infographic-designer o italia-data-visualization quando pertinente. Preferire elementi vettoriali o nativi e conservare alternative testuali.
- Word/Docs: usare stili di paragrafo e tabelle native; PDF: conservare testo, link e struttura quando supportati. Non rasterizzare pagine testuali. Se il formato non supporta una funzione, dichiarare la limitazione.
- Prima della consegna renderizzare ogni pagina alla dimensione prevista; verificare sovrapposizioni, testo tagliato, leggibilità, interruzioni, numerazione, consistenza delle figure e assenza di contenuti modificati fuori mandato. Correggere e renderizzare nuovamente le pagine interessate. Registrare pagine controllate e limiti.

## Caso di prova
Brief: relazione tecnica di 5 pagine su un investimento produttivo, con testo e dati forniti. Atteso: copertina distinta, sintesi, relazione, quadro economico nativo e diagramma del processo, con fonti. Fallisce se tutte le pagine hanno la stessa composizione, se una tabella è tagliata o se vengono inventati valori. La sola descrizione del layout non costituisce test funzionale.

## Output
Documento modificabile, PDF se richiesto, specifica stili e rapporto di verifica visiva.

## Esempio
Manuale formativo A4: copertina tipografica, sezioni numerate, schema di processo, esempi e fonti.

## Fonti
- https://designers.italia.it/design-system/fondamenti/tipografia/
- https://designers.italia.it/design-system/fondamenti/

Consultare la versione applicabile prima dell'uso. Le estensioni per materiali editoriali o interazioni non documentate sono adattamenti AIGConsulting, non standard ufficiali.

## Controlli
- Verificare che ogni scelta sia coerente con mandato, formato, pubblico e fonte applicabile.
- Distinguere verificato, ipotesi, proposta e non verificato; riportare evidenze e limiti.
- Non dichiarare conformità, test o rendering non effettuati; non modificare fonti, brand o contenuti fuori mandato.
