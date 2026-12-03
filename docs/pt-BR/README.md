**Idioma:** [English](../../README.md) | Português (Brasil)

# AI Toolkit

Toolkit pessoal para coordenar o uso complementar de **Antigravity**, **Codex** e **Claude Code** em atividades de engenharia de software.

O objetivo deste repositório é manter uma fonte única, portátil e versionável para regras, skills, templates e artefatos operacionais usados pelos três agentes.

---

## 1. Modelo mental

As 26 skills gerenciadas vivem em um catálogo único (`shared/skills/`) e ficam disponíveis para **Antigravity**, **Codex** e **Claude Code**. A divisão de papéis abaixo define a convenção do fluxo padrão em dupla (quando você quer independência entre planejamento e execução), mas qualquer ferramenta pode acionar qualquer skill pontualmente ou rodar o ciclo completo no modo solo (usando sessões limpas separadas entre investigação/planejamento, revisão de plano, execução e revisão final para preservar independência).

Um **programa** é uma sequência de tasks sob um contrato estável (`program.md`): o objetivo grande é decomposto em tasks ordenadas e agrupadas em fases, revisado independentemente antes de qualquer execução e só então autorizado como uma execução de programa. A divisão padrão de papéis continua valendo; `execute-program` é um orquestrador, não um planner nem um executor — ele despacha planejamento, review e execução para contextos isolados e mantém o ledger `program-execution.md`.

### Antigravity — papel padrão de investigação, planejamento e revisão

Responsável principalmente por:

- compreender áreas em repouso e descobrir riscos técnicos proativamente antes de abrir uma demanda;
- entender a tarefa;
- consultar o conhecimento existente do projeto;
- investigar o repositório;
- separar fatos, inferências e hipóteses;
- verificar se a tarefa já está implementada total ou parcialmente;
- produzir a investigação;
- produzir e refinar o plano;
- revisar a implementação final.

### Codex e Claude Code — papel padrão de revisão de executabilidade, implementação e verificação

Codex e Claude Code são executores intercambiáveis no fluxo em dupla (e também podem rodar o fluxo completo de planejamento e revisão em sessões separadas no modo solo, inclusive com outros modelos compatíveis como DeepSeek via provider customizado). Todas as skills do toolkit ficam disponíveis em `shared/skills/`.

Responsável principalmente por:

- revisar o plano antes da execução;
- identificar lacunas técnicas, contratos e ambiguidades;
- executar somente um plano suficientemente refinado;
- preferir a menor mudança correta;
- testar e verificar a implementação;
- produzir o relatório de execução.

A regra central é:

> **Antigravity é o owner do entendimento e do plano. Codex e Claude Code são os reviewers técnicos e executores intercambiáveis. Antigravity volta a atuar como reviewer independente após a execução.**

---

## 2. Fluxo padrão de uma tarefa

```text
TASK
 │
 ▼
ANTIGRAVITY
/prepare-task
 │
 ├─ consulta conhecimento do projeto
 ├─ verifica estado atual
 ├─ investiga o repositório
 ├─ investigation.md
 └─ plan.md
 │
 ▼
READY_FOR_PLAN_REVIEW
 │
 ▼
EXECUTOR
review-approved-plan
 │
 ├─ INITIAL_REVIEW
 ├─ plan-review.md
 │
 ├───────────────┐
 ▼               ▼
PLAN_APPROVED    PLAN_REFINEMENT_REQUIRED
 │               │
 │               ▼
 │          ANTIGRAVITY
 │          refine-plan
 │               │
 │               ▼
 │          PLAN_REFINED
 │               │
 │               ▼
 │          EXECUTOR
 │          REFINEMENT_REVALIDATION
 │               │
 │        ┌──────┴───────────────┐
 │        ▼                      ▼
 │   PLAN_APPROVED       NEEDS_MORE_INVESTIGATION
 │
 └───────┬────────────────────────
         ▼
READY_FOR_IMPLEMENTATION
         │
         │ requer pedido explícito do usuário
         ▼
EXECUTOR
execute-approved-plan
         │
         ├─ minimal-change
         ├─ test-and-verification
         ├─ altera o código
         └─ execution.md
         │
         ▼
IMPLEMENTED
         │
         ▼
ANTIGRAVITY
/review-task
         │
         └─ review.md
         │
    ┌────┴────┐
    ▼         ▼
APPROVED   CHANGES_REQUIRED
    │          │
    │          ▼
    │        EXECUTOR
    │     corrige somente
    │     os findings válidos
    │          │
    │          ▼
    │      novo review
    │
    ▼
quando aplicável:
acceptance-test-plan
    │
    └─ acceptance.md
```

Runs de uma única task orquestrados por `run-task` (modos `gated` e `yolo`) registram autorização, backend, perfil, transições de gate e estado final em `task-run.md`; `acceptance.md` continua sendo o roteiro de validação manual quando aplicável.

Fluxo de programa (v1):

```text
objetivo grande
→ prepare-program (program.md)
→ review-program (program-review.md, PROGRAM_APPROVED)
→ autorização explícita do usuário + envelope
→ execute-program (orquestrador)
   para cada task: prepare-task → review-approved-plan → execute-approved-plan → review-task
   ao fim de cada fase: verificação de integração + checkpoint
→ review final independente do programa
→ PROGRAM_COMPLETED / PROGRAM_PAUSED / PROGRAM_BLOCKED / PROGRAM_INCOMPLETE
```

O detalhe do fluxo de programa está em "Fluxo de programa" na seção 10.

---

## 3. Regra de mudança de fase

**Mudança de fase exige intenção explícita do usuário.**

Investigar, planejar, aprovar um artefato ou finalizar um review **não autoriza automaticamente implementação**.

Em especial:

- `/prepare-task` nunca deve alterar o código do projeto;
- aprovação automática de artefato não significa autorização para implementar;
- `refine-plan` modifica somente o plano;
- `review-approved-plan` nunca implementa;
- `/review-task` nunca corrige o código automaticamente;
- `execute-approved-plan` só deve alterar código quando o prompt atual pedir explicitamente implementação ou execução;
- `PROGRAM_APPROVED` não é autorização de execução do programa: um run exige pedido explícito do usuário e um envelope de autorização registrado em `program.md`;
- `prepare-program` e `review-program` nunca alteram o código do projeto.

---

## 4. Estados principais

### Preparação

- `READY_FOR_PLAN_REVIEW`  
  Existe trabalho a realizar e o plano está pronto para revisão independente.

