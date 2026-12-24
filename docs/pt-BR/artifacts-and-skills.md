[← Índice](./README.md) · [English](../en/artifacts-and-skills.md)

## Estrutura do toolkit

```text
.ai/
├── README.md
├── docs/
│   ├── en/
│   │   ├── workflows.md
│   │   ├── artifacts-and-skills.md
│   │   ├── orca-integration.md
│   │   ├── bootstrap-and-homologation.md
│   │   └── principles-and-antipatterns.md
│   └── pt-BR/
│       ├── README.md
│       ├── workflows.md
│       ├── artifacts-and-skills.md
│       ├── orca-integration.md
│       ├── bootstrap-and-homologation.md
│       └── principles-and-antipatterns.md
├── install/
│   ├── windows.ps1
│   └── linux.sh
├── scripts/
│   ├── verify-toolkit.ps1
│   └── verify-toolkit.sh
├── config/
│   ├── defaults.yaml
│   └── local.example.yaml
├── shared/
│   ├── contracts/
│   ├── skills/
│   └── templates/
│       ├── investigation.md
│       ├── plan.md
│       ├── plan-review.md
│       ├── execution.md
│       ├── review.md
│       ├── acceptance.md
│       ├── program.md
│       ├── program-review.md
│       ├── program-execution.md
│       ├── task-run.md
│       ├── dispatch-planner.md
│       ├── dispatch-plan-review.md
│       ├── dispatch-refinement.md
│       ├── dispatch-refinement-revalidation.md
│       ├── dispatch-execution.md
│       ├── dispatch-impl-review.md
│       ├── dispatch-eligibility-cross-check.md
│       └── dispatch-final-program-review.md
├── antigravity/
│   └── GEMINI.md
├── codex/
│   └── instructions/
├── claude/
│   └── instructions/
└── workspaces/
    └── PROJECT_NAME/
        ├── tasks/
        │   └── TASK_NAME/
        │       ├── investigation.md
        │       ├── plan.md
        │       ├── plan-review.md
        │       ├── execution.md
        │       ├── review.md
        │       ├── acceptance.md
        │       └── task-run.md
        └── programs/
            └── PROGRAM_NAME/
                ├── program.md
                ├── program-review.md
                └── program-execution.md
```

### Responsabilidades por área

`install/`  
Scripts idempotentes de bootstrap para preparar uma máquina nova, criar os arquivos `local.yaml` e configurar os links globais de Antigravity, Codex e Claude Code.

`scripts/` contém os verificadores locais de integridade estrutural do toolkit.

`config/`  
Configuração estrutural versionável do toolkit (`config/defaults.yaml` e `config/local.example.yaml`), estritamente livre de chaves de agente por papel ou de pool de cota.

`shared/templates/`  
Templates canônicos de artefatos compartilhados pelos agentes.

`shared/skills/`  
Catálogo único de skills gerenciadas, compartilhado por Antigravity, Codex e Claude Code (fonte única). Skills externas injetadas por hosts, como `orca-cli` e `orchestration` do Orca, podem aparecer nessa pasta como links, mas ficam fora do catálogo gerenciado e não são instaladas nem validadas pelo toolkit.

`antigravity/`  
Regras globais (`GEMINI.md`) específicas do Antigravity.

`codex/`  
Regras específicas do Codex.

`claude/`  
Regras (`CLAUDE.md`) específicas do Claude Code.

`shared/contracts/`  
Contratos do toolkit. `shared/contracts/antigravity-codex-handoff.md` define ownership de artefatos, estados, transições e invariantes. `shared/contracts/routing-policy.md` define a política de roteamento independente de provedor (triagem pré-despacho, pools de cota, escada de capacidade, tetos de esforço e escalonamento autorizado no envelope). `shared/contracts/orca-host-adapter.md` define a integração opcional com o host Orca, sem alterar o contrato de handoff nem os gates de autorização.

