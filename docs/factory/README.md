# HandySpeak software factory

Two flows share one production tail: conductor → builder → gatekeeper → human
merge. Flow-specific values (stages, naming, brief values) live in each flow's
`context.md`; factory-wide values (brief, gate, commits, ledger, spec
lifecycle, retro) live here. The root session of the harness reads and
follows `.claude/agents/conductor.md` and acts as the conductor — it is never
spawned as a subagent; the specialists run as its subagents in the same
harness.

## Flow catalog

| Flow | Purpose | When to use | Context |
|---|---|---|---|
| `continuous-improvement` | Improve the codebase in rounds: review, validate the top issues, implement them | a codebase or architecture improvement request | [continuous-improvement/context.md](continuous-improvement/context.md) |
| `new-feature` | Take a feature from human request to a signed-off feature on `main` | a new feature request from a human — with or without a given spec/plan document and/or a given design | [new-feature/context.md](new-feature/context.md) |

Selection rule:

1. The conductor matches the request to one row, then reads that flow's
   `context.md` and runs its `## Stages` table.
2. Every request runs through one of these two flows; the factory has no
   other route. Every feature goes through `new-feature` — an existing plan in
   `planning/` enters it as a given spec. Where CLAUDE.md still describes
   ADDENDUM plans, this catalog wins.
3. When the request fits neither row clearly, or fits both, the conductor
   asks the human which flow to run before starting.

## Work-order brief

