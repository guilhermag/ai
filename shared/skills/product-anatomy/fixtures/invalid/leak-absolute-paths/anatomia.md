---
schema_version: 1
tipo: anatomia
id: exemplo-simples-anatomia
produto: Exemplo Simples
escopo: repositorio-unico
arquetipo: cli-simples
modulos_ativos: []
status: ativa
verificado_em: 2026-12-16
fontes:
  - repo: exemplo-simples
    ref: "v1.4.0 (abc1234)"
relacionados:
  mapa: ./mapa.md
---

# Anatomia de Exemplo Simples

Descreve a estrutura horizontal da CLI `exemplo_simples`. O roteador 80/20 é [`./mapa.md`](./mapa.md); este documento cobre forma, estado, fluxos, contratos e armadilhas.

## Legenda de evidência

- **`[codigo]`**: verificado diretamente nas fontes em `fontes` (ancorado por caminho e símbolo/método).
- **`[runtime]`**: comportamento garantido pela linguagem ou runtime.
- **`[a-confirmar]`**: depende de execução, de fonte inacessível ou de divergência aberta.

## Índice de seções

| Seção | Assunto | Quando ler |
|---|---|---|
| 1 | Princípio fundador | Entender por que a CLI é pequena e linear |
| 2 | Estrutura de arquivos, "Onde encontrar X" e "Arquivos ignoráveis" | Localizar código e saber o que pular |
| 3 | Unidades estruturais e composição | Ver a divisão entre CLI, serviço, modelos e I/O |
| 4 | Estado, ciclo de vida e fluxos principais | Seguir leitura, normalização e escrita |
| 5 | Fronteiras de APIs, dependências e fonte autoritativa | Conferir o contrato JSON e a fonte de verdade |
| 6 | Convenções, nomenclatura e código gerado vs manual | Interpretar nomes e estrutura |
| 7 | Armadilhas conhecidas (`A1`) | Evitar o erro de ordenação e escrita parcial |
| 8 | Limites e critério de parada | Saber quando parar de inferir |

## Estado de cobertura

| Seção | Estado | Base de evidência |
|---|---|---|
| 1. Princípio fundador | pronta | `cli.py`, `servico.py`, `modelos.py` |
| 2. Estrutura de arquivos | pronta | árvore do repositório e manifest |
| 3. Unidades estruturais | pronta | `cli.py`, `servico.py`, `modelos.py`, `io_json.py` |
| 4. Estado e fluxos | pronta | fluxo principal conferido de ponta a ponta |
| 5. Fronteiras de APIs | pronta | `modelos.py` e exemplos de saída |
| 6. Convenções | pronta | nomes e estrutura dos módulos |
| 7. Armadilhas conhecidas | pronta | `A1` sustentado por `servico.py` e `io_json.py` |
| 8. Limites e critério de parada | pronta | delimitação de escopo |

## 1. Princípio fundador

A ferramenta resolve uma tarefa única em três passos lineares: ler um arquivo JSON, normalizar cada item e escrever um relatório agregado. O `main` apenas delega; as regras ficam em `servico.processar_arquivo`. `[codigo]`

## 2. Estrutura de arquivos, "Onde encontrar X" e "Arquivos ignoráveis"

```text
src/exemplo_simples/cli.py      [codigo]
src/exemplo_simples/servico.py  [codigo]
src/exemplo_simples/modelos.py  [codigo]
src/exemplo_simples/io_json.py  [codigo]
tests/                          [codigo]
```

| O que você precisa verificar | Onde olhar (arquivo + símbolo) | Evidência e notas |
|---|---|---|
| Entrada da CLI e códigos de saída | `src/exemplo_simples/cli.py` (`main`, `build_parser`) | `[codigo]` |
| Normalização de itens | `src/exemplo_simples/servico.py` (`processar_arquivo`, `normalizar`) | `[codigo]` |
| Contrato de dados | `src/exemplo_simples/modelos.py` (`Item`, `Relatorio`) | `[codigo]` |
| Leitura/escrita e erros de I/O | `src/exemplo_simples/io_json.py` (`ler`, `escrever`) | `[codigo]` |

**Arquivos ignoráveis**: `pyproject.toml`, `README.md`, `uv.lock` e `tests/` — exceto ao conferir versão, dependências ou regressões.

## 3. Unidades estruturais e composição

- `cli.py` compõe `build_parser` + `servico.processar_arquivo` + `io_json.escrever`. `[codigo]`
- `servico.py` transforma `Item` em `Relatorio` e concentra as regras. `[codigo]`
- `modelos.py` define os objetos de entrada/saída; `io_json.py` isola o filesystem. `[codigo]`

## 4. Estado, ciclo de vida e fluxos principais

Fluxo principal `[codigo]`:

1. `cli.main` lê o caminho de entrada e o caminho de saída.
2. `io_json.ler` devolve uma lista de dicionários; `servico.normalizar` converte em `Item`.
3. `servico.processar_arquivo` ordena por `id` e monta `Relatorio`.
4. `io_json.escrever` grava JSON com `ensure_ascii=False` e escrita atômica.

O processo não mantém estado entre execuções; cada chamada é isolada. `[runtime]`

## 5. Fronteiras de APIs, dependências e fonte autoritativa

A fonte autoritativa do contrato é `modelos.py` (`Item`, `Relatorio`) e os testes de saída. Dependências externas limitam-se à biblioteca padrão; o manifest declara a versão do pacote. `[codigo]`

## 6. Convenções, nomenclatura e código gerado vs manual

Nomes de módulo em `snake_case`, funções públicas sem prefixo e modelos em `PascalCase`. Não há código gerado. `[codigo]`

## 7. Armadilhas conhecidas

| ID | Armadilha | Efeito e cuidado | Evidência |
|---|---|---|---|
| **A1** | Ordenar somente na escrita | `processar_arquivo` já devolve a ordem canônica; reordenar apenas em `escrever` esconde divergência entre execução e teste | `[codigo]` `servico.py`, `io_json.py` |

## 8. Limites deste documento e critério de parada

- **Fora do escopo**: desempenho em arquivos muito grandes, empacotamento e distribuição.
- **Critério de parada**: se o código e este documento divergirem e a fonte não decidir, pare e pergunte ao dev indicando o símbolo e o dado faltante.

- C:/Users/exemplo/projeto
- C:\Users\exemplo\projeto
- C:/dev/exemplo
- /Users/exemplo/projeto
- /home/exemplo/projeto