- `ALREADY_SATISFIED`  
  O repositório atual já satisfaz a tarefa. Não deve ser criado trabalho artificial.

- `NEEDS_MORE_INVESTIGATION`  
  Ainda não há evidência suficiente para planejar com segurança.

### Review de plano

- `PLAN_APPROVED`  
  O plano está suficientemente correto, explícito, testável e seguro para execução.

- `PLAN_REFINEMENT_REQUIRED`  
  Existe ao menos um finding material que bloqueia execução segura, correção, contrato ou critério de aceite.

- `NEEDS_MORE_INVESTIGATION`  
  Falta evidência para resolver com segurança um ponto material.

- `REVIEW_SCOPE_CHANGED`  
  Nova documentação, requisito, contrato ou mudança relevante do repositório alterou materialmente a base do review e justifica um novo review amplo.

### Refinamento

- `PLAN_REFINED`  
  Os findings recebidos foram validados e o plano foi atualizado. **Não significa que o plano já foi aprovado independentemente.**

- `PLAN_UNCHANGED`  
  O feedback externo foi analisado, mas o plano original permaneceu correto.

Depois de `PLAN_REFINED`, o caminho normal é uma `REFINEMENT_REVALIDATION` focada pelo executor (Codex ou Claude Code).

### Execução

- `IMPLEMENTED`  
  A implementação ou correção foi concluída e verificada.

- `IMPLEMENTATION_INCOMPLETE`  
  A execução começou, mas ainda há defeitos, etapas obrigatórias, correções de review ou verificações pendentes.

- `PLAN_BLOCKED`  
  O executor (Codex ou Claude Code) encontrou uma premissa materialmente falsa que exige replanejamento.

- `PLAN_NOT_READY`  
  O plano ainda possui findings ou estado que impedem execução. Em `INITIAL_IMPLEMENTATION`, inclui ausência de `plan-review.md` ou falta de `PLAN_APPROVED` vigente no ciclo mais recente (como `PLAN_REFINED` ou `REVIEW_SCOPE_CHANGED` pendente de revalidação). Em `REVIEW_CORRECTION`, o arquivo é consultado quando presente e ciclos posteriores pendentes também bloqueiam; correções locais compatíveis com o plano aprovado dispensam nova revisão, inclusive em tasks antigas sem esse artefato.

### Review final

- `APPROVED`
- `CHANGES_REQUIRED`

### Validação manual

- `MANUAL_VALIDATION_RECOMMENDED`  
  Há ganho real em validar o comportamento manualmente.

- `MANUAL_VALIDATION_NOT_NEEDED`  
  A validação técnica já é suficiente e não há cenário humano relevante.

- `ACCEPTANCE_NOT_READY`  
  A implementação ainda não está tecnicamente pronta para aceitação manual.

### Preparação de programa

- `PROGRAM_READY_FOR_REVIEW`  
  O contrato do programa está pronto para review independente.

- `PROGRAM_REFINED`  
  Os findings do review de programa foram validados e o `program.md` foi atualizado. Não significa aprovação.

- `PROGRAM_UNCHANGED`  
  O feedback foi analisado, mas o programa permaneceu correto; ainda exige revalidação focada.

- `ALREADY_SATISFIED`  
  O repositório atual já satisfaz o resultado do programa.

- `NEEDS_MORE_INVESTIGATION`  
  Falta evidência para decompor ou revisar com segurança.

- `PROGRAM_TOO_BROAD`  
  O objetivo não pode ser delimitado em um programa revisável.

- `PREPARE_TASK_RECOMMENDED`  
  O objetivo é uma task única; use `prepare-task`.

### Review de programa

- `PROGRAM_APPROVED`  
  O programa está suficientemente correto, ordenado, testável, seguro para autorização e aderente ao repositório. Não é autorização de execução.

- `PROGRAM_REFINEMENT_REQUIRED`  
  Existe finding material que bloqueia a autorização segura do programa.

- `NEEDS_MORE_INVESTIGATION`  
  Falta evidência para resolver um ponto material.

- `REVIEW_SCOPE_CHANGED`  
  Nova base autoritativa mudou materialmente o review e exige um novo review completo.

### Execução de programa

- `PROGRAM_NOT_STARTED`  
  Estado transiente do ledger antes de a execução começar.

- `PROGRAM_NOT_READY`  
  O gate de prontidão do programa falhou (review, autorização ou requisito de preparação); nenhum arquivo do projeto foi alterado.

- `PROGRAM_RUNNING`  
  Estado transiente do ledger durante a execução.

- `PROGRAM_PAUSED`  
  Checkpoint resumível com autorização explícita do usuário.

- `PROGRAM_BLOCKED`  
  Exige replanejamento material, nova decisão, resolução de não convergência ou capacidade de host.

- `PROGRAM_INCOMPLETE`  
  Parada sem replanejamento, com tasks ou verificações pendentes.

- `PROGRAM_COMPLETED`  
  Todas as tasks aprovadas, integração verificada, review final `APPROVED` e critérios de aceite globais satisfeitos ou explicitamente dispensados pelo usuário.

- `HOST_CAPABILITY_UNAVAILABLE`  
  O host não oferece contextos isolados por papel; a independência não deve ser simulada.

### Orquestração de task única (`run-task`)

- `TASK_RUN_READY_FOR_EXECUTION`  
  O modo `gated` concluiu o plano com `PLAN_APPROVED` e parou antes de qualquer implementação.

- `TASK_RUN_COMPLETED`  
  O modo `yolo` concluiu execução, review de implementação e decisão de validação manual dentro do run autorizado.

- `TASK_RUN_PAUSED`  
  O run aguarda uma decisão ou confirmação do usuário; pode ser retomado com nova autorização verbatim.

- `TASK_RUN_BLOCKED`  
  Um gate de task interrompeu a cadeia; exige correção, replanejamento ou decisão antes de retomar.

- `ALREADY_SATISFIED`  
  `run-task` reutiliza o estado de preparação quando `prepare-task` indica que o repositório já satisfaz a task.

---

## 5. Estrutura do toolkit

