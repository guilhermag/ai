[← Back to README](../../README.md) · [Português (Brasil)](./script-load-order.pt-BR.md)

# A script order caught in plan review

The `guia_hunter` evolution plan proposed new browser scripts while preserving direct use through `file://`. The scripts shared the `window.GuiaHunter` namespace. The plan therefore needed to specify an order that matched how the existing scripts initialized and extended that object.

## What the second review changed

The first plan review returned `REQUIRES_REFINEMENT`. While checking the corrections in the second cycle, the reviewer identified a separate issue (F-06). The proposed script list put `wowhead-icons.js` before `estado-e-navegacao.js`. The review cited an assignment in the existing source where the latter creates a new object. That assignment would replace the namespace and discard properties registered there by an earlier script.

```js
window.GuiaHunter = { /* initial state and functions */ }
```

| Evidence | Decision |
|---|---|
| Script order in the draft | The icon module appeared before the namespace initializer. |
| Existing code cited by the reviewer | The initializer assigns a new object to `window.GuiaHunter`. |
| Refined plan | Load `estado-e-navegacao.js` first, followed by the icon module and then the other scripts. The review closed F-06 and returned `PLAN_APPROVED`. |

The second cycle caught a new issue while checking closure of the first findings. The record supports a change to the implementation plan. It contains no browser run for this change.

<details open>
<summary>Evidence sources</summary>

The task was `evolucao-completa-guia-wowhead-icons`. The plan review records F-06 and the approval. The refined plan records the required order under the changes to `index.html`.

</details>
