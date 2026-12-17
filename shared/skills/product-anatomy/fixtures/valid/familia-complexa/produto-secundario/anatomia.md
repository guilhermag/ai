---
schema_version: 1
tipo: anatomia
id: produto-secundario-anatomia
produto: Produto Secundário
escopo: familia-repositorios
arquetipo: frontend-painel
modulos_ativos:
  - ui-componentes
status: ativa
verificado_em: 2026-12-16
fontes:
  - repo: tela-exemplo-c
    ref: "9a8b7c6 (Tela C)"
  - repo: tela-exemplo-d
    ref: "6f5e4d3 (Tela D)"
  - repo: lib-compartilhada
    ref: "v2.3.0 (9f8e7d6)"
relacionados:
  mapa: ./mapa.md
  fichas:
    - ../_plataformas/plataforma-exemplo.md
---

# Anatomia do Produto Secundário

Descreve a forma horizontal dos painéis de indicadores. [`./mapa.md`](./mapa.md) é o roteador 80/20; [`../_plataformas/plataforma-exemplo.md`](../_plataformas/plataforma-exemplo.md) cobre a semântica vertical compartilhada com o Produto Exemplo.

## Legenda de evidência

- **`[codigo]`**: verificado diretamente nas fontes em `fontes` (ancorado por caminho e símbolo/método).
- **`[runtime]`**: comportamento garantido pela linguagem, framework ou runtime.
- **`[a-confirmar]`**: depende de execução, de fonte inacessível ou de divergência aberta.

## Índice de seções

| Seção | Assunto | Quando ler |
|---|---|---|
| 1 | Princípio fundador do painel | Entender a composição por widgets |
| 2 | Estrutura de arquivos, "Onde encontrar X" e "Arquivos ignoráveis" | Localizar painel, consultas e esquema |
| 3 | Unidades estruturais e composição | Investigar painel, widget e filtro |
| 4 | Estado, ciclo de vida e fluxos principais | Seguir carga, atualização e filtros |
| 5 | Fronteiras de APIs, dependências e fonte autoritativa | Conferir serviços e o SDK |
| 6 | Convenções, nomenclatura e código gerado vs manual | Interpretar nomes do painel |
| 7 | Armadilhas conhecidas (`A1`) | Evitar o erro de cache do widget |
| 8 | Limites e critério de parada | Saber quando parar de inferir |
| M1 | Módulo `ui-componentes` — widgets e vínculos | Entender componentes e vínculos |

## Estado de cobertura

| Seção | Estado | Base de evidência |
|---|---|---|
| 1. Princípio fundador | pronta | Tela C, Tela D e `lib-compartilhada` |
| 2. Estrutura de arquivos | pronta | duas telas e manifestos |
| 3. Unidades estruturais | pronta | painel, widgets, consultas e esquema |
| 4. Estado e fluxos | pronta | consultas das duas telas; runtime `[a-confirmar]` pontual em `A1` |
| 5. Fronteiras de APIs | pronta | `.d.ts` de `lib-compartilhada` e consultas das telas |
| 6. Convenções | pronta | gerador e duas telas |
| 7. Armadilhas conhecidas | pronta | duas telas e `[runtime]` |
| 8. Limites e critério de parada | pronta | delimitação de escopo |
| M1. `ui-componentes` | parcial | vistas das duas telas; componentes variam por versão do SDK |

## 1. Princípio fundador do painel

O painel compõe widgets independentes; cada widget declara uma consulta ao gateway, um intervalo de atualização e uma forma de exibição. Filtros do painel são compartilhados e propagados a todos os widgets. O gerador cria esquemas no mesmo formato do Produto Exemplo, mas não há `rascunho`: painéis são somente leitura. `[codigo]` (`Tela C.painel.ts`, `Tela C.consultas.ts`).

## 2. Estrutura de arquivos, "Onde encontrar X" e "Arquivos ignoráveis"

```text
src/paineis/<painel>/<painel>.painel.ts      [codigo]
src/paineis/<painel>/<painel>.consultas.ts   [codigo]
src/paineis/<painel>/<painel>.esquema.ts     [codigo]
src/paineis/<painel>/<painel>.vista.ts       [codigo]
```