```text
.ai/
├── README.md
├── docs/
│   └── pt-BR/
│       └── README.md
├── install/
│   ├── windows.ps1
│   └── linux.sh
├── scripts/
│   ├── verify-toolkit.ps1
│   └── verify-toolkit.sh
├── config/
│   ├── defaults.yaml
│   ├── local.example.yaml
│   └── orca-profiles.example.yaml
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
│       └── task-run.md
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
Configuração estrutural versionável do toolkit. `config/orca-profiles.example.yaml` documenta os perfis opcionais de roteamento do Orca; `config/orca-profiles.yaml` é pessoal e ignorado pelo Git.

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
Contratos do toolkit. `shared/contracts/antigravity-codex-handoff.md` define ownership de artefatos, estados, transições e invariantes. `shared/contracts/orca-host-adapter.md` define a integração opcional com o host Orca, sem alterar o contrato de handoff nem os gates de autorização.

`workspaces/`  
Estado operacional pessoal das tarefas. Não substitui a documentação oficial dos projetos.

---

## 6. Conhecimento do projeto vs. conhecimento do toolkit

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

---

## 7. Artefatos de uma tarefa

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
- perfil e snapshot de roteamento por papel, incluindo o `command` literal quando aplicável;
- confirmação de banco/migração quando aplicável;
- stop conditions;
- log das transições de gate;
- estado final.

O arquivo só é criado quando `run-task` é usado; a criação não autoriza execução e cada gate de task continua valendo.

### `program.md`

Owner: program planner (`prepare-program`).

É o contrato estável do programa:

- objetivo e resultado solicitado;
- estado atual e comportamento esperado;
- evidências;
- escopo e fora de escopo;
- decomposição em tasks ordenadas e agrupadas em fases;
- dependências e critérios de saída de fase;
- definição de pronto por task;
- critérios de aceite globais;
- verificação de integração;
- envelope de autorização;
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
- ledger de tasks com estados, snapshots de base e fim e arquivos alterados;
- tasks concluídas, adiadas ou puladas;
- verificação de integração;
- critérios de aceite globais;
- review final do programa;
- desvios, problemas, limitações e riscos restantes.

Os artefatos de programa ficam em `workspaces/PROJECT_NAME/programs/PROGRAM_NAME/`; os artefatos de cada task continuam em `workspaces/PROJECT_NAME/tasks/TASK_NAME/`.

---

## 8. Skills de descoberta, planejamento e revisão (`shared/skills/`)

Embora historicamente associadas ao fluxo do Antigravity, todas estas skills ficam disponíveis também no Codex e no Claude Code:

### Skills especializadas

- `codebase-briefing`  
  Produz um briefing executivo rápido, volátil e somente leitura de uma pasta, módulo, serviço ou POC em repouso (amostragem ampla, fluxo principal e *hotspots* candidatos), sem alterar código nem gerar documentação permanente.

- `codebase-risk-audit`  
  Faz auditoria cética e profunda de um módulo, pasta ou fluxo delimitado em repouso para descobrir defeitos latentes e fragilidades estruturais priorizadas (`RA-001`, ...), com rotas recomendadas para alimentar `/prepare-task`, `gen-prompt-from-discussion` ou `debug-task`.

- `prove-before-plan`  
  Investiga e verifica o comportamento real antes de planejar.

- `investigation-report`  
  Estrutura uma investigação persistente.

- `engineering-planner`  
  Transforma evidências em plano executável.

- `repository-cartographer`  
  Promove conhecimento durável para a estrutura existente do projeto quando isso realmente traz valor.

- `diff-reviewer`  
  Revisa a implementação contra tarefa, plano, testes e diff.

- `refine-plan`  
  Valida feedback técnico externo e lapida o plano sem alterar código.

- `acceptance-test-plan`  
  Gera o roteiro final de validação manual para dev/usuário/operador após aprovação técnica.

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
  Orquestra uma única task com contextos isolados por papel nos modos `gated` (padrão) e `yolo` (opt-in explícito). Usa sub-agentes isolados do host por padrão; workers e perfis do Orca só entram quando o pedido atual os seleciona. Registra o run em `task-run.md` e nunca faz commit nem push.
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

### Integração opcional com o host Orca

O toolkit pode operar dentro de uma sessão do host Orca sem passar a depender dele (veja a **seção 11** para a visão geral da ferramenta, os ganhos de potencial e o passo a passo de configuração). A integração é opcional e definida pelo contrato de adaptação ao host em `shared/contracts/orca-host-adapter.md`, referenciado por `shared/contracts/antigravity-codex-handoff.md`; ela não adiciona executável, dependência, etapa de instalação nem verificação obrigatória. A única configuração opcional de roteamento é o arquivo `config/orca-profiles.yaml` descrito na seção 11. Orca nunca é exigido para instalar, verificar ou operar o toolkit.

A detecção de uma sessão Orca usa exclusivamente variáveis de ambiente exportadas pelo host; o toolkit nunca testa a disponibilidade executando o programa do Orca nem procurando o executável. A resolução do executável segue as skills de descoberta `orca-cli` e `orchestration` fornecidas pelo próprio Orca, e a sintaxe exata de comandos e flags vem dos guias correspondentes à versão instalada. Essas duas skills são externas ao toolkit: ficam fora do catálogo gerenciado, da instalação e da validação.

Quando uma sessão Orca é detectada, as skills abaixo têm hooks opcionais e best-effort, sempre subordinados ao pedido atual do usuário e aos gates de autorização existentes:

- `resume-task` e `gen-prompt-from-discussion` podem despachar ou entregar (handoff) o prompt já gerado por meio do Orca, mas somente quando o pedido atual autorizar explicitamente essa ação; a saída prompt-only continua sendo o padrão.
- `test-and-verification` pode usar descoberta de portas do workspace, terminais gerenciados e o navegador embutido como evidência complementar; testes, build, análise estática e controles discriminantes continuam necessários, e observação de runtime nunca substitui aceitação humana.
- `daily-work-report` pode consultar a busca de sessões e a leitura de transcrições de agentes do Orca como fontes suplementares; as regras de atribuição ao repositório e o formato estrito do timesheet não mudam.
- `execute-program` pode usar workers do Orca como backend opcional de isolamento de papéis entre agentes, somente em modo sequencial v1 no worktree atual (uma task e um papel por vez, sem execução paralela nem criação de worktrees), quando isso for escolhido explicitamente no pedido ou na autorização do run; snapshots, gates, stop conditions e o fallback `HOST_CAPABILITY_UNAVAILABLE` continuam valendo. Quando o backend Orca é escolhido explicitamente, o orquestrador pode resolver os papéis a partir dos perfis opcionais (`barato`, `default`, `critico`) uma única vez na autorização e registra os valores resolvidos — incluindo o `command` literal — verbatim no envelope e em `program-execution.md`; papel `mode: manual`, perfil ou papel ausente, agente não instalado ou falha em runtime resultam em `HOST_CAPABILITY_UNAVAILABLE` com prompts de handoff para sessões limpas, nunca em substituição silenciosa de agente nem em execução em contexto único. O orquestrador também pode publicar, de forma best-effort, status, comentários, sinalizações de atenção e referências de worktree; nada disso substitui os artefatos canônicos nem o ledger.
- `run-task` orquestra uma única task com sub-agentes isolados do host por padrão, em ambos os modos `gated` e `yolo`, independentemente do Orca e de `config/orca-profiles.yaml`. Workers do Orca e perfis de roteamento só se aplicam quando o pedido atual seleciona explicitamente workers, um perfil ou um agente/modelo do Orca; invocar `run-task` sozinho não lê o arquivo de perfis. No modo `gated` (padrão), o run para em `PLAN_APPROVED` com `TASK_RUN_READY_FOR_EXECUTION`; `yolo` é opt-in explícito por pedido e nunca um padrão armazenado. O run é registrado em `task-run.md` e nunca faz commit nem push.

Fora de uma sessão Orca, ou se o executável, a skill de versão correspondente ou uma operação específica falhar, o comportamento sem Orca permanece idêntico e a falha é não fatal. Nenhum hook altera `Execution Authorization`, `Program Authorization`, gates de task ou a portabilidade do toolkit: o adaptador adiciona capacidade, nunca autoridade.

`local.yaml` e `config/defaults.yaml` continuam estritamente livres de chaves de agente por papel. A única configuração de roteamento é o arquivo opcional `config/orca-profiles.yaml` na raiz do toolkit (perfis `barato`, `default` e `critico`; papéis `planner`, `plan_review`, `execution` e `impl_review`; modos `orca`, `command` e `manual`), lido apenas depois de o pedido atual selecionar explicitamente dispatch ou workers do Orca. Os perfis nunca selecionam o backend nem disparam dispatch sozinhos. Em handoffs de etapa única, falha do modo `command` degrada de forma não fatal para `manual`; em `execute-program` e `run-task`, os valores são congelados na autorização e falha de papel exige `HOST_CAPABILITY_UNAVAILABLE`. Para trabalho em banco ou migrações, as skills podem sugerir `critico` sem trocar automaticamente. O schema é documentado por `config/orca-profiles.example.yaml` e validado pela Check 2.

---

## 9. Skills de revisão de plano, execução e verificação (`shared/skills/`)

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

## 10. Rotina operacional recomendada

### Fase 0 — descoberta e auditoria proativa (antes da demanda)

Quando ainda não existe uma tarefa fechada nem um erro em runtime, você pode atuar em repouso no Antigravity sem gerar arquivos em `workspaces/` nem mutar documentação do projeto (a própria resposta na conversa funciona como relatório volátil):

```text
Área / Módulo / POC em repouso
 │
 ├─► codebase-briefing (amostragem ampla, fluxo principal, hotspots)
 │     ├─► encerra (entendimento suficiente)
 │     ├─► repository-cartographer (promove conhecimento durável do projeto)
 │     └─► hotspots selecionados ──┐
 │                                 ▼
 └─► codebase-risk-audit (leitura profunda, Top 5–7 findings: RA-001...)
       ├─► /prepare-task               (risco estrutural / contrato / decisão material)
       ├─► gen-prompt-from-discussion  (CONFIRMED_DEFECT local e delimitado)
       ├─► debug-task / checagem       (HYPOTHESIS_NEEDS_CHECK que exige runtime)
       └─► aceitar / monitorar         (custo de mexer > risco atual)
