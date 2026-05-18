# Skills

Coleção de skills personalizadas para o Claude Code.

## Skills disponíveis

### [doc-fluxos](./doc-fluxos/SKILL.md)

Documenta fluxos de processos em projetos novos ou legados. Rastreia a cadeia de arquivos do ponto de entrada (tela, controller, job, scheduler, handler, evento) até as camadas finais (serviço, repositório, integração, banco), gerando um `.md` por processo.

**Quando usar:**
- Mapear, documentar, explicar, entender ou rastrear o caminho entre múltiplos arquivos de uma funcionalidade
- "Quero entender o que esse endpoint faz até o banco"
- "Antes de mexer preciso entender o caminho"

**Quando não usar:**
- Escopo de um único arquivo/método (JSDoc, docstring)
- Diagramas de classe UML
- Escrita de testes, refactor, README de projeto ou spec OpenAPI/Swagger

## Estrutura

```
Skills/
└── doc-fluxos/
    ├── SKILL.md          # Definição e instruções da skill
    └── .claude/
        └── settings.local.json
```

## Uso

Skills são invocadas no Claude Code com `/nome-da-skill`. Consulte a documentação de cada skill no seu `SKILL.md`.
