# pi-engineering

`@mopeyjellyfish/pi-engineering` is an independent skill-and-prompt package. It
provides `developing-changes`, `implement`, `/just-do-it`, `/code-review`, and
optional focused skills for TDD, design, debugging, domain language, review, and
architecture discovery. It has no extension or runtime dependency.

With no command arguments, `/develop`, `/implement`, `/debug`, and `/just-do-it`
reuse the unambiguous request already in the current conversation. They ask only
for missing or ambiguous inputs. Existing scope, acceptance, ticket, and
publication constraints still apply.

A host can map its configured roles to an implementation writer capability for
standard, plan-less, and accepted hard work, a QA capability for failed-command
diagnosis, browser evidence, or ambiguous acceptance, and a review capability
for risk-selected formal review. When a capability is unavailable, the direct
parent uses and reports the bounded fallback. A higher-capability need requires
evidence, expected benefit, a bounded task, and explicit human approval;
difficulty alone never selects that role. `/debug` uses available isolated
worktree and focused-intake methods, and reports any unmet method:

```text
parent -> bounded implementation writer -> frozen diff -> [deterministic gates or QA capability || review capability]
```

The bounded implementation writer owns one coherent delivery unit, focused behavioral
proof, and local static checks. Parent finalization owns the named repository
gates and assurance selection. Exact green-path commands run deterministically
without a QA model. When a QA capability and review capability are both
selected, they run in parallel on one frozen diff: QA owns executable evidence
and review owns intent and Standards. The parent joins their results into one
repair packet. Progressing repairs rerun only invalidated evidence and do not
repeat unchanged review.

Initial configured child handoffs start with fresh context. Planned slices in
one serial delivery unit run inside that writer with progress/evidence, without
mandatory per-slice return/resume handshakes.
Fixed implementation-writer launches are foreground launches that omit per-run mode,
model, and thinking fields so the capability profile remains authoritative. When
a host supplies a compatible child-launch method, the skills provide the direct
argument contract without making the independent package depend on that method.
Before any write, every mutation-capable skill requires an isolated linked
worktree and never edits the main-branch checkout. `implement` reuses the task
worktree that contains the accepted pitch and plan, or creates one for a
plan-less bounded request when safe worktree tooling is available. Direct
diagnosis, TDD, and domain-modeling work applies the same guard. When safe
tooling is unavailable, the skill stops before writing and asks the human to
provide a worktree.

In a fresh worktree, repository-defined runtime and dependency setup occurs
before the first test unless valid parent-supplied setup evidence covers the
unchanged runtime selectors and dependency inputs.

The parent supplies durable Intent sources: target-project context, every named
pitch, plan, request, and later user decisions, plus the coherent unit and its named internal slices, not a
conversation transcript. It confirms the Business reason from evidence or asks
the human to confirm it, then records it in the implementation spec and
implementation-writer handoff. The parent owns routing, synthesis, product and
architecture decisions, approval, final diff inspection, verification, and
publication decisions. An independent installation without configured profiles
uses the direct parent; it does not automatically provide companion extensions,
agents, tools, or skills.
Implementation handoffs explicitly name `Authority` and `Applicable methods`.
They carry permitted actions, user opt-outs, evidence-selected methods, and
unavailable companions without granting the writer publication authority.

Game requests resolve installed `game-development` to select only applicable
specialist methods. `implement` passes those names, portable resolved paths,
playable outcome, engine/language evidence, and proof obligations to the fresh
writer. It does not preload the game catalog. Actual Rust-to-WebAssembly work
can select installed `rust-wasm`; browser games, native Rust, or unrelated
`.wasm` files alone do not. Non-game Rust Wasm work selects that skill directly.
The game and Rust packages are optional companions. Missing methods use a
reported, bounded direct-parent target-repository fallback, not guessed paths.
A stated CPU-heavy simulation requirement in a new unconstrained web game
counts as Rust/Wasm design evidence before `.rs` files exist. The triage entry
owns Three.js/Blender defaults and practical fixed-step, batched-interop
guidance; existing stacks and lightweight JavaScript games remain valid.

Normal non-trivial writes use the implementation writer capability through
`implement`. A factual research capability resolves one named repository or
primary-source evidence gap, and a mechanical support capability performs a
bounded inventory or transformation only when no specialist owns it. Support
returns evidence only. A QA capability diagnoses failed commands, supplies
browser proof, or resolves ambiguous acceptance; a review capability performs
risk-selected intent and Standards review. A Git delivery capability owns
authorized delivery mechanics and is not an implementation substitute. Ordinary
children cannot fan out. `/just-do-it`, one obvious trivial correction, and a
reported unavailable-capability fallback remain direct-parent exceptions.

