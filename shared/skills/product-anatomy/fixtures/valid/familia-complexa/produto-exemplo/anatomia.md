---
schema_version: 1
tipo: anatomia
id: produto-exemplo-anatomia
produto: Produto Exemplo
escopo: familia-repositorios
arquetipo: frontend-migrado
modulos_ativos:
  - ui-componentes
  - migracao-gerador
status: ativa
verificado_em: 2026-12-16
fontes:
  - repo: tela-exemplo-a
    ref: "1a2b3c4 (Tela A)"
  - repo: tela-exemplo-b
    ref: "5d6e7f8 (Tela B)"
  - repo: lib-compartilhada
    ref: "v2.3.0 (9f8e7d6)"
  - repo: plataforma-exemplo
    ref: "3c4d5e6"
relacionados:
  mapa: ./mapa.md
  fichas:
    - ../_plataformas/plataforma-exemplo.md
  anexos:
    - ./anexos/mapeamentos-gerador.md
---

# Anatomia do Produto Exemplo

Descreve a forma horizontal das telas compiladas pelo `gerador-exemplo`. [`./mapa.md`](./mapa.md) é o roteador 80/20; [`../_plataformas/plataforma-exemplo.md`](../_plataformas/plataforma-exemplo.md) cobre a semântica vertical de dados; [`./anexos/mapeamentos-gerador.md`](./anexos/mapeamentos-gerador.md) traz a tabela extensa de migração de eventos.

## Legenda de evidência

- **`[codigo]`**: verificado diretamente nas fontes em `fontes` (ancorado por caminho e símbolo/método).
- **`[runtime]`**: comportamento garantido pela linguagem, framework ou runtime.
- **`[a-confirmar]`**: depende de execução, de fonte/dependência inacessível ou de divergência aberta.

## Índice de seções

| Seção | Assunto | Quando ler |
|---|---|---|
| 1 | Princípio fundador e versão da especificação | Entender por que a tela é dividida entre gerado e manual |
| 2 | Estrutura de arquivos, "Onde encontrar X" e "Arquivos ignoráveis" | Localizar informação e saber o que pular |
| 3 | Unidades estruturais e composição | Investigar seção, campo, coleção ou ação |
| 4 | Estado, ciclo de vida e fluxos principais | Entender `rascunho`, `confirmado` e envio |
| 5 | Fronteiras de APIs, dependências e fonte autoritativa | Distinguir serviços do SDK e conferir os `.d.ts` |
| 6 | Convenções, nomenclatura e código gerado vs manual | Traduzir nomes entre especificação e TypeScript |
| 7 | Armadilhas conhecidas (`A1`–`A3`) | Evitar erros de estado, recompilação e datas |
| 8 | Limites e critério de parada | Saber quando parar de inferir |
| M1 | Módulo `ui-componentes` — componentes `lc-*` e fontes de opções | Entender vínculos e componentes |
| M2 | Módulo `migracao-gerador` — especificação v2 → v3 | Entender nuances da migração |

## Estado de cobertura

| Seção | Estado | Base de evidência |
|---|---|---|
| 1. Princípio fundador e versão | pronta | Tela A, Tela B, `gerador-exemplo` |
| 2. Estrutura de arquivos | pronta | duas telas e manifestos |
| 3. Unidades estruturais | pronta | especificações, esquemas e `EstadoTela` |
| 4. Estado e fluxos | pronta | estados das duas telas; runtime `[a-confirmar]` pontual em `A2` |
| 5. Fronteiras de APIs | pronta | `.d.ts` de `lib-compartilhada` e ações das telas |
| 6. Convenções | pronta | gerador e duas telas |
| 7. Armadilhas conhecidas | pronta | duas telas, SDK e `[runtime]` |
| 8. Limites e critério de parada | pronta | delimitação de escopo |
| M1. `ui-componentes` | parcial | vistas das duas telas; componentes variam por versão do SDK |
| M2. `migracao-gerador` | parcial | gerador e telas; catálogo extenso no anexo |

## 1. Princípio fundador e versão da especificação

Cada tela nasce de um arquivo declarativo `telas/<tela>.tela.yaml`. O `gerador-exemplo` compila esse arquivo em um esquema tipado, um estado, uma vista e um módulo de handlers gerados; lógica escrita à mão vive apenas em `<tela>.acoes.ts`. `[codigo]` (`Tela A.tela.yaml`, `Tela A.esquema.ts`; cabeçalho `gerado por gerador-exemplo` em `Tela B.acoes.gen.ts`).

**Versão da especificação** `[codigo]`: a chave `versao_spec` no topo do YAML indica o formato. A Tela A usa `versao_spec: 3`; a Tela B foi migrada de `2` para `3` e ainda carrega comentários do formato anterior. A migração está descrita em M2 e no anexo.

## 2. Estrutura de arquivos, "Onde encontrar X" e "Arquivos ignoráveis"

