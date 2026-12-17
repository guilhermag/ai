---
schema_version: 1
tipo: mapa
id: exemplo-simples-mapa
produto: Exemplo Simples
escopo: repositorio-unico
status: ativa
verificado_em: 2026-12-16
aplicavel_quando:
  sinais_obrigatorios:
    - "pyproject.toml declara o pacote exemplo_simples"
    - "existe src/exemplo_simples/cli.py com função main"
  excluir_quando:
    - "repositórios sem interface de linha de comando"
fontes:
  - repo: exemplo-simples
    ref: "v1.4.0 (abc1234)"
relacionados:
  anatomia: ./anatomia.md
---

# Exemplo Simples: mapa

Ferramenta de linha de comando em Python que lê um arquivo de itens, normaliza registros e grava um relatório JSON.

## Quando se aplica

- **Aplicar**: `pyproject.toml` declara `exemplo_simples` e existe `src/exemplo_simples/cli.py`.
- **Não aplicar**: projetos sem CLI ou que não gerem relatório JSON.

## Onde as coisas ficam

| Arquivo / Alvo | O que contém |
|---|---|
| `src/exemplo_simples/cli.py` | Parser de argumentos e orquestração (`main`, `build_parser`) |
| `src/exemplo_simples/servico.py` | Normalização e regras de negócio (`processar_arquivo`) |
| `src/exemplo_simples/modelos.py` | Estruturas de entrada e saída (`Item`, `Relatorio`) |
| `src/exemplo_simples/io_json.py` | Leitura e escrita de arquivos (`ler`, `escrever`) |
| `tests/` | Âncoras de regressão do fluxo principal |

## Invariantes críticos

- **Fluxo único**: CLI → serviço → I/O, sem regra de negócio no parser (`[codigo]` em `cli.py`).
- **Saída determinística**: itens ordenados por `id` antes da escrita (`servico.py`).
- **Erro de entrada**: arquivo inválido termina com código 2 e mensagem em stderr (`io_json.py`).

## Referências sob demanda

| Arquivo | Quando abrir | O que responde |
|---|---|---|
| [`./anatomia.md`](./anatomia.md) | Entender estrutura, estado, fluxo, contratos ou armadilhas | Núcleo de 8 seções, `A1`, limites e critério de parada |

Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. Conteúdo extenso de exemplo sem vazamentos. 
