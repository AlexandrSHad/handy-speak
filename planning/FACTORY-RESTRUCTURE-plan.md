# Factory Restructure Plan — two flows, one agent team

Status: **approved and implemented (2026-12-04), uncommitted — awaiting the human's review and commit.** The addendum-retirement batch (§7) has not run.

Turns the single-purpose continuous-improvement agent team into a two-flow
factory: **continuous improvement** and **new feature** share the generic
production tail (conductor → builder → gatekeeper → human merge), while every
flow-specific value — branch patterns, PR titles, artifact names — lives in
exactly one place: that flow's `context.md`.

## 1. Locked decisions

| # | Decision |
|---|---|
| D1 | Shared `docs/factory/README.md`: work-order brief schema + context.md section template + **flow catalog** (so a conductor can select the right flow). |
| D2 | One generalized **conductor**, driven by the selected flow's `context.md`. No per-flow conductors. The **root session is the conductor**; the specialists run as its subagents in the same harness. One instance runs in one harness; the factory docs name no specific harness. |
| D3 | New-feature stages are **newly designed** from software-factory work-order practices + gstack's office-hours / plan-review loop + Osmani's spec-driven-development skill + Spec Kit. Stages: Intake → Challenge *(conditional)* → Specify → Design *(conditional; ends with a Re-check of the spec)* → Decompose → Implement → Accept → Retro (§4). Intake routes by size: **Small** features get one human approval for spec + work order instead of two. |
| D4 | The new-feature flow is the **only feature path**. It starts from a human feature request and **accepts given inputs** — an existing spec/plan document and/or a finished design — instead of re-deriving them. Interim: until the addendum-retirement batch (D10) runs, CLAUDE.md "Per-feature tracking" still mentions ADDENDUM plans; that rule is known-stale and the factory docs take precedence. |
| D5 | Continuous-improvement artifact naming stays as R1 actually used it (`R<n>-<type>/` round folder, `S1-<type>-review.md`, `S2-issue-C<n>.md`, `S2-issues-implementation-sequence.md`, `S3-issue-C<n>-pr-summary.md`, `r<n>/c<n>-<slug>` branches, S-stage labels). Only the parent folder moves. The old `context.md` prose disagreed with the R1 files (round folder with and without the `R` prefix) — the restructure corrects the prose to the files. Amended 2026-12-04 at the human's request: the R1 artifact prefixes `S01`/`S02` were renamed to `S1`/`S2` (files, docs, agents, code comments, tests) so file prefixes match the stage labels. |
| D6 | Physical move of `docs/continuous-improvement/` → `docs/factory/continuous-improvement/` + reference sweep across every touched doc. |
| D7 | The feature flow's entry stages get **three new dedicated agents** — **challenger** (Challenge, conditional), **specifier** (Specify, design brief, Re-check), **planner** (Decompose) — keeping stage → agent → artifact → human gate parity with CI. The gatekeeper gains an **Accept mode**. |
| D8 | Every instance — a CI round or a feature — has a **progress ledger** (`progress.json`) owned and written only by the conductor, and specs follow one **lifecycle** in both flows: spec-first, amended only with human approval while the instance is open, frozen when it closes (§3.4). |
| D9 | Every instance ends with a **Retro** run by the conductor: an instance-local `retro.md`, whose proposals change the shared factory docs, agent files, CLAUDE.md or skills only with human approval (§3.5). Both flows. |
| D10 | The **addendum flow is retired**: the factory has no route to it from this change on. Its remaining pieces (the `addendum-implementation-plan` skill, CLAUDE.md "Per-feature tracking") are removed or rewritten in a separate batch when the human says it is ready (§7, "Addendum-retirement batch"). Existing `planning/ADDENDUM-*.md` stay as history. |
| D11 | A feature ends with an **Accept** stage: a fresh gatekeeper checks merged `main` against every spec success criterion, with evidence, and the human signs the feature off (§4). |
| Naming | Feature work items: `F<number>-<feature-id>` (e.g. `F1-quick-phrases`), number restarting at 1 per feature. Feature branches are namespaced `feat/<feature-id>/f<n>-<slug>`; PR titles carry the feature-id as scope and a per-item change type: `<change-type>(<feature-id>): <summary> (F<n>)`. |

## 2. Target layout

```
docs/
  factory/
    README.md                          # factory-level: flow catalog, brief schema, who commits, template, ledger + spec lifecycle, retro
    continuous-improvement/
      context.md                       # moved + restructured to the template
      R1-architecture/…                # existing round artifacts, untouched (no ledger backfill)
      R<n>-<type>/progress.json        # ledger for each round from R2 on (conductor)
      R<n>-<type>/retro.md             # retro for each round from R2 on (conductor)
    new-feature/
      context.md                       # new
      <feature-id>/                    # created at intake, one folder per feature
        progress.json                  # ledger (conductor)
        <feature-id>-intake.md         # Intake output: request, given inputs, routing (conductor)
        <feature-id>-challenge.md      # Challenge output, conditional (challenger)
        <feature-id>-spec.md           # Specify stage output (specifier)
        <feature-id>-design-brief.md   # Design stage input, conditional (specifier)
        design/                        # Design output, or a link to a given design
        <feature-id>-capability-map.md # Decompose, only when the spec bundles capabilities (planner)
        <feature-id>-sequence.md       # Decompose output, Standard route only (planner)
        F<n>-<feature-id>.md           # work order per item (planner)
        F<n>-pr-summary.md             # builder output
        <feature-id>-accept.md         # Accept stage output (gatekeeper, accept mode)
        retro.md                       # Retro stage output (conductor)

.claude/agents/
  conductor.md                         # generalized
  builder.md                           # generalized
  gatekeeper.md                        # generalized + Accept mode
  surveyor.md                          # CI-only; paths updated
  cross-examiner.md                    # CI-only; paths updated
  challenger.md                        # NEW — Challenge stage, conditional (new-feature)
  specifier.md                         # NEW — Specify stage, design brief, Re-check (new-feature)
  planner.md                           # NEW — Decompose stage (new-feature)
```

