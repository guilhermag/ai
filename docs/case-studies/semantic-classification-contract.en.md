[← Back to README](../../README.md) · [Português (Brasil)](./semantic-classification-contract.pt-BR.md)

# A passing suite and a failed model response

During the acquisition observability work in `career-intelligence`, the reviewer independently ran the full Java and Python suites. All 164 Java and 48 Python tests passed. The reviewer approved the implementation and identified a separate acceptance check using the real local model. The check asked whether a detail fetch could produce and persist a semantic duplicate assessment.

## What acceptance changed

The first attempt ran into RA-007, a failure in the model response contract. The fix made the JSON contract explicit in the classification prompt, including the exact keys for the verdict, confidence, three outcome probabilities and reasoning. It bumped the criteria to `v1.1` and added a regression test for the contract declared in the prompt.

| Evidence | Observation |
|---|---|
| Technical review | The Java and Python suites passed. The review called for a live check with the local model. |
| First acceptance attempt | The model response contract blocked the semantic assessment check. |
| After the correction | Detail fetch returned HTTP 200 and persisted an `EVALUATED` assessment with `SAME_OPPORTUNITY`, criteria `v1.1` and no error. |

The prompt test checks what the model is asked to return. The acceptance rerun checks what the application actually persisted for one input. The run verifies that scenario after the correction. Estimating compliance across inputs would require more runs.

<details open>
<summary>Evidence sources</summary>

The task was `phase-0-acquisition-observability`. The counts come from its technical review and the live result from acceptance scenario DEV-3. The prompt and test changes are in commit `2ef073a`, `fix: enforce semantic classification output contract`.

</details>