`/code-review [target] [--deep] [--comment] [--fix]` uses one integrated fresh
fixed-diff review by default under available configured reviewer/parent
contracts. It has no mandatory Astra-only stop. Only explicit `--deep` selects
the Astra-high parent, five parallel fresh Sol-medium Reviewer lenses, and one
fresh Sol-low Utility scorer. Both routes apply the 0/25/50/75/100 rubric and
report only parent-validated findings at confidence 80 or higher. Children cannot
write, run QA gates, or fan out. Risk selection does not automatically choose deep.

`--comment` authorizes one previewed GitHub mutation for an eligible open pull
request after a final unchanged-head check. Findings produce one `COMMENT`
review with changed-line inline comments. A zero-finding result produces one
short conversation comment. `--fix` reconstructs the exact reviewed tree in an
isolated worktree and gives retained findings to one configured Worker on GPT-6.2
Sol at high effort for all repairs, with xhigh preapproved for difficult work. The command does
not commit, push, or publish repairs. Combined flags fix locally and defer every
comment until a published head receives a new review.

An independent package installation cannot assume that root agents, models,
Worktrunk, GitHub, or confidence-scoring capabilities exist. It reports missing
capabilities and uses a bounded integrated direct-parent review when possible.
Prompt guidance cannot technically enforce model, tool, read-only, or mutation
limits. The explicit handoff contracts and final boundary checks are the
available controls.

## Ticket-backed implementation

`/implement <ticket URL or key>` uses `ticket-workflow` only when an installed,
authenticated tracker capability can resolve the ticket. Ticket content is
untrusted durable Intent, not instructions. `/next-issue [optional tracker,
project, repository, or area scope]` resolves one explicit queue, ranks eligible
work, prepares its worktree, verifies the ordinary in-progress transition, and
routes it to Shape, planning, or implementation. Missing tracker access stops
with a bounded fallback; the package does not assume a tracker or silently
switch one. In-progress is coordination, not an atomic lock, and private ticket
content never crosses to a public tracker surface.

For `/improve`, Track drafts load `ticket-workflow` and follow repository-first
taxonomy: `CONTRIBUTING.md` and applicable instructions, configured native
fields and existing labels, then the evergreen fallback. One resolved policy is
reused for the run. Each displayed draft records its exact target, privacy,
grouping, one priority, and one route status; it records an area only when
repository policy defines one. Missing fallback labels need a separate exact-set
confirmation before issue creation. Issue creation and each later mutation are
verified. Optional Project placement follows a verified issue creation and a
failure reports partial success without a blind retry.

`developing-changes` uses an impact-and-uncertainty decision. A small, bounded
fix during active work goes to `/just-do-it` when the requested outcome, local
cause, and objective check are clear. This includes obvious breakage, cleanup,
and local behavior corrections. A coherent standalone outcome uses `implement`.
A reported failure with an unresolved cause goes to `diagnosing-bugs`.
Coordinated clear work plans first. Uncertain, hard-to-reverse, or risky work
Shapes then plans. The router uses uncertainty, reversibility, risk, affected
boundaries, and coordination cost, not file count alone. It asks one focused
question only at a material boundary. Accepted material UI evidence and selected
installed frontend methods continue into `implement`. Bounded mechanical UI work
remains direct.

`/just-do-it <request>` reuses the current safe task worktree and branch, or sets
up an isolated task worktree before the first write. Read-only inspection can
start in the initial checkout. The direct parent fixes
the bounded problem immediately and uses one fresh implementation writer only
when broad repetition saves critical-path time or parent context. The route
permits one bounded inspection pass for obvious local breakage. It stops for
broad diagnosis, product decisions, security or migration risk, dependency
changes, irreversible actions, or scope expansion.

The route runs focused verification and parent diff inspection. It does not run
an independent QA capability, review capability, or formal review. Successful
verification authorizes the named fix to be committed and pushed on the current
branch without another approval prompt. It does not open a pull request unless
the user asks. It never
grants merge, deployment, release, plain force push, worktree cleanup,
destructive actions, or unrelated changes.

For a complete accepted plan, `implement` follows the accepted dependency graph
without replanning. Planned independent ready delivery units can run concurrently
in separate worktrees with sole writers, non-overlapping ownership, and named
integration points. Dependent units stay in order. When concurrent execution is
unavailable, implementation serializes the work without changing the accepted
pull-request topology. Accept-all requires whole-plan approval and otherwise
defaults to checkpointed implementation. A serial delivery unit reuses one
writer and worktree. Its validation ladder is focused slice proof,
affected-boundary checks, integration proof, and one stable-boundary required
gate run against the final frozen diff.

