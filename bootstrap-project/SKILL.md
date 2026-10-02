---
name: bootstrap-project
description: "Prepara ou atualiza a base documental de projetos novos ou existentes para colaboração humano e IA: AGENTS.md, vault Markdown/Obsidian, decisões, features e contexto persistente. Use ao inicializar a organização de um projeto ou pedir AI PROJECT WORKSPACE; a stack e a arquitetura pertencem ao projeto."
---

# AI PROJECT WORKSPACE

Produza uma base de conhecimento e um caminho de trabalho que outro agente possa continuar sem o histórico da conversa. Adapte a estrutura ao repositório; não copie arquitetura, domínio, infraestrutura, nomes de times, caminhos locais ou gates de um projeto anterior.

## Entrada e modos

Use `$bootstrap-project` e o pedido em linguagem natural. "Analise/proponha" usa **inspect/plan** sem escrita no projeto. "Crie/prepare/inicialize/atualize" autoriza **apply** para a organização local solicitada: apresente o escopo na conversa e continue sem pedir a mesma autorização. "Verifique" usa **check**. A instalação desta skill global não autoriza aplicá-la automaticamente no repositório aberto.

## Fluxo

1. Leia as instruções aplicáveis ao repositório e confira mudanças existentes. Faça inventário de README, documentação, vault, decisões, planos, skills, agentes, scripts e integrações. O helper `scripts/workspace.py inspect --root <repo>` lista evidências sem abrir segredos nem executar o código. É um inventário heurístico: confirme caminhos e fontes no repositório.
2. Entenda propósito, estágio do projeto e fontes de verdade. Diferencie fatos observados, decisões registradas, propostas e desconhecidos. Identifique a stack pelos manifests apenas para contextualização. Não transforme framework detectado em escolha arquitetural, nem crie justificativas retroativas.
3. Reutilize a raiz documental existente. Em projetos novos, prefira `docs/` se não houver escolha do usuário. Leia [references/workspace-model.md](references/workspace-model.md) para selecionar Core e módulos opcionais. Não leia a documentação inteira por precaução. Em requisitos incompletos, registre `A definir` e formule a próxima etapa de descoberta.
4. Produza um plano curto: manter, criar, atualizar e conflitos. Pergunte apenas pelas escolhas que realmente impedem avançar (por exemplo, duas raízes igualmente canônicas). Resolva opções reversíveis pela evidência existente e explicite a escolha. Para Linear ou outros serviços, leia [references/integrations.md](references/integrations.md) somente quando selecionados.
5. Configure o helper conforme [references/helper.md](references/helper.md). Execute **plan**, examine cada operação e depois **apply** se a escrita local foi solicitada. O helper cria o núcleo, templates e módulos escolhidos; preserva arquivos desconhecidos e bloqueia modificações em conteúdo gerado alterado por humanos. Personalize documentos com evidências reais após criar o scaffold. Conteúdo já editado é responsabilidade humana: altere-o pelo fluxo normal de revisão, nunca contorne conflitos do helper com sobrescrita ou adoção automática de hashes.
6. Finalize conteúdo: resuma o propósito conhecido, adicione mapa do código e comandos reais quando disponíveis, descreva a arquitetura existente como observação/decisão conforme a evidência, registre lacunas e referências. As pastas opcionais só devem existir com conteúdo ou procedimento útil. Para projeto novo, a arquitetura pode permanecer explicitamente a definir.
7. Execute **check**, confira links, referências e diff. O helper verifica estrutura e links locais; a análise semântica de decisões, fatos e fontes continua sendo responsabilidade do agente. Corrija problemas gerados pelo bootstrap e relate limitações existentes. Não execute testes do produto por mera criação de documentação; verifique comandos apenas se necessário para sustentar uma afirmação.
8. Entregue os caminhos, a ordem de entrada e exemplos para continuar: definir produto/requisitos, decidir arquitetura, documentar a primeira feature ou executar uma issue. Registre a execução relevante conforme as regras do projeto.

## Invariantes

- Uma fonte por tipo de informação: documentação explica o sistema; tracker explica trabalho pendente; decisões preservam escolhas; planos explicam execução; handoffs registram retomada; história guarda evidências.
- `AGENTS.md` é entrada curta e contrato de trabalho. Referencie detalhes em vez de duplicá-los. Preserve instruções locais; não gere outro arquivo de orientação concorrente.
- Conhecimento é acessível por filesystem/Git. Obsidian é opcional; não instalar plugins nem substituir configurações humanas.
- Decisão aceita não significa implementada. Código evidencia comportamento atual, mas não revoga ADR: divergências exigem investigação e registro.
- Um tracker deve ser escolhido para tarefas. Não presumir Linear nem copiar seu backlog inteiro em Markdown. Se nenhum tracker foi escolhido, uma seção curta de trabalho local no contexto é suficiente até definir a ferramenta.
- Arquivos/templates de decisões nunca representam decisões já tomadas. Não gerar ADRs aceitas, features implementadas, deploys ou validações inexistentes.
- O helper não remove arquivos, migra diretórios, executa Git/deploy, instala dependências ou cria recursos externos. Tais ações exigem escopo próprio, e a documentação deve distinguir configurado, proposto e pendente.
- Reexecução deve preservar personalizações e apontar conflitos. Nunca resolver divergências entre fontes copiando estados antigos automaticamente.

## Recursos

- [Modelo e documentos](references/workspace-model.md): fontes, conteúdo mínimo, arquitetura e memória.
- [Helper e idempotência](references/helper.md): configuração, comandos, limites e conflitos.
- [Integrações opcionais](references/integrations.md): Linear e adaptadores de agentes.
- `assets/templates/`: modelos usados pelo helper; copie/adapte somente os pertinentes.

Responda no idioma do usuário; o helper oferece textos iniciais em pt-BR. Adapte o idioma dos documentos quando solicitado.
