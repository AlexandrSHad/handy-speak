# Continuous improvement

Flow-specific values only; factory-wide rules live in the [factory README](../README.md).

## Flow

- **Name:** `continuous-improvement`
- **Purpose:** improve the codebase in rounds — review for one improvement type, analyse the most
  critical issues, fix them one PR each.
- **Use when:** the request is a codebase or architecture improvement.
- **Improvement types:** `architecture` is the only type defined. Type missing from the request →
  ask the human. Type not in this list → tell the human and stop.

## Stages

| Stage | Agent | Input | Output | Human gate |
|---|---|---|---|---|
| S1 | surveyor | improvement type + codebase | `S1-<type>-review.md` | — |
| S2 | cross-examiner | `S1-<type>-review.md` | one `S2-issue-C<n>.md` per issue + `S2-issues-implementation-sequence.md` | approves issues + sequence |
| S3 | conductor → builder → gatekeeper, per issue | `S2-issue-C<n>.md` + brief | PR + `S3-issue-C<n>-pr-summary.md` per issue | merges each PR |
| Retro | conductor | per [Retro](../README.md#retro) | `retro.md` (+ approved shared-doc changes) | approves / rejects each proposal, then the round closes |

## Naming

`<n>` after `R`/`r` is the round number; after `C`/`c` it is the issue number within the round.
`<type>` is the improvement type. File prefixes match the stage labels (`S1`, `S2`, `S3`).

| Thing | Pattern | R1 precedent |
|---|---|---|
| Instance (round) | `R<n>-<type>` | `R1-architecture` |
| Round folder | `R<n>-<type>/` in this folder | `R1-architecture/` |
| Work item | `C<n>` | `C1` |
| S1 review | `S1-<type>-review.md` | `S1-architecture-review.md` |
| Issue file | `S2-issue-C<n>.md` | `S2-issue-C1.md` |
| Sequence | `S2-issues-implementation-sequence.md` | same |
| PR summary | `S3-issue-C<n>-pr-summary.md` | `S3-issue-C1-pr-summary.md` |
| Branch | `r<n>/c<n>-<slug>`, `<slug>` short kebab-case | `r1/c1-phrase-model` |
| PR title | `<change-type>(r<n>): <one-line summary> (C<n>)` | `refactor(r1): move Phrase to lib/data/phrase.dart + layering guard (C1)` |

## Brief values

Schema and rules: [work-order brief](../README.md#work-order-brief). Paths are from the repo root.

| Field | Value |
|---|---|
| `flow` | `continuous-improvement` |
| `instance` | `R<n>-<type>` |
| `work-item` | `C<n>` |
| `spec` | `docs/factory/continuous-improvement/R<n>-<type>/S2-issue-C<n>.md` |
| `change-type` | taken from the issue file |
| `branch` | `r<n>/c<n>-<slug>`, `<slug>` taken from the issue file |
| `pr-title` | `<change-type>(r<n>): <summary> (C<n>)`, `<summary>` taken from the issue file |
| `pr-summary` | `docs/factory/continuous-improvement/R<n>-<type>/S3-issue-C<n>-pr-summary.md` |

## Flow rules

**Round start (conductor).** Resolve the improvement type (see `## Flow`), then create the round
folder and, from R2 on, its `progress.json` ([progress ledger](../README.md#progress-ledger)) — both before S1.

**S1 — review (surveyor).** Reviews the codebase for the requested type. Done when
`S1-<type>-review.md` is saved in the round folder.

**S2 — deep analysis (cross-examiner).** Takes the first three critical issues from the review
(fewer if the review has fewer) and analyses each in depth. Each issue file states its change-type,
a branch slug and a one-line PR summary — the source of the brief's `branch` `<slug>` and `pr-title`
`<summary>`, never guessed; if one is missing, the conductor asks the human. Done when every chosen
issue has its `S2-issue-C<n>.md` and the sequence file states the issue order, the parallelism/worktree plan and
the merge protocol. After the human approves, the conductor adds the issues to `progress.json` in
sequence order.

**S3 — implementation loop (conductor).** One issue per branch and PR, in sequence order; parallel
issues follow the sequence's worktree plan. Per issue:

1. The builder takes the brief for the next not-yet-implemented issue, branches off up-to-date
   `main`, implements exactly per the issue file, runs the [gate](../README.md#gate), writes the
   pr-summary, and opens the PR with the pr-summary as its description.
2. A gatekeeper — a fresh instance per PR, never the author — reviews two axes and posts findings:
   **Spec** (the diff against the issue file and the pr-summary, including every claim the code
   must back) and **Standards** (the repo's documented conventions).
3. The builder addresses the findings on the branch, re-runs the gate after every review round and
   records the rounds in the pr-summary; the gatekeeper re-reviews until it approves.
4. The human merges ([who commits](../README.md#who-commits)).
5. The conductor runs the sequence's integration checklist — the [gate](../README.md#gate) re-run on
   the combined `main`. The next issue branches off the updated `main`.

The loop ends when every issue is merged or deferred by the human.

**Spec lifecycle.** The `S2-issue-C<n>.md` files and the sequence are the round's spec
([spec lifecycle](../README.md#spec-lifecycle)): amended only with human approval, by the
cross-examiner, in an `## Amendments` section at the end of the file; frozen once the round is
`closed`.

**Retro (conductor).** The round ends with the [retro](../README.md#retro): the conductor writes
`retro.md` in the round folder, the human approves or rejects each proposal, then the round closes.
R1 has neither `progress.json` nor `retro.md`; both start with R2.
