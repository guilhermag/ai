[← Voltar ao README](../pt-BR/README.md) · [English](./script-load-order.en.md)

# A ordem dos scripts que mudou na revisão do plano

O plano de evolução do `guia_hunter` previa novos scripts de navegador e preservava o uso direto por `file://`. Os scripts compartilhavam o namespace `window.GuiaHunter`. A ordem prevista precisava respeitar como os scripts existentes inicializavam e estendiam esse objeto.

## O que mudou na segunda revisão

A primeira revisão do plano retornou `REQUIRES_REFINEMENT`. Ao conferir as correções no segundo ciclo, o revisor identificou um novo problema (F-06). A ordem proposta colocava `wowhead-icons.js` antes de `estado-e-navegacao.js`. A revisão citou uma atribuição no código existente em que o segundo script cria um objeto novo. Essa atribuição substituiria o namespace e descartaria propriedades registradas por um script anterior.

```js
window.GuiaHunter = { /* estado e funções iniciais */ }
```

| Evidência | Decisão |
|---|---|
| Ordem de scripts no rascunho | O módulo de ícones vinha antes do inicializador do namespace. |
| Código existente citado na revisão | O inicializador atribui um objeto novo a `window.GuiaHunter`. |
| Plano refinado | Carregar `estado-e-navegacao.js` primeiro, seguido pelo módulo de ícones e pelos demais scripts. A revisão encerrou F-06 e retornou `PLAN_APPROVED`. |

O segundo ciclo encontrou um problema novo enquanto verificava o encerramento dos primeiros achados. O registro sustenta uma mudança no plano de implementação. O comportamento no navegador ficou fora da evidência deste caso.

<details>
<summary>Fontes da evidência</summary>

A tarefa foi `evolucao-completa-guia-wowhead-icons`. A revisão do plano registra F-06 e a aprovação. O plano refinado registra a ordem exigida nas mudanças do `index.html`.

</details>