| O que você precisa verificar | Onde olhar (arquivo + símbolo) | Evidência e notas |
|---|---|---|
| Configuração do painel e widgets | `<painel>.painel.ts` (`ConfigPainel`, `ConfigWidget`) | `[codigo]` |
| Consultas e intervalos de atualização | `<painel>.consultas.ts` (`consultaWidget`, `intervaloSegundos`) | `[codigo]` |
| Tipos dos dados exibidos | `<painel>.esquema.ts` (`definirCampo`) | `[codigo]` |
| Vista e vínculos | `<painel>.vista.ts` | `[codigo]` |

**Arquivos ignoráveis para lógica de negócio**: `src/main.ts`, `src/config/ambiente*.ts`, `vite.config.ts`, `tsconfig*.json` e `*.test.ts`.

## 3. Unidades estruturais e composição

- **Painel**: agrupa widgets, define o layout em grade e os filtros compartilhados. `[codigo]`
- **Widget**: unidade de consulta e exibição; tem cache próprio em `widget.cache` com validade em segundos. `[codigo]`
- **Filtro do painel**: valor compartilhado (período, unidade); alterar um filtro invalida o cache de todos os widgets dependentes. `[codigo]`

## 4. Estado, ciclo de vida e fluxos principais

- `montar()` cria os widgets declarados no painel e dispara a carga inicial em paralelo. `[codigo]`
- Cada widget mantém `dados`, `carregando` e `atualizadoEm`; o painel coordena atualizações periódicas. `[codigo]`
- Alterar um filtro cancela consultas pendentes e recarrega os widgets que declaram aquele filtro em `dependeDe`. `[codigo]`
- `desmontar()` cancela temporizadores e requisições pendentes. `[codigo]`

## 5. Fronteiras de APIs, dependências e fonte autoritativa

- **`ClienteDados`** e **`EstadoPainel`** vêm de `lib-compartilhada`; a fonte autoritativa são os `.d.ts` instalados. `[codigo]`
- O widget não chama o gateway diretamente; toda consulta passa por `ClienteDados`. `[codigo]`
- A semântica de datas, dinheiro e ausentes está na ficha `plataforma-exemplo.md`; não a duplique aqui.

## 6. Convenções, nomenclatura e código gerado vs manual

Nomes de painel e widget seguem `kebab-case` na especificação e `camelCase` no TypeScript; tipos usam `PascalCase` com prefixo `Config`. Os arquivos `*.painel.ts` e `*.consultas.ts` são gerados, mas ajustes manuais existem no parque; confira o símbolo real. `[codigo]`

## 7. Armadilhas conhecidas

| ID | Armadilha | Efeito e cuidado | Evidência |
|---|---|---|---|
| **A1** | Cache do widget vs filtro do painel | Um widget que não declara o filtro em `dependeDe` continua servindo o cache antigo após a troca de filtro; não assuma que todos os widgets refletem o mesmo período; o efeito em runtime com atualização periódica permanece `[a-confirmar]` | `[codigo]` `Tela C.painel.ts`, `Tela D.painel.ts`; `[runtime]` |

## 8. Limites deste documento e critério de parada

- **Fora do escopo**: regras de negócio específicas de cada painel; semântica vertical (`plataforma-exemplo.md`); testes visuais e desempenho.
- **Critério de parada**: confira o código e os `.d.ts` antes de concluir; diante de divergência que o código não decide, pare e pergunte ao dev com a divergência e o dado faltante.

## M1. Módulo `ui-componentes` — Widgets e vínculos

Os widgets usam `lc-grafico-linha`, `lc-grafico-barras`, `lc-indicador`, `lc-tabela` e `lc-filtro-periodo`; o vínculo segue `vinculo="widget.<nome>.dados"` e filtros usam `vinculo="painel.filtros.<nome>"`. `[codigo]` (`Tela C.vista.ts`, `Tela D.vista.ts`). A presença de componentes varia por versão do SDK; confira na vista antes de usar. `[a-confirmar]` para versões não amostradas.
