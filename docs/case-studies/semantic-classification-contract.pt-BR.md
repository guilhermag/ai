[← Voltar ao README](../pt-BR/README.md) · [English](./semantic-classification-contract.en.md)

# A suíte passou, mas a resposta do modelo falhou

Durante o trabalho de observabilidade da aquisição de vagas no `career-intelligence`, o revisor executou de forma independente as suítes completas de Java e Python. Passaram 164 testes Java e 48 Python. O revisor aprovou a implementação e indicou uma checagem de aceite com o modelo local real. A checagem verificava se a busca de detalhes conseguia gerar e persistir uma avaliação semântica de duplicidade.

## O que o aceite mudou

A primeira tentativa encontrou RA-007, uma falha no contrato de resposta do modelo. A correção explicitou no prompt de classificação o contrato JSON, com as chaves exatas para veredito, confiança, probabilidades dos três resultados e justificativa. A versão dos critérios passou para `v1.1`, e um teste de regressão passou a verificar o contrato declarado no prompt.

| Evidência | Observação |
|---|---|
| Revisão técnica | As suítes Java e Python passaram. A revisão indicou uma checagem com o modelo local. |
| Primeira tentativa de aceite | O contrato de resposta do modelo impediu a checagem da avaliação semântica. |
| Após a correção | A busca de detalhes retornou HTTP 200 e persistiu uma avaliação `EVALUATED` com `SAME_OPPORTUNITY`, critérios `v1.1` e sem erro. |

O teste do prompt verifica o que se pede ao modelo. A repetição do aceite verifica o que a aplicação realmente persistiu para uma entrada. O resultado confirma esse cenário após a correção. Estimar a aderência ao contrato para outras entradas exigiria mais execuções.

<details>
<summary>Fontes da evidência</summary>

A tarefa foi `phase-0-acquisition-observability`. As contagens vêm da revisão técnica, e o resultado com o modelo vem do cenário de aceite DEV-3. A alteração no prompt e no teste está no commit `2ef073a`, `fix: enforce semantic classification output contract`.

</details>
