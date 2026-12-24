[← Índice](./README.md) · [English](../en/workflows.md)

## Fluxo padrão de uma tarefa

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

Runs de uma única task orquestrados por `run-task` (modos `gated` e `yolo`) registram autorização, backend, triagem, pool de cota, tier inicial, snapshot de roteamento, log de escalonamento, transições de gate, nota de calibração consultiva e estado final em `task-run.md`; `acceptance.md` continua sendo o roteiro de validação manual quando aplicável.

Após `APPROVED`, a consolidação opcional de conhecimento pós-entrega via `repository-cartographer` pode ser recomendada junto ao `acceptance-test-plan`; isso não adiciona estado formal novo e exige autorização explícita do usuário.

Fluxo de programa:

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

O detalhe do fluxo de programa está em [Fluxo de programa](#fluxo-de-programa).

---

## Regra de mudança de fase

**Mudança de fase exige intenção explícita do usuário.**

Investigar, planejar, aprovar um artefato ou finalizar um review **não autoriza automaticamente implementação**.

Em especial:

- `/prepare-task` nunca deve alterar o código do projeto;
- aprovação automática de artefato não significa autorização para implementar;
- `refine-plan` modifica somente o plano e apenas acrescenta registros de fechamento dos findings ao `plan-review.md`;
- `review-approved-plan` nunca implementa;
- `/review-task` nunca corrige o código automaticamente;
- `repository-cartographer` altera a documentação do repositório-alvo somente com autorização explícita do usuário; recomendações de pós-entrega do `/review-task` e do `execute-program` são estritamente consultivas;
- `check-docs` é estritamente somente leitura: reporta desvios de documentação em um diff pendente e nunca altera documentação nem código-fonte;
- `execute-approved-plan` só deve alterar código quando o prompt atual pedir explicitamente implementação ou execução;
- `PROGRAM_APPROVED` não é autorização de execução do programa: um run exige pedido explícito do usuário e um envelope de autorização registrado em `program.md`;
- `prepare-program` e `review-program` nunca alteram o código do projeto.

---

## Estados principais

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

## Rotina operacional recomendada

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

### Etapa H — consolidação de conhecimento pós-entrega quando aplicável

Depois de um `APPROVED` técnico ou de um `PROGRAM_COMPLETED`, o `repository-cartographer` pode consolidar conhecimento durável e living specs na documentação do próprio repositório-alvo versionada no Git.

As entradas são os artefatos da task (`plan.md`, `execution.md`, `review.md`) ou do programa (`program.md`, `program-execution.md`, além dos artefatos relevantes das tasks) resolvidos pela configuração do toolkit, junto com o diff final.

Antes de editar, a skill aplica um filtro de materialidade. Bugfixes rotineiros, ajustes cosméticos, refatorações internas puramente locais e mudanças já documentadas com precisão são ignorados. A consolidação se limita a contratos duráveis, regras de domínio, decisões de arquitetura, fronteiras, armadilhas não óbvias e âncoras de verificação.

A saída é a verdade atual do sistema em tempo presente, seguindo as convenções de documentação já existentes no projeto-alvo. Quando o projeto já possui seu próprio modelo de documentação para specs, SDD, ADRs, arquitetura ou ciclos de desenvolvimento, a skill o segue; somente quando não existe estrutura equivalente ela recorre ao seu próprio padrão conciso, organizado por módulo, área ou capacidade. Textos brutos de `plan.md`, `plan-review.md`, `execution.md`, `review.md`, `program.md`, `program-review.md` e `program-execution.md`, slugs de task e diários cronológicos de mudança nunca são despejados no repositório.

Esta etapa não adiciona estado formal novo. Ela só roda quando o usuário a autoriza explicitamente em um pedido separado, e nunca modifica o código-fonte do projeto, faz commit ou push.

---

### Verificação de desvio de documentação antes de commit ou PR (`check-docs`)

Antes de um commit ou pull request, o `check-docs` audita um diff pendente (mudanças em stage, a working tree ou um intervalo `<base>..HEAD`) contra a documentação, specs, SDD, ADRs, READMEs e instruções de agentes (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) já existentes no projeto-alvo.

Ele aplica um filtro rápido de materialidade e então reporta, com base em evidências, contradições, afirmações desatualizadas, omissões materiais (como flags de CLI, endpoints, schemas, variáveis de ambiente, fluxos ou armadilhas alterados) e lacunas de paridade bilíngue ou de referências cruzadas. Ele lê a documentação do mesmo snapshot do diff auditado (o índice para mudanças em stage, o commit de destino para um intervalo) e executa as verificações de documentação do projeto somente quando elas comprovadamente não alteram nada e o snapshot auditado é a working tree; caso contrário, reporta-as como ignoradas. Ele nunca deixa o Git executar um filtro clean ou process configurado nem um hook de monitor do sistema de arquivos, e reporta um caminho filtrado alterado como não auditado em vez de atualizado.

O relatório é volátil e fica na conversa. Ele retorna `DOCS_UP_TO_DATE`, `DOCS_UPDATE_RECOMMENDED`, `DOCS_AUDIT_INCOMPLETE`, `NO_DIFF_TO_CHECK` ou `SCOPE_TOO_BROAD`. Nenhum deles é estado formal de handoff, e a skill não cria nada em `workspaces/`.

O `check-docs` nunca altera documentação nem código-fonte. Atualizações estruturais recomendadas ou consolidação de living specs são escritas separadamente pelo `repository-cartographer`, somente com autorização explícita do usuário.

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
   caminho sequencial, na ordem de dependências:
     prepare-task → review-approved-plan → refine-plan/revalidação quando necessário
     → execute-approved-plan → review-task → acceptance-test-plan quando aplicável
     → atualização do ledger
   em cada fase: verificação de integração
→ checkpoint de fase (PROGRAM_PAUSED, por padrão)
→ verificação de integração final + review final independente
→ PROGRAM_COMPLETED
```

Os padrões são checkpoint `PHASE`, sub-agentes locais em contextos limpos (workers do Orca dentro de uma sessão Orca detectada quando `default_backend: orca-workers` está definido; veja [Orca como backend padrão](./orca-integration.md#orca-como-backend-padrão)), execução sequencial e política de commit `NONE`. O orquestrador nunca faz push.

A execução sequencial é o padrão. A execução paralela exige uma fase `PARALLEL_CANDIDATE` aprovada, `Enable parallel phases: true` explícito no envelope confirmado do run, worktrees distintos por task com papéis isolados e aprovação no gate de elegibilidade do lote. O checkpoint `TASK` usa o caminho sequencial. Em uma fase candidata, verifique a base comum em cada worktree e exija `PLAN_APPROVED` vigente para todas as tasks candidatas à execução antes do gate de elegibilidade do lote. O gate combina checagens mecânicas e uma revisão semântica isolada. O ledger registra o modo efetivo e o motivo. Com `NONE`, o orquestrador integra os deltas entre as árvores registradas das tasks com um índice temporário, verifica a identidade da árvore e não cria commits. As dependências só são liberadas após as verificações de integração aplicáveis.

O usuário pode retomar um `PROGRAM_PAUSED`/`PROGRAM_INCOMPLETE` com autorização explícita; o orquestrador não expande o escopo nem cria tasks fora da decomposição aprovada.

Depois de `PROGRAM_COMPLETED`, o `execute-program` pode incluir uma recomendação consultiva estritamente somente leitura para executar a consolidação pós-entrega do `repository-cartographer` em uma invocação separada e autorizada.

### Retomar uma task (`resume-task`)

Quando uma tarefa já tem artefatos em `workspaces/PROJECT_NAME/tasks/TASK_NAME/` e você quer continuar de onde parou sem adivinhar a etapa:

- acione `/resume-task` (ou consulte diretamente `py -3 shared/skills/resume-task/task_status.py --task <TASK_NAME> --json`, ou `--next`, no Windows; `python3` no Linux);
- o script é determinístico e somente leitura: lê `plan-review.md`, `execution.md`, `review.md` e `acceptance.md`, reporta estado atual, próxima skill, necessidade de autorização, evidências e mensagem pronta;
- se você pedir explicitamente despacho no Orca, `resume-task` envia apenas a próxima etapa única já resolvida, sem encadear fases nem pular gates.

### Orquestrar uma task única (`run-task`)

Quando você quer conduzir uma única task automaticamente por papéis isolados sem escrever um `program.md`:

- **Modo padrão (`gated`):** roda preparação e review de plano em contextos isolados e para exatamente em `PLAN_APPROVED` (`TASK_RUN_READY_FOR_EXECUTION`), antes de qualquer mudança de código;
- **Modo `yolo` (opt-in explícito por pedido):** quando você autoriza explicitamente no prompt atual, encadeia execução e review final (e `acceptance-test-plan` quando aplicável), parando em `TASK_RUN_COMPLETED` ou `TASK_RUN_BLOCKED` — nunca faz commit nem push;
- **Backend de isolamento:** usa `host-subagents` por padrão; workers do Orca (`orca-workers`) e roteamento explícito em runtime entram apenas quando o pedido atual os seleciona, ou quando `default_backend: orca-workers` está definido e uma sessão Orca é detectada (veja [Orca como backend padrão](./orca-integration.md#orca-como-backend-padrão));
- o run é registrado em `task-run.md` (autorização verbatim, backend, triagem, pool de cota, tier, snapshot de roteamento, log de escalonamento, transições de gate e nota de calibração consultiva).

---