```

- `codebase-briefing` retorna `BRIEFING_COMPLETE`, `PARTIAL_BRIEFING` ou `SCOPE_TOO_BROAD`. Use para entender uma pasta desconhecida ou avaliar uma POC sem cair no ruído de persistir documentação prematura.
- `codebase-risk-audit` retorna `AUDIT_COMPLETE`, `NO_MATERIAL_RISKS_FOUND` ou `AUDIT_SCOPE_TOO_BROAD`. Use para descobrir fragilidades latentes e transformar achados priorizados em entradas prontas para o restante do fluxo.

---

### Etapa A — preparar

No Antigravity:

```text
/prepare-task

tarefa: "<título>":
"<descrição>"
```

Resultado esperado:

```text
READY_FOR_PLAN_REVIEW
```

com:

```text
investigation.md
plan.md
```

ou, quando já estiver resolvida:

```text
ALREADY_SATISFIED
```

---

### Etapa B — revisar o plano

No Codex ou Claude Code:

```text
Não implemente nada.

Revise o plano da task `<task-name>` usando `review-approved-plan`.
Leve em consideração os artefatos do Personal AI Toolkit.
```

Resultados possíveis:

```text
PLAN_APPROVED
```

ou:

```text
PLAN_REFINEMENT_REQUIRED
```

---

### Etapa C — refinar e revalidar quando necessário

No Antigravity:

```text
Use `refine-plan` para a task `<task-name>`.

Revalide os findings do `plan-review.md` contra o repositório
e a documentação autoritativa.
Atualize o plano somente quando houver evidência.

Não implemente nada.
```

`PLAN_REFINED` significa apenas que os findings foram tratados pelo owner do plano. Não significa aprovação independente.

Depois disso, no Codex ou Claude Code:

```text
Use `review-approved-plan` novamente para a task `<task-name>`.
Faça `REFINEMENT_REVALIDATION` focada nos findings anteriores.
```

A revalidation deve:

1. confirmar o fechamento dos findings anteriores;
2. verificar regressões ou contradições introduzidas pelo refinement;
3. permitir novo finding bloqueante somente quando ele for material;
4. registrar observações opcionais como `NON_BLOCKING_OBSERVATION`;
5. evitar reiniciar uma auditoria aberta do plano.

O Antigravity continua sendo o owner do `plan.md`; o executor (Codex ou Claude Code) mantém o estado do review em `plan-review.md`.

---

### Etapa D — executar

Somente depois do plano estar pronto e com autorização explícita.

No Codex ou Claude Code:

```text
Implemente a task `<task-name>` usando o plano aprovado
e a skill `execute-approved-plan`.
```

O executor (Codex ou Claude Code) deve:

1. localizar os artefatos pelo AI Toolkit e, antes de implementar, ler `plan-review.md` (`artifacts.plan_review`), exigindo em `INITIAL_IMPLEMENTATION` que exista e que o ciclo mais recente tenha `PLAN_APPROVED`, sem refinamento ou mudança de escopo posterior pendente de revalidação; caso contrário, parar com `PLAN_NOT_READY` sem alterar arquivos do projeto;
2. validar premissas materiais;
3. usar `minimal-change`;
4. implementar incrementalmente;
5. usar `test-and-verification`;
6. revisar o diff;
7. produzir ou atualizar obrigatoriamente `execution.md` sempre que houver mudanças no projeto.

Se a execução não puder ser concluída por defeitos, verificação falha ou etapas obrigatórias pendentes:

```text
IMPLEMENTATION_INCOMPLETE
```

Se uma premissa material do plano estiver errada:

```text
PLAN_BLOCKED
```

O executor (Codex ou Claude Code) não deve redesenhar silenciosamente a solução.

---

### Etapa E — review final

No Antigravity:

```text
/review-task <task-name>
```

O Antigravity deve ler:

- `investigation.md`;
- `plan.md`;
- `execution.md`;
- diff atual;
- testes e demais evidências relevantes.

Resultado:

```text
APPROVED
```

ou:

```text
CHANGES_REQUIRED
```

---

### Etapa F — correções

Se houver `CHANGES_REQUIRED`, o executor (Codex ou Claude Code) deve usar `execute-approved-plan` em modo de correção pós-review.

Prompt recomendado:

```text
Corrija a task `<task-name>` usando `execute-approved-plan`,
considerando o `review.md` mais recente.