`workspaces/`  
Estado operacional local, ignorado pelo Git (`/workspaces/*/`) e efêmero das tarefas. Protege fronteiras de dados e propriedade intelectual entre repositórios pessoais e corporativos. Não substitui a documentação oficial dos projetos.

---

## Conhecimento do projeto vs. conhecimento do toolkit

Cada projeto pode possuir sua própria área de conhecimento para agentes e ferramentas de IA.

Essa estrutura continua sendo a fonte de conhecimento durável daquele projeto.

O toolkit pessoal não deve competir com ela.

```text
Conhecimento do projeto
= como o sistema funciona

.ai
= como o usuário trabalha com agentes

.ai/workspaces
= estado operacional das tarefas
```

Quando uma investigação revela conhecimento durável e reutilizável sobre o projeto, a skill `repository-cartographer` pode ajudar a promovê-lo para a área de conhecimento já existente no repositório.

A consolidação tem dois gatilhos. Durante a investigação, o `repository-cartographer` pode promover conhecimento durável encontrado no repositório. Após a entrega, a mesma skill pode destilar o estado atual do sistema, incluindo living specs, de uma task ou programa entregue para a documentação já existente no repositório-alvo.

A consolidação pós-entrega escreve a verdade atual do sistema em tempo presente, aplica um filtro de materialidade que ignora mudanças triviais e nunca despeja textos brutos de `plan.md`, `plan-review.md`, `execution.md`, `review.md`, `program.md`, `program-review.md` ou `program-execution.md` no repositório. Ela exige autorização explícita do usuário e nunca é invocada automaticamente.

---

## Artefatos de uma tarefa

### `investigation.md`

Produzido principalmente pelo Antigravity.

Registra:

- problema;
- resultado solicitado;
- estado atual da implementação;
- comportamento observado;
- fluxo relevante;
- evidências;
- fatos verificados;
- inferências;
- hipóteses;
- causa raiz quando comprovada;
- comportamento existente que deve ser preservado;
- comportamento faltante ou incorreto;
- riscos.

### `plan.md`

Owner: Antigravity.

É o contrato de implementação.

Deve informar:

- objetivo;
- comportamento atual;
- comportamento esperado;
- evidências;
- causa raiz quando aplicável;
- escopo;
- fora de escopo;
- comportamento existente a preservar;
- áreas afetadas;
- passos de implementação;
- plano de testes técnicos;
- estratégia de aceitação manual;
- critérios de aceite;
- riscos;
- premissas;
- notas para handoff.

### `plan-review.md`

Owner: Codex ou Claude Code como reviewer independente do plano.

Registra o estado persistente do ciclo de review do plano:

- modelo e effort utilizados na sessão (quando conhecidos);
- modo de review (`INITIAL_REVIEW`, `REFINEMENT_REVALIDATION` ou mudança de escopo);
- ciclo atual;
- base autoritativa usada na revisão;
- findings com IDs estáveis (`PR-001`, `PR-002`, ...);
- fechamento dos findings anteriores;
- novos findings materiais;
- observações não bloqueantes;
- mudança de escopo de review;
- estado de convergência;
- veredito.

O objetivo é permitir revalidação focada sem reabrir uma auditoria completa a cada ciclo.

### `execution.md`

Owner: Codex ou Claude Code.

Registra:

- estado da execução;
- modelo e effort utilizados na sessão (quando conhecidos);
- plano utilizado;
- review utilizado, quando aplicável;
- mudanças realizadas;
- arquivos alterados;
- findings de review tratados, quando aplicável;
- testes e verificações;
- resultados;
- critérios de aceite;
- desvios do plano;
- problemas encontrados;
- limitações e riscos restantes.

### `review.md`

Owner: Antigravity.

Registra:

- modelo e effort utilizados na sessão (quando conhecidos);
- aderência ao plano;
- critérios de aceite;
- findings;
- controle de escopo;
- qualidade da verificação;
- prontidão para validação manual;
- riscos de regressão;
- veredito final.

