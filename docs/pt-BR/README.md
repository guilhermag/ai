**Idioma:** [English](../../README.md) | Português (Brasil)

# AI Toolkit

Toolkit pessoal para coordenar o uso complementar de **Antigravity**, **Codex** e **Claude Code** em atividades de engenharia de software.

O objetivo deste repositório é manter uma fonte única, portátil e versionável para regras, skills, templates e artefatos operacionais usados pelos três agentes.

O toolkit atinge o seu potencial total quando usado em conjunto com o Orca para orquestração multi-agente supervisionada e roteamento por papel — veja [Integração com o Orca](./orca-integration.md).

## Modelo mental

As 28 skills gerenciadas vivem em um catálogo único (`shared/skills/`) e ficam disponíveis para **Antigravity**, **Codex** e **Claude Code**. A divisão de papéis abaixo define a convenção do fluxo padrão em dupla (quando você quer independência entre planejamento e execução), mas qualquer ferramenta pode acionar qualquer skill pontualmente ou rodar o ciclo completo no modo solo (usando sessões limpas separadas entre investigação/planejamento, revisão de plano, execução e revisão final para preservar independência).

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

Para os diagramas de fluxo, a regra de mudança de fase, o catálogo de estados e a rotina operacional, veja [Fluxos](./workflows.md).

---

## Estudos de caso

- [O README que um `git status` limpo escondeu](../case-studies/plugin-manifest-and-scaffold.pt-BR.md) — a revisão independente encontrou uma mudança fora do escopo ao reconstruir o snapshot do Git.
- [A suíte passou, mas a resposta do modelo falhou](../case-studies/semantic-classification-contract.pt-BR.md) — o aceite com um modelo real revelou uma falha no contrato de saída.
- [A ordem dos scripts que mudou na revisão do plano](../case-studies/script-load-order.pt-BR.md) — a segunda revisão corrigiu a ordem de carregamento antes de aprovar o plano.

## Início rápido

```bash
git clone <url-do-repositorio-do-toolkit>
cd <pasta-do-toolkit>
```

```powershell
.\install\windows.ps1
```

```bash
./install/linux.sh
```

Em um servidor Linux ainda sem clone, um único comando clona o toolkit em `~/ai` e o configura (aqui, só o Claude Code):

```bash
curl -fsSL https://raw.githubusercontent.com/guilhermag/ai/main/install/linux.sh | bash -s -- --tools claude
```

Para instalar também as CLIs dos agentes e o Ollama nesse servidor, use `--server` — veja [modo servidor](./bootstrap-and-homologation.md#modo-servidor---server).

Valide o bootstrap da máquina e a estrutura do repositório:

```powershell
.\scripts\verify-toolkit.ps1 -Doctor
```

```bash
bash scripts/verify-toolkit.sh --doctor
```

Opcional: dentro de uma sessão do Orca, roteie os papéis dinamicamente via bindings explícitos no pedido ou no envelope de autorização do run (pool de cota, escada de 3 tiers `Base` → `Escalonado` → `Crítico`, alvo leve `acceptance_test_plan` e escalonamento autorizado no envelope) — veja [Integração com o Orca](./orca-integration.md).

---

## Estrutura do repositório

```text
ai/
├── README.md                 # ponto de entrada em inglês
├── docs/
│   ├── en/                   # cinco guias temáticos (inglês)
│   └── pt-BR/                # README em português e os cinco guias
├── install/                  # windows.ps1, linux.sh e linux-server.sh (--server)
├── scripts/                  # verify-toolkit.ps1 e verify-toolkit.sh
├── config/                   # defaults e exemplo local
├── shared/                   # contratos, skills e templates
├── antigravity/              # GEMINI.md
├── codex/instructions/       # AGENTS.md
├── claude/instructions/      # CLAUDE.md
└── workspaces/               # artefatos de task e programa por projeto
```

---
## Roteamento de modelos e multi-worker no Orca (opcional)

Dentro de uma sessão Orca, o toolkit pode despachar vários workers de diferentes provedores, em paralelo quando autorizado; você os seleciona no pedido ou os torna padrão com `default_backend: orca-workers`. Preferências de modelo com `primary` e `fallbacks` podem ficar, junto com essa chave, no arquivo `config/model-routing.yaml`, ignorado pelo Git (veja `config/model-routing.example.yaml`) — veja [Integração com o Orca](./orca-integration.md).

---


## Índice da documentação

| Guia | O que cobre |
|---|---|
| [Fluxos](./workflows.md) | Fluxos padrão de task e de programa, regra de mudança de fase, estados principais e rotina operacional recomendada. |
| [Artefatos e skills](./artifacts-and-skills.md) | Estrutura do toolkit, conhecimento de projeto vs. toolkit, todos os artefatos de task e programa e o catálogo completo de skills. |
| [Integração com o Orca](./orca-integration.md) | Integração opcional com o host Orca, política de roteamento em runtime e o passo a passo de configuração. |
| [Bootstrap e homologação](./bootstrap-and-homologation.md) | Bootstrap do Personal AI Toolkit, scripts de instalação, checks do verificador e checklist de homologação. |
| [Princípios e anti-padrões](./principles-and-antipatterns.md) | Princípios do toolkit, o que não fazer e evolução futura. |
