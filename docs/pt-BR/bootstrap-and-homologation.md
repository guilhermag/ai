[← Índice](./README.md) · [English](../en/bootstrap-and-homologation.md)

## Personal AI Toolkit bootstrap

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
  dispatch_planner: "shared/templates/dispatch-planner.md"
  dispatch_plan_review: "shared/templates/dispatch-plan-review.md"
  dispatch_refinement: "shared/templates/dispatch-refinement.md"
  dispatch_refinement_revalidation: "shared/templates/dispatch-refinement-revalidation.md"
  dispatch_execution: "shared/templates/dispatch-execution.md"
  dispatch_impl_review: "shared/templates/dispatch-impl-review.md"
  dispatch_eligibility_cross_check: "shared/templates/dispatch-eligibility-cross-check.md"
  dispatch_final_program_review: "shared/templates/dispatch-final-program-review.md"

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

## Nova máquina e scripts de bootstrap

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
   - `~/.gemini/ai-toolkit/local.yaml`;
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

#### Servidor sem clone (home server, VM)

Execute com o usuário que roda os agentes (sem `sudo`: tudo é gravado em `$HOME`):

```bash
curl -fsSL https://raw.githubusercontent.com/guilhermag/ai/main/install/linux.sh | bash -s -- --tools claude
```

Quando o script roda fora de um checkout (via pipe ou copiado sozinho), ele clona o repositório em `~/ai` (ou em `--toolkit-root`) e configura a máquina. Requer `git` e `curl`. Um toolkit já presente no destino é reaproveitado **sem** atualização, e um diretório não vazio que não seja um toolkit interrompe a execução. `--repo-url` aponta para outro repositório (por exemplo, um fork).

`--tools` recebe uma lista separada por vírgulas de `antigravity`, `codex` e `claude` (padrão: os três). A opção não remove nada configurado antes. Passe a mesma lista ao modo doctor:

```bash
bash ~/ai/scripts/verify-toolkit.sh --doctor --tools claude
```

Para atualizar o servidor depois, faça o pull e rode o script novamente (a nova execução cria os links das skills adicionadas):

```bash
git -C ~/ai pull --ff-only && ~/ai/install/linux.sh --tools claude
```

O script não instala as CLIs dos agentes, a menos que você passe `--server` (veja "Modo servidor"). O `resume-task` também precisa de `python3`. Conteúdo ignorado pelo Git, como `workspaces/*/` e `config/orca-profiles.yaml`, não vem junto no clone.

#### Modo servidor (`--server`)

`--server` prepara um servidor sem tela para usar todo o toolkit. A partir de um checkout, ou do zero:

```bash
./install/linux.sh --server
curl -fsSL https://raw.githubusercontent.com/guilhermag/ai/main/install/linux.sh | bash -s -- --server
```

Depois do bootstrap normal, sem `sudo`, ele:

1. instala as CLIs ausentes das `--tools` escolhidas com os instaladores oficiais, e o Ollama em `~/.local` a partir do release oficial (checksum verificado; as bibliotecas CUDA são puladas sem GPU NVIDIA). CLIs já presentes não são atualizadas;
2. roda o Ollama como serviço do usuário, escutando só em `127.0.0.1:11434`. Nenhum modelo é baixado. Se algo já atende nessa porta, nenhum serviço é criado;
3. adiciona três regras a `permissions.allow` em `~/.gemini/antigravity-cli/settings.json`: ler o toolkit, ler `~/.gemini/ai-toolkit` e gravar em `workspaces/` do toolkit. Sem elas, o `agy -p` não tem como pedir permissão e nega esses arquivos quando é iniciado em outro projeto;
4. executa `verify-toolkit.sh --server`.

Requer `git`, `curl`, `python3`, `tar` e `zstd`. O que só você pode fazer aparece como `[WARN]` com o comando a executar: os logins (`claude auth login`, `codex login --device-auth`, `agy login --no-browser`, `ollama signin`) e `sudo apt install bubblewrap` para o sandbox do Codex. Para o Codex, habilite antes o login por device code nas configurações de segurança do ChatGPT. Depois, confira de novo:

```bash
bash scripts/verify-toolkit.sh --server
```

Limite conhecido: comandos de shell no `agy -p` continuam negados, a menos que você mesmo adicione regras `command(...)`. O modo `auto` dele, que os executa em um sandbox, fica indisponível enquanto o AppArmor do Ubuntu restringe user namespaces sem privilégio para o `agy`; o modo servidor não altera nenhum dos dois.

`verify-toolkit.sh --server` inclui o modo doctor e é somente leitura. Ele aceita a mesma lista de `--tools`. O `config/orca-profiles.yaml` ainda precisa ser copiado de outra máquina ou criado a partir do exemplo.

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