## 3. `docs/factory/README.md` — the factory contract

Single source of truth for five things (nothing flow-specific):

1. **Flow catalog** — one entry per flow: name, one-line purpose, selection
   rule. Routing: *codebase/architecture improvement request →
   continuous-improvement; new feature request from a human — with or
   without a given spec/plan document or design → new-feature.* There is no
   route outside the factory (the addendum flow is retired, D10). Ambiguous →
   the conductor asks the human.
2. **Work-order brief schema** — what the conductor passes to the builder for
   every work item. Fields:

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

   `change-type` is set per work item (`feat`, `fix`, `refactor`, `test`,
   `ci`, `chore`, `docs`), so a feature's prep refactor is not titled `feat`.
   The PR-title scope carries the feature-id, so `(F<n>)` is never ambiguous
   across features. Feature branches live under the `feat/` namespace, the way
   CI branches live under `r<n>/`.

   The local **gate** command is factory-level, also defined here once:
   `puro flutter analyze` + `puro flutter test` (the only gate while M8/CI is
   deferred).

   Rule: the conductor never spawns a builder with a missing field; the
   builder and gatekeeper stop and ask when a field is absent — naming is
   never guessed.

   **Who commits** (as R1 ran it; agents can write to git — this is a rule,
   not a technical limit):

   | Who | Commits | Never |
   |---|---|---|
   | builder | its own work-item branch: commits, pushes, opens the PR | commits to `main`; merges |
   | human | every PR merge; everything that goes to `main` directly — factory artifacts written outside a work-item branch (intake, challenge, specs, design briefs and designs, capability maps, work orders, sequences, accept reports, `progress.json`, `retro.md`, approved retro changes) and process changes like this restructure | — |
   | conductor, surveyor, cross-examiner, challenger, specifier, planner, gatekeeper | nothing — they write files (or, for the gatekeeper, PR review comments) and the human commits them | commit, push, merge |

3. **context.md section template** — the fixed section structure every flow's
   `context.md` follows (this is what lets one conductor drive any flow):

   | Section | Contains |
   |---|---|
   | `## Flow` | name, one-line purpose, when to use (echoes the catalog entry) |
   | `## Stages` | table: stage → agent → input artifact → output artifact → human gate |
   | `## Naming` | work-item format, branch pattern, PR title pattern, per-instance folder rule |
   | `## Brief values` | this flow's concrete patterns per brief field |
   | `## Flow rules` | stage behavior rules unique to this flow |

4. **Progress ledger and spec lifecycle** — the same for every flow.

   **Ledger.** Each instance folder holds `progress.json`, the one place that
   says where the instance stands, so any new session (or harness) can
   resume without re-reading the conversation that started it. JSON rather
   than markdown because agents are less inclined to rewrite structured data
   freely (Anthropic's long-running-harness practice).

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

   - `stage` is a stage name from the flow's `## Stages` table (CI: `S1`,
     `S2`, `S3`; new feature: `Intake`, `Challenge`, `Specify`, `Design`,
     `Decompose`, `Implement`, `Accept`), plus `Retro` — the last row of
     every flow's stage table (§3.5) — and `closed`, the only value outside
     the tables. Re-check is recorded as `Design`. A stage skipped by routing is never
     entered; `<feature-id>-intake.md` records why it was skipped.
   - Item `status`: `planned` → `in-progress` → `pr-open` → `merged`, or
     `deferred` (human decision, reason in `note`).
   - Item fields that correspond to brief fields use the brief names
     (`work-item`, `change-type`, `spec`, `branch`); `title`, `pr`, `status`,
     `review-rounds` and `note` are ledger-only. File paths (`spec`) are
     relative to the instance folder; the conductor adds the folder prefix
     when it builds a brief from the ledger.
   - **Single writer:** only the conductor writes `progress.json` — at every
     stage change, item transition and human decision. Specialist agents
     report back; they never edit it.
   - **Creation:** at the instance's first stage (CI: round start, before S1;
     new feature: Intake). Items are added when the item list is approved
     (CI: after S2, from `S2-issues-implementation-sequence.md`; new feature:
     after Decompose, from `<feature-id>-sequence.md`, or the single work
     order on the Small route), in sequence order.
   - **Resume rule:** a conductor starting on an existing instance reads
     `progress.json` first and continues from the first item that is not
     `merged` or `deferred`; if the ledger and git/GitHub disagree (e.g. a PR
     merged but the ledger says `pr-open`), it reports the mismatch and asks
     before acting.
   - R1 is not backfilled; ledgers start with R2 and the first feature.

   **Spec lifecycle (spec-first).** "Spec" means the instance's contract
   files: CI — the `S2-issue-C<n>.md` files and the sequence; new feature —
   `<feature-id>-spec.md`, the work orders and the sequence.

   - **Open instance:** the spec is the contract the builder implements and
     the gatekeeper checks. The builder never edits it; if it finds the spec
     wrong or incomplete, it stops and reports.
   - **Amendment:** only with human approval, made by the agent that owns
     the file (cross-examiner for S2 files, specifier for the spec, planner
     for work orders and sequence). Each amendment is appended to an
     `## Amendments` section at the end of the file — date, what changed,
     why, which items it affects — and the conductor notes the affected items
     in the ledger.
   - **Close:** when every item is `merged` or `deferred` — and, for a
     feature, the human has signed off the Accept stage — the conductor runs
     the Retro (§3.5); once the human has decided on its proposals, the
     conductor sets `stage: closed`. The spec is frozen from then on: never
     edited again.
   - **Later change:** a change to closed work starts a new instance (a new
     round or feature) whose spec links the old one; the old spec stays as
     the record of what was built.