The conductor passes one brief to the builder per work item; the gatekeeper
reviews against the same fields. Each flow's concrete values are in its
`context.md` `## Brief values`. Brief paths (`spec`, `pr-summary`) are
repo-root paths; the ledger keeps `spec` relative to the instance folder and
the conductor adds the prefix (see [progress ledger](#progress-ledger)).

| Field | Meaning | CI value pattern | New-feature value pattern |
|---|---|---|---|
| `flow` | which flow owns the item | `continuous-improvement` | `new-feature` |
| `instance` | round / feature id | `R<n>-<type>` | `<feature-id>` |
| `work-item` | item id used everywhere | `C<n>` | `F<n>-<feature-id>` |
| `spec` | spec file the item implements exactly | `…/S2-issue-C<n>.md` | `…/F<n>-<feature-id>.md` |
| `change-type` | Conventional-Commit type of the PR | from the issue file | from the work order |
| `branch` | exact branch name | `r<n>/c<n>-<slug>` | `feat/<feature-id>/f<n>-<slug>` |
| `pr-title` | exact PR title | `<change-type>(r<n>): <summary> (C<n>)` | `<change-type>(<feature-id>): <summary> (F<n>)` |
| `pr-summary` | summary file path | `…/S3-issue-C<n>-pr-summary.md` | `…/F<n>-pr-summary.md` |

`change-type` is set per work item, from: `feat`, `fix`, `refactor`, `test`,
`ci`, `chore`, `docs`. A feature's prep refactor is titled `refactor`.

**Missing field:** the conductor spawns a builder only with every field
filled. A builder or gatekeeper that finds a field absent stops and asks the
conductor. Naming is never guessed.

### Gate

The local gate, defined once for every flow: `puro flutter analyze` +
`puro flutter test` (the only gate while M8/CI is deferred). Every work-item
branch passes it before its PR opens.

**Post-merge:** after each merge, the conductor re-runs the gate on the
combined `main`. A red result is reported to the human and recorded by the
conductor in the affected item's `note` in `progress.json`, so the
[Retro](#retro) can find it.

### Who commits

Agents can write to git; this split is a rule.

| Who | Commits | Never |
|---|---|---|
| builder | its own work-item branch: commits, pushes, opens the PR | commits to `main`; merges |
| human | every PR merge; everything that goes to `main` directly — factory artifacts written outside a work-item branch (reviews, intake, challenge, specs, design briefs and designs, capability maps, work orders, sequences, accept reports, `progress.json`, `retro.md`, approved retro changes) and process changes to the factory docs and agent files | — |
| conductor, surveyor, cross-examiner, challenger, specifier, planner, gatekeeper | nothing — they write files (or, for the gatekeeper, PR review comments) and the human commits them | commit, push, merge |

## context.md template

Every flow's `context.md` uses exactly these five sections, so one conductor
can drive any flow. `## Stages` ends with a `Retro` row.

| Section | Contains |
|---|---|
| `## Flow` | name, one-line purpose, when to use (echoes the catalog entry) |
| `## Stages` | table: stage → agent → input artifact → output artifact → human gate |
| `## Naming` | work-item format, branch pattern, PR title pattern, per-instance folder rule |
| `## Brief values` | this flow's concrete patterns per brief field |
| `## Flow rules` | stage behavior rules unique to this flow |

## Progress ledger

Each instance folder (a CI round or a feature) holds `progress.json`: the one
place that says where the instance stands, so any new session can resume
without the conversation that started it.

```json
{
  "flow": "new-feature",
  "instance": "quick-phrases",
  "stage": "Implement",
  "updated": "2026-12-04",
  "items": [
    {
      "work-item": "F1-quick-phrases",
      "title": "phrase store + model",
      "change-type": "feat",
      "spec": "F1-quick-phrases.md",
      "branch": "feat/quick-phrases/f1-phrase-store",
      "pr": 21,
      "status": "merged",
      "review-rounds": 2,
      "note": ""
    }
  ]
}
```

- **`stage`:** a stage name from the flow's `## Stages` table (CI: `S1`,
  `S2`, `S3`; new feature: `Intake`, `Challenge`, `Specify`, `Design`,
  `Decompose`, `Implement`, `Accept`), plus `Retro` (last row of every
  table) and `closed` (the only value outside the tables). Re-check is
  recorded as `Design`. A stage skipped by routing is never entered;
  `<feature-id>-intake.md` records why.
- **Item `status`:** `planned` → `in-progress` → `pr-open` → `merged`, or
  `deferred` (human decision, reason in `note`).
- **Field names:** item fields that correspond to brief fields use the brief
  names (`work-item`, `change-type`, `spec`, `branch`); `title`, `pr`,
  `status`, `review-rounds` and `note` are ledger-only. `spec` is relative to
  the instance folder; the conductor adds the folder prefix when it builds a
  brief from the ledger.
- **Single writer:** only the conductor writes `progress.json` — at every
  stage change, item transition and human decision. Specialist agents report
  back to the conductor.
- **Creation:** at instance start, with `stage` set to the flow's first
  stage (CI `S1`, new feature `Intake`). Items are added, in sequence order
  (Small route: the single work order), when the human approves the item
  list. The flow's `context.md` says
  which stage and file that is.
- **Resume:** a conductor starting on an existing instance reads
  `progress.json` first and continues from the first item that is not
  `merged` or `deferred`. If the ledger and git/GitHub disagree (e.g. a PR
  merged while the ledger says `pr-open`), it reports the mismatch and asks
  the human before acting.
- R1 has no ledger; ledgers start with R2 and the first feature.

## Spec lifecycle

Spec-first, the same in both flows. "Spec" means the instance's contract
files: CI — the `S2-issue-C<n>.md` files and the sequence; new feature —
`<feature-id>-spec.md`, the work orders and the sequence.

- **Open instance:** the spec is the contract the builder implements and the
  gatekeeper checks. The builder treats it as read-only; when it finds the
  spec wrong or incomplete, it stops and reports to the conductor.
- **Amendment:** only with human approval, made by the agent that owns the
  file (cross-examiner for S2 files, specifier for the spec, planner for
  work orders and sequence). Each amendment is appended to a
  `## Amendments` section at the end of the file — date, what changed, why,
  which items it affects — and the conductor notes the affected items in the
  ledger.
- **Close:** when every item is `merged` or `deferred` — and, for a feature,
  the human has signed off the Accept stage — the conductor runs the
  [Retro](#retro). Once the human has decided on its proposals, the conductor
  sets `stage: closed`. From then on the spec is frozen.
- **Later change:** a change to closed work starts a new instance (a new
  round or feature) whose spec links the old one; the old spec stays as the
  record of what was built.

## Retro

The last stage of every instance before `closed`; how the factory learns.

Two levels: `retro.md` is local to the instance (in its folder, next to
`progress.json`) and records what happened in that run. The shared docs every
future run reads change only through the retro's proposals, with human
approval. Lessons that matter only to that one feature or round stay in its
`retro.md`.

- **Owner:** the conductor writes `retro.md`.
- **Inputs:** `progress.json` (deferred items, `review-rounds`), the
  pr-summaries (review rounds recorded by the builder), the gatekeeper
  findings, every `## Amendments` section, post-merge gate failures, and for
  a feature the Accept report and the Intake routing decisions (was skipping
  the challenger or the Design stage right?).
- **`retro.md` sections:**
  1. *Summary* — items merged / deferred, total review rounds, amendments
     count (from the ledger).
  2. *What recurred* — a finding, failure or spec gap seen more than once:
     what, where (items/PRs), how many times.
  3. *What worked* — kept short; only what is worth protecting.
  4. *Proposed changes* — table: target file → change → why (which
     recurrence it prevents) → status (`proposed` / `approved` / `rejected`
     / `applied`).
  5. *Instance-local notes* — lessons that apply only to this feature or
     round.
- **Where a proposal targets:** how the flow runs → that flow's
  `context.md`; factory-wide (brief, ledger, gate, lifecycle) → this README;
  one role's behaviour → that file in `.claude/agents/`; a coding convention
  → `CLAUDE.md` or the relevant skill.
- **Rule of thumb:** something that happened once is a note; something that
  recurred becomes a proposal to change a guide (doc, prompt, skill) or a
  sensor (test, check, review rule).
- **Applying:** the human approves or rejects each proposal. The conductor
  applies the approved ones — docs and prompts only, product code stays
  untouched — and marks them `applied`. The human commits them with the
  instance's closing commit or separately.
- **Early signal:** when the same gatekeeper finding appears in two PRs of
  an open instance, the conductor tells the human then, instead of waiting
  for the Retro — the next builder brief may need a note.
- R1 has no retro.