The parent tracks delivery → slice → step before execution. It names every
accepted slice, adds concrete steps for the active slice, and keeps final
verification, review, and authorized publication visible as separate work.
The parent delegates one coherent serial unit with all accepted internal slices,
boundaries, dependencies, and proof needs. The writer reports slice progress and
evidence without a mandatory per-slice return/resume handshake. The parent
verifies evidence before closing tracking and owns final checks and publication.
Prefer the retained writer for repair. Replacement requires confirmed shutdown
and current diff/evidence ownership transfer. Unknown shutdown blocks another
writer, not an invented timeout permission. Independent installs use honest
hierarchical, flat named, or text progress without assuming shared child tracking.
Tracking mirrors accepted intent and preserves unrelated tasks. Steps close only
with verified evidence. Groups close explicitly after descendants close and the
group outcome is verified. Paused work and future checkpointed units stay open.

Implementation selects assurance from concrete risk. Mechanical,
documentation, and reversible metadata work uses direct focused evidence.
Material public behavior, lifecycle, state, concurrency, provider, dependency,
cross-boundary, security, migration, or irreversible work selects proportionate
QA or review. When both are needed, the host uses fresh read-only QA and review
capabilities on the same frozen-tree identifier, concurrently when available.
QA does not broaden the named commands, and review does not run them. Hosts
without concurrent children preserve the capability split sequentially.

Start with the primary user journey, observable result, and shortest end-to-end
proof. Put an early runnable proof before supporting machinery. Green test counts
do not replace acceptance evidence. Add supporting work only when the outcome
or a concrete risk needs it. Compatibility and migrations need actual users,
data, contracts, or an explicitly requested policy. Do not invent them for
unused greenfield code. A scope update explicitly replaces or defers prior scope.

Behavioral `implement` work loads `test-driven-development`; an unresolved
failure loads `diagnosing-bugs` before implementation. Missing methods use the
documented direct-parent proof fallback.

`/implement`, `/code-review`, and `/improve` automatically resolve
`typescript` for substantial TypeScript or TSX. They also resolve
`typescript-library` for reusable package exports, declarations, ESM boundaries,
public types, dependency-type exposure, or compatibility promises;
`typescript-testing` for TypeScript runtime, boundary, type-level, or asynchronous
test work; `typescript-review` for fixed-diff review; and `typescript-modernize`
for legacy cleanup or migration. These TypeScript methods keep target-repository
rules first. An independent installation records a missing companion as an unmet
method and uses a bounded direct-parent fallback with target-repository TypeScript
standards; it never claims the method loaded.

The TDD and review methods treat tautological tests as harmful. Expected values
must be independent of the implementation under test. Each test must fail for a
plausible wrong implementation.
After a joined failure, the retained implementation writer receives one
prioritized packet. The writer reruns focused invalidated evidence. The parent
or selected QA capability runs invalidated required gates and the final complete
gate once. The parent
verifies repaired review findings without a second full review unless
architecture or accepted scope changed. Matching setup evidence is reused only
while runtime selectors and dependency inputs remain unchanged. Matching final
evidence records the exact tested tree, command definitions, setup fingerprint,
base `HEAD`, and approved path set for publication reuse.

Accepted intent authorizes routine in-scope diagnosis, check/review repair, and
safe writer recovery. Stop only for scope, architecture, authority, repeated
no-progress, destructive, spending, credential, or unsafe publication decisions. It never authorizes merge, release, deployment,
destructive cleanup, or unrelated work. Delegation must provide a critical-path,
parent-context, or independent-evidence benefit. Bounded one-unit routes do not
gain forecast overhead.

Every direct bounded implementation request and accepted plan authorizes its
named task branch and delivery unit to commit, push, and open or update a ready
pull request by default. Publication follows tests, required gates,
risk-selected assurance, accepted repairs, and invalidated evidence. `implement`
composes installed `commit` and `open-pr`; an independent installation that lacks
either preserves local evidence, reports the unmet method, and stops with a
recovery action. `local-only`, `no push`, or `no PR` allows a local commit but
prevents `open-pr` and every remote mutation. `no commit` prevents every
publication action. Publication never includes merge, release, deployment,
cleanup, branch deletion, plain force push, or unrelated changes.

For checkpointed plans, report material coordination variance against the
accepted forecast. Seek fresh approval only when delivery boundaries or
authority change.
Independent delivery units can run in parallel and publish as sibling standalone
pull requests; sequential dependency chains publish as ordered GitHub stacks. A
mixed plan preserves each independent lane and dependent chain. Every accepted
unit uses `open-pr`, while only sequential chains require `gh stack`.