5. **Retro — how the factory learns** — the same for every flow; the last
   stage of every instance before `closed`.

   Two levels: **`retro.md`** is local to the instance (in its folder, next
   to `progress.json`) and records what happened in that run; the **shared
   docs** every future run reads change only through the retro's proposals,
   with human approval. Lessons that matter only to that one feature or round
   stay in its `retro.md`.

   - **Owner:** the conductor writes `retro.md`. It needs no new agent: the
     inputs are already files.
   - **Inputs:** `progress.json` (deferred items, `review-rounds`), the
     pr-summaries (review rounds recorded by the builder), the gatekeeper
     findings, every `## Amendments` section, post-merge gate failures, and
     for a feature the Accept report and the Intake routing decisions (was
     skipping the challenger or the Design stage right?).
   - **`retro.md` sections:**
     1. *Summary* — items merged / deferred, total review rounds, amendments
        count (from the ledger).
     2. *What recurred* — a finding, failure or spec gap seen more than once:
        what, where (items/PRs), how many times.
     3. *What worked* — kept short; only what is worth protecting.
     4. *Proposed changes* — table: target file → change → why (which
        recurrence it prevents) → status (`proposed` / `approved` /
        `rejected` / `applied`).
     5. *Instance-local notes* — lessons that apply only to this feature or
        round.
   - **Where a proposal targets:** how the flow runs → that flow's
     `context.md`; factory-wide (brief, ledger, gate, lifecycle) →
     `docs/factory/README.md`; one role's behaviour → that file in
     `.claude/agents/`; a coding convention → `CLAUDE.md` or the relevant
     skill.
   - **Rule of thumb (from harness-engineering practice):** something that
     happened once is a note; something that recurred becomes a proposal to
     change a guide (doc, prompt, skill) or a sensor (test, check, review
     rule).
   - **Applying:** the human approves or rejects each proposal; the
     conductor applies the approved ones (docs and prompts only — never
     product code) and marks them `applied`; the human commits them with the
     instance's closing commit or separately.
   - **Early signal:** if the same gatekeeper finding appears in two PRs of
     an open instance, the conductor tells the human then, instead of
     waiting for the Retro — the next builder brief may need a note.
   - R1 gets no retroactive retro.

## 4. `docs/factory/new-feature/context.md` — the flow

**Feature-id**: kebab-case slug chosen with the human at intake, stable
forever, used in work items, branches, PR titles, and the instance folder.

**Stages** (labels are words, not `F<n>` — those are work-item ids):

| Stage | Agent | Input | Output | Human gate |
|---|---|---|---|---|
| Intake | conductor | feature request + any given inputs | feature folder + feature-id + `progress.json` + `<feature-id>-intake.md` (routing) | **confirms feature-id and routing** |
| Challenge *(conditional)* | **challenger** | intake | `<feature-id>-challenge.md` | **picks the approach and scope mode** |
| Specify | **specifier** | intake (+ chosen approach, + given spec/design) | `<feature-id>-spec.md` | **approves spec** (changes loop back) — on the Small route, approved together with the work order |
| Design *(conditional)* | specifier writes the brief; the human runs the design session | approved spec | `<feature-id>-design-brief.md`, then `design/` | **approves design** |
| Re-check *(only after Design)* | **specifier** | spec + design | spec amendments (§3.4) | **approves amendments** |
| Decompose | **planner** | approved spec (+ design) | `F<n>-<feature-id>.md` work orders + `<feature-id>-sequence.md` (Standard) / one work order (Small) | **approves capability map** (only when one is written), then **approves work orders + sequence** (Standard) |
| Implement | conductor → builder → gatekeeper | work order + brief | PR per work item | **merges each PR** (same authority as CI) |
| Accept | **gatekeeper** (accept mode, fresh instance) | spec + merged `main` | `<feature-id>-accept.md` | **signs the feature off** |
| Retro | conductor | ledger, pr-summaries, findings, amendments, accept report | `retro.md` (+ approved shared-doc changes) | **approves / rejects each proposal**, then the feature closes |

The conductor adds the work items to `progress.json` once the work orders
(and, on the Standard route, the sequence) are approved, and keeps the ledger
current through Implement and Accept; the feature closes per the spec
lifecycle (§3.4) after the Retro (§3.5). Re-check is part of the Design
stage in the ledger (`stage: Design`).

### Routing (decided at Intake)

The conductor proposes every routing decision in `<feature-id>-intake.md`
with a one-line reason; the human confirms or overrides each one. Routing
never changes silently: if it turns out wrong mid-flow, the conductor stops
and asks.

**Given inputs.** The request may come with a spec/plan document (e.g. a
plan in `planning/`) and/or a finished design. Intake records each by path.
A given spec is *normalized* by the specifier, not re-derived (see Specify).
A given design is linked from `design/` and the Design stage is skipped.

**Challenge — run or skip.** The challenger is involved only when the
decision is not straightforward.

| Skip when any of these holds | Run when any of these holds |
|---|---|
| the request names one approach and the human confirms it | more than one plausible approach with real trade-offs |
| a given spec already settles the approach | the problem or the user value is unclear ("make X better") |
| the change is a small adjustment or fix of existing behaviour | scope is unclear or large |
| Small route with an obvious solution | a new interaction model for the children, or a choice that is hard to reverse (data model, persistence, architecture) |

