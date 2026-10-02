# Integrações selecionadas pelo projeto

## Linear

Somente configurar quando o usuário ou a documentação existente indicar seu uso. A documentação responde como o sistema funciona; Linear responde o que precisa ser feito.

1. Descubra as tools realmente disponíveis pelo catálogo da sessão. Não copie prefixos, schemas ou credenciais de outro projeto.
2. Consulte teams, projects, labels e estados antes de referenciá-los. Reutilize recursos existentes; pesquise issue equivalente antes de criar.
3. Defina team/project, convenções de issues, fonte de prioridade/estado e relação issue -> feature -> plano -> PR -> evidência.
4. Criar Team/Project/issues ou mudar estados requer que a ação faça parte do pedido; preparar o workspace documental não autoriza criar backlog remoto. Preserve autorização já concedida.
5. Registre disponibilidade/configuração real. Se o conector está ausente, documente conexão pendente e continue a organização local. Não leia tokens de arquivos nem simule integração concluída.
6. Vincule URL de issue/documento e caminho da feature. Não espelhe o backlog inteiro no vault. Handoffs podem conter próximos passos de uma execução; prioridade e status canônicos continuam no tracker.

Registre adaptadores autorizados por runtime (desktop, CLI ou runner). Uma ferramenta nativa do runner não deve conflitar com instruções do desktop. Evite GraphQL/HTTP improvisado quando houver conector autorizado; nunca exporte credenciais.

## Agentes e skills

`AGENTS.md` é o contrato do projeto. `.agents/skills/` é a localização de descoberta por repositório no Codex documentado atualmente. Respeite convenção existente quando aplicável: um catálogo explícito ou adapter pode apontar para outra fonte. Não mantenha cópias editadas independentemente.

Só crie `.codex/config.toml`, `.claude/` ou equivalente se o ambiente selecionado exigir adaptação. Preserve configurações existentes e limite alterações aos campos necessários. Não copie agentes Angular, regras de domínio, serviços ou infraestrutura de um projeto de referência.

## Outros trackers

Se o projeto usa GitHub Issues, Jira ou outra ferramenta, aplique o mesmo contrato de fontes e referências. Se nenhum tracker foi escolhido, registre essa decisão pendente e mantenha apenas trabalho local atual no contexto; não introduza Linear automaticamente.