### `acceptance.md`

Owner: Antigravity, como gerador do roteiro de validação humana.

É opcional e só deve ser criado quando a task se beneficia de validação manual por usuário, desenvolvedor, QA ou operador.

Registra:

- decisão sobre necessidade de validação manual;
- ambiente e pré-condições;
- dados de teste;
- cenários `USER_MANUAL`;
- cenários `DEVELOPER_MANUAL`;
- cenários `OPERATOR_MANUAL`;
- resultados esperados;
- evidências a capturar;
- limitações conhecidas;
- checklist final de aceitação humana.

A criação do arquivo não significa que os testes manuais já foram executados.

### `task-run.md`

Owner: orquestrador de task única (`run-task`).

É o ledger de um run de `run-task` (modo `gated` ou `yolo`):

- autorização do usuário registrada verbatim;
- backend de isolamento selecionado (`host-subagents` ou `orca-workers`, ou `none` quando nenhum backend ficou utilizável);
- modo (`gated` ou `yolo`);
- triagem, pool de cota ativo, tier inicial e política de escalonamento pré-autorizada;
- snapshot de roteamento resolvido por papel (incluindo o alvo leve opcional `acceptance_test_plan` e o `command` literal quando aplicável);
- confirmação de banco/migração quando aplicável;
- stop conditions;
- log das transições de gate;
- log de escalonamento (atualizado antes de qualquer despacho escalonado);
- nota de calibração consultiva (não vinculante);
- ledger de despacho gravado antecipadamente, com papel, chave de idempotência, intenção e resultado reconciliado do host;
- estado final.

O arquivo só é criado quando `run-task` é usado; a criação não autoriza execução e cada gate de task continua valendo.

`task-run.md` e `program-execution.md` também têm um `## Fallback Log`: cada fallback de modelo ou agente, seu gatilho e sua autorização são registrados ali antes do novo despacho. As preferências opcionais de roteamento ficam em `config/model-routing.yaml` (pessoal, ignorado pelo Git), documentadas por `config/model-routing.example.yaml`.

### `program.md`

Owner: program planner (`prepare-program`).

É o contrato estável do programa:

- objetivo e resultado solicitado;
- estado atual e comportamento esperado;
- evidências;
- escopo e fora de escopo;
- decomposição em tasks ordenadas e agrupadas em fases;
- modo de execução da fase (`SEQUENTIAL` por padrão ou `PARALLEL_CANDIDATE` com justificativa de proporcionalidade e independência planejada);
- dependências e critérios de saída de fase;
- definição de pronto por task;
- critérios de aceite globais;
- verificação de integração;
- envelope de autorização;
- `Enable parallel phases` no envelope, com padrão `false`;
- stop conditions;
- riscos, premissas e questões abertas.

O `program.md` não autoriza execução e não é um mega-plano: os planos detalhados de cada task são criados just-in-time.

### `program-review.md`

Owner: reviewer independente do programa (`review-program`).

Registra o estado persistente do review do programa:

- modo de review (`INITIAL_REVIEW`, `REFINEMENT_REVALIDATION` ou mudança de escopo);
- ciclo atual;
- base autoritativa usada;
- findings com IDs estáveis (`PG-001`, ...);
- fechamento dos findings anteriores;
- observações não bloqueantes;
- estado de convergência;
- veredito.

### `program-execution.md`

Owner: orquestrador (`execute-program`).

É o ledger mutável de uma execução de programa:

- estado do programa e revisão usada;
- envelope e autorização do usuário registrados;
- baseline (`baseline_head`, `baseline_snapshot`, `baseline_status`);
- ledger de despacho gravado antecipadamente, modos de fase declarado e efetivo, matriz de elegibilidade e mapa de worktrees;
- ledger de tasks com estados, snapshots de base e fim e arquivos alterados;
- ledger e eventos de integração, incluindo liberação de dependências, e lista de limpeza no encerramento;
- tasks concluídas, adiadas ou puladas;
- verificação de integração;
- critérios de aceite globais;
- review final do programa;
- desvios, problemas, limitações e riscos restantes.