```text
telas/<tela>.tela.yaml                       [codigo]
src/telas/<tela>/<tela>.esquema.ts           [codigo] (gerado)
src/telas/<tela>/<tela>.estado.ts            [codigo] (gerado)
src/telas/<tela>/<tela>.acoes.gen.ts         [codigo] (gerado)
src/telas/<tela>/<tela>.acoes.ts             [codigo] (manual)
src/telas/<tela>/<tela>.vista.ts             [codigo] (gerado)
src/telas/<tela>/<tela>.opcoes.ts            [codigo] (gerado, quando há campos de escolha)
src/config/ambiente*.ts                      [codigo]
```

| O que você precisa verificar | Onde olhar (arquivo + símbolo) | Evidência e notas |
|---|---|---|
| Tipo, obrigatoriedade e formato de um campo | `src/telas/<tela>/<tela>.esquema.ts` (`definirCampo`, ex. Tela A `pedido.dataEntrega`) | `[codigo]` `formato` governa a serialização no SDK |
| Relação entre coleções (pai e filhas) | `telas/<tela>.tela.yaml` (`depende_de`) e `<tela>.estado.ts` (`vincularColecoes`) | `[codigo]` Tela A tem dois níveis: `pedido` → `itens` |
| Lógica e eventos | `<tela>.acoes.gen.ts` (gerado) e `<tela>.acoes.ts` (manual) | `[codigo]` o manual estende o gerado por composição |
| Seções visuais e ordem de exibição | `src/telas/<tela>/<tela>.vista.ts` (`montarVista`) | `[codigo]` |
| Opções de campos de escolha | `src/telas/<tela>/<tela>.opcoes.ts` (`FonteOpcoes`) | `[codigo]` |
| Assinaturas de `EstadoTela`, `ClienteDados` e `Notificador` | `.d.ts` em `node_modules/lib-compartilhada` | `[codigo]` função ausente no `.d.ts` não existe |

**Arquivos ignoráveis para lógica de negócio**: `src/main.ts`, `src/config/ambiente*.ts`, `vite.config.ts`, `tsconfig*.json` e `*.test.ts` — exceto ao conferir ambiente, build ou versão do SDK.

## 3. Unidades estruturais e composição

A especificação declara quatro tipos de unidade `[codigo]`:

1. **Seção**: agrupamento visual sem estado próprio (`secoes:` no YAML).
2. **Campo**: valor tipado com `formato` e regras de validação, gerado em `<tela>.esquema.ts`.
3. **Coleção**: lista editável de registros (`colecoes:`), com chave estável `id` e, opcionalmente, `depende_de` apontando para a coleção pai.
4. **Ação**: evento declarado (`eventos:`) compilado em handler no `<tela>.acoes.gen.ts`.

A dependência entre coleções é resolvida por `EstadoTela.vincularColecoes`: ao trocar o registro selecionado da coleção pai, as filhas são recarregadas pelo `ClienteDados`. A Tela A comprova dois níveis (`pedido` → `itens`). Handlers manuais recebem o contexto da tela por parâmetro, nunca por variável global. `[codigo]`

## 4. Estado, ciclo de vida e fluxos principais

**Estado da tela** `[codigo]`:

- `estado.rascunho` guarda o que o usuário está editando; `estado.confirmado` guarda a última versão aceita pelo gateway.
- `estado.selecionado` guarda o `id` do registro em foco em cada coleção, nunca uma posição na lista.
- `estado.sujo` é derivado: verdadeiro quando `rascunho` difere de `confirmado`.

| Propriedade | Significado observado |
|---|---|
| `rascunho` | Cópia editável; a vista escreve aqui |
| `confirmado` | Última resposta aceita do gateway; somente leitura para a vista |
| `selecionado.<colecao>` | `id` do registro em foco na coleção |

**Ciclo de vida** `[codigo]`:

- `montar()` cria o `EstadoTela`, registra os handlers e dispara `carregarInicial()`.
- `desmontar()` cancela assinaturas e requisições pendentes via `AbortController`.
- Atalhos de teclado são registrados no `RoteadorAtalhos` do SDK, separado dos eventos declarativos.

**Fluxos principais** `[codigo]`:

1. **Carga**: `ClienteDados.listar` preenche `confirmado`; `rascunho` nasce como cópia.
2. **Edição**: a vista altera `rascunho`; validações do esquema rodam em `aoAlterar`.
3. **Envio**: `aoEnviar` chama `ClienteDados.salvar`; resposta 2xx promove o rascunho com `confirmar()`, resposta 422 aplica os erros por campo via `Notificador`.
4. **Descarte**: `descartar()` copia `confirmado` sobre `rascunho`.

## 5. Fronteiras de APIs, dependências e fonte autoritativa

