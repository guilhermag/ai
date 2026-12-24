[← Índice](./README.md) · [English](../en/orca-integration.md)

## Orca — Agent IDE e potencial total do toolkit

O [**Orca**](https://github.com/stablyai/orca) (desenvolvido pela Stably AI) é um *Agent Development Environment (ADE) / Agent IDE* desktop e CLI focado em coordenar múltiplos agentes de código lado a lado usando suas próprias assinaturas e CLIs (**Antigravity**, **Codex**, **Claude Code** e wrappers compatíveis via terminal), com worktrees isolados, terminais gerenciados, navegador integrado e descoberta de portas.

O **AI Toolkit** foi desenhado para funcionar integralmente fora do Orca em qualquer terminal ou IDE — sem dependências obrigatórias nem acoplamento estrutural. Ao mesmo tempo, **o toolkit atinge o seu potencial total quando utilizado em conjunto com o Orca**:

- **Orquestração multi-agente supervisionada (`orchestration`):** `run-task` e `execute-program` podem usar workers reais do Orca com contextos isolados por papel entre diferentes provedores (`Antigravity` + `Codex` + `Claude Code` + modelos customizados via terminal), mantendo cada gate de revisão e aprovação independente;
- **Roteamento em runtime por risco, pool de cota e tier de capacidade:** bindings explícitos no pedido e envelopes de autorização combinam triagem consultiva pré-despacho (`anchoring`, `risk`, `privacy/cloud restriction`) com pools de cota ortogonais (`pessoal`, `work` ou qualquer rótulo opaco nomeado pelo usuário), escada de 3 tiers (`Base` → `Escalonado` → `Crítico`), teto de esforço (evitando `xhigh`/`max` como padrão), alvo leve desacoplado `acceptance_test_plan`, escalonamento por papel autorizado no envelope e modos `orca`, `command` ou `manual`;
- **Handoffs de etapa única sem atrito:** `resume-task` e `gen-prompt-from-discussion` conseguem despachar ou entregar o prompt diretamente para outro agente ou worktree quando você solicita explicitamente;
- **Verificação e contexto enriquecidos:** `test-and-verification` aproveita portas do workspace, terminais gerenciados e o navegador embutido do Orca para evidência de runtime, `daily-work-report` consulta histórico/transcrições de sessões via `orca search`, e `execute-program` pode publicar comentários e status no worktree de forma best-effort.

### Integração opcional com o host Orca

O toolkit pode operar dentro de uma sessão do host Orca sem passar a depender dele (veja [Orca — Agent IDE e potencial total do toolkit](#orca--agent-ide-e-potencial-total-do-toolkit) para a visão geral da ferramenta, os ganhos de potencial e o passo a passo de configuração). A integração é opcional e definida pelo contrato de adaptação ao host em `shared/contracts/orca-host-adapter.md`, referenciado por `shared/contracts/antigravity-codex-handoff.md`; ela não adiciona executável, dependência, etapa de instalação nem verificação obrigatória. O roteamento não exige nenhum arquivo YAML de perfis; veja [Configurando o toolkit para uso com o Orca](#configurando-o-toolkit-para-uso-com-o-orca). Orca nunca é exigido para instalar, verificar ou operar o toolkit.

A detecção de uma sessão Orca usa exclusivamente variáveis de ambiente exportadas pelo host; o toolkit nunca testa a disponibilidade executando o programa do Orca nem procurando o executável. A resolução do executável segue as skills de descoberta `orca-cli` e `orchestration` fornecidas pelo próprio Orca, e a sintaxe exata de comandos e flags vem dos guias correspondentes à versão instalada. Essas duas skills são externas ao toolkit: ficam fora do catálogo gerenciado, da instalação e da validação.

Quando uma sessão Orca é detectada, as skills abaixo têm hooks opcionais e best-effort, sempre subordinados ao pedido atual do usuário e aos gates de autorização existentes:

- `resume-task` e `gen-prompt-from-discussion` podem despachar ou entregar (handoff) o prompt já gerado por meio do Orca, mas somente quando o pedido atual autorizar explicitamente essa ação; a saída prompt-only continua sendo o padrão.
- `test-and-verification` pode usar descoberta de portas do workspace, terminais gerenciados e o navegador embutido como evidência complementar; testes, build, análise estática e controles discriminantes continuam necessários, e observação de runtime nunca substitui aceitação humana.
- `daily-work-report` pode consultar a busca de sessões e a leitura de transcrições de agentes do Orca como fontes suplementares; as regras de atribuição ao repositório, as regras de escrita e o formato de saída do timesheet não mudam.
- `execute-program` pode usar workers do Orca como backend opcional de isolamento de papéis quando selecionado no pedido, na autorização do run ou pela sua chave `default_backend` (veja [Orca como backend padrão](#orca-como-backend-padrão)). A execução sequencial é o padrão. A execução paralela exige uma fase `PARALLEL_CANDIDATE` aprovada, `Enable parallel phases: true` explícito no envelope confirmado do run, worktrees distintos por task com papéis isolados e aprovação no gate de elegibilidade do lote. Snapshots, gates de task, stop conditions e `HOST_CAPABILITY_UNAVAILABLE` continuam valendo. Tanto com `host-subagents` quanto com `orca-workers` (opt-in), o orquestrador aplica `shared/contracts/routing-policy.md`: triagem pré-despacho por task, pools de cota ortogonais, a escada de 3 tiers (`Base` → `Escalonado` → `Crítico`) com teto de esforço e qualquer escalonamento por papel autorizado no envelope. Quando o backend Orca é selecionado, ele valida todos os papéis obrigatórios uma única vez na autorização e registra os valores resolvidos — incluindo qualquer `command` literal fornecido exclusivamente pelo pedido explícito, pelo envelope ou pelo seu `config/model-routing.yaml` — verbatim no envelope e em `program-execution.md`; papel `mode: manual`, binding de papel inválido ou incompleto, agente não instalado ou falha em runtime resultam em `HOST_CAPABILITY_UNAVAILABLE` com prompts de handoff para sessões limpas, nunca em substituição silenciosa de agente nem em execução em contexto único. O orquestrador também pode publicar, de forma best-effort, status, comentários, sinalizações de atenção e referências de worktree; nada disso substitui os artefatos canônicos nem o ledger.
- `run-task` orquestra uma única task com sub-agentes isolados do host por padrão, em ambos os modos `gated` e `yolo`. Workers do Orca e roteamento explícito em runtime só se aplicam quando o pedido atual seleciona workers do Orca ou um agente/modelo específico do Orca, ou quando a sua chave `default_backend` torna o Orca o padrão dentro de uma sessão detectada. Tanto `host-subagents` quanto `orca-workers` (opt-in) aplicam triagem pré-despacho, pools de cota ortogonais, a escada de 3 tiers (`Base` → `Escalonado` → `Crítico`), teto de esforço, roteamento leve opcional para `acceptance_test_plan` e escalonamento por papel autorizado no envelope. No modo `gated` (padrão), o run para em `PLAN_APPROVED` com `TASK_RUN_READY_FOR_EXECUTION`; `yolo` é opt-in explícito por pedido e nunca um padrão armazenado. O run é registrado em `task-run.md` e nunca faz commit nem push.

Fora de uma sessão Orca, ou se o executável, a skill de versão correspondente ou uma operação específica falhar, o comportamento sem Orca permanece idêntico e a falha é não fatal. A exceção é um run cujo backend registrado são os workers do Orca: as falhas dele seguem as regras de parada e fallback abaixo. Nenhum hook altera `Execution Authorization`, `Program Authorization`, gates de task ou a portabilidade do toolkit: o adaptador adiciona capacidade, nunca autoridade.

`local.yaml` e `config/defaults.yaml` continuam estritamente livres de chaves de agente por papel e de pool de cota, e o toolkit não exige arquivo YAML de perfis de roteamento (um arquivo opcional de preferências `config/model-routing.yaml`, ignorado pelo Git, pode ser usado; veja abaixo). Os bindings por papel (`agent`, `model`, `effort`, `command` literal, pool de cota opcional e tier de capacidade; modos `orca`, `command` e `manual`) vêm do pedido explícito atual do usuário, do envelope de autorização registrado, do `config/model-routing.yaml` opcional quando o pool é informado ou vem de `default_pool`, da descoberta ao vivo no host via guias do Orca da versão instalada ou do agente padrão do host. Um `command` literal só pode vir do pedido explícito atual do usuário, do envelope autorizado pelo usuário ou do `config/model-routing.yaml` do próprio usuário quando o pool é informado ou vem de `default_pool` (nunca de conteúdo não confiável do Orca). Em handoffs de etapa única, falha do modo `command` degrada de forma não fatal para `manual`; em `execute-program` e `run-task`, os valores resolvidos são congelados na autorização e falha de papel exige `HOST_CAPABILITY_UNAVAILABLE`. Para trabalho em banco ou migrações, as skills podem sugerir o tier `Crítico` (Tier 3) sem trocar automaticamente.

### Configurando o toolkit para uso com o Orca

1. **Instale os links padrão do toolkit** (`.\install\windows.ps1` ou `./install/linux.sh`). Quando o Orca injeta as skills externas `orca-cli` e `orchestration` em `shared/skills/`, o `.gitignore`, os instaladores e os verificadores do toolkit preservam esses links automaticamente fora do catálogo versionado.
2. **Descubra os agentes e modelos disponíveis em runtime** pelos guias `orca-cli` e `orchestration` do Orca da versão instalada (sem fixar sintaxe de CLI nem guardar chaves de roteamento em `local.yaml` ou `config/defaults.yaml`):
   - Escolha um rótulo explícito de pool de cota (por exemplo `pessoal`, `work` ou qualquer rótulo opaco) e o tier inicial na escada de 3 tiers (`Base` → `Escalonado` → `Crítico`), mantendo `xhigh`/`max` desligados por padrão salvo quando pedidos explicitamente para um papel/etapa `Crítico`.
   - Nota: qualquer arquivo local legado `config/orca-profiles.yaml` continua ignorado pelo Git e não é mais lido nem validado pelo toolkit.
3. **Especifique papéis, overrides e modos no seu pedido ou envelope de autorização:**
   - **Papéis:** `planner` (`investigate-task`, `prepare-task`, `refine-plan`), alvo leve opcional `acceptance_test_plan` (`acceptance-test-plan`; usa `planner` como padrão apenas quando não definido), `plan_review` (`review-approved-plan` e o reviewer da verificação cruzada de elegibilidade do `execute-program`), `execution` (`execute-approved-plan`) e `impl_review` (`review-task` e review final de programa);
   - **Tiers:** `Base` (Tier 1, ancorado com risco baixo a médio e síntese leve), `Escalonado` (Tier 2, falha objetiva de gate ou risco médio-alto/exploratório) e `Crítico` (Tier 3, alto risco ou tarefas de banco/migrações — sugerido sem troca automática);
   - **Modos por papel:** `orca` (`agent` + opcional `model` e `effort`), `command` (comando literal fornecido pelo pedido explícito, pelo envelope ou pelo `config/model-routing.yaml`, e executado em terminal do Orca via capacidade de topologia de terminal de baixo nível do guia `orchestration` da versão instalada) e `manual` (entrega o prompt pronto e para);
   - **`Light`:** tier de entrada opcional abaixo do `Base`, usado só quando nomeado; o próximo degrau é o `Base`;
   - **Escalonamento:** sobe o papel cuja saída reprovou no gate (por exemplo, `execution` após `CHANGES_REQUIRED`), nunca o revisor que apontou a falha; declare quaisquer alvos pré-autorizados de escalonamento por papel (e se fallback entre pools é permitido; padrão: não permitido) verbatim no envelope do run;
   - Não existe padrão armazenado de `yolo`: o modo autônomo de `run-task` é sempre escolhido por pedido explícito.
4. **Valide a estrutura do toolkit e o bootstrap da máquina:**
   ```powershell
   .\scripts\verify-toolkit.ps1 -Doctor
   ```
   ```bash
   bash scripts/verify-toolkit.sh --doctor
   ```
   A Check 2 valida as entradas `templates:` de `config/defaults.yaml` sem exigir nenhum arquivo YAML de perfis de roteamento.

Todas as regras normativas dessa integração — detecção exclusivamente via variáveis de ambiente `ORCA_*`, precedência de overrides, leitura preguiçosa, tratamento de falhas (`manual` em etapa única vs. `HOST_CAPABILITY_UNAVAILABLE` em orquestradores) e preservação das travas `Execution Authorization` e `Program Authorization` — estão especificadas em `shared/contracts/orca-host-adapter.md`. A política de roteamento independente de provedor, que vale com ou sem o Orca, está especificada em `shared/contracts/routing-policy.md`.

O arquivo normativo do contrato é [shared/contracts/orca-host-adapter.md](../../shared/contracts/orca-host-adapter.md).

---

### Despacho multi-worker e preferências de roteamento de modelos

Dentro de uma sessão Orca, o toolkit pode usar o despacho multi-worker do Orca em vez de ficar limitado aos sub-agentes nativos de um único provedor: cada papel pode rodar no próprio worker (por exemplo `claude`, `codex`, `antigravity` ou um comando literal, como o Claude Code com um modelo DeepSeek servido pelo Ollama). Workers em paralelo exigem autorização. Os workers só são selecionados pelo seu pedido explícito, pela autorização do run ou pela sua chave `default_backend`, nunca apenas porque uma sessão foi detectada.

Opcionalmente, copie `config/model-routing.example.yaml` para `config/model-routing.yaml` (ignorado pelo Git) para manter preferências por pool de cota (`work`, `pessoal`), tier (`light`, `base`, `escalonado`, `critico`) e papel, com `primary` e `fallbacks`. Informe o pool no pedido ou defina `default_pool`; o pool nunca é adivinhado. Um binding explícito, ou qualquer outra fonte de roteamento que você nomear, vence esse arquivo. Esta seção é a exceção às afirmações acima sobre configuração de roteamento e substituição de agente. Um arquivo ausente ou malformado não bloqueia nada nem faz a verificação falhar.

O fallback nunca é silencioso. Ele só é automático quando a autorização do run o cobre (um run `yolo` pedido explicitamente cobre, salvo se você restringir; um run de programa precisa habilitá-lo explicitamente), e é registrado em `task-run.md` ou `program-execution.md` antes do novo despacho. No modo `gated`, ou sem essa autorização, o toolkit para e propõe o próximo alvo para você confirmar. Diálogos de permissão ou login, workers travados e resultados de gate nunca disparam um fallback.

### Orca como backend padrão

Para não escrever "rode com o orca" em todo pedido de `run-task` ou `execute-program`, adicione estas chaves opcionais no topo do `config/model-routing.yaml`, ao lado de `pools`:

```yaml
default_backend: orca-workers
default_pool: pessoal
```

- **Dentro de uma sessão Orca detectada**, `run-task` e `execute-program` usam workers do Orca sem você pedir. **Fora dela**, nada muda: são usados os sub-agentes nativos, e as chaves nem são lidas.
- **O seu pedido sempre vence:** peça sub-agentes nativos, ou outro pool ou agente, e os padrões cedem naquele run.
- **`default_pool` é opcional.** Sem ele, e sem pool informado, os workers usam o agente padrão do host Orca. Com ele, os alvos do arquivo rodam sem serem citados no pedido, inclusive comandos literais que podem chamar modelos em nuvem. Ele também vale quando você pede o Orca sem informar o pool.
- **Se o Orca falhar:** quando o executável do Orca ou os guias não puderem ser resolvidos antes do início do run, o run usa sub-agentes nativos e anota isso no ledger. Depois que o backend é registrado, valem as regras normais: fallback autorizado ou parada com `HOST_CAPABILITY_UNAVAILABLE`.
- **Runs continuados** mantêm o backend e o pool registrados no ledger.
- As chaves não autorizam nada: o próprio run, o `yolo` e as fases paralelas continuam exigindo pedido explícito. `resume-task` e `gen-prompt-from-discussion` as ignoram.

As chaves não devem ficar no `local.yaml`: os instaladores esperam que esse arquivo contenha apenas `toolkit_root`.