Os artefatos de programa ficam em `workspaces/PROJECT_NAME/programs/PROGRAM_NAME/`; os artefatos de cada task continuam em `workspaces/PROJECT_NAME/tasks/TASK_NAME/`.

---

## Skills de descoberta, planejamento e revisão (`shared/skills/`)

Embora historicamente associadas ao fluxo do Antigravity, todas estas skills ficam disponíveis também no Codex e no Claude Code:

### Skills especializadas

- `codebase-briefing`  
  Produz um briefing executivo rápido, volátil e somente leitura de uma pasta, módulo, serviço ou POC em repouso (amostragem ampla, fluxo principal e *hotspots* candidatos), sem alterar código nem gerar documentação permanente.

- `codebase-risk-audit`  
  Faz auditoria cética e profunda de um módulo, pasta ou fluxo delimitado em repouso para descobrir defeitos latentes e fragilidades estruturais priorizadas (`RA-001`, ...), com rotas recomendadas para alimentar `/prepare-task`, `gen-prompt-from-discussion` ou `debug-task`.

- `check-docs`  
  Audita um diff pendente (stage, working tree ou `<base>..HEAD`) contra a documentação, specs, ADRs e instruções de agentes já existentes no projeto antes de um commit ou PR, reportando contradições, omissões materiais e lacunas de paridade bilíngue ou de referências cruzadas em um relatório volátil e somente leitura (`DOCS_UP_TO_DATE`, `DOCS_UPDATE_RECOMMENDED`, `DOCS_AUDIT_INCOMPLETE`, `NO_DIFF_TO_CHECK`, `SCOPE_TOO_BROAD`). Nunca altera arquivos; atualizações estruturais são encaminhadas ao `repository-cartographer`.

- `prove-before-plan`  
  Investiga e verifica o comportamento real antes de planejar.

- `investigation-report`  
  Estrutura uma investigação persistente.

- `engineering-planner`  
  Transforma evidências em plano executável.

- `repository-cartographer`  
  Mapeia áreas recorrentes do repositório e, após a entrega, consolida conhecimento durável e living specs em tempo presente no modelo de documentação existente do projeto (recorrendo a um padrão conciso organizado por módulo, área ou capacidade somente quando ele não existe) quando isso realmente traz valor.

- `product-anatomy`  
  Cria, reaudita e valida pacotes de anatomia autocontidos no Spec v1 (`mapa.md`, `anatomia.md`, `ficha` de plataforma e `anexo` opcionais), com especificação, validador determinístico e fixtures próprios, para um repositório único ou uma família de repositórios. Os artefatos gerados usam pt-BR por padrão ou o idioma de documentação do projeto-alvo. Diferentemente do `codebase-briefing` (orientação rápida, volátil e somente leitura, que pode servir de entrada) e do `repository-cartographer` (conhecimento durável no modelo de documentação do próprio repositório-alvo), a skill `product-anatomy` é responsável por pacotes operacionais padronizados para consumo sob demanda por IA, exige autorização explícita de escrita e sua pasta é autocontida e portável fora do toolkit.

- `diff-reviewer`  
  Revisa a implementação contra tarefa, plano, testes e diff.

- `refine-plan`  
  Valida feedback técnico externo e lapida o plano sem alterar código.

- `acceptance-test-plan`  
  Gera o roteiro final de validação manual para dev/usuário/operador após aprovação técnica. Os comandos seguem o sistema em que a validação será feita: PowerShell no Windows, bash no Linux. Sem uma escolha explícita sua, vale o sistema do host em que a skill roda.

- `debug-and-deduce`  
  Investiga falhas técnicas separando fatos de hipóteses, ranqueando causas plausíveis e escolhendo a próxima verificação que melhor discrimina entre elas.