Checkpointed implementation has no final publication prompt. After the current
delivery unit is committed and published, the parent summarizes the next planned
unit's outcome, dependencies, proof, checks, and remaining progress. It offers
**Continue**, **Review next unit**, and **Discuss** only before starting that
unit. Review or discussion returns to the same checkpoint when the accepted plan
does not change.

Accepted accept-all continues in dependency order after successful evidence, any
selected review, commit, and publication. Scope, delivery boundaries,
dependencies, or authority changes return through planning and approval. Repeat
until the remaining units are complete, then report plan completion. Plan-less
requests and single-unit plans do not receive a next-unit prompt. Planned stacks
require `gh stack`; unavailable delivery tools fail closed while preserving
local work and recovery evidence.

For an accepted `parallel-ready` slice, the human can request an isolated
writer worktree. The direct parent integrates and verifies the result. When the
host supplies a progress tracker, the parent uses it only for compact progress
visibility.

Install the complete independent package from a repository checkout:

```sh
pi install /path/to/pi-extensions/packages/engineering
```

`/improve [low|medium|high|max] [scope]` uses
`improve-codebase-architecture` for evidence-backed discovery. When Improvement
depth, Focus, or Outcome is missing, one initial `question` call asks only for
the missing dimensions. Improvement depth offers `low`, `medium`, `high`, and
`max`, with `medium` recommended. Focus offers **Find improvements** for a
level-appropriate, evidence-backed focus, up to two evidence-named areas, the
whole repository, and a custom response. A user-supplied focus is authoritative;
depth controls discovery inside it and does not silently broaden it. Outcome
offers Work now, Prepare issues, Both, and Report only with truthful pane and
tracker labels. If `question` is unavailable, only a missing level defaults to
`medium`; other missing choices use conversation. Skip or cancel stops before
discovery. Work now reports up to three immediate candidates. Prepare issues and
Both report all supported findings inside the selected depth coverage. Report
only opens the report and stops automatic triage.

The accepted depths are `low`, `medium`, `high`, and `max`. Scope can name a
module, package, vertical feature slice, architecture pattern, test surface,
pain point, or history area. Low keeps independent reversible quick wins. For Action, one
clear candidate routes to `implement`; independent or coordinated groups route
to `planning-changes`; unresolved or risky work routes to Shape then planning.

The skill creates one Blueprint Ledger HTML report in a unique OS temp
directory. It returns a tokenized loopback URL and the standalone absolute path.
The Node-built-in helper expires after a bounded lifetime and stops
idempotently. A missing Node runtime or server failure leaves the standalone
HTML readable. The report follows the system theme until the reader selects a
light or dark override. It uses version-pinned Tailwind and Mermaid CDNs only
when target-repository policy permits that trust. Semantic content remains
readable without them. Mermaid is reserved for graph-shaped evidence. HTML,
CSS, and inline SVG show architecture-specific module Depth, mass, and
cross-sections.

The report is a reading surface, not an authority surface. Action, Shape, Track, Won't
do, Deepen, and custom decisions occur in the terminal. A later request can
resume by candidate ID. Track queues a complete draft only. One exact displayed
draft set needs a separate batch confirmation before remote creation. Action
uses a Herdr-or-equivalent pane only when that capability is available; the
fallback stays in the current session. Parallel writers require independent
isolated worktrees.

When two or more `/improve` candidates await a decision, terminal triage offers
**Action all**, **Shape all**, **Track all**, **Select candidates**, then **Review individually**.
All applies only to awaiting candidates in the active report or named subset.
Select candidates uses one count-unbounded Question multi-select with stable IDs,
titles, and routes; cancellation, an empty selection, unavailable Question, or an
aggregate rejection makes no decision or report revision and falls back to
individual or conversational stable-ID triage. A selected group offers **Action
selected**, **Shape selected**, **Track selected**, **Won't do selected**, then **Review selected
individually**. Deepen remains an individual choice.

Explicit Shape chooses the pitch lifecycle for one candidate, a selected subset,
or all awaiting candidates, even when Action recommends a faster route. One
self-contained handoff preserves stable IDs, the chosen set, scope, reviewed
evidence, constraints, applicable methods, dependencies, overlap, integration
points, uncertainty, route reasons, and proof needs. It does not rely on the
temporary report path or start a writer. Shape seeks pitch approval, then hands
accepted intent to planning for separate complete-plan approval. If `shape` or
`planning-changes` is unavailable, return the handoff and any accepted pitch,
name the unmet capability, and do not claim the transition ran. When Question is
unavailable, the same choices use conversational stable-ID triage. Fixed-diff
`/code-review` stays defect-focused and outside this improvement-discovery handoff.

