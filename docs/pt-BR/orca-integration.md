[← Índice](./README.md) · [English](../en/orca-integration.md)

## Orca — Agent IDE e potencial total do toolkit

O [**Orca**](https://github.com/stablyai/orca) (desenvolvido pela Stably AI) é um *Agent Development Environment (ADE) / Agent IDE* desktop e CLI focado em coordenar múltiplos agentes de código lado a lado usando suas próprias assinaturas e CLIs (**Antigravity**, **Codex**, **Claude Code** e wrappers compatíveis via terminal), com worktrees isolados, terminais gerenciados, navegador integrado e descoberta de portas.

O **AI Toolkit** foi desenhado para funcionar integralmente fora do Orca em qualquer terminal ou IDE — sem dependências obrigatórias nem acoplamento estrutural. Ao mesmo tempo, **o toolkit atinge o seu potencial total quando utilizado em conjunto com o Orca**:

- **Orquestração multi-agente supervisionada (`orchestration`):** `run-task` e `execute-program` podem usar workers reais do Orca com contextos isolados por papel entre diferentes provedores (`Antigravity` + `Codex` + `Claude Code` + modelos customizados via terminal), mantendo cada gate de revisão e aprovação independente;
- **Roteamento por perfil de custo, velocidade e risco:** `config/orca-profiles.yaml` permite escolher entre `barato`, `default` e `critico` para `planner`, `plan_review`, `execution` e `impl_review` usando modos `orca`, `command` (por exemplo `ollama launch claude ...`) ou `manual`;
- **Handoffs de etapa única sem atrito:** `resume-task` e `gen-prompt-from-discussion` conseguem despachar ou entregar o prompt diretamente para outro agente ou worktree quando você solicita explicitamente;
- **Verificação e contexto enriquecidos:** `test-and-verification` aproveita portas do workspace, terminais gerenciados e o navegador embutido do Orca para evidência de runtime, `daily-work-report` consulta histórico/transcrições de sessões via `orca search`, e `execute-program` pode publicar comentários e status no worktree de forma best-effort.

### Integração opcional com o host Orca

O toolkit pode operar dentro de uma sessão do host Orca sem passar a depender dele (veja [Orca — Agent IDE e potencial total do toolkit](#orca--agent-ide-e-potencial-total-do-toolkit) para a visão geral da ferramenta, os ganhos de potencial e o passo a passo de configuração). A integração é opcional e definida pelo contrato de adaptação ao host em `shared/contracts/orca-host-adapter.md`, referenciado por `shared/contracts/antigravity-codex-handoff.md`; ela não adiciona executável, dependência, etapa de instalação nem verificação obrigatória. A única configuração opcional de roteamento é o arquivo `config/orca-profiles.yaml` descrito em [Configurando o toolkit para uso com o Orca](#configurando-o-toolkit-para-uso-com-o-orca). Orca nunca é exigido para instalar, verificar ou operar o toolkit.

A detecção de uma sessão Orca usa exclusivamente variáveis de ambiente exportadas pelo host; o toolkit nunca testa a disponibilidade executando o programa do Orca nem procurando o executável. A resolução do executável segue as skills de descoberta `orca-cli` e `orchestration` fornecidas pelo próprio Orca, e a sintaxe exata de comandos e flags vem dos guias correspondentes à versão instalada. Essas duas skills são externas ao toolkit: ficam fora do catálogo gerenciado, da instalação e da validação.

Quando uma sessão Orca é detectada, as skills abaixo têm hooks opcionais e best-effort, sempre subordinados ao pedido atual do usuário e aos gates de autorização existentes:

- `resume-task` e `gen-prompt-from-discussion` podem despachar ou entregar (handoff) o prompt já gerado por meio do Orca, mas somente quando o pedido atual autorizar explicitamente essa ação; a saída prompt-only continua sendo o padrão.
- `test-and-verification` pode usar descoberta de portas do workspace, terminais gerenciados e o navegador embutido como evidência complementar; testes, build, análise estática e controles discriminantes continuam necessários, e observação de runtime nunca substitui aceitação humana.
- `daily-work-report` pode consultar a busca de sessões e a leitura de transcrições de agentes do Orca como fontes suplementares; as regras de atribuição ao repositório, as regras de escrita e o formato de saída do timesheet não mudam.
- `execute-program` pode usar workers do Orca como backend opcional de isolamento de papéis quando selecionado explicitamente no pedido ou na autorização do run. A execução sequencial é o padrão. A execução paralela exige uma fase `PARALLEL_CANDIDATE` aprovada, `Enable parallel phases: true` explícito no envelope confirmado do run, worktrees distintos por task com papéis isolados e aprovação no gate de elegibilidade do lote. Snapshots, gates de task, stop conditions e `HOST_CAPABILITY_UNAVAILABLE` continuam valendo. Quando o backend Orca é escolhido explicitamente, o orquestrador pode resolver os papéis a partir dos perfis opcionais (`barato`, `default`, `critico`) uma única vez na autorização e registra os valores resolvidos — incluindo o `command` literal — verbatim no envelope e em `program-execution.md`; papel `mode: manual`, perfil ou papel ausente, agente não instalado ou falha em runtime resultam em `HOST_CAPABILITY_UNAVAILABLE` com prompts de handoff para sessões limpas, nunca em substituição silenciosa de agente nem em execução em contexto único. O orquestrador também pode publicar, de forma best-effort, status, comentários, sinalizações de atenção e referências de worktree; nada disso substitui os artefatos canônicos nem o ledger.
- `run-task` orquestra uma única task com sub-agentes isolados do host por padrão, em ambos os modos `gated` e `yolo`, independentemente do Orca e de `config/orca-profiles.yaml`. Workers do Orca e perfis de roteamento só se aplicam quando o pedido atual seleciona explicitamente workers, um perfil ou um agente/modelo do Orca; invocar `run-task` sozinho não lê o arquivo de perfis. No modo `gated` (padrão), o run para em `PLAN_APPROVED` com `TASK_RUN_READY_FOR_EXECUTION`; `yolo` é opt-in explícito por pedido e nunca um padrão armazenado. O run é registrado em `task-run.md` e nunca faz commit nem push.

Fora de uma sessão Orca, ou se o executável, a skill de versão correspondente ou uma operação específica falhar, o comportamento sem Orca permanece idêntico e a falha é não fatal. Nenhum hook altera `Execution Authorization`, `Program Authorization`, gates de task ou a portabilidade do toolkit: o adaptador adiciona capacidade, nunca autoridade.

`local.yaml` e `config/defaults.yaml` continuam estritamente livres de chaves de agente por papel. A única configuração de roteamento é o arquivo opcional `config/orca-profiles.yaml` na raiz do toolkit (perfis `barato`, `default` e `critico`; papéis `planner`, `plan_review`, `execution` e `impl_review`; modos `orca`, `command` e `manual`), lido apenas depois de o pedido atual selecionar explicitamente dispatch ou workers do Orca. Os perfis nunca selecionam o backend nem disparam dispatch sozinhos. Em handoffs de etapa única, falha do modo `command` degrada de forma não fatal para `manual`; em `execute-program` e `run-task`, os valores são congelados na autorização e falha de papel exige `HOST_CAPABILITY_UNAVAILABLE`. Para trabalho em banco ou migrações, as skills podem sugerir `critico` sem trocar automaticamente. O schema é documentado por `config/orca-profiles.example.yaml` e validado pela Check 2.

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
   - **Papéis:** `planner` (`investigate-task`, `prepare-task`, `refine-plan`, `acceptance-test-plan`), `plan_review` (`review-approved-plan` e o reviewer da verificação cruzada de elegibilidade do `execute-program`), `execution` (`execute-approved-plan`) e `impl_review` (`review-task` e review final de programa);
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

O arquivo normativo do contrato é [shared/contracts/orca-host-adapter.md](../../shared/contracts/orca-host-adapter.md).

---

### Despacho multi-worker e preferências de roteamento de modelos

Dentro de uma sessão Orca, o toolkit pode usar o despacho multi-worker do Orca em vez de ficar limitado aos sub-agentes nativos de um único provedor: cada papel pode rodar no próprio worker (por exemplo `claude`, `codex`, `antigravity` ou um comando literal, como o Claude Code com um modelo DeepSeek servido pelo Ollama). Workers em paralelo exigem autorização. Os workers só são selecionados pelo seu pedido explícito ou pela autorização do run, nunca apenas porque uma sessão foi detectada.

Opcionalmente, copie `config/model-routing.example.yaml` para `config/model-routing.yaml` (ignorado pelo Git) para manter preferências por pool de cota (`work`, `pessoal`), tier (`light`, `base`, `escalonado`, `critico`) e papel, com `primary` e `fallbacks`. Informe o pool no pedido; o pool nunca é adivinhado. Um binding explícito, ou qualquer outra fonte de roteamento que você nomear, vence esse arquivo. Esta seção é a exceção às afirmações acima sobre configuração de roteamento e substituição de agente. Um arquivo ausente ou malformado não bloqueia nada nem faz a verificação falhar.

O fallback nunca é silencioso. Ele só é automático quando a autorização do run o cobre (um run `yolo` pedido explicitamente cobre, salvo se você restringir; um run de programa precisa habilitá-lo explicitamente), e é registrado em `task-run.md` ou `program-execution.md` antes do novo despacho. No modo `gated`, ou sem essa autorização, o toolkit para e propõe o próximo alvo para você confirmar. Diálogos de permissão ou login, workers travados e resultados de gate nunca disparam um fallback.
