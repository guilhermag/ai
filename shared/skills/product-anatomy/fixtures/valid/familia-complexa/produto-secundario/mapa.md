---
schema_version: 1
tipo: mapa
id: produto-secundario-mapa
produto: Produto Secundário
escopo: familia-repositorios
status: ativa
verificado_em: 2026-12-16
aplicavel_quando:
  sinais_obrigatorios:
    - "package.json declara dependência lib-compartilhada"
    - "existe src/paineis/<painel>/<painel>.painel.ts"
  excluir_quando:
    - "painéis escritos à mão ou sem lib-compartilhada"
fontes:
  - repo: tela-exemplo-c
    ref: "9a8b7c6 (Tela C)"
  - repo: tela-exemplo-d
    ref: "6f5e4d3 (Tela D)"
  - repo: lib-compartilhada
    ref: "v2.3.0 (9f8e7d6)"
relacionados:
  anatomia: ./anatomia.md
  fichas: ["../_plataformas/plataforma-exemplo.md"]
---

# Produto Secundário: mapa

Painéis de indicadores compilados pelo mesmo `gerador-exemplo` sobre `lib-compartilhada`, compartilhando o gateway `plataforma-exemplo` com o Produto Exemplo.

## Quando se aplica

- **Aplicar**: `package.json` declara `lib-compartilhada` e existe `src/paineis/<painel>/<painel>.painel.ts`.
- **Não aplicar**: painéis escritos à mão ou projetos sem o SDK compartilhado.

## Onde as coisas ficam

| Arquivo / Alvo | O que contém |
|---|---|
| `src/paineis/<painel>/<painel>.painel.ts` | Configuração do painel e dos widgets |
| `src/paineis/<painel>/<painel>.consultas.ts` | Consultas de cada widget ao gateway |
| `src/paineis/<painel>/<painel>.esquema.ts` | Tipos dos dados exibidos |
| `node_modules/lib-compartilhada/**/*.d.ts` | Fonte autoritativa de serviços e tipos |

## Invariantes críticos

- **Painel é composição de widgets**: cada widget mantém sua própria consulta, cache e estado (`[codigo]` em `<painel>.painel.ts`).
- **Contratos vêm do SDK**: consultas usam `ClienteDados` de `lib-compartilhada`.
- **Semântica de dados é do gateway**: datas, dinheiro e ausentes ficam na ficha `plataforma-exemplo.md`.

## Referências sob demanda

| Arquivo | Quando abrir | O que responde |
|---|---|---|
| [`./anatomia.md`](./anatomia.md) | Entender painel, widgets, estado e fluxos | 8 seções, módulo `ui-componentes`, `A1` |
| [`../_plataformas/plataforma-exemplo.md`](../_plataformas/plataforma-exemplo.md) | Investigar serialização, datas, dinheiro ou ausentes | Caminho do valor e regras `P0`, `D1`, `N1`, `V1`, `O1`–`O2` |