When rows on both sides apply, the conductor proposes *run*. The human can
always force run or skip.

**Design — run or skip.** Runs when the feature changes UI and no design was
given. Skipped when there is no UI change or a design was given.

**Size — Small or Standard.**

| Small (all must hold) | Standard |
|---|---|
| one capability; about 5 files or fewer; no Design stage; Challenge skipped | everything else |

- **Small route:** Specify and Decompose run back-to-back without a human
  gate between them; the planner writes a single work order
  (`F1-<feature-id>.md`) and no sequence file and no capability map. The
  human approves spec + work order **once**. Everything after (Implement,
  Accept, Retro) is unchanged.
- **Standard route:** every stage as in the table, each with its own gate.

### Challenge stage design (conditional; from gstack office-hours + plan-ceo-review)

The challenger questions the request before anything is specified:

- **Restate the problem** in the user's terms — who it is for (the child,
  the parent configuring it, the peer listening) and what changes for them.
- **Challenge the premise**: is this the right problem; is there a simpler
  way to get the outcome; what happens if we don't build it.
- **2–3 approaches** with trade-offs (effort, risk, reversibility,
  accessibility impact), and a **recommendation**.
- **Scope mode** for the recommended approach: *expand*, *hold* or
  *reduce*, with the reason.
- **Stop after writing**: no spec, no plan. The human picks the approach
  and scope mode; the conductor records the choice in
  `<feature-id>-intake.md` and the specifier starts from it.

### Specify stage design (from SDD + gstack `/office-hours`)

The specifier writes the spec with these rules:

- **Given spec**: when a spec/plan document was given, the specifier
  normalizes it into the template below, keeps its decisions, and lists only
  gaps and contradictions as open questions — it does not re-derive settled
  content.

- **Assumptions first**: before any spec content, an
  `ASSUMPTIONS I'M MAKING` list — "correct me now or I'll proceed with
  these." The human gate is the clarification loop; open questions travel as
  an `## Open questions` section the human answers on review.
- **Success criteria over vague requirements**: "make X better" is reframed
  into specific, testable conditions before it enters the spec.
- **Spec template sections**: Objective · Success criteria · Scope ·
  Out of scope (deferred) · Constraints · Acceptance criteria · Open
  questions.
- **Deferred list is scope enforcement**: ideas that arrive mid-build get
  parked in Out of scope (deferred), never folded into a live spec.
- **Stop after writing**: the specifier ends its turn with the spec saved
  and a summary + open questions for the human. Planning starts only after
  approval, in a later turn — except on the Small route, where the conductor
  runs the planner straight after and the human approves both together.
- Accessibility-first audience and the three UI languages (EN/CS/UK) are
  part of the spec's Constraints by default (CLAUDE.md carries the details;
  the spec references, never restates).
- **Success criteria must be checkable at Accept**: each one names how it
  will be evidenced (a test, a device run, a screenshot per locale, a
  measured value).

### Design stage design (conditional; keeps what worked in the retired addendum flow)

- The specifier writes `<feature-id>-design-brief.md` from the approved
  spec. It splits everything into **Settled — do not redesign** and
  **Your call**; anything the design may overturn is marked as a live
  experiment. This stops a design session quietly relitigating settled
  decisions.
- The human runs the design session (any design tool) and puts the output
  in `design/`. The human approves the design.
- **Re-check**: the specifier compares the design with the spec; visual
  discoveries that change a decision become spec amendments (§3.4), listed
  for human approval. Nothing reopens by drift.

### Decompose stage design (from SDD Phase 0/2 + cross-examiner precedent)

The planner turns the approved spec into work orders:

- **Capability map when the spec bundles several independently testable
  capabilities**: a module table + build order (ten lines) in
  `<feature-id>-capability-map.md`, human-approved *before* work orders are
  written (its own gate in the Decompose row). Single-capability features
  skip it.
- **Work-order files** (`F<n>-<feature-id>.md`) carry: scope, change-type, constraints,
  acceptance criteria, verification list (suites to write/extend per
  `handyspeak-suites`), verified file set. Traceable to the spec section.
- **Sequence file** (`<feature-id>-sequence.md`) mirrors the cross-examiner's:
  order with reasons, file-overlap matrix, parallelism/worktree plan, merge
  protocol, the factory gate every branch must pass.
- Judgment aids: `codebase-design` (where seams go), `tdd`,
  `flutter-apply-architecture-best-practices`, `flutter-add-widget-test`.
- **The settled repo layout wins** (CLAUDE.md "Project layout": `lib/state/`,
  `lib/widgets/`, `lib/data/`, …). The Flutter architecture skill recommends
  a different layout (MVVM under `lib/ui/features/…`, `lib/domain/…`); the
  planner uses it to reason about boundaries, never to move files or plan a
  restructure. Changing the layout is a separate, explicit decision.
- **Small route:** one work order, no sequence file, no capability map.

### Accept stage design (from Spec Kit `converge` + gstack ship's plan-completion audit)

After the last work item is merged or deferred, the conductor spawns a
**fresh gatekeeper in accept mode** on the combined `main`:

- It checks **every** success criterion in the spec, not individual diffs,
  and records per criterion: the evidence (test names, gate output, device
  smoke run, EN/CS/UK screenshots when UI changed, measured values), who
  produced it, and **pass / fail**.
- Evidence it cannot produce itself (a device run, screenshots) it requests
  from the human through the conductor, and records as human-provided.
