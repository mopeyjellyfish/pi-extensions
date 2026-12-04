# Architecture

## Package boundaries

The root package is private and provides David's complete compatible personal
Pi profile, documented in the root README. It loads every compatible local
production extension and every skill exactly once from its package directory,
including the Apache-2.0 Grafana skills package. `pi-lsp` remains independently
installable but optional because Pi rejects its `write` and `edit` tool-name
conflicts with Hashline. The root validator keeps that exact exception
reasoned and rot-guarded. It pins `@playwright/cli`, `pi-claude-bridge`, and
`pi-subagents` as external production dependencies. It loads the Claude bridge
and subagent extensions plus explicit subagent prompts without loading the
subagent dependency's broad orchestration skill.
It exposes six package agents, all using GPT-6.2 Sol
(`openai/gpt-6.2-sol`): Worker at high; Reviewer, QA, and Git at medium;
Researcher and Utility at low for latency. The private mapping is Worker = implementation writer
capability; Researcher = factual research capability; Utility = mechanical
support capability; QA = QA capability; Reviewer = review capability; and Git =
Git delivery capability. Support returns evidence only.

The opt-in settings fragment selects GPT-6.2 Astra (`openai/gpt-6.2-astra`) at
`medium` for fresh sessions after a manual merge. Installation does not overwrite
parent settings. Select `high` explicitly for `--deep`, or `high`/`xhigh` for
difficult Shape and planning work. All implementation uses the same Sol-high Worker, including UI,
frontend, non-frontend, and mixed tasks. Worker `high` and `xhigh` are preapproved
for any implementation; the parent may select
`model: "openai/gpt-6.2-sol:xhigh"` for difficult tasks without another
approval. Model selection does not add another agent or writer. Other model or
effort overrides require explicit human approval through `question`, not
automatic escalation after difficulty or failure. Required formal review uses
a fresh Sol-medium Reviewer context, not only the parent's assessment.
`/just-do-it`, one obvious trivial correction, and an
unavailable-implementation-writer fallback are direct-parent exceptions; the
unavailable route is an honest fallback and is reported.
Independent read-only lanes need named disjoint evidence gaps plus a
critical-path or parent-context benefit and are joined before decisions. Ordinary
children do not fan out. Accepted `parallel-ready` implementation lanes may run
concurrently only in separate isolated worktrees with sole writers,
non-overlapping ownership, complete dependencies, and named integration points.

Implementation keeps focused repair loops in Worker and selects QA and formal
review by risk. Mechanical, documentation, and reversible metadata work has
direct focused evidence. Material public behavior, lifecycle, state,
concurrency, provider, dependency, cross-boundary, security, migration, or
irreversible work has proportionate independent evidence. Deterministic green
commands do not select QA. QA and Reviewer are distinct and run concurrently
only on one frozen boundary when both are selected. QA owns executable gates,
and Reviewer does not rerun them. The parent joins their repair packet before the
retained Worker repairs it when available. Replacement requires confirmed
shutdown and current diff/evidence ownership transfer, never concurrent writers. Git delivery uses installed
methods and is not an implementation substitute.
QA uses Sol medium for bounded verification and repeatable browser checks against
explicit criteria. Difficult diagnosis, subjective visual judgment, or unclear
criteria return to the parent for assessment or an explicitly approved model
override, not an automatic model change.

The private profile maps optional second opinions to `AskClaude` only under a
non-`claude-bridge` parent with Claude Code authentication, available provider
access, and permitted source disclosure. Calls use `mode: "read"` and
`isolated: true`: `claude-fable-5-1` at `medium` provides intent, taste, and
planning perspective. This per-call adviser selection does not change the
pinned `pi-claude-bridge` 0.8.0 provider default; the normal provider default
remains `claude-fable-5`. `claude-opus-5` at `high` provides only a distinct
rigorous challenge. A different model's perspective can help with Astra-authored
work, but AskClaude is not a routine second review. The two profiles do not
receive the same question, and the Opus challenge does not duplicate the formal
Sol Reviewer. Any workflow-specific independent-review budget still applies;
an applicable mandatory Go specification review takes precedence over the
optional planning challenge. Advice is
evidence only. The parent retains architecture, synthesis, approval, and
verification. When authentication, provider access, disclosure permission, or
the tool is unavailable, the direct parent continues and reports the missing
advice. Parent settings and adviser selection remain user settings, so
installation never overwrites Pi authentication, preferences, or bridge
configuration.

