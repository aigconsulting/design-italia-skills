# Design Italia Skills

Catalogo indipendente AIGConsulting per siti, applicazioni, documenti, presentazioni e comunicazione visiva ispirato a Designers Italia. Non è un prodotto ufficiale né una certificazione di conformità.

## Catalogo

- [italia-design-orchestrator](italia-design-orchestrator/SKILL.md)
- [italia-design-system](italia-design-system/SKILL.md)
- [italia-web-designer](italia-web-designer/SKILL.md)
- [italia-app-designer](italia-app-designer/SKILL.md)
- [italia-ui-components](italia-ui-components/SKILL.md)
- [italia-document-designer](italia-document-designer/SKILL.md)
- [italia-presentation-designer](italia-presentation-designer/SKILL.md)
- [italia-infographic-designer](italia-infographic-designer/SKILL.md)
- [italia-data-visualization](italia-data-visualization/SKILL.md)
- [italia-visual-communication](italia-visual-communication/SKILL.md)
- [italia-conversational-ui](italia-conversational-ui/SKILL.md)
- [italia-ai-assistant-designer](italia-ai-assistant-designer/SKILL.md)
- [italia-content-design](italia-content-design/SKILL.md)
- [italia-accessibility](italia-accessibility/SKILL.md)
- [italia-responsive-design](italia-responsive-design/SKILL.md)
- [italia-design-reviewer](italia-design-reviewer/SKILL.md)

## Utilizzo

Copiare le cartelle degli skill nella directory supportata dal client, ad esempio `~/.claude/skills/`, `~/.config/opencode/skills/` o `.agents/skills/`. Usare l'orchestratore per combinare competenze; consultare le fonti aggiornate prima dell'uso. Le prescrizioni web non diventano automaticamente standard editoriali. Per documenti e slide usare adattamenti dichiarati e verificare il rendering.

## Modello adattato a 3 parti

Nelle skill pilotate l'artefatto di design (alberatura, wireframe, specifica, testo, codice, tabella dei token, registro dei controlli…) resta il prodotto. Accanto, la skill compila una **scheda JSON** validata da uno script incluso nella skill, con tre parti:

1. **brief**: i dati essenziali (mandato, pubblico, formato, identità autorizzata, riferimento al design system e quelli propri della skill), ciascuno con uno stato del vocabolario comune; ogni skill indica i suoi essenziali in ordine di priorità e che cosa basta per dichiararli;
2. **registro delle scelte**: ogni scelta con la sua origine (`letto_in_fonte` in un testo incollato e datato, `adattamento_aigconsulting` dichiarato come tale, `richiesta_utente`, `proposta`) e una motivazione neutra;
3. **registro delle verifiche**: controlli eseguiti solo con un'evidenza datata (output incollato o resa effettivamente prodotta), altrimenti controlli da fare; mai esiti di conformità.

La scheda riporta anche l'artefatto prodotto (o perché non lo è), le fonti da consultare, al massimo tre domande, rifiuti, temi non coperti, rinvii ad altre skill del catalogo e l'esito (COMPLETO, PARZIALE, BLOCCATO_DA_DATI, BLOCCATO_DA_FONTI) secondo regole deterministiche. COMPLETO vuol dire scheda chiusa con evidenze datate, non conformità.

Una skill può aggiungere una sezione propria: l'orchestratore registra il `piano` di composizione (passi in ordine, skill del catalogo, prerequisiti con il loro stato; un passo è pronto solo se i dati essenziali della sua skill sono noti); la revisione usa il registro delle verifiche come registro dei riscontri (presente, assente, da confermare).

Confini comuni: nessuna formula di conformità o certificazione e nessuna dichiarazione di accessibilità redatta per l'ente; nessuno stemma, logo di PA o brand di terzi senza identità autorizzata dichiarata; versioni del kit, soglie WCAG e misure solo come lette in un testo incollato; nessun dato personale reale negli esempi.

`scripts/show_contrast.py` mostra passo per passo il calcolo del rapporto di contrasto fra due colori esadecimali, senza soglie né giudizi; è copiato nelle skill che lo usano.

## Skill pilotate

- [italia-design-system](italia-design-system/SKILL.md)
- [italia-content-design](italia-content-design/SKILL.md)
- [italia-accessibility](italia-accessibility/SKILL.md)
- [italia-web-designer](italia-web-designer/SKILL.md)
- [italia-app-designer](italia-app-designer/SKILL.md)
- [italia-ui-components](italia-ui-components/SKILL.md)
- [italia-responsive-design](italia-responsive-design/SKILL.md)
- [italia-conversational-ui](italia-conversational-ui/SKILL.md)
- [italia-document-designer](italia-document-designer/SKILL.md)
- [italia-presentation-designer](italia-presentation-designer/SKILL.md)
- [italia-infographic-designer](italia-infographic-designer/SKILL.md)
- [italia-data-visualization](italia-data-visualization/SKILL.md)
- [italia-visual-communication](italia-visual-communication/SKILL.md)
- [italia-ai-assistant-designer](italia-ai-assistant-designer/SKILL.md)
- [italia-design-reviewer](italia-design-reviewer/SKILL.md)
- [italia-design-orchestrator](italia-design-orchestrator/SKILL.md)

Tutte le 16 skill del catalogo sono pilotate; `scripts/check_catalog.py` richiede la forma pilotata per ciascuna.

## Verifica

`python3 scripts/check_catalog.py` controlla indice, frontmatter, sezioni del modello e voci di `index.json` con versione e file; non valida risultati grafici, accessibilità o efficacia agentica. Per ogni skill: `python3 <skill>/scripts/check_skill.py`, `python3 <skill>/scripts/test_<nome>.py`, `python3 scripts/test_validator_common.py`, `python3 scripts/sync_common.py --check` (copie dei moduli comuni), `python3 scripts/check_index.py` (versioni e file del catalogo; `--print-recipe` per ricalcolarle) e il validatore di ogni skill sul proprio esempio, anche da copia isolata. La stessa sequenza gira in CI.

## Fonti

- [Designers Italia](https://designers.italia.it/)
- [Fondamenti](https://designers.italia.it/design-system/fondamenti/)
- [Visualizzazione dati](https://designers.italia.it/design-system/fondamenti/visualizzazione-dati/)
- [Profilo assistente virtuale](https://designers.italia.it/risorse-per-progettare/progettare/contenuti-e-linguaggio/crea-il-profilo-di-un-assistente-virtuale/)

## Stati ed esiti
Le sigle di stato seguono il [vocabolario comune skills-core 0.4.0](https://github.com/aigconsulting/skills-core/blob/63b2779f2b6e09548ee006d0ac3c1d9373be2d90/status-vocabulary.md) (bozza, commit 63b2779). Controllo, anche in CI: `python3 <skills-core>/scripts/check_status_vocabulary.py . --strict`