- It also lists spec items that were deferred, and any behaviour in `main`
  that the spec does not cover (scope drift).
- **Any fail** → either a new work order written by the planner (Standard:
  added through a sequence amendment; Small: a second work order) and back to
  Implement, or an explicit human deferral recorded in
  `<feature-id>-accept.md`.
- The human **signs the feature off**; only then does the Retro run.

## 5. `docs/factory/continuous-improvement/context.md` — unchanged behavior

Content is the current `docs/continuous-improvement/context.md`, restructured
into the template sections. All stage behavior, the improvement-type rule,
the top-3-issues rule, the S1/S2/S3 loop, and artifact names stay identical
(D5). Differences are form only: the stage table names the agents, naming
patterns move from prose into `## Naming` / `## Brief values`, and the names
are corrected to the ones the R1 files actually use (`R<n>-<type>/`,
`S1-<type>-review.md`, `S2-issue-C<n>.md`, `S3-issue-C<n>-pr-summary.md`).
The same correction applies to `surveyor.md` and `cross-examiner.md` (§6).

One addition, shared with the new-feature flow (§3.4): from R2 on, each round
folder gets a conductor-owned `progress.json` (created at round start, items
added from the S2 sequence after S2), and the S2 files follow the spec
lifecycle — amended only with human approval via an `## Amendments` section,
frozen when the round closes. The round ends with the factory Retro stage
(§3.5): the conductor writes `retro.md` in the round folder and the human
decides on its proposals before the round closes. No other CI artifact
changes.

## 6. Agent files

General principle (per `writing-for-agents`): agent files carry steps and
guardrails only; every convention value is a pointer to README or the flow's
`context.md`. One meaning, one place.

| File | Change |
|---|---|
| `conductor.md` | Runs as the root session — the "delegated orchestrator" option and the harness names in today's file are removed; never runs in the background (every stage ends at a human gate); when its context grows long, a fresh root session resumes from `progress.json`. First step (new): read `docs/factory/README.md`, select flow (or ask human), read the flow's `context.md`. Stages, artifacts, and spawn targets come from that file's stage table. For a feature: runs Intake — records given inputs and proposes every routing decision (Challenge run/skip, Design run/skip, Small/Standard) with reasons in `<feature-id>-intake.md` for human confirmation; chains Specify → Decompose on the Small route; hands the design brief to the human and waits for `design/`; spawns the fresh accept-mode gatekeeper and relays its evidence requests. Emits briefs per the README schema. Keeps: per-instance folder creation, relaying human decisions, post-merge integration gate (gate re-run on combined `main`), worktree plan execution, "writes no product code and no reviews". Adds: sole owner of `progress.json` (create, update at every transition, resume rule, mismatch check against git/GitHub, closing the instance) and routing spec amendments to the owning agent after human approval (§3.4); runs the Retro — writes `retro.md`, raises the early signal on repeated findings, applies only human-approved proposals, docs and prompts only (§3.5). |
| `builder.md` | Body line "You implement exactly one issue, chosen by the conductor from the round's `S2-issues-implementation-sequence.md`" → "implement exactly one work item from the brief"; the description ("Implements one continuous-improvement issue from the S2 sequence…") is generalized the same way. The brief's fields (spec, work-item, change-type, branch, pr-title, pr-summary) replace all hardcoded S2/r-prefix values; CI patterns survive only as one example line. Loop steps, skills list, and guardrails unchanged; adds "stop and ask if the brief is incomplete" and "never edit the spec or `progress.json` — report a wrong spec and stop". |
| `gatekeeper.md` | "the issue's `S2-issue-<issue-number>.md`" → "the spec file named in the brief". Both axes, gate integrity, verdicts, fresh-instance rule, and guardrails unchanged. R1 precedents stay (flow-agnostic lessons). Adds **Accept mode** (new-feature only, §4 Accept stage): checks merged `main` against every spec success criterion, records evidence and who produced it, pass/fail per criterion, deferred items and scope drift; writes only `<feature-id>-accept.md`; asks for human-provided evidence through the conductor. |
| `surveyor.md` | CI-only. Description gains "continuous-improvement flow only". Path updates to `docs/factory/continuous-improvement/…`; review file name corrected to `S1-<type>-review.md`. Body otherwise unchanged. |
| `cross-examiner.md` | CI-only. Same treatment as surveyor: description and paths; the review file it reads corrected to `S1-<type>-review.md`; the issue file it writes corrected to `S2-issue-C<n>.md`. Adds the amendment rule for its S2 files (§3.4). |
| `challenger.md` (new) | Frontmatter: name, description front-loading "new-feature flow, Challenge stage (conditional)", `tools: Read, Grep, Glob, Bash`. Body: restate the problem for the child / parent / peer, premise challenge, 2–3 approaches with trade-offs and a recommendation, scope mode (expand / hold / reduce), stop-after-writing. Guardrails: writes only `<feature-id>-challenge.md`; no spec, no plan, no code, branches, commits, pushes. Spawned only when Intake routing says *run*. |
| `specifier.md` (new) | Frontmatter: name, description front-loading "new-feature flow, Specify stage, design brief and Re-check", `tools: Read, Grep, Glob, Bash`. Body: start from the chosen approach when Challenge ran; given-spec normalization; assumptions-first, success-criteria reframing (each criterion says how it is evidenced), spec template, stop-after-writing, open-questions summary; design brief (settled vs your call, live experiments); Re-check against the design; amendment rule (§3.4). Guardrails: writes only the spec file and the design brief; no code, branches, commits, pushes. |
| `planner.md` (new) | Frontmatter: name, description front-loading "new-feature flow, Decompose stage", `tools: Read, Grep, Glob, Bash`. Body: capability-map rule, work-order template, sequence file requirements, Small-route rule (one work order, no sequence), new work orders after a failed Accept, judgment aids, settled-layout-wins rule (§4), amendment rule (§3.4). Guardrails: writes only the capability map, work orders + sequence; no code, branches, commits, pushes. |

