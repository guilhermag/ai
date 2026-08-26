# AI Toolkit

Toolkit pessoal para coordenar o uso complementar de **Antigravity** e **Codex** em atividades de engenharia de software.

O objetivo deste repositório é manter uma fonte única, portátil e versionável para regras, skills, templates e artefatos operacionais usados pelos dois agentes.

---

## 1. Modelo mental

A dupla possui responsabilidades deliberadamente diferentes:

### Antigravity — investigação, planejamento e revisão

Responsável principalmente por:

- entender a tarefa;
- consultar o conhecimento existente do projeto;
- investigar o repositório;
- separar fatos, inferências e hipóteses;
- verificar se a tarefa já está implementada total ou parcialmente;
- produzir a investigação;
- produzir e refinar o plano;
- revisar a implementação final.

### Codex — revisão de executabilidade, implementação e verificação

Responsável principalmente por:

- revisar o plano antes da execução;
- identificar lacunas técnicas, contratos e ambiguidades;
- executar somente um plano suficientemente refinado;
- preferir a menor mudança correta;
- testar e verificar a implementação;
- produzir o relatório de execução.

A regra central é:

> **Antigravity é o owner do entendimento e do plano. Codex é o reviewer técnico e executor. Antigravity volta a atuar como reviewer independente após a execução.**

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
CODEX
review-approved-plan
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
 └───────┬───────┘
         ▼
READY_FOR_IMPLEMENTATION
         │
         │ requer pedido explícito do usuário
         ▼
CODEX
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
               │
               ▼
             CODEX
          corrige somente
          os findings válidos
               │
               ▼
          novo review
```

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
- `execute-approved-plan` só deve alterar código quando o prompt atual pedir explicitamente implementação ou execução.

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
  O plano está suficientemente completo e executável.

- `PLAN_REFINEMENT_REQUIRED`  
  Existem lacunas ou ambiguidades que devem ser tratadas antes da execução.

- `NEEDS_MORE_INVESTIGATION`  
  O próprio review revelou falta de evidência.

### Refinamento

- `PLAN_REFINED`  
  O plano foi atualizado após validação dos findings.

- `PLAN_UNCHANGED`  
  O feedback externo foi analisado, mas o plano original permaneceu correto.

### Execução

- `IMPLEMENTED`  
  A implementação e a verificação foram concluídas.

- `PLAN_BLOCKED`  
  O Codex encontrou uma premissa materialmente falsa que exige replanejamento.

- `PLAN_NOT_READY`  
  O plano ainda possui findings ou estado que impedem execução.

### Review final

- `APPROVED`
- `CHANGES_REQUIRED`

---

## 5. Estrutura do toolkit

```text
.ai/
├── README.md
├── config/
│   └── defaults.yaml
├── shared/
│   └── templates/
│       ├── investigation.md
│       ├── plan.md
│       ├── execution.md
│       └── review.md
├── antigravity/
│   ├── GEMINI.md
│   └── skills/
├── codex/
│   ├── instructions/
│   └── skills/
└── workspaces/
    └── PROJECT_NAME/
        └── tasks/
            └── TASK_NAME/
                ├── investigation.md
                ├── plan.md
                ├── execution.md
                └── review.md
```

### Responsabilidades por área

`config/`  
Configuração estrutural versionável do toolkit.

`shared/templates/`  
Templates canônicos de artefatos compartilhados pelos agentes.

`antigravity/`  
Regras e skills específicas do Antigravity.

`codex/`  
Regras e skills específicas do Codex.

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
- plano de testes;
- critérios de aceite;
- riscos;
- premissas;
- notas para handoff.

### `execution.md`

Owner: Codex.

Registra:

- plano utilizado;
- mudanças realizadas;
- arquivos alterados;
- testes e verificações;
- resultados;
- critérios de aceite;
- desvios do plano;
- problemas encontrados;
- limitações e riscos restantes.

### `review.md`

Owner: Antigravity.

Registra:

- aderência ao plano;
- critérios de aceite;
- findings;
- controle de escopo;
- qualidade da verificação;
- riscos de regressão;
- veredito final.

---

## 8. Skills do Antigravity

### Skills especializadas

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

### Skills de orquestração

- `investigate-task`
- `prepare-task`
- `review-task`

Essas skills devem ser chamadas explicitamente quando o fluxo completo for desejado.

---

## 9. Skills do Codex

- `review-approved-plan`  
  Faz review independente do plano sem implementar.

- `execute-approved-plan`  
  Executa um plano suficientemente refinado e autorizado.

- `minimal-change`  
  Prioriza a menor mudança correta e evita expansão desnecessária de escopo.

- `test-and-verification`  
  Exige evidência apropriada antes de considerar a implementação concluída.

---

## 10. Rotina operacional recomendada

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

No Codex:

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

### Etapa C — refinar quando necessário

No Antigravity:

```text
Use `refine-plan` para a task `<task-name>`.

