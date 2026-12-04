[← Índice](./README.md) · [English](../en/principles-and-antipatterns.md)

## Princípios do toolkit

### Evidência antes de opinião

Não tratar hipóteses sobre o código como fatos.

### Não assumir que uma task precisa de implementação

Primeiro verificar o estado atual do repositório.

### Plano não é autorização

Um plano pode estar pronto e aprovado sem que qualquer arquivo de código seja alterado.

### Review de plano antes da execução

Descobrir uma lacuna no plano é muito mais barato do que descobri-la durante implementação.

### Plano tem owner

Antigravity mantém o `plan.md`.

Codex e Claude Code revisam e executam.

### Menor mudança correta

Evitar refactors, modernizações e abstrações não necessárias.

### Verificação baseada em risco

Compilação não prova comportamento.

Testes devem demonstrar o que mudou.

### Review independente após execução

Quem executou não é o único responsável por declarar sucesso.

### Aprovação técnica não é aceitação humana

`APPROVED` significa que a implementação está tecnicamente pronta.

Quando houver comportamento relevante para usuário, desenvolvedor ou operador, `acceptance-test-plan` pode gerar um roteiro separado para validação humana.

### Materialidade antes de perfeccionismo

O reviewer pode descobrir pontos novos, mas um novo ponto só deve bloquear quando afeta materialmente:

- corretude;
- critérios de aceite;
- contrato que a task promete estabilizar;
- segurança, privacidade ou integridade;
- capacidade de executar sem uma decisão material não planejada;
- regressão introduzida pelo refinement;
- nova fonte autoritativa adicionada ao review.

Se o plano pode ser executado por um agente competente, satisfazer a task e os critérios de aceite sem nova decisão material, o ponto deve ser tratado como observação não bloqueante.

### Convergência de review

O ciclo padrão é:

```text
INITIAL_REVIEW
→ refine-plan
→ REFINEMENT_REVALIDATION
```

A revalidation não deve virar um novo review geral.

Novo contexto autoritativo pode reabrir o review, mas deve ser explicitamente registrado como `REVIEW_SCOPE_CHANGED`.

Um plano não precisa ser perfeito; precisa ser suficientemente correto, explícito, testável, limitado e seguro para execução.

### Handoff proporcional ao tamanho da tarefa

Nem toda mudança pequena precisa gerar `investigation.md` e `plan.md`.

Quando a discussão já contém contexto suficiente, `gen-prompt-from-discussion` deve produzir um prompt direto e autocontido. Quando ainda existem decisões materiais, o fluxo completo de `/prepare-task` continua sendo obrigatório.

### Exemplos são evidência, não escopo por padrão

Casos concretos usados durante uma discussão não devem ser copiados literalmente para o handoff quando apenas exemplificam uma falha mais ampla. O nível de abstração do prompt deve corresponder ao problema realmente estabelecido pela evidência.

### Conhecimento durável volta para o projeto

O toolkit não deve se tornar uma knowledge base paralela dos repositórios.

`workspaces/` é andaime operacional local, ignorado pelo Git e efêmero, que protege fronteiras de dados e propriedade intelectual entre repositórios pessoais e corporativos. Não é documentação do projeto.

Após a entrega, conhecimento e living specs no estado atual do sistema, em tempo presente, são destilados para a documentação do próprio projeto-alvo versionada no Git, seguindo suas convenções existentes. A consolidação pós-entrega aplica um filtro de materialidade e ignora mudanças triviais. Artefatos brutos de task ou programa e diários cronológicos de mudança nunca são copiados para a documentação durável do projeto.

### Programa não é mega-plano

O `program.md` define objetivo, decomposição, fases, dependências, critérios de aceite, envelope e stop conditions.

Os planos de implementação de cada task continuam sendo criados just-in-time, contra o repositório real no momento em que a task é alcançada.

### O orquestrador não é o executor

`execute-program` despacha planejamento, review e execução para contextos isolados por papel.

Quando o host não suporta contextos isolados, ele retorna `HOST_CAPABILITY_UNAVAILABLE` em vez de simular independência.

### O envelope de autorização limita o run

Aprovação do programa não é autorização de execução.

O run existe somente dentro do envelope registrado em `program.md`, e o orquestrador para nos stop conditions: não há execução ilimitada nem expansão dinâmica de escopo.

A independência de review continua valendo dentro do programa: cada task mantém seus próprios gates de plano, execução e review.

---

## O que não fazer

- Não copiar manualmente planos inteiros entre agentes quando os artefatos já estão no toolkit.
- Não permitir que `/prepare-task` implemente código.
- Não executar plano ainda marcado como `READY_FOR_PLAN_REVIEW`.
- Não aplicar feedback do executor (Codex ou Claude Code) ao plano sem revalidar no Antigravity.
- Não permitir que o executor (Codex ou Claude Code) redesenhe silenciosamente um plano bloqueado.
- Não reiniciar um review completo durante `REFINEMENT_REVALIDATION` sem mudança material da base de review.
- Não usar `PLAN_REFINEMENT_REQUIRED` para melhorias opcionais, future-proofing ou preferências arquiteturais.
- Não tratar `PLAN_REFINED` como sinônimo de `PLAN_APPROVED`.
- Não considerar teste passando como prova suficiente se ele não cobre o comportamento alterado.
- Não tratar `APPROVED` como prova de que um humano já validou a funcionalidade.
- Não criar `acceptance.md` para toda task por obrigação.
- Não usar `/prepare-task` por obrigação quando uma discussão pequena já contém contexto suficiente para um handoff seguro.
- Não transformar um exemplo ilustrativo no escopo literal da correção.
- Não generalizar um caso específico além do que a evidência suporta.
- Não transformar toda descoberta de uma task em documentação permanente.
- Não despejar artefatos brutos de task ou diários cronológicos de mudança na documentação durável do projeto-alvo; destilar a verdade atual em tempo presente.
- Não tratar `workspaces/` como documentação permanente do projeto nem executar `repository-cartographer` automaticamente a partir de `review-task` ou `execute-program` sem autorização explícita do usuário.
- Não armazenar regras genéricas repetidas em vários repositórios.
- Não executar um programa sem `PROGRAM_APPROVED` vigente e autorização explícita do usuário.
- Não colocar planos de implementação de tasks no `program.md`.
- Não deixar o orquestrador planejar, executar ou revisar no mesmo contexto quando há papéis isolados disponíveis.
- Não burlar os gates de task (`plan-review.md`, `PLAN_NOT_READY`, `review.md`) dentro de um programa.
- Não expandir dinamicamente a decomposição aprovada nem criar tasks fora dela.
- Não fazer commit ou push fora do envelope de autorização.
- Não simular independência de sub-agentes.

---

## Evolução futura

Depois que o fluxo estiver estável em tarefas reais, o toolkit pode evoluir com:

- validações adicionais nos scripts de bootstrap;
- integração GitHub/GitLab/Jira;
- CI;
- observabilidade e logs;
- banco read-only para investigação;
- hooks determinísticos;
- formatters e validações automáticas;
- novos artefatos somente quando trouxerem ganho real;
- novas skills criadas a partir de padrões repetidos no uso;
- execução paralela de tasks de programa em múltiplos worktrees e orquestração automática entre hosts remotos (explicitamente fora do escopo v1, que suporta despacho multi-agente sequencial no worktree atual).

A prioridade é manter o toolkit como um sistema útil de engenharia, não como uma coleção de prompts.