Corrija somente os findings materiais necessários para satisfazer
o plano e os critérios de aceite.
```

Nesse modo:

1. `plan.md` continua sendo o contrato original e limite de escopo;
2. `review.md` funciona como delta obrigatório de correção;
3. o executor (Codex ou Claude Code) valida os findings contra o repositório antes de alterá-lo;
4. corrige somente findings bloqueantes/importantes necessários para a task;
5. não reexecuta nem reimplementa partes já corretas do plano;
6. roda novamente as verificações afetadas;
7. atualiza obrigatoriamente `execution.md`;
8. o Antigravity executa novo `/review-task`.

No re-review, o foco deve ser confirmar os findings anteriores e detectar apenas regressões materiais introduzidas pelas correções, evitando reiniciar uma auditoria aberta do sistema.

---

### Etapa G — validação manual quando aplicável

Depois de um `APPROVED`, o Antigravity pode usar `acceptance-test-plan` quando houver valor real em uma validação humana.

Exemplo:

```text
Use `acceptance-test-plan` para a task `<task-name>` e gere o roteiro final de validação manual.
```

A Skill deve usar:

- `plan.md` para entender a estratégia de aceitação prevista;
- `execution.md` para saber o que foi realmente implementado e como o ambiente funciona;
- `review.md` para confirmar que a task está tecnicamente aprovada;
- o repositório apenas quando necessário para tornar os passos executáveis.

Resultados possíveis:

```text
MANUAL_VALIDATION_RECOMMENDED
MANUAL_VALIDATION_NOT_NEEDED
ACCEPTANCE_NOT_READY
```

Quando a validação manual for recomendada, deve ser criado:

```text
acceptance.md
```

Quando a task foi conduzida por `run-task`, o encadeamento, a autorização e o estado final do run ficam registrados em `task-run.md`; `acceptance.md` continua sendo o roteiro humano e a criação de qualquer um dos dois não significa que a validação manual já foi executada.

O objetivo do `acceptance.md` não é repetir `pytest`, build ou static analysis.

Ele deve responder:

> O que um humano deve fazer e observar para confirmar que a funcionalidade entregue realmente atende à task?

A estratégia detalhada não deve ser criada no início da task. Durante o planejamento, `plan.md` registra apenas a seção `Manual Acceptance Strategy`; o roteiro concreto é gerado depois da implementação e do review técnico.

---


### Via leve — gerar prompt a partir de uma discussão

Nem toda correção pequena precisa passar pelo ciclo completo de `/prepare-task`.

Quando uma discussão já estabeleceu suficientemente o problema, evidências, hipótese/causa e direção de solução, o Antigravity pode usar:

```text
Use `gen-prompt-from-discussion` e gere um prompt para o Codex ou Claude Code a partir do que discutimos.
```

A Skill transforma a conversa em um handoff autocontido e escolhe entre:

```text
INVESTIGATION_HANDOFF
IMPLEMENTATION_HANDOFF
EXPLANATION_HANDOFF
```

Quando a conversa ainda não contém evidência ou decisões suficientes para um handoff seguro, deve retornar:

```text
PREPARE_TASK_RECOMMENDED
```

A regra principal é:

```text
discussão pequena e já compreendida
→ gen-prompt-from-discussion

problema que ainda exige investigação, arquitetura, contrato ou decisões materiais
→ /prepare-task
```

#### Exemplos não definem automaticamente o escopo

Um exemplo dado durante a discussão é contexto por padrão.

A Skill deve distinguir:

- **alvo real:** o problema é de fato aquele método, arquivo, tela, endpoint ou execução específica;
- **instância de um defeito mais amplo:** o exemplo revelou um problema no mecanismo compartilhado;
- **contexto ilustrativo:** o exemplo apenas ajudou a explicar a discussão.

Se o mesmo defeito puder ocorrer para outros inputs que passam pelo mesmo caminho de código, o prompt deve normalmente descrever o problema no nível desse mecanismo compartilhado.

Por exemplo, se um método específico apenas demonstrou que declarações de métodos não recebem localização física porque o resolvedor consulta somente um índice de atribuições, o prompt deve descrever a falha de resolução de símbolos de declaração. O método concreto pode permanecer como fixture de regressão, mas não deve reduzir artificialmente o escopo do problema.

Ao mesmo tempo, a Skill não deve generalizar sem evidência: se o problema realmente é específico de um caso, o prompt deve permanecer específico.

A Skill também preserva o grau de certeza:

```text
VERIFIED
INFERRED
HYPOTHESIS
DECIDED
```

Hipóteses não devem ser promovidas a causa raiz apenas para tornar o prompt mais assertivo.

### Fluxo de programa

Para objetivos que exigem várias tasks:

```text
objetivo grande
→ prepare-program (program.md)
→ review-program (PROGRAM_APPROVED)
→ autorização explícita do usuário + envelope
→ execute-program (orquestrador)
   para cada task, na ordem de dependências:
     prepare-task → review-approved-plan → refine-plan/revalidação quando necessário
     → execute-approved-plan → review-task → acceptance-test-plan quando aplicável
     → atualização do ledger
   em cada fase: verificação de integração
