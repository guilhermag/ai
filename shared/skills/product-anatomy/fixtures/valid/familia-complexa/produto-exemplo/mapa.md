---
schema_version: 1
tipo: mapa
id: produto-exemplo-mapa
produto: Produto Exemplo
escopo: familia-repositorios
status: ativa
verificado_em: 2026-12-16
aplicavel_quando:
  sinais_obrigatorios:
    - "package.json declara dependência lib-compartilhada"
    - "existe telas/<tela>.tela.yaml e src/telas/<tela>/<tela>.esquema.ts"
  excluir_quando:
    - "telas escritas à mão, sem especificação declarativa ou sem lib-compartilhada"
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
  anatomia: ./anatomia.md
  fichas: ["../_plataformas/plataforma-exemplo.md"]
  anexos: ["./anexos/mapeamentos-gerador.md"]
---

# Produto Exemplo: mapa

Telas web compiladas a partir de especificações declarativas pelo `gerador-exemplo`, sobre o SDK `lib-compartilhada` e o gateway JSON `plataforma-exemplo`.

## Quando se aplica

- **Aplicar**: `package.json` declara `lib-compartilhada` e existem `telas/<tela>.tela.yaml` e `src/telas/<tela>/<tela>.esquema.ts`.
- **Não aplicar**: telas escritas à mão ou projetos sem o SDK compartilhado.

## Onde as coisas ficam

| Arquivo / Alvo | O que contém |
|---|---|
| `telas/<tela>.tela.yaml` | Especificação declarativa: seções, campos, coleções e eventos |
| `src/telas/<tela>/<tela>.esquema.ts` | Tipos e validações gerados a partir da especificação |
| `src/telas/<tela>/<tela>.estado.ts` | Instância de `EstadoTela` com `rascunho` e `confirmado` |
| `src/telas/<tela>/<tela>.acoes.gen.ts` | Handlers gerados (sobrescritos a cada compilação) |
| `src/telas/<tela>/<tela>.acoes.ts` | Extensões manuais dos handlers |
| `src/telas/<tela>/<tela>.vista.ts` | Composição visual com componentes `lc-*` |
| `node_modules/lib-compartilhada/**/*.d.ts` | Fonte autoritativa de serviços e tipos do SDK |

## Invariantes críticos

- **A especificação é a fonte da verdade**: mudança estrutural vai no `.tela.yaml` e é recompilada; arquivos `*.gen.ts` não são editados à mão (`[codigo]` no cabeçalho gerado).
- **Rascunho e confirmado são estados distintos**: a vista edita `rascunho`; só `confirmar()` promove para `confirmado`. Detalhes em `anatomia.md`.
- **API vem do SDK instalado**: função ausente nos `.d.ts` não existe; não presuma assinaturas.
- **Semântica de dados é do gateway**: datas, dinheiro e ausentes ficam na ficha `plataforma-exemplo.md`.

## Referências sob demanda

| Arquivo | Quando abrir | O que responde |
|---|---|---|
| [`./anatomia.md`](./anatomia.md) | Entender estrutura, estado, fluxos, contratos ou armadilhas | 8 seções, módulos `ui-componentes` e `migracao-gerador`, `A1`–`A3` |
| [`../_plataformas/plataforma-exemplo.md`](../_plataformas/plataforma-exemplo.md) | Investigar serialização, datas, dinheiro ou ausentes | Caminho do valor e regras `P0`, `D1`, `N1`, `V1`, `O1`–`O2` |
| [`./anexos/mapeamentos-gerador.md`](./anexos/mapeamentos-gerador.md) | Migrar uma especificação v2 para v3 | Tabela extensa de eventos v2 → v3 e handlers gerados |