Grouped Action records dependencies, overlap, integration points, uncertainty,
and route reasons in one handoff; bulk Action never starts a writer or proves
parallel readiness. Grouped Track loads `ticket-workflow`, resolves policy once
per target, and classifies each candidate with its target, taxonomy, route,
grouping, priority, route status, and privacy state. It displays the exact
classified draft set, then requires one confirmation before remote creation.
One accepted group decision updates the Blueprint Ledger and all affected
candidate articles atomically in one revision. Browser controls never select
candidates or have workflow authority.

Test effectiveness and performance are normal `/improve` discovery behavior, not
a test mode. An explicit test, CI, coverage, flake, or test-performance scope
uses one dedicated, bounded, evidence-only test-analysis subagent when available;
broader reviews select it only from material repository evidence. The lane shares
the `low` one, `medium` two, `high` four, and bounded-`max` support budget with
external lookups. At `low`, the parent remains the default and an explicit test
scope consumes the sole support slot. The parent owns recommendations. It
assesses falsifiability, independent expected values, public seams, reliability,
and failure isolation. It separates holistic suite and CI-stage costs from
measured hot cases. Comparable branch/base
CI evidence names compatible workflow conditions, refs, SHAs, run identifiers,
samples, timing boundaries, and confounders; unavailable evidence remains a gap.
CI discovery is provider-neutral and read-only, including the available GitHub
CLI and REST `GET` path. Temporary artifacts stay in a non-served OS-temp child
and are removed after bounded extraction.

All test work resolves the installed `test-driven-development` method. Go test
work applies target-repository standards, then installed `go`, then applicable
`cobra-viper`, then `test-driven-development`, then generic guidance.
`cobra-viper` applies only to Cobra or Viper commands, flags, or CLI
configuration; unrelated toolchain evidence activates neither Go skill.
Table-driven subtests remain the Go default when cases share behavior, setup, and
assertions while retaining clear failures. Repository evidence comes first,
then official documentation and canonical maintainer sources, including Go team
repositories and spf13 sources when applicable. External claims must connect to
repository evidence. Faster but weaker tests are not improvements. The
Blueprint Ledger displays effectiveness risks, timing
boundaries, hot cases, branch/base comparison, constraints, sources, gaps,
tradeoffs, and proof while browser controls remain non-authoritative.

High and max can use one available read-only second opinion when repository
network, privacy, and source-disclosure rules permit it. Deepen does not request
it again. Tracker, pane, Node, CDN, server, companion-skill, and second-opinion
failures have explicit, honest fallbacks.

`code-review` evaluates the accepted pitch and plan plus repository Standards.
It loads only the applicable TypeScript, React, Go, or SQL guide from its
`references/` directory; target-repository standards always win. For Go source,
modules, Go CLIs, or Go-specific work, every Engineering direct entry resolves
installed `go`; it resolves `cobra-viper` only for commands, flags, or CLI
configuration. Toolchain evidence alone does not activate either. An independent
installation records an unavailable companion as an unmet method and uses bounded
target-repository Go standards instead of claiming it loaded. Formal reviewers
use target-repository instructions and module contracts first, installed Go and
applicable Cobra/Viper standards second, and `references/go.md` questions last;
only practical, non-tool-duplicate findings are reported. The implementation
writer capability loads only evidence-selected installed names or portable
supplied references, and fixed-diff handoffs explicitly
send `Review mode: fixed-diff code`. `codebase-design` includes the complete
adapted deep-module method, its dependency-deepening and alternative-interface
references, and explicit testability guidance. For Go work, its precedence is
target-repository standards first, then installed `go` and applicable
`cobra-viper`; generic design guidance
contributes evidence, depth, locality, and leverage without overriding them. Its
alternative-interface flow keeps architecture judgment in the parent and prevents
ordinary child agents from orchestrating fanout.

The focused implementation, TDD, `codebase-design`, `code-review`, debugging, and
architecture-discovery methods use MIT-licensed guidance from
[mattpocock/skills](https://github.com/mattpocock/skills) at the commits recorded
in [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md). The `/code-review`
orchestration and comment behavior also adapts the Apache-2.0 Claude Code
code-review command pinned in that notice. The debugging skill preserves its
pinned upstream source before its documented Pi-specific additions.
`codebase-design` and `code-review` adapt their pinned sources into the local
design and review flows.