→ checkpoint de fase (PROGRAM_PAUSED, por padrão)
→ verificação de integração final + review final independente
→ PROGRAM_COMPLETED
```

Defaults v1: checkpoint `PHASE`; sub-agentes locais em contextos limpos para preservar independência; execução sequencial; nenhum commit automático e nenhum push. O usuário pode retomar um `PROGRAM_PAUSED`/`PROGRAM_INCOMPLETE` com autorização explícita; o orquestrador não expande o escopo nem cria tasks fora da decomposição aprovada.

### Retomar uma task (`resume-task`)

Quando uma tarefa já tem artefatos em `workspaces/PROJECT_NAME/tasks/TASK_NAME/` e você quer continuar de onde parou sem adivinhar a etapa:

- acione `/resume-task` (ou consulte diretamente `py shared/skills/resume-task/task_status.py --task <TASK_NAME> --json`, ou `--next`, no Windows; `python3` no Linux);
- o script é determinístico e somente leitura: lê `plan-review.md`, `execution.md`, `review.md` e `acceptance.md`, reporta estado atual, próxima skill, necessidade de autorização, evidências e mensagem pronta;
- se você pedir explicitamente despacho no Orca, `resume-task` envia apenas a próxima etapa única já resolvida, sem encadear fases nem pular gates.

### Orquestrar uma task única (`run-task`)

Quando você quer conduzir uma única task automaticamente por papéis isolados sem escrever um `program.md`:

- **Modo padrão (`gated`):** roda preparação e review de plano em contextos isolados e para exatamente em `PLAN_APPROVED` (`TASK_RUN_READY_FOR_EXECUTION`), antes de qualquer mudança de código;
- **Modo `yolo` (opt-in explícito por pedido):** quando você autoriza explicitamente no prompt atual, encadeia execução e review final (e `acceptance-test-plan` quando aplicável), parando em `TASK_RUN_COMPLETED` ou `TASK_RUN_BLOCKED` — nunca faz commit nem push;
- **Backend de isolamento:** usa `host-subagents` por padrão (independente do Orca); workers e perfis do Orca (`orca-workers`) entram apenas quando o pedido atual os seleciona explicitamente;
- o run é registrado em `task-run.md` (autorização verbatim, backend, perfil e transições de gate).

---

## 11. Orca — Agent IDE e potencial total do toolkit

O [**Orca**](https://github.com/stablyai/orca) (desenvolvido pela Stably AI) é um *Agent Development Environment (ADE) / Agent IDE* desktop e CLI focado em coordenar múltiplos agentes de código lado a lado usando suas próprias assinaturas e CLIs (**Antigravity**, **Codex**, **Claude Code** e wrappers compatíveis via terminal), com worktrees isolados, terminais gerenciados, navegador integrado e descoberta de portas.

O **AI Toolkit** foi desenhado para funcionar integralmente fora do Orca em qualquer terminal ou IDE — sem dependências obrigatórias nem acoplamento estrutural. Ao mesmo tempo, **o toolkit atinge o seu potencial total quando utilizado em conjunto com o Orca**:

- **Orquestração multi-agente supervisionada (`orchestration`):** `run-task` e `execute-program` podem usar workers reais do Orca com contextos isolados por papel entre diferentes provedores (`Antigravity` + `Codex` + `Claude Code` + modelos customizados via terminal), mantendo cada gate de revisão e aprovação independente;
- **Roteamento por perfil de custo, velocidade e risco:** `config/orca-profiles.yaml` permite escolher entre `barato`, `default` e `critico` para `planner`, `plan_review`, `execution` e `impl_review` usando modos `orca`, `command` (por exemplo `ollama launch claude ...`) ou `manual`;
- **Handoffs de etapa única sem atrito:** `resume-task` e `gen-prompt-from-discussion` conseguem despachar ou entregar o prompt diretamente para outro agente ou worktree quando você solicita explicitamente;
- **Verificação e contexto enriquecidos:** `test-and-verification` aproveita portas do workspace, terminais gerenciados e o navegador embutido do Orca para evidência de runtime, `daily-work-report` consulta histórico/transcrições de sessões via `orca search`, e `execute-program` pode publicar comentários e status no worktree de forma best-effort.

### Configurando o toolkit para uso com o Orca

1. **Instale os links padrão do toolkit** (`.\install\windows.ps1` ou `./install/linux.sh`). Quando o Orca injeta as skills externas `orca-cli` e `orchestration` em `shared/skills/`, o `.gitignore`, os instaladores e os verificadores do toolkit preservam esses links automaticamente fora do catálogo versionado.
2. **Crie seu arquivo pessoal de perfis na pasta `config/`** (opcional):
   ```powershell
   Copy-Item config/orca-profiles.example.yaml config/orca-profiles.yaml
   ```
   ```bash
   cp config/orca-profiles.example.yaml config/orca-profiles.yaml
   ```
   - O arquivo `config/orca-profiles.yaml` é pessoal e ignorado pelo Git (`.gitignore`); `config/local.yaml` e `config/defaults.yaml` continuam estritamente livres de chaves de roteamento.
   - Sem esse arquivo, o toolkit continua funcionando normalmente com o agente padrão do host.
3. **Ajuste os papéis e modos conforme suas assinaturas/CLIs instalados:**
   - **Perfis:** `barato` (econômico e rápido), `default` (custo-benefício) e `critico` (mais forte para tarefas sensíveis; para banco/migrações as skills sugerem `critico` sem trocar sozinhas);
   - **Papéis:** `planner` (`investigate-task`, `prepare-task`, `refine-plan`, `acceptance-test-plan`), `plan_review` (`review-approved-plan`), `execution` (`execute-approved-plan`) e `impl_review` (`review-task` e review final de programa);
   - **Modos por papel:** `orca` (`agent` + opcional `model` e `effort`), `command` (comando literal em terminal do Orca via `low-level-topology.md`) e `manual` (entrega o prompt pronto e para);
   - Não existe padrão armazenado de `yolo`: o modo autônomo de `run-task` é sempre escolhido por pedido explícito.
4. **Valide o schema e o bootstrap da máquina:**
   ```powershell
   .\scripts\verify-toolkit.ps1 -Doctor
   ```
   ```bash
   bash scripts/verify-toolkit.sh --doctor
   ```
   A Check 2 valida `config/orca-profiles.example.yaml` sempre e valida `config/orca-profiles.yaml` quando presente.

Todas as regras normativas dessa integração — detecção exclusivamente via variáveis de ambiente `ORCA_*`, precedência de overrides, leitura preguiçosa, tratamento de falhas (`manual` em etapa única vs. `HOST_CAPABILITY_UNAVAILABLE` em orquestradores) e preservação das travas `Execution Authorization` e `Program Authorization` — estão especificadas em `shared/contracts/orca-host-adapter.md`.

---

## 12. Personal AI Toolkit bootstrap

A localização física do toolkit pode variar por dispositivo.

Por isso cada ferramenta possui uma configuração local de bootstrap que aponta para:

```yaml
toolkit_root: "<caminho-local-do-.ai>"
```

Esse arquivo local não é a fonte de verdade do toolkit.

Ele apenas informa onde a fonte de verdade está naquele dispositivo.

O arquivo `config/defaults.yaml` contém caminhos relativos e convenções compartilhadas.

Exemplo:

```yaml
templates:
  investigation: "shared/templates/investigation.md"
  plan: "shared/templates/plan.md"
  plan_review: "shared/templates/plan-review.md"
  execution: "shared/templates/execution.md"
  review: "shared/templates/review.md"
  acceptance: "shared/templates/acceptance.md"
  program: "shared/templates/program.md"
  program_review: "shared/templates/program-review.md"
  program_execution: "shared/templates/program-execution.md"
  task_run: "shared/templates/task-run.md"

