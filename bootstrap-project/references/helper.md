# Helper: scaffold preservador

`scripts/workspace.py` usa somente Python 3.10+ e biblioteca padrão. Não instala dependências nem consulta serviços. Se Python não estiver no PATH, use runtime disponível na sessão; não instale um runtime sem necessidade.

## Configuração

Escreva um JSON temporário fora do repositório para definir a aplicação. Exemplo:

```json
{
  "project_name": "Meu Projeto",
  "purpose": "Objetivo conhecido do projeto, conforme o pedido ou README.",
  "docs_root": "docs",
  "modules": ["product", "features", "architecture"],
  "obsidian": true,
  "extend_agents": false,
  "tracker": {
    "provider": "none",
    "status": "não escolhido",
    "team": "",
    "project": "",
    "url": "",
    "labels": [],
    "issue_conventions": ""
  }
}
```

Campos obrigatórios: `project_name`, `docs_root`. Propósito desconhecido fica `A definir com requisitos e usuários.`. Módulos válidos: `product`, `features`, `architecture`, `domain`, `operations`, `plans`, `reference`. Não selecionar categorias sem necessidade. A raiz deve estar dentro do repositório, sem `..`, links simbólicos, junctions ou colisão com diretórios de configuração/código.

O helper oferece nomes padrão para projetos novos. Para um vault com taxonomia já estabelecida, a abordagem preferida é adaptar os arquivos reais com o agente. Não criar `Home.md` duplicada se o vault já usa `00-Indice/Home.md`. `inspect` encontra candidatos, mas não escolhe a raiz por conta própria.

`extend_agents: true` autoriza o helper a acrescentar somente um bloco identificado de navegação a um AGENTS existente. Use apenas quando ele concordar com as instruções existentes. O padrão preserva o arquivo inteiro e aponta a adaptação manual necessária.

## Comandos

Os caminhos para o script são relativos à pasta desta skill, não ao projeto:

```text
python <skill>/scripts/workspace.py inspect --root <repo>
python <skill>/scripts/workspace.py plan --root <repo> --config <config.json>
python <skill>/scripts/workspace.py apply --root <repo> --config <config.json>
python <skill>/scripts/workspace.py check --root <repo> --config <config.json>
```

`inspect` lista artefatos organizacionais e manifests, sem revelar valores de configuração. `plan` mostra destino, ação, motivo e hashes; não escreve. `apply` recalcula e aplica somente se não houver conflitos; verifica novamente os hashes antes de escrever e grava arquivos individualmente de forma atômica. `check` verifica manifesto, arquivos, marcadores e links locais dos documentos gerados. Não valida semântica, código, GitHub remoto ou a operação do conector.

Saída JSON; erros de uso/segurança retornam 1, conflitos ou achados de verificação retornam 2. `preserve` de arquivo humano é normal e não bloqueia criação dos demais. A saída identifica personalizações e adaptações manuais necessárias.

## Idempotência e conteúdo humano

O manifesto `<docs_root>/.ai-workspace.json` registra versão do gerador, configuração e hashes dos arquivos/blocos gerados. Não armazena tarefas, credenciais ou histórico do chat. Ausência de modificação não altera timestamps.

- Novo destino: `create`.
- Documento sem propriedade registrada: `preserve`, mesmo se seu texto parecer um template.
- Gerado intacto e sem mudança desejada: `skip`.
- Gerado intacto com mudança de configuração/template: `update-managed`.
- Gerado editado por humano: `preserve` se não há nova proposta; `conflict` se houver conteúdo novo a aplicar. Use edição normal revisável para incorporar uma mudança.
- Arquivo gerado removido ou bloco apagado: conflito, sem recriação silenciosa.
- Decisões existentes e conteúdo fora do manifesto nunca são sobrescritos ou removidos.

O bloco de `.gitignore` cobre apenas UI/cache local do Obsidian na raiz escolhida; existentes fora do bloco permanecem byte a byte. Arquivos `.obsidian/*.json` já presentes são preservados. O helper não instala plugins.

Personalizar documentos após o scaffold é esperado: o próximo `check` informa `customized`; o helper não reverte esse conteúdo. A aplicação é atômica por arquivo, não uma transação de todo o diretório. Falha parcial deve ser relatada e inspecionada; não apagar arquivos para tentar novamente. Uma geração parcial sem manifesto é preservada na reexecução, exigindo conciliação pelo agente.

Não renomear/migrar diretórios automaticamente. Não alterar IDs de decisões nem status de issues pelo helper. Renovar a configuração ou os templates não autoriza descartar personalizações.

## Verificação do helper

`python <skill>/scripts/verify_workspace.py` executa cenários isolados em pastas temporárias: preservação de conteúdo humano, idempotência, conflitos, links, caminhos e módulos opcionais. Esses testes não alteram o projeto chamador e não requerem dependências externas.
