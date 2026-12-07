[← Voltar ao README](../pt-BR/README.md) · [English](./plugin-manifest-and-scaffold.en.md)

# O README que um `git status` limpo escondeu

A primeira tarefa do programa `ollama-cloud-balance` montou a base de um plugin Orca. O plano previa exatamente seis novos arquivos versionados e reservava mudanças no `README.md` para uma tarefa posterior. O Codex implementou a base e o Claude Code fez a revisão em um contexto separado.

A tarefa adicionou `* -text` em `.gitattributes`, desativando a normalização de finais de linha pelo Git. O checkout já tinha uma cópia do `README.md` em CRLF por causa de `core.autocrlf=true`, enquanto o blob gravado usava LF. Com a normalização desativada, os bytes passaram a divergir. O índice existente reaproveitou os metadados em cache, então `git status --porcelain -u` continuou mostrando apenas as seis adições esperadas.

## O que mudou o parecer

O revisor reconstruiu o snapshot da tarefa com um índice temporário novo. A comparação revelou o `README.md` como a única diferença fora do escopo, e o revisor devolveu a tarefa com `CHANGES_REQUIRED` (F-001).

```bash
# Bash: GIT_INDEX_FILE deve apontar para um caminho novo fora da cópia de trabalho.
GIT_INDEX_FILE="$review_index" git read-tree HEAD
GIT_INDEX_FILE="$review_index" git add -A
GIT_INDEX_FILE="$review_index" git write-tree
```

## Evidências

| Verificação | Primeira revisão | Após a correção |
|---|---|---|
| Hash do README | `524271…` divergia de HEAD (`56dc5e…`) | Ambos os hashes correspondiam a `56dc5e…` |
| Árvore reconstruída com índice novo | `bfa285…` incluía a diferença no README | `e32854d…` correspondia à árvore esperada com seis adições |
| Parecer | `CHANGES_REQUIRED` | `APPROVED` |

O executor restaurou os bytes exatos do README gravado no Git. O revisor reconstruiu o snapshot de forma independente, confirmou as seis adições e repetiu com sucesso a validação do plugin. A aprovação cobriu a base do plugin. O aceite em desktop ficou para uma etapa posterior do programa.

<details>
<summary>Detalhes técnicos</summary>

A revisão também reconstruiu o índice em uma cópia nova do repositório e repetiu a checagem após alterar a data de modificação do README. No segundo ciclo, `git hash-object --no-filters README.md` confirmou que os bytes correspondiam a HEAD e `orca plugin validate . --json` retornou `valid: true`. O plugin foi entregue depois no commit `7633662`.

| Git | SHA-1 |
|---|---|
| `git hash-object README.md` (F-001) | `524271668c585085087db8fc6b80d0c0b01c442c` |
| `git rev-parse HEAD:README.md` | `56dc5e371db1179e438b20e7ef0dd26c430cb2f1` |
| `git write-tree` (F-001) | `bfa285be23bb59165c9e3a7b558e4f898769d1a1` |
| `git write-tree` (esperada) | `e32854d1574855f4d0bc568c0341a81a8fa9bf36` |

</details>