Revalide os findings do review do Codex contra o repositório
e atualize o plano somente quando houver evidência.

Não implemente nada.
```

O Antigravity continua sendo o owner do `plan.md`.

---

### Etapa D — executar

Somente depois do plano estar pronto e com autorização explícita.

No Codex:

```text
Implemente a task `<task-name>` usando o plano aprovado
e a skill `execute-approved-plan`.
```

O Codex deve:

1. localizar os artefatos pelo AI Toolkit;
2. validar premissas materiais;
3. usar `minimal-change`;
4. implementar incrementalmente;
5. usar `test-and-verification`;
6. revisar o diff;
7. produzir `execution.md`.

Se uma premissa material do plano estiver errada:

```text
PLAN_BLOCKED
```

O Codex não deve redesenhar silenciosamente a solução.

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

Se houver `CHANGES_REQUIRED`:

1. Codex corrige somente os findings válidos e dentro do escopo;
2. atualiza a verificação e o `execution.md` quando necessário;
3. Antigravity executa novo `/review-task`;
4. repetir até `APPROVED`.

---

## 11. Personal AI Toolkit bootstrap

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
  execution: "shared/templates/execution.md"
  review: "shared/templates/review.md"

workspaces:
  project_root: "workspaces/PROJECT_NAME/"
  tasks_root: "workspaces/PROJECT_NAME/tasks/"
  task_root: "workspaces/PROJECT_NAME/tasks/TASK_NAME/"

artifacts:
  investigation: "investigation.md"
  plan: "plan.md"
  execution: "execution.md"
  review: "review.md"
```

Os agentes não devem procurar o toolkit pelo filesystem.

Devem usar o bootstrap conhecido e resolver os caminhos a partir de `toolkit_root` + `defaults.yaml`.

---

## 12. Nova máquina

O bootstrap manual de uma nova máquina consiste principalmente em:

1. disponibilizar/clonar/sincronizar a pasta `.ai`;
2. criar o `local.yaml` de cada ferramenta com o `toolkit_root` correto;
3. recriar os links simbólicos/junctions necessários;
4. confirmar que Antigravity e Codex enxergam suas regras globais e skills;
5. testar resolução dos templates e workspaces.

No futuro esse processo pode ser automatizado por scripts como:

```text
install/windows.ps1
install/linux.sh
```

---

## 13. Princípios do toolkit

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

Codex revisa e executa.

### Menor mudança correta

Evitar refactors, modernizações e abstrações não necessárias.

### Verificação baseada em risco

Compilação não prova comportamento.

Testes devem demonstrar o que mudou.

### Review independente após execução

Quem executou não é o único responsável por declarar sucesso.

### Conhecimento durável volta para o projeto

O toolkit não deve se tornar uma knowledge base paralela dos repositórios.

---

## 14. O que não fazer

- Não copiar manualmente planos inteiros entre agentes quando os artefatos já estão no toolkit.
- Não permitir que `/prepare-task` implemente código.
- Não executar plano ainda marcado como `READY_FOR_PLAN_REVIEW`.
- Não aplicar feedback do Codex ao plano sem revalidar no Antigravity.
- Não permitir que o Codex redesenhe silenciosamente um plano bloqueado.
- Não considerar teste passando como prova suficiente se ele não cobre o comportamento alterado.
- Não transformar toda descoberta de uma task em documentação permanente.
- Não armazenar regras genéricas repetidas em vários repositórios.

---

## 15. Evolução futura

Depois que o fluxo estiver estável em tarefas reais, o toolkit pode evoluir com:

- scripts automáticos de bootstrap;
- integração GitHub/GitLab/Jira;
- CI;
- observabilidade e logs;
- banco read-only para investigação;
- hooks determinísticos;
- formatters e validações automáticas;
- novos artefatos somente quando trouxerem ganho real;
- novas skills criadas a partir de padrões repetidos no uso.

A prioridade é manter o toolkit como um sistema útil de engenharia, não como uma coleção de prompts.