Go-targeted work requires one substantive specification review at the
implementation-ready plan boundary. Review a pitch early only when consequential
Go design decisions must be committed before planning. Reuse unchanged evidence.
Go source, modules, CLIs, or Go-specific guidance/routing activate the rule, not
unrelated toolchain evidence. Templates record applicability and review evidence,
including a deferred pitch pass. Independent packages resolve installed names and
honestly report bounded target-repository standards fallback when unavailable.

Engineering direct entries use the same evidence-based routing for Go source,
modules, Go CLIs, and Go-specific work: resolve `go`, and resolve `cobra-viper`
only for commands, flags, or CLI configuration. Toolchain evidence alone does
not activate either. Fresh Workers receive applicable installed names or portable resolved skill
references, not every language and framework.
Fixed-diff Go review applies target-repository instructions and module contracts,
installed Go and applicable Cobra/Viper standards, then `references/go.md`;
findings need practical consequences and must not duplicate current tool output.

The `/implement`, `/code-review`, and `/improve` entries use evidence-based
TypeScript routing: `typescript` for substantial TypeScript or TSX;
`typescript-library` for reusable package exports, declarations, ESM boundaries,
public types, dependency-type exposure, or compatibility promises;
`typescript-testing` for TypeScript runtime, boundary, type-level, or asynchronous
test work; `typescript-review` for fixed-diff review; and `typescript-modernize`
for legacy cleanup or migration. Target-repository rules remain first, and
unrelated toolchain evidence alone does not activate a method. Worker and Reviewer keep minimal common selections. Their `skillPath` lists
remain discovery candidates, and handoffs supply evidence-selected names or
portable resolved references for fresh children. An unavailable companion
is recorded and uses bounded direct-parent target-repository TypeScript standards
without claiming it loaded.

Game development uses the installed `game-development` triage entry. It selects
only specialists supported by the accepted playable outcome and inspected
engine/language evidence. Engineering entry points and fresh-Worker handoffs
preserve that selection as installed names and resolved portable paths, not a
preloaded catalog. `pi-games` owns the game specialists, helpers, and the
`/add-multiplayer` prompt. The triage entry selects `realtime-multiplayer` for
live online play, not local co-op or turn-based work. `pi-rust` owns `rust-wasm` and its
references. The packages remain independent, without runtime extensions or a
hard companion dependency. Select `rust-wasm` for Rust-to-WebAssembly work,
an explicit request for that boundary, or the CPU-heavy design case below.
Browser games and unrelated Wasm dependencies do not select it. Non-game
Rust Wasm work selects the Rust skill directly. Missing companions use the
reported, bounded target-repository fallback.

Art direction defines visual rules from player decisions. Three.js environment
art applies those rules to a playable world, and game VFX communicates events.
Those methods do not select WebGPU or Rust by themselves. Visual validation
and performance own proof of cue readability and first-play or tier cost.
`game-playtesting` owns uncoached first-session observation, not automated QA
or director acceptance.

For new unconstrained web games, prefer Three.js for 3D and for 2.5D where
depth, lighting, or perspective contributes to play. For sprite, tilemap, or
conventional 2D, prefer a 2D framework or Canvas. Use Blender where the assets
warrant it. A stated CPU-heavy simulation requirement is affirmative design
evidence for Rust/Wasm before `.rs` files exist. Use standalone `bevy_ecs` only
when entity interactions justify an ECS, not the full Bevy engine. JavaScript
owns browser input and rendering. Rust uses fixed steps and batched interop.
Measure simulation, transfer, and render budgets on target devices. Preserve
existing stacks and lightweight loops. Architecture is not a quality guarantee.
The Rust package owns the game snapshot reference for layout, lifetime, and
release-build parity and timing when a Rust simulation bridge is selected.

The `/code-review [target] [--deep] [--comment] [--fix]` prompt is a thin entry
to the Engineering method. Ordinary review uses one integrated fixed-diff pass
and honors available configured reviewer/parent contracts. It does not require
an Astra-only command stop. Only explicit `--deep` selects the Astra-high parent,
five parallel fresh Sol-medium Reviewer lenses, and one fresh Sol-low Utility
scorer. Both routes retain confidence 80 or higher after parent validation using
the 0/25/50/75/100 rubric. Children are read-only, run no QA gates, and cannot
fan out. Risk selection never automatically escalates to deep.

