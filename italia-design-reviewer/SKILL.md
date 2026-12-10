---
name: italia-design-reviewer
description: Revisiona qualità grafica, funzionale, editoriale e accessibilità.
---

# italia-design-reviewer

## Scopo
Revisiona qualità grafica, funzionale, editoriale e accessibilità.

## Input
Mandato, pubblico, contenuto o artefatto, formato, vincoli tecnici, identità autorizzata, fonti e versione disponibile. Se mancano dati essenziali, dichiarare ipotesi o limiti.

## Procedura
Fissa versione dell'artefatto, mandato e fonti. Esamina gerarchia, griglia, leggibilità, coerenza token, pertinenza immagini, varietà compositiva, contenuti, interazioni e accessibilità. Per documenti e slide renderizza tutte le pagine; per web verifica stati e viewport. Registra rilievi puntuali con evidenza, gravità interna e correzione proposta; non attribuire conformità ufficiale né modificare senza mandato.

## Protocollo di qualità e gate di verifica (adattamento AIGConsulting)
Registrare per ciascun controllo: identificativo, versione artefatto, pagina/slide/viewport, criterio, evidenza osservata, esito PASS/FAIL/NON_VERIFICABILE/NON_APPLICABILE (NON_VERIFICABILE: controllo non eseguibile in questa revisione, con il motivo), gravità e proposta. Non trasformare preferenze editoriali in obblighi normativi.
- Q01 Integrità: confronto con testo, dati e fonti autorizzati; nessuna alterazione sostanziale non richiesta.
- Q02 Gerarchia: titolo dominante, livelli distinguibili, percorso di lettura coerente; verificare a dimensione reale.
- Q03 Composizione: margini, griglie, allineamenti, spazi e assenza di collisioni o clipping; controllo di tutte le pagine/slide.
- Q04 Varietà: layout coerenti con il contenuto; per deck eterogenei di almeno 6 slide verificare almeno tre famiglie oltre alla copertina oppure motivazione della deroga.
- Q05 Visual: ogni visual ha funzione informativa riconoscibile, fonte e alternativa quando applicabile; nessun dato inventato.
- Q06 Leggibilità: dimensione, densità, contrasto e resa effettiva; verificare con strumenti quando disponibili, non inferire conformità da screenshot.
- Q07 Editabilità: testo, grafici e tabelle nativi se richiesti; verificare il file sorgente e non soltanto l'esportazione.
- Q08 Accessibilità: struttura, ordine di lettura, alternative, semantica, tastiera e focus secondo formato; delegare approfondimenti a italia-accessibility.
- Q09 Coerenza: token, stili, font e brand autorizzati; verificare scostamenti motivati.
- Q10 Resa: render completo, controllo visivo e nuova verifica dopo correzioni; indicare motore, formato, risoluzione e copertura.
Classificare come bloccanti per la consegna qualitativa i difetti che rendono contenuti illeggibili, alterano dati, eliminano informazioni o impediscono un compito essenziale. Non attestare superamento del gate se un controllo applicabile decisivo non è stato eseguito. La review interna non è certificazione o review indipendente.

## Caso di prova
Dato un deck con testo tagliato su slide 4 e copertina stock priva di funzione, riportare due rilievi distinti, evidenze, gravità e correzioni. Non attribuire PASS senza ispezione del render corretto. Per un sito, verificare almeno stati essenziali, viewport e tastiera; per un documento, tutte le pagine.

## Output
Rapporto con perimetro, rilievi, evidenze, correzioni e test non svolti.

## Esempio
Deck con copertina debole e slide ripetitive: indica pagine, causa e layout alternativi.

## Fonti
- https://designers.italia.it/design-system/fondamenti/accessibilita/
- https://designers.italia.it/design-system/fondamenti/

Consultare la versione applicabile prima dell'uso. Le estensioni per materiali editoriali o interazioni non documentate sono adattamenti AIGConsulting, non standard ufficiali.

## Controlli
- Verificare che ogni scelta sia coerente con mandato, formato, pubblico e fonte applicabile.
- Distinguere verificato, ipotesi, proposta e non verificato; riportare evidenze e limiti.
- Non dichiarare conformità, test o rendering non effettuati; non modificare fonti, brand o contenuti fuori mandato.
