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
| `src/exemplo_simples/normalizacao.py` | Regras de limpeza de texto (`normalizar_nome`) |
| `src/exemplo_simples/datas.py` | Conversão de datas de entrada (`ler_data`) |
| `src/exemplo_simples/moedas.py` | Conversão de valores monetários (`para_centavos`) |
| `src/exemplo_simples/ordenacao.py` | Critério de ordenação do relatório (`chave_item`) |
| `src/exemplo_simples/erros.py` | Exceções de domínio (`EntradaInvalida`) |
| `src/exemplo_simples/config.py` | Leitura de variáveis de ambiente (`carregar_config`) |
| `src/exemplo_simples/logs.py` | Configuração de logging (`configurar_logs`) |
| `src/exemplo_simples/esquema.json` | Esquema JSON da entrada |
| `src/exemplo_simples/relatorio.json` | Esquema JSON da saída |
| `tests/test_cli.py` | Regressão da interface de linha de comando |
| `tests/test_servico.py` | Regressão da normalização |
| `tests/test_io_json.py` | Regressão de leitura e escrita |
| `tests/dados/` | Arquivos de entrada de exemplo |
| `Makefile` | Atalhos de teste e lint (`make test`, `make lint`) |
| `pyproject.toml` | Pacote, versão e ponto de entrada `exemplo-simples` |

## Invariantes críticos

- **Fluxo único**: CLI → serviço → I/O, sem regra de negócio no parser (`[codigo]` em `cli.py`).
- **Saída determinística**: itens ordenados por `id` antes da escrita (`servico.py`).
- **Erro de entrada**: arquivo inválido termina com código 2 e mensagem em stderr (`io_json.py`).
- **Valores monetários em centavos**: nunca `float` no relatório (`moedas.py`).
- **Datas sem fuso**: a entrada aceita apenas `AAAA-MM-DD` (`datas.py`).

## Referências sob demanda

| Arquivo | Quando abrir | O que responde |
|---|---|---|
| [`./anatomia.md`](./anatomia.md) | Entender estrutura, estado, fluxo, contratos ou armadilhas | Núcleo de 8 seções, `A1`, limites e critério de parada |