- `daily-work-report`  
  Reconstrói as atividades do dia a partir de artefatos de tarefas, sessões locais dos agentes e do Git, gerando resumo profissional para apontamento de horas.

- `gen-prompt-from-discussion`  
  Transforma uma discussão técnica já amadurecida em um prompt autocontido para outro agente, sem exigir `/prepare-task` quando o problema já está suficientemente entendido. Evita overfitting em exemplos: casos concretos são tratados como contexto/evidência, a menos que sejam de fato o alvo específico.


### Skills de orquestração

- `investigate-task`  
- `prepare-task`  
- `review-task`  
- `resume-task`  
  Resolve o estado atual de uma task a partir dos artefatos e indica a próxima skill, com evidência, necessidade de autorização e mensagem pronta. Não implementa, não revisa e não altera código-fonte.
- `run-task`  
  Orquestra uma única task com contextos isolados por papel nos modos `gated` (padrão) e `yolo` (opt-in explícito). Usa sub-agentes isolados do host por padrão; workers do Orca e roteamento em runtime só entram quando o pedido atual ou a sua chave `default_backend` os seleciona. Registra o run em `task-run.md` e nunca faz commit nem push.
- `debug-task`  
  Orquestra um debugging delimitado: diagnostica com `debug-and-deduce`, mantém falhas contextuais fora do escopo e encaminha o diagnóstico verificado para `gen-prompt-from-discussion` ou para escalonamento de planejamento. Nunca altera código-fonte.

Essas skills devem ser chamadas explicitamente quando o fluxo completo for desejado.

### Skills de orquestração de programa

- `prepare-program`  
  Verifica o estado atual do repositório e decompõe um objetivo grande em tasks únicas, ordenadas e agrupadas em fases, com definição de pronto, critérios de aceite globais, verificação de integração, envelope de autorização e stop conditions. Não implementa, não cria artefatos de task e não autoriza execução.

- `review-program`  
  Faz o review independente do `program.md`, persiste `program-review.md` com findings estáveis (`PG-001`, ...) e retorna `PROGRAM_APPROVED`, `PROGRAM_REFINEMENT_REQUIRED`, `NEEDS_MORE_INVESTIGATION` ou `REVIEW_SCOPE_CHANGED`. Não implementa e não edita o programa.

- `execute-program`  
  Executa um programa autorizado como orquestrador: conduz cada task pelo ciclo existente com contextos isolados por papel, aplica os gates de task, registra baseline e snapshots por task, atualiza `program-execution.md`, pausa nos checkpoints e encerra nos stop conditions. Não é planner nem executor.

A integração opcional com o host Orca está documentada em [Orca — Agent IDE e potencial total do toolkit](./orca-integration.md).

---

## Skills de revisão de plano, execução e verificação (`shared/skills/`)

Embora historicamente associadas aos executores (Codex e Claude Code), todas estas skills ficam disponíveis para os três agentes a partir da fonte única (`shared/skills/`). As regras globais ficam em `codex/instructions/AGENTS.md` e `claude/instructions/CLAUDE.md`.

Mantenha os dois arquivos de instruções dos executores idênticos, exceto pelo caminho de `local.yaml`. A proibição de atribuição de IA em commits e PRs e as regras de bootstrap e resolução de recursos também se aplicam a `antigravity/GEMINI.md`.

- `review-approved-plan`  
  Faz review independente do plano sem implementar.

- `execute-approved-plan`  
  Executa um plano suficientemente refinado e autorizado.

- `minimal-change`  
  Prioriza a menor mudança correta e evita expansão desnecessária de escopo.

- `test-and-verification`  
  Exige evidência apropriada antes de considerar a implementação concluída.

- `resolve-merge-conflicts`  
  Resolve conflitos de merge, rebase, cherry-pick ou revert preservando a intenção semântica, sem recorrer a `ours`/`theirs` por padrão.

---
