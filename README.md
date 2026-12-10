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

## Verifica

`python3 scripts/check_catalog.py` controlla indice, frontmatter e struttura minima; non valida risultati grafici, accessibilità o efficacia agentica.

## Fonti

- [Designers Italia](https://designers.italia.it/)
- [Fondamenti](https://designers.italia.it/design-system/fondamenti/)
- [Visualizzazione dati](https://designers.italia.it/design-system/fondamenti/visualizzazione-dati/)
- [Profilo assistente virtuale](https://designers.italia.it/risorse-per-progettare/progettare/contenuti-e-linguaggio/crea-il-profilo-di-un-assistente-virtuale/)

## Stati ed esiti
Le sigle di stato seguono il [vocabolario comune](https://github.com/aigconsulting/skills-core/blob/main/status-vocabulary.md) (bozza 0.1.0). Controllo: `python3 <skills-core>/scripts/check_status_vocabulary.py .`