## 7. Reference sweep

Move `docs/continuous-improvement/` → `docs/factory/continuous-improvement/`
with a plain file move; git detects the rename when the change is committed.
The human commits this restructure (§9 step 11).

Then update every reference, found by `git grep -n "continuous-improvement"`
excluding the moved folder's own internals:

- `CLAUDE.md` — the "Continuous improvement" bullet becomes a "Factory"
  bullet: two flows, `docs/factory/` paths, the shared tail, the brief rule.
- `CLAUDE.md` project-layout block — the `planning/` line names
  `IMPLEMENTATION_PLAN.md`, which does not exist; the real file is
  `INITIAL_IMPLEMENTATION_PLAN.md`. Correct the name.
- All eight `.claude/agents/*.md` files (covered in §6).
- `context.md` itself has no absolute self-references (it uses the relative
  `./R<n>-<type>/`), so nothing inside the moved folder needs updating.
- `docs/adr/0005-storage-schema-versioning-and-data-safety.md` L70, L72 —
  links into `R1-architecture/` (`S2-issue-C3.md`, `S3-issue-C3-pr-summary.md`);
  repoint them to `docs/factory/continuous-improvement/R1-architecture/`.
- Any other hits in `planning/` or `docs/` — update each.

Left as is on purpose:

- `planning/ADDENDUM-09-ci-pipeline-plan.md` — untouched, including its
  `docs/continuous-improvement/…` paths and line-number citations; it is
  handled separately later.
- `.pi/settings.json` — unchanged.
- The `handoff/` archive and merged PR bodies.

### Addendum-retirement batch (separate; run when the human says it is ready)

This change already retires the addendum flow in the factory itself: the
flow catalog has no route to it (D10). The leftover pieces outside the
factory are cleaned up together, in one batch, after this restructure:

1. Delete `.agents/skills/addendum-implementation-plan/` (git history keeps
   it).
2. Rewrite CLAUDE.md "Per-feature tracking": substantial features go through
   the new-feature flow (`docs/factory/new-feature/context.md`), paired with
   feature tests per `handyspeak-suites`; no new ADDENDUM plans.
