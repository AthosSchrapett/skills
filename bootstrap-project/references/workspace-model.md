# Modelo de conhecimento e trabalho

## Core

| Artefato | Responsabilidade |
|---|---|
| AGENTS.md | Propósito curto, navegação, regras, validação e limites |
| Home.md | Onboarding humano e links centrais |
| MAP.md | Menu enxuto por necessidade do agente |
| Project.md | Propósito, escopo, estágio, fatos e desconhecidos |
| Working-Agreement.md | Como trabalhar, atualizar docs e concluir |
| AI/Context.md | Contexto curto e apontadores para retomada |
| Decisions/Index.md | Local das decisões e seus estados |
| Templates/ | Decisão, feature, plano e execução/handoff |

São responsabilidades, não nomes impostos. Se já existem Home/MOCs, regras ou convenções equivalentes, reutilize-os e ajuste referências. O helper preserva documentos já existentes; quando a taxonomia existente tem nomes diferentes, faça a adaptação pelo agente em vez de criar uma segunda taxonomia com o scaffold.

## Optional

- Product: usuários, problema, objetivos, limites e métricas quando relevantes.
- Features: descrição durável de capacidades, regras e contratos; referência para issues e implementação.
- Architecture: desenho existente ou processo de descoberta/decisão. Inclua restrições, alternativas e tradeoffs com a stack escolhida pelo projeto.
- Domain: vocabulário e invariantes; evite domínio artificial em scripts pequenos.
- Operations: desenvolvimento local, ambientes, deploy, incidentes e recuperação, conforme existirem.
- Plans: propostas de execução para mudanças complexas; tracker conserva status de trabalho.
- Reference: material auxiliar e links externos com origem e data quando relevante.
- Obsidian: configurações compartilháveis mínimas, sem plugins novos. UI/cache local fica ignorado no Git.

Não crie pastas vazias nem catálogos sem função. O pedido de "toda documentação" significa cobertura das necessidades reais do projeto: não exige preencher arquitetura desconhecida ou todas as categorias.

## Memória

Conhecimento permanente vive em produto, features, domínio, arquitetura, operações e convenções. Decisões têm contexto, alternativas, escolha, consequências, estado e referências. Contexto atual informa revisão, objetivo ativo, validações, bloqueios e próxima ação, com links para as fontes. Histórico registra execuções relevantes com evidência; não precisa guardar toda conversa.

Para trabalhos simultâneos, use handoffs por issue/objetivo, referenciados no contexto global. Quando um trabalho termina, promova seus fatos duráveis para a documentação apropriada e deixe a nota como histórico identificado. Datas de validade ou condições de revisão ajudam a evitar que hipóteses temporárias pareçam permanentes.

## Decisões

Tipos: arquitetura, produto e operação. Use um identificador único, contexto, alternativas, decisão, consequências, estado e vínculos. Estados da decisão: proposta, aceita, rejeitada ou substituída. Registre o estado da implementação separadamente. Alteração de escolha relevante exige nova decisão ou substituição explícita; não reescreva o passado silenciosamente.

## Features e planos

Feature permanente: problema, atores, comportamento atual, regras, contratos, exceções, limites, evidência e links ao código. Plano: alteração proposta, passos, dependências, riscos e estratégia de verificação. Issue: unidade de entrega, prioridade, responsável, bloqueios e aceite. Separe atual de alvo; não trate uma spec proposta como comportamento implantado.

## AGENTS.md

Inclua propósito, mapa documental, origem das tarefas, regras de preservação, limites de segurança e ações externas, validação e definição de pronto. Comandos devem ser encontrados no repositório e associados ao diretório correto. Para desconhecidos, indique como descobrir; não invente npm/dotnet/docker nem uma branch de entrega.

Arquitetura detalhada permanece na documentação. Resuma apenas restrições necessárias para trabalhar e a referência das decisões. Instrua leitura sob demanda. Arquivos específicos de agentes devem apontar para o mesmo contrato, sem cópias concorrentes.

## Definição de pronto

Defina por tipo de mudança e por projeto. Documentação pode ser concluída por revisão e links; código precisa das verificações relevantes existentes; produção tem gates próprios quando houver produção. PR aberto, decisão aceita e validação em ambiente são resultados distintos. Não exigir staging/produção de uma entrega que não os utiliza.

## Bootstrap e arquitetura

Organizar workspace -> descobrir propósito/requisitos/restrições -> observar ou definir arquitetura -> registrar decisões -> implementar. A base documental oferece o procedimento e lugares para conhecimento. Nenhum template deve afirmar Clean Architecture, DDD, CQRS, framework, banco ou infraestrutura antes de decisão/evidência no projeto.