The default command makes no mutation. `--comment` permits one previewed,
head-pinned GitHub `COMMENT` review with changed-line inline comments, or one
short no-issues conversation comment. `--fix` reconstructs the exact reviewed
tree in an isolated worktree and gives one Worker only retained findings.
All repairs use configured Worker on GPT-6.2 Sol at high effort, with xhigh
preapproved for difficult work.
Combined flags repair locally and defer comments. Repairs are not committed,
pushed, or published. An independent Engineering install reports unavailable
root capabilities and uses a bounded integrated direct-parent fallback. Prompt
resources cannot enforce model, tool, read-only, or mutation constraints in
code, so handoff contracts and boundary verification are the available controls.

Each directory under `packages/` is an independent npm package with its own Pi
manifest, runtime dependencies, documentation, tests, and optional native
helper. Production resources install into unrelated target repositories and
must use the target repository's instructions and vocabulary; they cannot assume this monorepo's
paths, packages, agents, tools, skills, extensions, commands, or
development-only resources are present. Independent packages do not
automatically provide companion extensions or agents.

A package must not depend on undeclared modules or on another workspace by accident. Pi-provided packages belong in `peerDependencies` when imported; third-party modules needed while a package resource runs belong in `dependencies`; development-only tools belong in `devDependencies`. Markdown-only skill packages need no Pi runtime peer. Root tooling does not become available when Pi installs a package with production dependencies only.

## Outcome and coherent delivery

Start with the primary user journey, observable result, and shortest end-to-end
proof. Put an early runnable proof before supporting machinery. Green test counts
do not replace acceptance evidence. Add supporting work only when the outcome
or a concrete risk needs it. Compatibility and migrations need actual users,
data, contracts, or an explicitly requested policy. Do not invent them for
unused greenfield code. A scope update explicitly replaces or defers prior scope.

One writer executes the accepted serial delivery unit's named internal slices
without a mandatory per-slice return/resume handshake. The parent verifies
progress evidence, final checks, and one risk-selected stable-boundary review.
Single-unit plans accept the whole outcome, boundaries, and dependencies without
forecast or topology ceremony. Detail the next behavior as evidence warrants.
Routine in-scope diagnosis, check/review repair, and safe writer recovery are
authorized. Prefer retained writers. Replacement needs confirmed shutdown and
current diff/evidence ownership transfer. Unknown shutdown blocks another writer.
Human stops remain for scope, architecture, authority, repeated no-progress,
destructive, spending, credential, or unsafe publication decisions.

## Improvement review to delivery

`/improve` keeps architecture discovery read-only and offers explicit **Shape
all**, **Shape selected**, and individual **Shape** alongside appetite-aware
Action, Track, selection, Won't do, and Deepen. Action retains its inferred
implementation, direct planning, or Shape route. Explicit Shape chooses the
pitch lifecycle even when a faster route is available.

After explicit visual selection, `/improve-ui` offers **Shape and plan** or
**Plan directly**. Focused `interface-craft` critique and audit stay read-only
and offer that choice only when follow-on delivery is requested. Browser and
design-board controls never authorize Shape, planning, implementation, tracker
mutation, or publication. Terminal choices use conversation when `question` is
unavailable.

Each route carries self-contained reviewed evidence, the selected set or accepted
visual direction, constraints, dependencies, uncertainty, and proof needs. Shape
preserves settled decisions instead of repeating discovery or visual selection.
Review evidence and route choice are not approval. Shape seeks pitch approval,
then planning seeks separate complete-plan approval before implementation. A
missing `shape` or `planning-changes` capability returns the handoff and any
accepted pitch, names the unmet capability, and never claims the transition ran.
Independent packages do not automatically install these companions. Fixed-diff
`/code-review` remains defect-focused, with unchanged behavior and authority.

## Runtime model

Pi loads extension TypeScript, Agent Skills, and prompt templates directly.
Extension packages therefore publish reviewed TypeScript source rather than a
generated build directory, while Markdown-only skill or prompt packages publish
their resources without fake extension scaffolding. Package manifests identify
resources under `pi.extensions`, `pi.skills`, and `pi.prompts`. The private root
profile uses explicit paths so its active surface stays auditable.

