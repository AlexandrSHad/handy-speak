# Agent work runs through a two-flow factory

The agent team was built for one flow, continuous improvement: its
flow-specific values (branch patterns, PR titles, artifact names) were
duplicated across the role prompts, the process had no path for a new
feature, and features instead went through a separate addendum pipeline
outside it.

We decided to run all agent work through one factory with two flows,
continuous improvement and new feature, sharing one tail: conductor →
builder → gatekeeper → human merge. Each flow's `context.md` is the single
source of truth for its own values, and [`docs/factory/README.md`](../factory/README.md)
is the factory contract (work-order brief, gate, who commits, flow catalog).
The new-feature flow adds three agents — challenger, specifier, planner —
with conditional Challenge and Design stages and a closing Accept stage in
which a fresh gatekeeper checks merged `main` against the spec. Both flows
keep a progress ledger, follow one spec lifecycle and end with a retro. The
addendum flow is retired; its leftovers (the addendum skill, the CLAUDE.md
"Per-feature tracking" wording) are cleaned up in a later batch.

Consequences: a new flow is one `context.md` plus a catalog entry; agent
prompts stop being per-flow; every feature goes through one gated path.
Continuous-improvement rounds change only where the shared contract needs
it: the human approves the S2 issues and sequence before S3 starts; each
S2 issue file states its change-type, branch slug and one-line PR summary
so briefs are never guessed; the gatekeeper also checks that a PR's branch
and title match its brief; and worktree folder names replace the `/` of a
branch name with `-`.
