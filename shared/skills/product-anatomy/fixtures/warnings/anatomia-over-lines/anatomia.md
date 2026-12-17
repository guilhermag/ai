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

## Apêndice de exemplo

- Linha de preenchimento 1.
- Linha de preenchimento 2.
- Linha de preenchimento 3.
- Linha de preenchimento 4.
- Linha de preenchimento 5.
- Linha de preenchimento 6.
- Linha de preenchimento 7.
- Linha de preenchimento 8.
- Linha de preenchimento 9.
- Linha de preenchimento 10.
- Linha de preenchimento 11.
- Linha de preenchimento 12.
- Linha de preenchimento 13.
- Linha de preenchimento 14.
- Linha de preenchimento 15.
- Linha de preenchimento 16.
- Linha de preenchimento 17.
- Linha de preenchimento 18.
- Linha de preenchimento 19.
- Linha de preenchimento 20.
- Linha de preenchimento 21.
- Linha de preenchimento 22.
- Linha de preenchimento 23.
- Linha de preenchimento 24.
- Linha de preenchimento 25.
- Linha de preenchimento 26.
- Linha de preenchimento 27.
- Linha de preenchimento 28.
- Linha de preenchimento 29.
- Linha de preenchimento 30.
- Linha de preenchimento 31.
- Linha de preenchimento 32.
- Linha de preenchimento 33.
- Linha de preenchimento 34.
- Linha de preenchimento 35.
- Linha de preenchimento 36.
- Linha de preenchimento 37.
- Linha de preenchimento 38.
- Linha de preenchimento 39.
- Linha de preenchimento 40.
- Linha de preenchimento 41.
- Linha de preenchimento 42.
- Linha de preenchimento 43.
- Linha de preenchimento 44.
- Linha de preenchimento 45.
- Linha de preenchimento 46.
- Linha de preenchimento 47.
- Linha de preenchimento 48.
- Linha de preenchimento 49.
- Linha de preenchimento 50.
- Linha de preenchimento 51.
- Linha de preenchimento 52.
- Linha de preenchimento 53.
- Linha de preenchimento 54.
- Linha de preenchimento 55.
- Linha de preenchimento 56.
- Linha de preenchimento 57.
- Linha de preenchimento 58.
- Linha de preenchimento 59.
- Linha de preenchimento 60.
- Linha de preenchimento 61.
- Linha de preenchimento 62.
- Linha de preenchimento 63.
- Linha de preenchimento 64.
- Linha de preenchimento 65.
- Linha de preenchimento 66.
- Linha de preenchimento 67.
- Linha de preenchimento 68.
- Linha de preenchimento 69.
- Linha de preenchimento 70.
- Linha de preenchimento 71.
- Linha de preenchimento 72.
- Linha de preenchimento 73.
- Linha de preenchimento 74.
- Linha de preenchimento 75.
- Linha de preenchimento 76.
- Linha de preenchimento 77.
- Linha de preenchimento 78.
- Linha de preenchimento 79.
- Linha de preenchimento 80.
- Linha de preenchimento 81.
- Linha de preenchimento 82.
- Linha de preenchimento 83.
- Linha de preenchimento 84.
- Linha de preenchimento 85.
- Linha de preenchimento 86.
- Linha de preenchimento 87.
- Linha de preenchimento 88.
- Linha de preenchimento 89.
- Linha de preenchimento 90.
- Linha de preenchimento 91.
- Linha de preenchimento 92.
- Linha de preenchimento 93.
- Linha de preenchimento 94.
- Linha de preenchimento 95.
- Linha de preenchimento 96.
- Linha de preenchimento 97.
- Linha de preenchimento 98.
- Linha de preenchimento 99.
- Linha de preenchimento 100.
- Linha de preenchimento 101.
- Linha de preenchimento 102.
- Linha de preenchimento 103.
- Linha de preenchimento 104.
- Linha de preenchimento 105.
- Linha de preenchimento 106.
- Linha de preenchimento 107.
- Linha de preenchimento 108.
- Linha de preenchimento 109.
- Linha de preenchimento 110.
- Linha de preenchimento 111.
- Linha de preenchimento 112.
- Linha de preenchimento 113.
- Linha de preenchimento 114.
- Linha de preenchimento 115.
- Linha de preenchimento 116.
- Linha de preenchimento 117.
- Linha de preenchimento 118.
- Linha de preenchimento 119.
- Linha de preenchimento 120.
- Linha de preenchimento 121.
- Linha de preenchimento 122.
- Linha de preenchimento 123.
- Linha de preenchimento 124.
- Linha de preenchimento 125.
- Linha de preenchimento 126.
- Linha de preenchimento 127.
- Linha de preenchimento 128.
- Linha de preenchimento 129.
- Linha de preenchimento 130.
- Linha de preenchimento 131.
- Linha de preenchimento 132.
- Linha de preenchimento 133.
- Linha de preenchimento 134.
- Linha de preenchimento 135.
- Linha de preenchimento 136.
- Linha de preenchimento 137.
- Linha de preenchimento 138.
- Linha de preenchimento 139.
- Linha de preenchimento 140.
- Linha de preenchimento 141.
- Linha de preenchimento 142.
- Linha de preenchimento 143.
- Linha de preenchimento 144.
- Linha de preenchimento 145.
- Linha de preenchimento 146.
- Linha de preenchimento 147.
- Linha de preenchimento 148.
- Linha de preenchimento 149.
- Linha de preenchimento 150.
- Linha de preenchimento 151.
- Linha de preenchimento 152.
- Linha de preenchimento 153.
- Linha de preenchimento 154.
- Linha de preenchimento 155.
- Linha de preenchimento 156.
- Linha de preenchimento 157.
- Linha de preenchimento 158.
- Linha de preenchimento 159.
- Linha de preenchimento 160.
- Linha de preenchimento 161.
- Linha de preenchimento 162.
- Linha de preenchimento 163.
- Linha de preenchimento 164.
- Linha de preenchimento 165.
- Linha de preenchimento 166.
- Linha de preenchimento 167.
- Linha de preenchimento 168.
- Linha de preenchimento 169.
- Linha de preenchimento 170.
- Linha de preenchimento 171.
- Linha de preenchimento 172.
- Linha de preenchimento 173.
- Linha de preenchimento 174.
- Linha de preenchimento 175.
- Linha de preenchimento 176.
- Linha de preenchimento 177.
- Linha de preenchimento 178.
- Linha de preenchimento 179.
- Linha de preenchimento 180.
- Linha de preenchimento 181.
- Linha de preenchimento 182.
- Linha de preenchimento 183.
- Linha de preenchimento 184.
- Linha de preenchimento 185.
- Linha de preenchimento 186.
- Linha de preenchimento 187.
- Linha de preenchimento 188.
- Linha de preenchimento 189.
- Linha de preenchimento 190.
- Linha de preenchimento 191.
- Linha de preenchimento 192.
- Linha de preenchimento 193.
- Linha de preenchimento 194.
- Linha de preenchimento 195.
- Linha de preenchimento 196.
- Linha de preenchimento 197.
- Linha de preenchimento 198.
- Linha de preenchimento 199.
- Linha de preenchimento 200.
- Linha de preenchimento 201.
- Linha de preenchimento 202.
- Linha de preenchimento 203.
- Linha de preenchimento 204.
- Linha de preenchimento 205.
- Linha de preenchimento 206.
- Linha de preenchimento 207.
- Linha de preenchimento 208.
- Linha de preenchimento 209.
- Linha de preenchimento 210.
- Linha de preenchimento 211.
- Linha de preenchimento 212.
- Linha de preenchimento 213.
- Linha de preenchimento 214.
- Linha de preenchimento 215.
- Linha de preenchimento 216.
- Linha de preenchimento 217.
- Linha de preenchimento 218.
- Linha de preenchimento 219.
- Linha de preenchimento 220.