Extension factories perform registration and bounded initialization only. Long-lived processes, sockets, watchers, and timers start from `session_start` or from the command or tool that needs them. Every session-scoped resource has idempotent cleanup in `session_shutdown`.

Extensions must remain correct in TUI, RPC, JSON, and print modes:

- Guard terminal-only components with `ctx.mode === "tui"`.
- Guard dialogs and notifications with `ctx.hasUI` where required.
- Never write protocol data or diagnostics directly to standard output.
- Propagate `AbortSignal` to nested model, network, process, and file operations.
- Truncate custom tool output using Pi's exported limits and truncation helpers.
- Restore branch-aware state from session entries or tool-result details on `session_start`.

## TypeScript

The repository's minimum runtime is Node `22.20.0`, a Jod LTS release, with ES2022 and Node16 module semantics. `.nvmrc` selects Node `24.18.0` for routine development, while CI also exercises the minimum runtime. The `@types/node` minor line tracks that minimum so type checking cannot silently admit APIs unavailable to supported users. Strict compiler options and type-aware ESLint rules apply to production, tests, fixtures, and tooling. Library declaration checking alone is skipped because the current host's transitive declarations contain unresolved optional types; repository source is never skipped.

Prettier owns formatting. ESLint owns correctness, maintainability, dependency boundaries, promise safety, and protocol-specific restrictions. Knip detects unused files, exports, and dependencies.

## Root development tooling

The private root launcher activates the declared Node and Go selectors, records
a setup fingerprint for the selectors and lockfile, and reuses matching setup.
The root check runner executes independent required commands with a configurable
bounded concurrency (default three), buffers output in command order, reports
all failures, and cancels child processes on interruption. It never invokes the
composite check command recursively. Final evidence records the exact tested
tree, base `HEAD`, approved path set, command definitions, and setup fingerprint;
publication reuses it only while every value remains unchanged.

## Go

An extension may add `packages/<name>/go/go.mod` when it needs a Go helper. Each helper remains an independent module and is tested with `GOWORK=off`, so it works outside this checkout. A root `go.mod` or `go.work` is intentionally absent until real shared Go code justifies it.

The Go runner discovers every nested `go.mod`, verifies module tidiness and integrity, applies the shared golangci-lint configuration, runs race-enabled shuffled tests, enforces 80% total coverage, and runs govulncheck.

Shipping native binaries is an extension-specific design decision. Prebuilt platform packages, install-time compilation, and download-on-first-use have different security and portability tradeoffs and require explicit review.

## Release model

Release Please tracks each package independently in manifest mode. It groups pending package bumps into one reviewable Release PR, but each package retains its own version and receives its own `pi-<name>-v<version>` tag and GitHub Release when that PR is merged. The `node-workspace` plugin updates the root lockfile while leaving versions unlinked. GitHub Releases do not currently publish packages to npm.

Release attribution follows changed package paths and preserved Conventional Commits. Rebase-only merges retain every validated commit, so a pull request can make a breaking change to one package and a patch change to another without collapsing their semantic types or file ownership. Breaking changes bump major versions, `feat` bumps minor versions, and visible non-feature types (`fix`, `perf`, `docs`, `chore`, `refactor`, `revert`, `build`, and `deps`) bump patch versions. Root-only changes do not bump package versions.

Once registered, package changelogs are generator-owned release artifacts. Release Please's Markdown renderer does not follow this repository's Prettier and markdownlint styles, so those tools narrowly exclude `packages/*/CHANGELOG.md`; all other Markdown remains checked. Release PR review verifies the generated notes semantically instead of reformatting content that the next automation update would replace.

## Verification layers

1. Manifest validation checks package structure, release metadata, dependency placement, Pi extensions/skills/prompts, the exact root profile, and npm pack contents.
2. Unit and integration tests exercise tools and executable code, not skill or prompt text.
3. Source smoke tests load each package with the real Pi CLI.
4. Packed smoke tests install the exact npm artifact with production dependencies and repeat Pi loading.
5. RPC smoke tests verify extension lifecycle behavior and skill command discovery in an isolated environment.

Pi lifecycle subprocesses do not send a model prompt, use user settings, persist sessions, expose credentials, or permit network access. Packed-artifact setup may contact the public npm registry to install runtime dependencies, but it runs with an isolated home and no ambient credentials, proxy settings, or npm configuration.
