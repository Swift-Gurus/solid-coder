# DRY embedding index

Design agreed on December 2, 2026. Implementation is pending.

## Storage and freshness

Solid Coder will keep one Git-tracked SQLite database at `.solid-coder/index.sqlite3`. A fresh clone can search the snapshot shipped with its commit. During development, DRY searches read the last successfully prepared snapshot. Saving a source file does not trigger an embedding request. A search result refers to the indexed version of its symbol, so the reviewer should check the source hash before presenting a line range against a modified worktree.

## Preparing a commit

1. The developer stages the source changes they intend to commit.
2. The developer runs the proposed `prepare-index` command. It reads source blobs from the Git staging area, including partial-file staging, and parses the in-scope methods and functions.
3. The command reuses vectors keyed by the hash of the embedding input, model ID, dimensions, and input-format version. It sends new inputs to OpenAI in token-bounded batches. Moves and deletions update the symbol inventory. An unchanged embedding input can reuse its vector at a new location.
4. After verifying the source is still staged at the versions it read, the command publishes the complete snapshot and stages the database. An API failure or concurrent source change leaves the previously staged snapshot available for retry. If all indexed inputs and locations already match, the command leaves the database untouched.
5. The developer commits normally. CI compares a manifest derived from the committed source with the database and checks that every symbol has a vector under the recorded configuration. This check can run offline.

```mermaid
sequenceDiagram
    actor Dev as Developer
    participant Git as Git staging area
    participant Prep as prepare-index
    participant DB as Tracked SQLite snapshot
    participant API as OpenAI embeddings
    Dev->>Git: Stage source changes
    Dev->>Prep: Prepare the index
    Prep->>Git: Read staged source blobs
    Prep->>DB: Look up reusable vectors
    opt New embedding inputs
        Prep->>API: Send batches of code blocks
        API-->>Prep: Return one vector per block
    end
    Prep->>Git: Verify staged source versions
    Prep->>DB: Publish complete snapshot
    Prep->>Git: Stage index.sqlite3
    Dev->>Git: Commit source and snapshot together
```

For example, if the developer edits both `A.swift` and `B.swift` and stages only `A.swift`, the snapshot contains the staged `A.swift` and the previous `B.swift`. The same rule applies to two hunks in a single file.

## Reading the snapshot

| Stored in SQLite | Use during review |
| --- | --- |
| Repository-relative path, qualified symbol, range, and source hash | Identify both sides of a match and check that locations are current. |
| Token fingerprint and embedding-input hash | Find candidates for exact comparison and reuse existing vectors on refresh. |
| Vector and embedding configuration | Rank similar methods locally. Similarity produces a reuse candidate. A mechanical duplicate observation requires verification against the indexed source. |

If branches both update the SQLite file, regenerate the snapshot from the merged, staged source. Vectors from either branch can be reused when their keys match. Authored frontmatter storage is a separate migration decision.
