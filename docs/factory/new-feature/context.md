# New feature

Flow-specific values only; factory-wide rules live in the [factory README](../README.md).

## Flow

- **Name:** `new-feature`
- **Purpose:** turn a human feature request into an approved spec, work
  orders built one PR each, and merged `main` accepted against every success
  criterion.
- **Use when:** the human requests a new capability or behaviour change,
  optionally with a given spec/plan document and/or a finished design — taken
  as inputs, never re-derived. This is the only feature path.

## Stages

| Stage | Agent | Input | Output | Human gate |
|---|---|---|---|---|
| Intake | conductor | feature request + any given inputs | feature folder + feature-id + `progress.json` + `<feature-id>-intake.md` (routing) | **confirms feature-id and routing** |
| Challenge *(conditional)* | **challenger** | intake | `<feature-id>-challenge.md` | **picks the approach and scope mode** |
| Specify | **specifier** | intake (+ chosen approach, + given spec/design) | `<feature-id>-spec.md` | **approves spec** (changes loop back) — on the Small route, approved together with the work order |
| Design *(conditional)* | specifier writes the brief; the human runs the design session | approved spec | `<feature-id>-design-brief.md`, then `design/` | **approves design** |
| Re-check *(only after Design)* | **specifier** | spec + design | spec amendments | **approves amendments** |
| Decompose | **planner** | approved spec (+ design) | `F<n>-<feature-id>.md` work orders + `<feature-id>-sequence.md` (Standard) / one work order (Small) | **approves capability map** (only when one is written), then **approves work orders + sequence** (Standard) |
| Implement | conductor → builder → gatekeeper | work order + brief | PR per work item | **merges each PR** |
| Accept | **gatekeeper** (accept mode, fresh instance) | spec + merged `main` | `<feature-id>-accept.md` | **signs the feature off** |
| Retro | conductor | per [Retro](../README.md#retro) | `retro.md` (+ approved shared-doc changes) | **approves / rejects each proposal**, then the feature closes |

The conductor adds the work items to the [ledger](../README.md#progress-ledger)
in sequence order (Small route: the single work order) once the work orders
(+ sequence on Standard) are approved,
and keeps it current through Implement and Accept. Re-check is recorded as
`stage: Design`; a stage skipped by routing is never entered. After the
[Retro](../README.md#retro) the feature closes per the
[spec lifecycle](../README.md#spec-lifecycle).

## Naming

**Feature-id:** kebab-case slug chosen with the human at Intake, stable
forever; used in the instance folder, work items, branches and PR titles.

**Instance folder:** `docs/factory/new-feature/<feature-id>/`, created at
Intake. Its files:

| File | Written by | When |
|---|---|---|
| `progress.json` | conductor (sole writer) | Intake, then every stage change, item transition and human decision |
| `<feature-id>-intake.md` | conductor | Intake: request, given inputs by path, routing with reasons, later the chosen approach and scope mode |
| `<feature-id>-challenge.md` | challenger | Challenge (conditional) |
| `<feature-id>-spec.md` | specifier | Specify; amendments at Re-check |
| `<feature-id>-design-brief.md` | specifier | Design (conditional) |
| `design/` | human (design session output); for a given design, the conductor writes `design/README.md` containing the path(s) to it at Intake | Design, or Intake |
| `<feature-id>-capability-map.md` | planner | Decompose, only when the spec bundles several capabilities |
| `<feature-id>-sequence.md` | planner | Decompose, Standard route only |
| `F<n>-<feature-id>.md` | planner | Decompose — one work order per item |
| `F<n>-pr-summary.md` | builder | Implement — one per item |
| `<feature-id>-accept.md` | gatekeeper (accept mode); conductor appends human deferrals | Accept |
| `retro.md` | conductor | Retro |

- **Work item:** `F<n>-<feature-id>` (e.g. `F1-quick-phrases`), numbered
  from 1 within each feature. Stage names are words; `F<n>` is only ever a
  work-item id.
- **Branch:** `feat/<feature-id>/f<n>-<slug>`.
- **PR title:** `<change-type>(<feature-id>): <summary> (F<n>)`.
- **Test files** are named by feature slug per the `handyspeak-suites` skill,
  never by work-item id.

## Brief values

[Work-order brief](../README.md#work-order-brief) fields (paths from repo root):

| Field | Value |
|---|---|
| `flow` | `new-feature` |
| `instance` | `<feature-id>` |
| `work-item` | `F<n>-<feature-id>` |
| `spec` | `docs/factory/new-feature/<feature-id>/F<n>-<feature-id>.md` |
| `change-type` | from the work order (`feat`, `fix`, `refactor`, `test`, `ci`, `chore`, `docs`) |
| `branch` | `feat/<feature-id>/f<n>-<slug>`, `<slug>` from the work order |
| `pr-title` | `<change-type>(<feature-id>): <summary> (F<n>)`, `<summary>` from the work order |
| `pr-summary` | `docs/factory/new-feature/<feature-id>/F<n>-pr-summary.md` |

Every branch passes the [gate](../README.md#gate); commits follow
[who commits](../README.md#who-commits).

## Flow rules

**Spec lifecycle.** The spec, the work orders and the sequence are the
feature's spec ([spec lifecycle](../README.md#spec-lifecycle)): amended only
with human approval, appended to an `## Amendments` section at the end of the
file; frozen once the feature is `closed`.

### Routing

The conductor proposes every routing decision below in
`<feature-id>-intake.md`, each with a one-line reason; the human confirms or
overrides each one. Routing changes only through the human: if it proves
wrong mid-flow, the conductor stops and asks.

**Given inputs.** Intake records each given input by path. A given spec/plan
document (e.g. a plan in `planning/`) is normalized by the specifier at
Specify. A given design is linked from `design/README.md` (the path(s) to
the given design), and Design is skipped.

**Challenge — run or skip.** Run the challenger only when the decision is not
straightforward.

| Skip when any of these holds | Run when any of these holds |
|---|---|
| the request names one approach and the human confirms it | more than one plausible approach with real trade-offs |
| a given spec already settles the approach | the problem or the user value is unclear ("make X better") |
| the change is a small adjustment or fix of existing behaviour | scope is unclear or large |
| Small route with an obvious solution | a new interaction model for the children, or a choice that is hard to reverse (data model, persistence, architecture) |

When rows on both sides apply, propose *run*. The human can always force run
or skip.

**Design — run or skip.** Run when the feature changes UI and no design was
given. Skip when there is no UI change or a design was given.

**Size — Small or Standard.**

| Small (all must hold) | Standard |
|---|---|
| one capability; about 5 files or fewer; no Design stage; Challenge skipped | everything else |

- **Small route:** Specify and Decompose run back-to-back with no human gate
  between them. The planner writes one work order (`F1-<feature-id>.md`), no
  sequence file, no capability map. The human approves spec + work order
  **once**. Implement, Accept and Retro run unchanged.
- **Standard route:** every stage as in the table, each with its own gate.

### Challenge stage

The challenger questions the request before anything is specified, in
`<feature-id>-challenge.md`:

- **Problem, restated** in the user's terms — who it is for (the child, the
  parent configuring it, the peer listening) and what changes for them.
- **Premise challenge** — is this the right problem; is there a simpler way
  to the outcome; what happens if it is not built.
- **2–3 approaches** with trade-offs (effort, risk, reversibility,
  accessibility impact), and a **recommendation**.
- **Scope mode** for the recommended approach — *expand*, *hold* or
  *reduce* — with the reason.

Stop after writing: the output is the challenge file alone. The human picks
the approach and scope mode; the conductor records the choice in
`<feature-id>-intake.md`, and the specifier starts from it.

### Specify stage

The specifier writes `<feature-id>-spec.md`:

- **Given spec:** normalize it into the template below, keep its decisions
  as settled, and raise only its gaps and contradictions as open questions.
- **Assumptions first:** before any spec content, an
  `ASSUMPTIONS I'M MAKING` list — "correct me now or I'll proceed with
  these." Open questions travel in `## Open questions`; the human answers
  them at the review gate, which is the clarification loop.
- **Template sections, in order:** Objective · Success criteria · Scope ·
  Out of scope (deferred) · Constraints · Acceptance criteria · Open
  questions.
- **Success criteria** are specific and testable — reframe "make X better"
  into checkable conditions — and each names the evidence that will prove it
  at Accept: a test, a device run, a screenshot per locale, a measured value.
- **Out of scope (deferred)** is scope enforcement: an idea that arrives
  mid-build is parked there, and the live spec stays as approved.
- **Constraints** include, by default, the accessibility-first audience and
  the three UI languages (EN/CS/UK) — referenced to `CLAUDE.md`, which
  carries the details.

Stop after writing: end the turn with the spec saved, a summary and the open
questions for the human. Decompose starts in a later turn, after approval —
except on the Small route, where the conductor runs the planner straight
after and the human approves both together.

### Design stage

- **Brief:** the specifier writes `<feature-id>-design-brief.md` from the
  approved spec, split into **Settled — do not redesign** and **Your call**;
  anything the design may overturn is marked a **live experiment**.
- **Session:** the human runs the design session in any design tool, puts the
  output in `design/`, and approves the design.
- **Re-check:** the specifier compares the design with the spec. Every visual
  discovery that changes a spec decision becomes a spec amendment per the
  [spec lifecycle](../README.md#spec-lifecycle), listed for human approval.
  Decisions change only through an approved amendment.

### Decompose stage

The planner turns the approved spec (+ design) into work orders:

- **Capability map:** when the spec bundles several independently testable
  capabilities, write `<feature-id>-capability-map.md` first — a module
  table + build order, about ten lines — and stop for human approval before
  writing work orders. Single-capability features skip it.
- **Work order** (`F<n>-<feature-id>.md`), each traceable to its spec
  section: scope, change-type, branch slug, one-line PR summary,
  constraints, acceptance criteria, verification list (suites to write or
  extend per `handyspeak-suites`), verified file set. The branch slug and PR
  summary are the source of the brief's `branch` `<slug>` and `pr-title`
  `<summary>`, never guessed; if one is missing, the conductor asks the
  human.
- **Sequence** (`<feature-id>-sequence.md`, Standard only): order with
  reasons, file-overlap matrix, parallelism/worktree plan, merge protocol,
  and the [gate](../README.md#gate) every branch must pass.
- **Judgment aids:** `codebase-design` (where seams go), `tdd`,
  `flutter-apply-architecture-best-practices`, `flutter-add-widget-test`.
- **The settled repo layout wins** (`CLAUDE.md` "Project layout":
  `lib/state/`, `lib/widgets/`, `lib/data/`, …). The Flutter architecture
  skill's MVVM layout serves only to reason about boundaries; every file goes
  where the settled layout puts it. A layout change is a separate human call.
- **Small route:** one work order only (see [Routing](#routing)).

### Accept stage

Once every work item is `merged` or `deferred`, the conductor spawns a **fresh
gatekeeper in accept mode** on the combined `main`; it writes `<feature-id>-accept.md`:

- **Every success criterion** in the spec — the spec, not individual diffs —
  with per criterion: the evidence (test names, gate output, device smoke
  run, EN/CS/UK screenshots when UI changed, measured values), who produced
  it, and **pass / fail**.
- **Human-provided evidence:** what it cannot produce itself (a device run,
  screenshots) it requests from the human through the conductor, and records
  as human-provided.
- **Deferred:** every spec item that was deferred.
- **Scope drift:** any behaviour in `main` that the spec does not cover.

**Any fail** → either a new work order from the planner (Standard: added
through a sequence amendment; Small: a second work order) and back to
Implement, or an explicit human deferral, which the conductor appends to
`<feature-id>-accept.md` under a `## Human deferrals` section. Once a fail's
new work orders are merged, Accept runs again with a fresh gatekeeper in
accept mode. The human **signs the feature off**; only then does the Retro
run.