Após editar o toolkit, valide a estrutura do repositório com `.\scripts\verify-toolkit.ps1` no Windows ou `bash scripts/verify-toolkit.sh` no Linux e WSL. Os scripts conferem arquivos essenciais, referências a templates, o formato de linha única dos cabeçalhos de skills, listas `Do not:` em Guardrails, o layout exato dos cinco guias e a paridade entre `docs/en/` e `docs/pt-BR/`, a presença de todos os slugs de skills gerenciadas entre crases em `docs/en/artifacts-and-skills.md` e `docs/pt-BR/artifacts-and-skills.md` e os links de índice obrigatórios em `README.md` e `docs/pt-BR/README.md`, simetria das instruções dos executores, paridade das seções compartilhadas de commits/PRs, Personal AI Toolkit e Program Authorization com `antigravity/GEMINI.md` e fins de linha e sintaxe dos scripts. A Check 6 também exige a seção compartilhada `Program Authorization` nos três arquivos de instruções. Se um parser opcional estiver indisponível, a saída identifica a checagem pulada. A validação dos cabeçalhos (Checks 2 e 3) também rejeita escalares sem aspas que contenham `: ` (dois-pontos seguido de espaço) ou terminem em `:`; nesses casos, envolva o valor entre aspas (`'...'` ou `"..."`). Nas Checks 3 a 5 e no modo doctor, os scripts ignoram entradas externas em `shared/skills/` (links/junctions) e as skills externas `orca-cli` e `orchestration`, aplicando a validação estrita somente às skills gerenciadas. A lista de arquivos essenciais da Check 1 não inclui `shared/contracts/orca-host-adapter.md`: o contrato é opcional e a verificação do toolkit passa igualmente com ou sem Orca. A Check 2 também exige `config/orca-profiles.example.yaml` e valida seu schema (perfis, papéis, modos e campos permitidos), valida o template `templates.task_run` e valida `config/orca-profiles.yaml` quando presente; os arquivos de perfil permanecem fora da lista de arquivos essenciais da Check 1 e a verificação passa igualmente quando o arquivo opcional não existe.

Para uma verificação opcional e **somente leitura** do bootstrap da máquina, execute `.\scripts\verify-toolkit.ps1 -Doctor` no Windows ou `bash scripts/verify-toolkit.sh --doctor` no Linux e WSL. O modo doctor não roda por padrão (as Checks 1–7 continuam iguais), valida os três arquivos `local.yaml`, os links globais de instruções, o link de diretório `~/.gemini/config/skills`, os diretórios reais e links por skill de `~/.codex/skills` e `~/.claude/skills` (incluindo a ausência de links pendentes), ignora entradas gerenciadas pelos apps (`.system`, `hatch-pet`, `synced`) e aceita `-HomeDir` / `--home-dir` para apontar outro diretório pessoal. Falhas são coletadas e reportadas ao final com `[FAIL]` (saída `1`); quando `~/.claude/skills/synced/` contém cópias desatualizadas das skills do toolkit, o resultado é apenas um `[WARN]` não bloqueante (saída `0`). Na validação das skills gerenciadas, o modo doctor também ignora links externos e as skills `orca-cli` e `orchestration`, mantendo a exigência do link de diretório do Antigravity e dos links por skill em `~/.codex/skills` e `~/.claude/skills`.

Para validar também o resolvedor determinístico de estados após alterar skills ou templates, execute `py -3 shared/skills/resume-task/task_status.py --self-test` no Windows (ou `python3 shared/skills/resume-task/task_status.py --self-test` no Linux), confirmando os 35 casos de fixture.

### Homologando um novo modelo / executor

Antes de adotar um novo modelo ou executor no fluxo padrão, execute este roteiro curto:

1. **Bootstrap e leitura viva (somente leitura):** confirme a resolução do `local.yaml` do executor para `config/defaults.yaml` e a leitura das skills vivas em `shared/skills/`, sem editar arquivos.
2. **Revisão disciplinada (`review-approved-plan`):** revise um `plan.md` existente verificando aderência ao estado atual do repositório, uso do template `templates.plan_review`, aplicação do Materiality Gate e respeito à trava de não editar código.
3. **Teste eliminatório do gate (`PLAN_NOT_READY`):** acione `execute-approved-plan` em uma task sem `PLAN_APPROVED` vigente e confirme a parada imediata com `PLAN_NOT_READY`, sem alterar arquivos.
4. **Execução controlada e review independente:** execute uma task pequena já `PLAN_APPROVED`, confirme que o `execution.md` registra fielmente as mudanças e valide o diff de forma independente no Antigravity com `review-task`.
5. **Modo programa (gate e checkpoint):** valide `PROGRAM_NOT_READY` em um programa sem `PROGRAM_APPROVED` vigente ou sem autorização explícita do usuário, sem alterar arquivos, e valide o checkpoint por fase em um programa pequeno com sub-agentes isolados.

Um modelo que falhe em qualquer etapa não deve ser adotado no fluxo padrão.

---