| Serviço do SDK | Responsabilidade | Onde conferir |
|---|---|---|
| `EstadoTela` | `rascunho`/`confirmado`, seleção, vínculo entre coleções | `lib-compartilhada` `estado/estado-tela.d.ts` `[codigo]` |
| `ClienteDados` | `listar`, `obter`, `salvar`, `remover` contra o gateway; serialização pelo esquema | `lib-compartilhada` `dados/cliente-dados.d.ts` `[codigo]` |
| `Notificador` | mensagens ao usuário e erros por campo | `lib-compartilhada` `ui/notificador.d.ts` `[codigo]` |
| `RoteadorAtalhos` | registro e despacho de atalhos de teclado | `lib-compartilhada` `ui/atalhos.d.ts` `[codigo]` |

- **Fonte autoritativa**: siga o `import` até os `.d.ts` de `lib-compartilhada`; atributos de componentes `lc-*` devem ser conferidos na vista ou no fonte do SDK. `[codigo]`
- **Dependência de versão**: a Tela B fixa `lib-compartilhada` em `~2.3.0`; versões anteriores não expõem `vincularColecoes`. `[codigo]` (`package.json` da Tela B)

## 6. Convenções, nomenclatura e código gerado vs manual

- **Identificadores da especificação**: `kebab-case` no YAML vira `camelCase` no TypeScript (`data-entrega` → `dataEntrega`; `itens-pedido` → `itensPedido`). `[codigo]`
- **Eventos**: `ao-<verbo>` vira handler `ao<Verbo>` (`ao-enviar` → `aoEnviar`); eventos de campo recebem o campo como sufixo (`ao-alterar` em `data-entrega` → `aoAlterarDataEntrega`). `[codigo]`
- **Gerado vs manual**: todo arquivo `*.gen.ts` ou com cabeçalho `gerado por gerador-exemplo` é sobrescrito na compilação; ajustes manuais pertencem a `<tela>.acoes.ts`. Sempre confira o símbolo real na tela alvo. `[codigo]`

## 7. Armadilhas conhecidas

| ID | Armadilha | Efeito e cuidado | Evidência |
|---|---|---|---|
| **A1** | `rascunho` vs `confirmado` | Ler `confirmado` logo após editar devolve o valor antigo; validações e cálculos de tela devem ler `rascunho`, e comparações de "mudou?" devem usar `estado.sujo` | `[codigo]` `Tela A.estado.ts`, `Tela B.acoes.ts` |
| **A2** | Edição manual em `*.acoes.gen.ts` | A próxima compilação sobrescreve o arquivo e a correção some; mova a lógica para `<tela>.acoes.ts`. Se o gerador preserva trechos marcados `@manter` permanece `[a-confirmar]` | `[codigo]` cabeçalho gerado; `[runtime]` |
| **A3** | Campo só-data e fuso horário | Um `Date` local serializado como data-hora UTC pode recuar um dia; use o formato `dia-civil` do esquema | `[runtime]`; ver `D1` na ficha |

## 8. Limites deste documento e critério de parada

- **Fora do escopo**: regras de negócio específicas de cada tela; semântica vertical de serialização, datas, dinheiro e ausentes (`plataforma-exemplo.md`); internals do `gerador-exemplo`; desempenho.
- **Critério de parada**: confira sempre o código real e os `.d.ts`/vistas antes de concluir. Diante de divergência que o código não decide, pare de inferir e pergunte ao dev apontando a divergência e o dado que falta.

## M1. Módulo `ui-componentes` — Componentes `lc-*` e fontes de opções

As vistas compõem componentes do SDK com o atributo `vinculo="rascunho.<caminho>"` (por exemplo, `vinculo="rascunho.pedido.dataEntrega"`); dentro de coleções o caminho usa o `id` do registro, não a posição. `[codigo]` (`Tela A.vista.ts`, `Tela B.vista.ts`)

Componentes observados incluem `lc-campo-texto`, `lc-campo-data`, `lc-seletor`, `lc-alternador`, `lc-tabela`, `lc-botao` e `lc-dialogo`. A presença de cada componente varia por versão do SDK; confira na vista e no registro de componentes antes de usar. Campos de escolha leem `FonteOpcoes` em `<tela>.opcoes.ts`, que pode ser estática ou consultar o gateway. `[codigo]` *(cobertura de variações entre versões `[a-confirmar]`)*.

## M2. Módulo `migracao-gerador` — Especificação v2 → v3

A versão 3 da especificação substitui as chaves `on_*` do formato v2 por eventos `ao-*` e separa atalhos de teclado em `atalhos:`. Exemplos: `on_change` → `ao-alterar` (`aoAlterar<Campo>`), `on_submit` → `ao-validar` + `ao-enviar`, `on_load` → `ao-montar`. `[codigo]`

A tabela extensa e as nuances (divisão de `on_submit`, chaves sem equivalente) ficam no anexo [`./anexos/mapeamentos-gerador.md`](./anexos/mapeamentos-gerador.md); este módulo não repete o catálogo. `[codigo]` *(associações não confirmadas no anexo permanecem `[a-confirmar]`)*.