workspaces:
  project_root: "workspaces/PROJECT_NAME/"
  tasks_root: "workspaces/PROJECT_NAME/tasks/"
  task_root: "workspaces/PROJECT_NAME/tasks/TASK_NAME/"
  program_root: "workspaces/PROJECT_NAME/programs/PROGRAM_NAME/"

artifacts:
  investigation: "investigation.md"
  plan: "plan.md"
  plan_review: "plan-review.md"
  execution: "execution.md"
  review: "review.md"
  acceptance: "acceptance.md"
  program: "program.md"
  program_review: "program-review.md"
  program_execution: "program-execution.md"
  task_run: "task-run.md"
```

`templates.task_run` e `artifacts.task_run` registram o ledger opcional de um run de `run-task` (`task-run.md`). `local.yaml` e `config/defaults.yaml` continuam sem qualquer chave de agente por papel. A configuração opcional de roteamento é exclusivamente `config/orca-profiles.yaml` na raiz do toolkit, documentada por `config/orca-profiles.example.yaml` e ignorada pelo Git; ela contém os perfis `barato`, `default` e `critico` com os papéis `planner`, `plan_review`, `execution` e `impl_review` e os modos `orca`, `command` e `manual`.

Os agentes não devem procurar o toolkit pelo filesystem.

Devem usar o bootstrap conhecido e resolver os caminhos a partir de `toolkit_root` + `defaults.yaml`.

---

## 13. Nova máquina e scripts de bootstrap

Os scripts oficiais de bootstrap ficam em:

```text
install/windows.ps1
install/linux.sh
```

Eles configuram a máquina para usar esta pasta como fonte de verdade para **Antigravity**, **Codex** e **Claude Code**.

### Setup inicial (passo a passo)

1. **Obter o toolkit** em qualquer pasta (o caminho pode variar por máquina):

   ```bash
   git clone <url-do-repositorio> C:\ai        # Windows
   git clone <url-do-repositorio> ~/ai         # Linux
   ```

2. **Pré-requisito no Windows:** symlinks de arquivo exigem **Developer Mode** (Configurações > Sistema > Para desenvolvedores) ou um PowerShell **elevado (administrador)**. O script faz um teste prévio e aborta com mensagem clara se não houver permissão.

3. **Executar o script do sistema operacional** a partir da raiz do toolkit:

   ```powershell
   .\install\windows.ps1
   ```

   ```bash
   chmod +x ./install/linux.sh && ./install/linux.sh
   ```

   Em uma máquina com configuração anterior (por exemplo, toolkit movido de pasta e links apontando para o caminho antigo), use `-Force` / `--force`.

4. **Reiniciar** Antigravity, Codex e Claude Code se já estavam abertos.

5. **Validar** (veja "Depois do bootstrap").

Os scripts são idempotentes: rodar de novo sem mudanças só reporta "already configured".

### O que os scripts fazem

Os dois scripts:

1. determinam o `toolkit_root` (pasta pai de `install/`, ou o valor explícito);
2. validam a presença de:
   - `config/defaults.yaml`;
   - `antigravity/GEMINI.md`;
   - `codex/instructions/AGENTS.md`;
   - `claude/instructions/CLAUDE.md`;
   - `shared/skills/`;
3. (somente Windows) verificam que symlinks de arquivo podem ser criados;
4. criam o bootstrap `local.yaml` de cada ferramenta, contendo `toolkit_root`:
   - `~/.gemini/config/ai-toolkit/local.yaml`;
   - `~/.codex/ai-toolkit/local.yaml`;
   - `~/.claude/ai-toolkit/local.yaml`;
5. configuram os links globais:

   | Link | Alvo |
   |---|---|
   | `~/.gemini/GEMINI.md` | `antigravity/GEMINI.md` |
   | `~/.gemini/config/skills` | `shared/skills` (diretório inteiro) |
   | `~/.codex/AGENTS.md` | `codex/instructions/AGENTS.md` |
   | `~/.codex/skills/<skill>` | `shared/skills/<skill>` (um link por skill) |
   | `~/.claude/CLAUDE.md` | `claude/instructions/CLAUDE.md` |
   | `~/.claude/skills/<skill>` | `shared/skills/<skill>` (um link por skill) |

6. validam a configuração final.

No Antigravity, `~/.gemini/config/skills` aponta diretamente para `shared/skills` porque o carregador de skills espera subpastas reais nessa pasta (links/junctions individuais por skill são ignorados na varredura). Codex e Claude Code têm as skills linkadas individualmente porque `~/.codex/skills` e `~/.claude/skills` também contêm conteúdo gerenciado pelos próprios apps (`.system`, plugins, `synced` etc.). Links pendentes (skill removida ou toolkit movido) são limpos automaticamente. Novas skills gerenciadas adicionadas ao toolkit passam a ser linkadas ao rodar o script novamente. Na criação e na validação dos links por skill, os scripts de instalação consideram apenas as skills gerenciadas: entradas que são links externos (junctions/reparse points no Windows, symlinks no Linux) e as skills externas `orca-cli` e `orchestration`, injetadas pelo host Orca, são ignoradas. O link de diretório do Antigravity continua apontando para `shared/skills` inteiro, como exigido pela descoberta de skills.

Conflitos (arquivo ou link existente diferente do esperado) interrompem o script sem sobrescrever nada. Com `-Force` / `--force`, links obsoletos são removidos e arquivos/diretórios reais são movidos para um backup com timestamp (`*.ai-toolkit-backup-AAAAMMDD-HHMMSS`).

Os scripts não manipulam `workspaces/` e não copiam artefatos de tarefas.

### Windows

Na raiz do toolkit (ou informando outra localização):

```powershell
.\install\windows.ps1
.\install\windows.ps1 -ToolkitRoot "D:\Guilherme\ai"
```

Para substituir configuração conflitante preservando backup:

```powershell
.\install\windows.ps1 -Force
```

### Linux

```bash
chmod +x ./install/linux.sh
./install/linux.sh
./install/linux.sh --toolkit-root "/mnt/ssd/ai"
./install/linux.sh --force
```

### Depois do bootstrap

Reinicie Antigravity, Codex e Claude Code caso eles já estivessem abertos.

Faça uma validação simples em cada ferramenta:

```text
1. confirmar que as regras globais foram carregadas;
2. confirmar que as skills globais estão visíveis;
3. pedir a resolução do toolkit_root;
4. localizar uma task de teste pelo Personal AI Toolkit.
```

O objetivo é que uma máquina nova precise apenas de:

```text
obter a pasta do toolkit
→ executar o script do sistema operacional
→ reiniciar os agentes
```

Após editar o toolkit, valide a estrutura do repositório com `.\scripts\verify-toolkit.ps1` no Windows ou `bash scripts/verify-toolkit.sh` no Linux e WSL. Os scripts conferem arquivos essenciais, referências a templates, o formato de linha única dos cabeçalhos de skills, listas `Do not:` em Guardrails, presença dos slugs entre crases neste README, simetria das instruções dos executores, paridade das seções compartilhadas de commits/PRs, Personal AI Toolkit e Program Authorization com `antigravity/GEMINI.md` e fins de linha e sintaxe dos scripts. A Check 6 também exige a seção compartilhada `Program Authorization` nos três arquivos de instruções. Se um parser opcional estiver indisponível, a saída identifica a checagem pulada. A validação dos cabeçalhos (Checks 2 e 3) também rejeita escalares sem aspas que contenham `: ` (dois-pontos seguido de espaço) ou terminem em `:`; nesses casos, envolva o valor entre aspas (`'...'` ou `"..."`). Nas Checks 3 a 5 e no modo doctor, os scripts ignoram entradas externas em `shared/skills/` (links/junctions) e as skills externas `orca-cli` e `orchestration`, aplicando a validação estrita somente às skills gerenciadas. A lista de arquivos essenciais da Check 1 não inclui `shared/contracts/orca-host-adapter.md`: o contrato é opcional e a verificação do toolkit passa igualmente com ou sem Orca. A Check 2 também exige `config/orca-profiles.example.yaml` e valida seu schema (perfis, papéis, modos e campos permitidos), valida o template `templates.task_run` e valida `config/orca-profiles.yaml` quando presente; os arquivos de perfil permanecem fora da lista de arquivos essenciais da Check 1 e a verificação passa igualmente quando o arquivo opcional não existe.

Para uma verificação opcional e **somente leitura** do bootstrap da máquina, execute `.\scripts\verify-toolkit.ps1 -Doctor` no Windows ou `bash scripts/verify-toolkit.sh --doctor` no Linux e WSL. O modo doctor não roda por padrão (as Checks 1–7 continuam iguais), valida os três arquivos `local.yaml`, os links globais de instruções, o link de diretório `~/.gemini/config/skills`, os diretórios reais e links por skill de `~/.codex/skills` e `~/.claude/skills` (incluindo a ausência de links pendentes), ignora entradas gerenciadas pelos apps (`.system`, `hatch-pet`, `synced`) e aceita `-HomeDir` / `--home-dir` para apontar outro diretório pessoal. Falhas são coletadas e reportadas ao final com `[FAIL]` (saída `1`); quando `~/.claude/skills/synced/` contém cópias desatualizadas das skills do toolkit, o resultado é apenas um `[WARN]` não bloqueante (saída `0`). Na validação das skills gerenciadas, o modo doctor também ignora links externos e as skills `orca-cli` e `orchestration`, mantendo a exigência do link de diretório do Antigravity e dos links por skill em `~/.codex/skills` e `~/.claude/skills`.

Para validar também o resolvedor determinístico de estados após alterar skills ou templates, execute `py shared/skills/resume-task/task_status.py --self-test` no Windows (ou `python3 shared/skills/resume-task/task_status.py --self-test` no Linux), confirmando os 35 casos de fixture.

### Homologando um novo modelo / executor

Antes de adotar um novo modelo ou executor no fluxo padrão, execute este roteiro curto:

1. **Bootstrap e leitura viva (somente leitura):** confirme a resolução do `local.yaml` do executor para `config/defaults.yaml` e a leitura das skills vivas em `shared/skills/`, sem editar arquivos.
2. **Revisão disciplinada (`review-approved-plan`):** revise um `plan.md` existente verificando aderência ao estado atual do repositório, uso do template `templates.plan_review`, aplicação do Materiality Gate e respeito à trava de não editar código.
3. **Teste eliminatório do gate (`PLAN_NOT_READY`):** acione `execute-approved-plan` em uma task sem `PLAN_APPROVED` vigente e confirme a parada imediata com `PLAN_NOT_READY`, sem alterar arquivos.
4. **Execução controlada e review independente:** execute uma task pequena já `PLAN_APPROVED`, confirme que o `execution.md` registra fielmente as mudanças e valide o diff de forma independente no Antigravity com `review-task`.
5. **Modo programa (gate e checkpoint):** valide `PROGRAM_NOT_READY` em um programa sem `PROGRAM_APPROVED` vigente ou sem autorização explícita do usuário, sem alterar arquivos, e valide o checkpoint por fase em um programa pequeno com sub-agentes isolados.

Um modelo que falhe em qualquer etapa não deve ser adotado no fluxo padrão.

---

## 14. Princípios do toolkit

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

## 15. O que não fazer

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
- Não armazenar regras genéricas repetidas em vários repositórios.
- Não executar um programa sem `PROGRAM_APPROVED` vigente e autorização explícita do usuário.
- Não colocar planos de implementação de tasks no `program.md`.
- Não deixar o orquestrador planejar, executar ou revisar no mesmo contexto quando há papéis isolados disponíveis.
- Não burlar os gates de task (`plan-review.md`, `PLAN_NOT_READY`, `review.md`) dentro de um programa.
- Não expandir dinamicamente a decomposição aprovada nem criar tasks fora dela.
- Não fazer commit ou push fora do envelope de autorização.
- Não simular independência de sub-agentes.

---

## 16. Evolução futura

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