3. Rewrite the CLAUDE.md project-layout description of `planning/` ("per-feature
   ADDENDUM plans (design source of truth)") to say the ADDENDUM files are
   historical records.
4. Remove the addendum skill's entry from the local, gitignored
   `.claude/settings.local.json` `skillOverrides`, if still present.
5. Grep for `addendum-implementation-plan` and for ADDENDUM-as-process
   instructions in CLAUDE.md, `.claude/agents/`, `.agents/skills/`, `docs/`;
   fix any hit. Existing `planning/ADDENDUM-*.md` files stay untouched.

Until the batch runs, the skill still exists but nothing in the factory
routes to it.

## 8. ADR-0006

Record the decision per repo ADR conventions (via `domain-modeling`):
**two-flow agent factory** — context (one flow, values scattered across role
prompts, no feature path inside the process, an addendum pipeline outside
it), decision (flow docs as single source of truth, README as the factory
contract, generic tail, three new agents, conditional Challenge and Design
stages, Accept stage, addendum flow retired), consequences (new flows = one
context.md + catalog entry; agent prompts stop being per-flow; every feature
goes through one gated path).

## 9. Migration order

1. Create `docs/factory/`; move `docs/continuous-improvement/` under it.
2. Write `docs/factory/README.md` (incl. ledger schema, spec lifecycle and
   retro).
3. Restructure `continuous-improvement/context.md` to the template (content
   preserved).
4. Write `new-feature/context.md` (stages, routing, Challenge, Specify,
   Design, Decompose, Accept).
5. Rewrite `conductor.md`, `builder.md`, `gatekeeper.md` (incl. Accept mode).
6. Add `challenger.md`, `specifier.md`, `planner.md`.
7. Update `surveyor.md`, `cross-examiner.md` (descriptions + paths).
8. Update `CLAUDE.md` (Factory bullet).
9. Grep sweep from §7; fix remaining hits.
10. Write `docs/adr/0006-two-flow-agent-factory.md`.
11. Validation pass (§10); present the diff; the human commits.

The addendum-retirement batch (§7) is not part of this order; it runs
separately when the human says it is ready.

## 10. Validation criteria (checkable)

- Every path any agent file or factory doc references resolves (glob check).
- Brief field names in README == fields the conductor emits == fields
  builder/gatekeeper expect — exact-name match across all files.
- Both `context.md` files contain every template section from §3.
- CI behavior is unchanged: a hypothetical R2 produces folders, file names,
  branch names, and PR titles that match the real R1 artifacts
  (`R1-architecture/`, `S1-…`, `S2-issue-C<n>.md`, `S3-issue-C<n>-…`,
  `r1/c<n>-<slug>`, PRs #13–#15).
- Feature naming: a dry-run brief for `F1-<feature-id>` resolves every field
  (branch `feat/<feature-id>/f1-<slug>`, title with its change-type) with no
  guessing.
- Ledger: the README's `progress.json` example parses as JSON; item fields
  that correspond to brief fields use the brief-schema names; both `context.md` files say when
  the ledger is created and when items are added; only `conductor.md` grants
  write access to it.
- Spec lifecycle: README, both `context.md` files and every spec-owning agent
  (cross-examiner, specifier, planner) describe the same amendment rule and
  the same close rule — exact wording of `## Amendments` and `closed`.
- Retro: both `context.md` stage tables end with a `Retro` stage before
  close; the README's `retro.md` section list and proposal-target list are
  the only definition (flow docs and `conductor.md` point to it); only
  `conductor.md` is told to write `retro.md` and apply approved proposals.
- New-feature stages: the same stage names (`Intake`, `Challenge`,
  `Specify`, `Design`, `Decompose`, `Implement`, `Accept`, `Retro`) appear in
  the `context.md` stage table, the README ledger `stage` list and
  `conductor.md` — exact-name match. `Re-check` is the one table-only row
  (recorded in the ledger as `Design`).
- Routing: the Challenge run/skip table, the Design run/skip rule and the
  Small/Standard table exist only in `new-feature/context.md`; the conductor
  and agents point to them. A dry run of three requests routes as expected:
  a small fix (Small, Challenge skipped, no Design), a new UI feature with an
  open approach (Standard, Challenge run, Design run), a given spec without UI
  (Standard or Small, Challenge skipped, Design skipped).
- Accept: the spec template requires each success criterion to name its
  evidence; `gatekeeper.md` has an accept mode that writes only
  `<feature-id>-accept.md`; the lifecycle close rule requires the Accept
  sign-off for features.
- The flow catalog has no route to the addendum flow; no factory doc or agent
  file mentions `addendum-implementation-plan`.
- `git grep -n "docs/continuous-improvement" -- ':!planning/FACTORY-RESTRUCTURE-plan.md' ':!planning/ADDENDUM-09-ci-pipeline-plan.md'`
  returns zero hits. This plan (it describes the move) and ADDENDUM-09 (left
  as is, §7) are the only allowed mentions.
- All eight agent frontmatters: `name` matches the filename; descriptions
  front-load their flow trigger ("continuous-improvement flow" /
  "new-feature flow").

## 11. Execution note

This restructure is implemented directly (docs + agent prompts only, no
Dart), not as an R2-architecture round — S1/S2 stages don't map onto a
process-docs change. The first real feature through the new flow is the
dogfood test.

Load `writing-for-agents` before writing any agent file in §6.

## 12. Future improvements (out of scope for this change)

### FI-1 — Enforce gates and guardrails instead of only asking for them

**The issue.** Every rule the factory relies on is prompt-level: it is
written in an agent file or a `context.md`, and the model is trusted to
follow it. Nothing *stops* a violation.

- **The gate is advisory.** The builder is told to run `puro flutter
  analyze` + `puro flutter test` and report the result. If it skips the run,
  runs only part of it, or misreports a failure, nothing blocks the PR — the
  gatekeeper's "gate integrity" check and the human are the only catch.
- **Tool allowlists are not a sandbox.** The surveyor, cross-examiner,
  gatekeeper (and the new challenger/specifier/planner) are limited to
  `Read, Grep, Glob, Bash`. Claude Code's subagent docs state that an agent
  with Bash can still change files through Bash. So "writes only the spec
  file", "edits no code" and "never commits to the branch" are requests, not
  constraints.
- **Agents differ by harness.** The team runs under DSH, Claude Code and pi.
  A Claude Code–only mechanism protects only Claude Code runs.

Anthropic's Claude Code guidance draws the line: CLAUDE.md, agent prompts
and skills are guidance the model may decide not to apply; hooks, permission
deny rules, tests, CI and branch protection are enforced — "if something has
to happen every time, make it a hook".

**Why it is acceptable for now.** The human reviews and merges every PR, the
gatekeeper re-checks gate integrity, and R1 showed no guardrail violations.
The risk grows as more work runs unattended or in parallel worktrees.

**Proposed solution (pick per need, cheapest first).**

1. **CI as the mechanical gate.** Required GitHub checks (analyze, test)
   plus branch protection on `main`, so a red PR cannot merge regardless of
   what any agent reported. This is the single biggest step; the planned CI
   pipeline work is where it lands — currently drafted in ADDENDUM-09, which
   enters the new-feature flow as a given spec (D4). The factory README's gate
   definition then gains a CI layer.
2. **Evidence instead of claims.** Require the builder to paste the exact
   gate commands and their output tail into the pr-summary; the gatekeeper
   fails the PR if the evidence is missing or doesn't match a fresh run.
   (Prompt-level, but checkable.)
3. **Claude Code hooks for write scope.** A `PreToolUse` hook on
   `Write`/`Edit` (and on `Bash` commands that write or run `git commit` /
   `git push`) that allows only the paths the active agent may touch — e.g.
   the specifier only `<feature-id>/…-spec.md`, read-only agents nothing.
   Hooks live in `.claude/settings.json`; check at implementation time
   whether hooks can also be scoped per agent in agent frontmatter.
4. **A `SubagentStop` / `Stop` hook for the builder** that runs the factory gate (§3.2)
   and blocks the stop if it is red, so "done" always means "gate green".
5. **Remove Bash where it isn't needed.** If an agent only needs to search,
   `Read, Grep, Glob` suffice; a permission deny rule can block `git commit`
   / `git push` for review-only roles.
6. **Cross-harness note.** Items 3–5 cover Claude Code only. For DSH and pi,
   rely on items 1–2 (CI and evidence), which work in any harness.

**Done looks like:** a PR whose gate is red cannot merge; a review-only
agent that tries to write or commit is blocked by the harness, not by its
own restraint; the factory README states which guardrails are enforced and
which remain prompt-level.

### FI-2 — Make the skills the factory relies on reachable and reproducible

**The issue.** The agents are told to use skills, but the factory does not
control where those skills come from or whether an agent can actually load
them. Two halves:

1. **Skills that live outside the repo.** `codebase-design`, `tdd`,
   `writing-for-agents` and `domain-modeling` (named as judgment aids in §4,
   §6, §8) are not in the repo. They come from the user-level
   `mattpocock-skills` plugin (v1.3.1 at the time of writing; Claude Code
   registers them as `mattpocock-skills:<name>`) and from copies in the
   global `~/.agents/skills/` (seen by DSH / pi). Consequences:
   - **Only works on this machine.** A cloud session, another computer, a
     fresh install or a CI runner gets the repo and nothing else. The agent
     files still name the skills, the agents proceed without them, and
     nothing reports it — plans just get weaker, silently.
   - **Behaviour drifts without a commit.** A plugin update changes the
     guidance the planner and builder follow, with no diff in git to trace
     a change in factory behaviour back to.
2. **Repo skills Claude Code cannot see.** The repo's own skills
   (`handyspeak-suites`, `flutter-*`, `dart-*`, …) live in `.agents/skills/`.
   Claude Code reads only `.claude/skills/`, plugin skills and user skills —
   not `.agents/skills/` (the request for that, anthropics/claude-code#31005,
   is still open). `.claude/skills/` holds only a README; the symlink bridge
   was deferred because symlinks need Windows Developer Mode. So in Claude
   Code these skills reach agents only as files read by path, not as skills.

A third, smaller point: naming a skill in an agent prompt does not make the
agent use it. Prose references use bare names (`tdd`), not the registered
ones (`mattpocock-skills:tdd`). The challenger, specifier and planner are limited to
`Read, Grep, Glob, Bash`, which may exclude the Skill tool subagents use to
invoke skills (verify when this is picked up). The dependable mechanism is
the agent `skills:` frontmatter field, which injects the full skill content
when the agent starts.

**Why it is acceptable for now.** Everything runs on this one machine, where
the plugin and the global copies are installed, and the builder already
reads `handyspeak-suites` by path. The risk appears when the factory runs
anywhere else or the plugin updates.

**Proposed solution (cheapest first).**

1. **Declare the sources.** Add a "Skill sources" table to
   `docs/factory/README.md`: skill → source (repo `.agents/skills/`,
   `mattpocock-skills` plugin, official Flutter/Dart) → how each harness sees
   it → install command. This makes the machine prerequisites explicit.
2. **Preload instead of naming.** Agents that need a skill declare it in
   `skills:` frontmatter with its registered name; prose keeps only a
   one-line reason.
3. **Bridge `.agents/skills/` into Claude Code without Developer Mode.** A
   small idempotent script (e.g. `tool/link-skills.ps1`) creates one Windows
   directory junction per skill, `.claude/skills/<name>` →
   `.agents/skills/<name>`; junctions don't need Developer Mode. Junctions
   are local, so they are gitignored and the script is part of setup. First
   check that Claude Code discovers a junctioned skill.
4. **Vendor the plugin skills only if the factory must run elsewhere.** Copy
   the four into `.agents/skills/`, pinned with the repo. That makes the
   factory self-contained, but the copies then need maintaining; check the
   plugin's licence first.

**Done looks like:** a fresh Claude Code session on a clean checkout (after
the documented setup) can load every skill any agent file names; each
agent's skills are declared in frontmatter; the README lists every external
skill with its source and version; a plugin update is visible as a
deliberate version bump, not a silent change.

### FI-3 — Choose a model per agent instead of inheriting one

**The issue.** No agent file sets a `model:` field, so every agent runs on
whatever model the session that spawns it uses — today usually the
strongest and most expensive one. That is simple, but the roles differ a
lot in what they need:

- **Judgment-heavy roles** — specifier (framing, assumptions, success
  criteria), planner (decomposition, seams), cross-examiner (deep analysis),
  gatekeeper (Spec + Standards review) — are where a stronger model pays off.
- **Mechanical or narrow roles** — surveyor's file sweep, a builder working
  a small, fully specified work order, the conductor's bookkeeping (ledger,
  briefs, retro summary) — may do as well on a cheaper, faster model.

Multi-agent runs cost several times the tokens of a single session
(Anthropic reports roughly 15× for its research system), so the model choice
per role is the largest cost lever the factory has. The opposite risk is
real too: a cheaper model that skips steps costs more in review rounds and
human attention than it saves.

**Why it is acceptable for now.** There is no data yet. R1 ran four
subagents for well under a dollar, and the factory has not run a single
feature. Tiering on guesses could save little and cost quality.

**Proposed solution.**

1. **Measure first.** After a few instances, read the ledgers and retros:
   review rounds per item, gate failures, amendments, and session cost per
   role.
2. **Try one role at a time.** Set `model:` in one agent file (e.g. the
   surveyor or the conductor) to a cheaper tier, run the next instance, and
   compare with the measured baseline. Keep the change only if review rounds
   and findings don't get worse.
3. **Keep the strongest model where judgment decides the outcome** — spec,
   decomposition, review — unless the data says otherwise. Practitioner
   evidence (martinfowler.com, "Are Harnesses Worth the Cost?", 2026) shows a
   good harness can make a cheaper model reliable while a frontier model
   gains little from it but cost — which is why this is measured, not
   assumed.
4. **Record the choice** per agent in the factory README (role → model →
   why → date measured), so a later model release prompts a re-check rather
   than a silent drift.

**Done looks like:** every agent file states its model deliberately; the
README records why; the choice is backed by data from real instances, and a
retro can flag when a role's model is too weak or needlessly strong.
