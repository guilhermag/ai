[← Back to README](../../README.md) · [Português (Brasil)](./plugin-manifest-and-scaffold.pt-BR.md)

# The README that a clean `git status` hid

The first task in the `ollama-cloud-balance` program set up an Orca plugin. Its plan allowed exactly six new tracked files and reserved changes to `README.md` for a later task. Codex implemented the scaffold and Claude Code reviewed it in a separate context.

The scaffold added `* -text` in `.gitattributes`, disabling Git’s line-ending normalization. The checkout already had a CRLF copy of `README.md` because `core.autocrlf=true`, while the committed blob used LF. With normalization disabled, those bytes differed. The existing index reused cached file metadata, so `git status --porcelain -u` still showed only the six expected additions.

## What changed the verdict

The reviewer rebuilt the task snapshot with a fresh temporary index. The comparison exposed `README.md` as the only unexpected path, and the reviewer returned `CHANGES_REQUIRED` (F-001).

```bash
# Bash: GIT_INDEX_FILE must point to a fresh path outside the working tree.
GIT_INDEX_FILE="$review_index" git read-tree HEAD
GIT_INDEX_FILE="$review_index" git add -A
GIT_INDEX_FILE="$review_index" git write-tree
```

## Evidence

| Check | First review | After correction |
|---|---|---|
| README hash | `524271…` differed from HEAD (`56dc5e…`) | Both hashes matched `56dc5e…` |
| Tree from a fresh index | `bfa285…` included the README change | `e32854d…` matched the expected tree with six additions |
| Verdict | `CHANGES_REQUIRED` | `APPROVED` |

The executor restored the exact bytes of the committed README. The reviewer independently rebuilt the snapshot, confirmed the six additions, and reran plugin validation successfully. The approval covered the scaffold. Desktop acceptance belonged to a later stage of the program.

<details open>
<summary>Technical details</summary>

The review also rebuilt the index in a fresh repository copy and checked the result again after changing the README’s modification time. In the second cycle, `git hash-object --no-filters README.md` confirmed the raw bytes matched HEAD and `orca plugin validate . --json` reported `valid: true`. The plugin was later delivered in commit `7633662`.

| Git | SHA-1 |
|---|---|
| `git hash-object README.md` (F-001) | `524271668c585085087db8fc6b80d0c0b01c442c` |
| `git rev-parse HEAD:README.md` | `56dc5e371db1179e438b20e7ef0dd26c430cb2f1` |
| `git write-tree` (F-001) | `bfa285be23bb59165c9e3a7b558e4f898769d1a1` |
| `git write-tree` (expected) | `e32854d1574855f4d0bc568c0341a81a8fa9bf36` |

</details>
