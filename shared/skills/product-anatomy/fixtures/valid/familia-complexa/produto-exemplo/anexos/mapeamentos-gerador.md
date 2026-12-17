---
schema_version: 1
tipo: anexo
id: produto-exemplo-mapeamentos-gerador
produto: Produto Exemplo
escopo: familia-repositorios
status: ativa
verificado_em: 2026-12-16
fontes:
  - repo: gerador-exemplo
    ref: "revisão 42 (sem git)"
  - repo: tela-exemplo-a
    ref: "1a2b3c4 (Tela A)"
  - repo: tela-exemplo-b
    ref: "5d6e7f8 (Tela B)"
relacionados:
  mapa: ../mapa.md
  anatomia: ../anatomia.md
---

# Anexo — Mapeamentos do gerador (especificação v2 → v3)

Catálogo extenso de chaves de evento da especificação v2 para eventos da v3 e para os handlers gerados. Existe como anexo porque o repositório do gerador não oferece uma fonte autoritativa consultável no alvo; o catálogo foi confrontado com o gerador e as duas telas de amostra em 2026-12-16. Evidência: `[codigo]` quando confirmado no gerador e/ou nas telas; `[a-confirmar]` quando só há indício no gerador ou a associação não foi observada na amostra.

| Chave v2 | Evento v3 | Handler gerado | Evidência |
|---|---|---|---|
| `on_change` | `ao-alterar` | `aoAlterar<Campo>` | `[codigo]` Tela A (`aoAlterarDataEntrega`) |
| `on_click` | `ao-acionar` | `aoAcionar<Botao>` | `[codigo]` Tela A |
| `on_focus` | `ao-focar` | `aoFocar<Campo>` | `[codigo]` Tela A |
| `on_load` | `ao-montar` | `aoMontar` | `[codigo]` Tela A |
| `on_unload` | `ao-desmontar` | `aoDesmontar` | `[codigo]` Tela A |
| `on_submit` | `ao-validar` + `ao-enviar` | `aoValidar` + `aoEnviar` | `[codigo]` Tela B + gerador |
| `on_cancel` | `ao-descartar` | `aoDescartar` | `[codigo]` Tela A |
| `on_row_add` | `ao-incluir-registro` | `aoIncluirRegistro<Colecao>` | `[codigo]` Tela A (`aoIncluirRegistroItens`) |
| `on_row_remove` | `ao-remover-registro` | `aoRemoverRegistro<Colecao>` | `[codigo]` Tela A |
| `on_row_select` | `ao-selecionar` | `aoSelecionar<Colecao>` | `[codigo]` Tela B |
| `on_fetch` | `ao-carregar` | `aoCarregar<Colecao>` | `[codigo]` Tela B |
| `on_fetched` | `apos-carregar` | `aposCarregar<Colecao>` | `[codigo]` gerador (`traduzirEvento`) |
| `on_saved` | `apos-enviar` | `aposEnviar` | `[codigo]` Tela B |
| `on_error` | `ao-falhar` | `aoFalhar` | `[codigo]` Tela B |
| `on_option_search` | `ao-buscar-opcoes` | `aoBuscarOpcoes<Campo>` | `[codigo]` Tela A |
| `on_dialog_close` | `ao-fechar-dialogo` | `aoFecharDialogo<Dialogo>` | `[a-confirmar]` só no gerador |
| `on_tab_change` | `ao-trocar-aba` | `aoTrocarAba` | `[a-confirmar]` só no gerador |
| `hotkeys.save` | `atalhos: salvar` | registrado no `RoteadorAtalhos` | `[codigo]` Tela A + gerador |
| `hotkeys.search` | `atalhos: buscar` | registrado no `RoteadorAtalhos` | `[codigo]` gerador (`traduzirAtalho`) |
| `on_blur` | — | sem equivalente; migrar para `ao-alterar` | `[a-confirmar]` descartado pelo gerador com aviso |
| `on_render` | — | sem equivalente; lógica vai para `montarVista` manual | `[a-confirmar]` ausente nas duas telas |

## Nuances confirmadas

- `on_submit` não tem equivalente único: o gerador divide em `ao-validar` (pode cancelar o envio retornando erros) e `ao-enviar`; confirmado no gerador e na Tela B.
- `on_fetch` → `ao-carregar` pode alterar os parâmetros da requisição antes do envio; `on_fetched` → `apos-carregar` recebe a resposta já desserializada e não pode cancelá-la.
- Chaves `hotkeys.*` não geram handler: viram entradas de `atalhos:` que apontam para um evento já existente (por exemplo, `salvar` → `ao-enviar`). Um atalho que aponta para evento inexistente é ignorado com aviso de compilação.
- Chaves sem equivalente (`on_blur`, `on_render`) geram aviso de compilação, não erro; a tela compila sem o comportamento antigo.
