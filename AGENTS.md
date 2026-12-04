# Repository guidance

## Scope

This repository contains independently installable Pi extension packages. Keep
changes narrow, preserve package independence, and do not introduce a
production extension as scaffolding for tooling, tests, or skills.

## Communication

Human-facing plans, handoffs, reviews, documentation, and status summaries use pragmatic Simplified Technical English and terms from the nearest `CONTEXT.md`. Preserve exact technical content.

## Production resources run in target repositories

Production extensions, skills, prompts, and agents install into unrelated target
repositories. Use the target repository's instructions and domain vocabulary.
Never assume this monorepo's paths, package names, agents, tools, skills,
extensions, commands, or development-only resources are installed merely
because they exist here. Editing a resource in this checkout does not make it
immediately available to the active Pi process; load the intended package from
the target worktree and reload or restart as required. No production resource
may be specific to this repository.

## Subagent execution profiles

Start with the parent. The opt-in settings fragment selects GPT-6.2 Astra
(`openai/gpt-6.2-astra`) at `medium` for fresh sessions after a manual merge;
installation does not overwrite parent settings. Select `high` explicitly for
`--deep`, or `high`/`xhigh` for difficult Shape and planning work. All six private
child roles use GPT-6.2 Sol (`openai/gpt-6.2-sol`). Worker uses `high` for all implementation,
including UI, frontend, non-frontend, and mixed tasks; `xhigh` is preapproved for
difficult implementation tasks. Reviewer, QA, and Git use `medium`; Researcher
and Utility use `low` for latency. Use a fresh Sol Reviewer context for formal
review; the parent's own assessment does not replace a required fixed-boundary
review. QA reports difficult diagnosis, subjective visual judgments, or unclear
acceptance criteria to the parent rather than changing models or expanding its
role.

The private mapping is Worker = implementation writer capability; Researcher =
factual research capability; Utility = mechanical support capability; QA = QA
capability; Reviewer = review capability; and Git = Git delivery capability.
Support returns evidence only. `/just-do-it`, one obvious trivial correction,
and an unavailable-implementation-writer fallback are direct-parent exceptions;
the parent reports the fallback.
Worker `high` and `xhigh` are preapproved for any implementation; do not ask again
merely to select them. Other model or effort overrides require a justified
`question` and explicit human approval; difficulty or a failed command never
selects an unapproved escalation automatically. If uncertain, ask.

Independent read-only lanes need named disjoint evidence gaps plus a
critical-path or parent-context benefit and are joined before decisions. Ordinary
children do not fan out. Run accepted `parallel-ready` implementation lanes
concurrently only in separate isolated worktrees, with one Worker and sole write
ownership per worktree, non-overlapping ownership, complete dependencies, and a
named integration point. Otherwise, serialize the work. Keep one writer per
worktree. Every child task states its goal, scope, authority, required evidence,
success criteria, validation, and output. The parent synthesizes results,
verifies evidence, inspects the final diff, and runs applicable checks. Use
host-provided role guidance without depending on repository-owned agent names or
tool allowlists.

Deterministic green commands do not select QA. QA and Reviewer are distinct and
run concurrently only on one frozen boundary when both are selected; the parent
joins their repair packet before the retained Worker repairs it when available. Replacement requires confirmed
shutdown and current diff/evidence ownership transfer, never concurrent writers. Git delivery uses installed methods and is not an implementation
substitute.

The private profile may use `AskClaude` only from a non-`claude-bridge` parent,
only when Claude Code authentication and the provider capability are available,
and only when source disclosure is permitted. Use `mode: "read"` and
`isolated: true`. Use `claude-fable-5-1` at `medium` for intent, taste, and
planning perspective. This per-call adviser selection does not change the
pinned `pi-claude-bridge` 0.8.0 provider default. Keep the normal provider
default on `claude-fable-5`. Use
`claude-opus-5` at `high` only for a distinct rigorous
challenge, particularly when Astra authored the work and a different model's
perspective would help. AskClaude is optional, not a routine second review. Ask
distinct questions; do not duplicate the same question or the formal Sol
Reviewer. Any workflow-specific independent-review budget still applies.
An applicable mandatory Go specification review takes precedence, so skip the
Opus planning challenge when that review consumes the budget. Advice is
evidence only; the parent retains architecture, synthesis, approval, and
verification. If authentication, provider access, disclosure permission, or
`AskClaude` is unavailable, continue with the direct parent and report that the
advice was not obtained.

## Start with repository truth

Before any repository mutation, inspect the current branch, worktree, and dirty
files. Read-only discovery may happen in the initial checkout, including Shape
and planning. All writes, including pitches, plans, documentation, tests, code,
generated metadata, and formatting, require an isolated linked worktree on a
non-main task branch. Never write in the main-branch checkout.

If the session is already rooted in, or Pi is already routed to, the correct
linked worktree, keep using it. Otherwise, use the Worktrunk tool to create or
activate the task worktree before the first write. If safe worktree tooling is
unavailable, stop and ask the human to provide an isolated worktree. Reuse one
task worktree across Shape, planning, and serial implementation. Give each
explicitly parallel writer a separate worktree and sole write ownership.
Preserve unrelated user changes.

Read the nearest sources of truth for the change:

- `package.json` for supported commands and the private root Pi profile;
- `packages/README.md` for the installable-package contract;
- `docs/architecture.md` for runtime, dependency, release, and verification
  boundaries;
- `docs/authoring.md` before adding or materially changing a package;
- the package's own `package.json`, `README.md`, source, and tests.

Confirm behavior against the pinned Pi dependency or Pi's authoritative docs.
Do not rely on remembered APIs when lifecycle, package loading, or tool
contracts may have changed.

## Development environment

Treat repository setup as part of creating or activating a fresh linked
worktree. Ignored dependencies, generated files, and local tool state do not
normally carry across worktrees. Before the first test, build, or generated-file
command, read the repository instructions, select the declared runtimes, run the
declared dependency setup once, and verify the required tool is available. Pass
setup evidence to later children with the worktree and a fingerprint of the
runtime selectors and lockfile. Reuse matching evidence after verifying inherited
tools; rerun setup only when evidence is absent or stale. A setup failure is not
behavioral test evidence. Diagnose it separately and do not rerun an unchanged
command.

Use Node from `.nvmrc` and Go from `.gvmrc`:

```sh
nvm use
source "$HOME/.gvm/scripts/gvm"
source .gvmrc
npm ci --ignore-scripts
```

For a deterministic root-profile development session, prefer `npm run dev`.
The launcher activates both runtimes before Pi starts, reuses matching setup,
and lets parent and child Bash calls inherit the selected toolchains.

Do not silently change either runtime line. Keep the root lockfile synchronized
when dependency metadata changes.

## Live Pi development

The repository deliberately does not commit a `.pi/settings.json` that loads
`..`. A developer may already have the Git profile installed globally, and
automatic project loading would register the same tools, commands, and skills
twice. Do not add an automatic project package entry for the working copy.

The private root manifest is David's complete compatible personal profile. It
loads all compatible local production extensions and every local skill:
Antigravity Bridge, Frontend Developer, Hashline, Playwright-cleanup, Question,
Simple English, Status Line, Todo, Web Search, and Worktrunk extensions; Feature Flow; complete
Engineering and Productivity skills and prompts; Simple English, Git, GitHub,
Worktrunk, Frontend Developer—including `interface-craft` and
`design-documentation`—Go, TypeScript, Grafana, game, Rust WebAssembly, and
trailer production skills; their existing prompt coverage; and the pinned
`pi-claude-bridge` and `pi-subagents` extensions,
subagent prompts, and six model-routed package agents. LSP remains independently
installable, but Pi rejects its `write` and `edit` tool-name conflicts with
Hashline. Assurance is risk-based: exact green-path commands run
deterministically, QA handles diagnosis, browser, or ambiguous acceptance, and
Reviewer handles material formal review. When both are required, they run
concurrently on one frozen diff and return one joined repair packet. The bundled
subagent orchestration skill is intentionally excluded. Pi reevaluates the root
manifest during `/reload`.

Go-targeted work requires one substantive fixed-document specification review at
the implementation-ready plan boundary. Review a pitch early only when
consequential Go design decisions must be committed before planning. Do not
repeat unchanged evidence. Go source, modules, CLIs, or Go-specific guidance and
routing activate this rule, not unrelated toolchain evidence. Independent
packages attempt installed-name resolution and report a bounded direct-parent
target-repository standards fallback when companions are unavailable.

Engineering direct-entry methods resolve installed `go` for Go source, modules,
Go CLIs, and Go-specific work, resolving `cobra-viper` only for commands, flags,
or CLI configuration; unrelated toolchain evidence alone does not activate them.
Worker loads only evidence-selected methods from installed names or supplied
portable skill references. Fixed-diff Go review follows target-repository
instructions and module contracts, applicable installed Go and Cobra/Viper
standards, then `code-review`'s `references/go.md`, and reports only practical
non-tool-duplicate findings.

`/implement`, `/code-review`, and `/improve` resolve installed TypeScript
methods from task evidence: `typescript` for substantial TypeScript or TSX;
`typescript-library` for reusable package exports, declarations, ESM boundaries,
public types, dependency-type exposure, or compatibility promises;
`typescript-testing` for TypeScript runtime, boundary, type-level, or asynchronous
test work; `typescript-review` for fixed-diff review; and `typescript-modernize`
for legacy cleanup or migration. Unrelated toolchain evidence alone does not
activate a method. Worker and Reviewer select only methods supported by task evidence. Their
common skill selections are small. Agent-local `skillPath` keeps candidates
available without adding them to the default catalog. Selected skills expose
metadata and paths, not full instructions. Read `SKILL.md` on demand. Handoffs
supply selected portable paths. Independent installation records an unavailable companion and uses bounded
direct-parent target-repository TypeScript standards without claiming it loaded.

Game creation and game development resolve installed `game-development` for
evidence-based specialist selection. Fresh Workers receive only selected
names and portable resolved paths, the playable outcome, engine/language
evidence, and proof obligations. Do not preload the catalog. Resolve
`rust-wasm` only for actual Rust-to-WebAssembly work or explicit work on that
boundary, not browser games, native Rust, or unrelated `.wasm` dependencies.
Non-game Rust Wasm work selects that skill directly. The game and Rust
packages remain independent. Report missing companions and use bounded
direct-parent target-repository standards without claiming they loaded.
A stated CPU-heavy simulation requirement in a new unconstrained web game is
affirmative evidence for the preferred Rust/Wasm route before `.rs` files
exist. The game triage skill owns the Three.js/Blender defaults and practical
fixed-step, batched-interop guidance. Preserve existing stacks and lightweight
JavaScript loops; use standalone `bevy_ecs` only when entity interactions justify
it, not full Bevy or a replacement renderer.
Select `game-art-direction` for a visual brief, `threejs-environment-art` for
world assembly and dressing in Three.js, and `game-vfx` for a gameplay event
cue. These tasks do not select Rust or WebGPU without separate evidence.

`/code-review [target] [--deep] [--comment] [--fix]` uses one integrated
fixed-diff review by default. Ordinary review honors available configured
reviewer and parent contracts, without an Astra-only command stop. Risk selects
review, not automatic deep orchestration. Only explicit `--deep` requires the
Astra-high parent, five fresh read-only Sol-medium Reviewer lenses, and one
fresh Sol-low Utility scorer. The 0/25/50/75/100 rubric and parent validation
retain only findings at confidence 80 or higher. Children cannot fan out, write,
or run QA gates. Omitted or `fixed-diff code` mode is integrated. Only explicit
`fixed-diff lens` mode uses a named lens.

The default result stays in Pi. `--comment` authorizes one previewed GitHub
mutation for an eligible open pull request after a final unchanged-head check.
Use one `COMMENT` review with changed-line inline comments, or one short
no-issues conversation comment. Refetch and report the canonical URL. `--fix`
reconstructs the exact reviewed tree in an isolated worktree and uses one Worker
for retained findings. All repairs use configured Worker on GPT-6.2 Sol at high
effort; xhigh is preapproved for difficult work. Do not commit, push, or publish repairs. Combined flags
fix locally and defer all comments. Prompt text cannot technically enforce
models, tools, read-only behavior, or mutation limits. Report unavailable
capabilities and do not silently substitute another route.

Pi reloads resources from the working directory where that Pi process started.
Activating a worktree through the Worktrunk extension routes file and Bash
tools, but it does not retarget Pi's resource loader. To test changes from a
linked worktree, start a new Pi process inside that worktree, either by entering
it first or by using Worktrunk's `--execute` option.

After `npm ci --ignore-scripts`, use the repository's pinned Pi and suppress
ambient globally or project-installed resources for a deterministic profile
development session:

```sh
npm exec -- pi \
  --no-extensions \
  --no-skills \
  --no-prompt-templates \
  --no-themes \
  -e .
```

Replace `.` with `packages/<name>` to load one package. Explicit `-e` package
resources remain available when discovery is disabled, so the session contains
the selected worktree sources without a second installed copy registering the
same tools, commands, or skills.

Review and accept the project-trust prompt only after inspecting the worktree.
When Pi is idle, use `/reload` after editing TypeScript, skills, package
manifests, or root profile paths. Restart Pi instead after changing
dependencies or startup-only CLI flags. A reload is a full lifecycle
transition:

- the old runtime receives `session_shutdown`;
- package manifests and resources are rediscovered from live source;
- the new runtime receives `session_start` with a reload reason.

Factories must remain bounded. Start long-lived resources only in
`session_start` or the command/tool that needs them, and stop them idempotently
in `session_shutdown`. Rebuild branch-aware state after startup, reload,
resume, and fork.

For manual reload acceptance, agents must:

1. Start the deterministic Pi command from the target worktree and confirm the
   expected extension and skills appear without conflict diagnostics.
2. Run the focused automated test before reloading.
3. Enter `/reload` while Pi is idle.
4. Exercise the changed tool, command, event, or skill and confirm the new
   behavior is present without duplicate registrations or stale state.
5. For lifecycle-sensitive changes, confirm tests cover `session_shutdown`
   cleanup and `session_start` reconstruction.
6. Run `npm run smoke:source`, then the required completion checks.

The generic source smoke proves loadability and lifecycle safety in a fresh Pi
process; the manual `/reload` loop is the acceptance proof that the active
development session picked up the edited worktree. Never commit Pi sessions,
package caches, trust state, or other runtime artifacts.

## Outcome and delivery boundaries

Start with the primary user journey, observable result, and shortest end-to-end
proof. Put an early runnable proof before supporting machinery. Green test counts
do not replace acceptance evidence. Add supporting work only when the outcome
or a concrete risk needs it. Compatibility and migrations need actual users,
data, contracts, or an explicitly requested policy. Do not invent them for
unused greenfield code. A scope update explicitly replaces or defers prior scope.

Delegate a coherent serial delivery unit to one writer with named internal
slices and progress/evidence, not a mandatory return/resume handshake per slice.
Accept the whole outcome, boundaries, and dependencies up front. Detail the next
executable behavior as evidence warrants. One-unit work needs no forecast or
topology ceremony. The parent owns final evidence, review, and publication.

Accepted delivery intent authorizes routine in-scope diagnosis, test/check
repair, review repair, and safe writer recovery. Prefer the retained writer.
If continuation fails, inspect the latest child state and preserve the current
diff, failed command, evidence, and next action. Resume only a confirmed resumable
run. A replacement is allowed after the old writer is definitively stopped and
current diff/evidence ownership is transferred. Never run concurrent writers in
one worktree. If shutdown cannot be confirmed, report that blocker rather than
guess or launch another writer. A timeout alone is not a new permission gate.
Stop for a real scope, architecture, dependency-boundary, or authority change,
repeated failure without new evidence or measurable progress, or a destructive,
spending, credential, or unsafe publication decision. Do not retry an unchanged
failed command without diagnosis and new evidence.

Use absolute routed paths when tool context is uncertain. Refresh Hashline
anchors after edits or stale-tag failures. Preserve owned-browser cleanup.
These instructions do not repair upstream runtime timeout or resume defects.

## Feature workflow

1. Identify the owning package and its public Pi behavior.
2. Find the nearest tests and add the smallest behavior-focused failing test
   before implementation when behavior changes.
3. Implement one vertical slice through the package's public factory, command,
   tool, or client surface.
4. Run the focused test and follow the live Pi reload acceptance steps when the
   behavior is interactive or lifecycle-sensitive.
5. Update the package README for user-visible behavior and root docs only when
   the repository-wide workflow changes.
6. Run the required completion checks and inspect the final diff for package
   boundary, release, dependency, and artifact hygiene.

Prefer real integration chains over tests coupled to private helpers. Mock true
process, filesystem, network, or UI boundaries only when necessary. Generic
smoke tests prove loading and lifecycle safety; they do not replace
extension-specific behavior tests.

## Test executable behavior, not document contents

Unit and integration tests cover tools and executable code, including helper
scripts shipped with skills. Do not add tests that read repository or packaged
Markdown files to assert their contents. This includes `SKILL.md`, prompts,
READMEs, agent instructions, plans, and other documentation.

- Do not assert document wording, headings, sections, examples, word counts,
  hashes, snapshots, or equality with a tool description.
- Do not scan Markdown documents from tests to enforce prose or lint policy.
  Use the existing Markdown lint and formatting commands instead.
- Do not move document-content assertions into generic test files, copied
  fixtures, or custom validation scripts. Do not add a test for this rule.
- A text-only change does not need a new unit test. Text-only packages need no
  test directory, test script, or test-runner dependency.
- Keep tests for code that parses, renders, edits, or routes Markdown. Use small
  synthetic inputs and assert executable behavior, not the contents of a shipped
  document. Keep manifest validation, package-content checks, and discovery smoke
  tests; file presence and loadability are not prose assertions.

Review text as text. Before adding a test, name the executable behavior that would
break if its assertion failed. A document edit alone is not such a failure.

## Required checks

Before handing off changes, run the focused tests followed by `npm run check`.
Useful focused commands include:

```sh
npm test -- --run path/to/test.ts
npm --workspace @mopeyjellyfish/pi-<name> test
npm run smoke:source
```

Also run `npm run workflows:check` after workflow changes and
`npm run security:check` after dependency or installation changes. Do not claim
a check passed unless it ran against the current worktree after the final edit.

## TypeScript

- Keep the compiler and type-aware ESLint clean without suppressing errors.
- Use explicit package dependencies and type-only imports.
- Keep Pi factories bounded; start and stop resources in session lifecycle
  hooks.
- Respect cancellation, state branching, output truncation, and non-interactive modes.
- Never write production extension output to standard output.
- Test registration, reload cleanup, cancellation, failures, state restoration,
  truncation, and useful non-interactive behavior where applicable.

## Provider-backed tools

Treat Pi's model registry and pinned provider contracts as the source of truth.
Prefer capability checks on `model.api` over model-name allowlists so compatible
new models work when Pi adds them. Use `ctx.model` as the default when behavior
should follow the conversation, and resolve explicit provider/model selections
through `ctx.modelRegistry.find()` without silently falling back to another
model or provider.

Read project-local provider configuration only when `ctx.isProjectTrusted()` is
true. Resolve it relative to `ctx.cwd`, which is also what makes configuration
worktree-specific when Pi starts inside a linked worktree. Configuration files
may select a model and a provider-neutral thinking level only; credentials
remain in Pi's auth storage and must never be written to a repository file.

Obtain request authentication with `ctx.modelRegistry.getApiKeyAndHeaders()`.
Preserve model and registry headers case-insensitively, then add only the
provider-native headers the selected API requires. Provider transports must:

- pass Pi's abort signal through fetch and streaming reads;
- surface bounded provider errors without leaking credentials;
- parse streaming data defensively and tolerate unknown event fields;
- treat result text, titles, and URLs as untrusted external input;
- deduplicate and validate sources before rendering them;
- bound both streaming updates and final output to Pi's tool limits.

Keep the Pi tool schema provider-neutral unless a control has portable meaning
across every supported API. A provider-backed tool that makes another request
with the current or configured model must preserve the selected execution
profile: use an explicit tool-specific thinking-level override when configured,
otherwise use `pi.getThinkingLevel()`, then map or clamp it through the target
model's metadata. Never force a lower reasoning level or response verbosity
merely to reduce search cost. Keep cost and latency tradeoffs under the user's
Pi model and thinking selection.

Use documented research-capable provider limits rather than lookup-only limits
for tools advertised for research. Bound transport errors, updates, retries,
and rendered output without starving the model's reasoning or provider-tool
loop. Continue resumable provider stop states such as Anthropic `pause_turn`
with the original content and a strict continuation bound. Reserve final-output
budget for citations so a long answer cannot truncate every source.

Treat versioned provider tools as behavior contracts, not date upgrades. Before
adopting a newer tool version, verify its default caller, compatibility, cost,
and streaming semantics against every supported model family; do not infer
support from model names alone.

Mock the provider network boundary in automated tests. Cover API-key and OAuth
paths when both are supported, completed and incremental citation events,
invalid configuration before fetch, cancellation, provider errors, and output
truncation. Real-provider acceptance uses the developer's existing Pi auth and
must never print, fixture, or commit credentials or responses containing them.

## Go

- Each extension owns an independent module under its package.
- Do not add a root Go module or workspace without an approved shared-code need.
- Keep `GOWORK=off` checks, race tests, module integrity, vulnerability checks, formatting, and coverage green.
- Use specific, explained `nolint` directives only when unavoidable.

## Repository hygiene

Every direct child of `packages/` is production and must remain independently
installable. A new package needs its manifest, README, changelog, license,
tests for executable code, and matching entries in `release-please-config.json` and
`.release-please-manifest.json`. Keep each existing production package
synchronized across those three release/version sources.

Use Conventional Commits for every commit and pull request title. Scope
package-owned changes so Release Please can attribute them, and preserve
validated commits with rebase-only merges. Root-only changes do not release a
package; package-local features, fixes, docs, dependencies, and chores do.

Release Please owns package changelog updates after a package is registered.
Its generated Markdown intentionally remains outside Prettier and markdownlint
because rewriting it in a release branch would be overwritten by the next
automation update. Review generated release notes for accuracy, but do not
hand-format them or weaken repository-wide Markdown rules to accommodate them.

Do not stage or commit credentials, local absolute paths, environment files,
generated artifacts, package archives, coverage, sessions, trust state, or
delegated-agent runtime files. GitHub Actions use least privilege and immutable
full-SHA action pins.

Keep the dependency release-age gate and low-frequency grouped update policy
intact. Routine major upgrades are manual. A security-driven age-gate exception
requires explicit review and pull-request documentation.

## Delivery efficiency

The root `npm run dev` launcher activates declared runtimes and reuses dependency
setup only while its lockfile and selector fingerprint matches. Worker and QA
may consume valid parent setup evidence after verifying inherited tools. Select
independent QA and formal review by risk; low-risk mechanical work needs direct
focused evidence, while material changes retain required independent evidence.
When both read-only lanes are required, freeze one diff and run them concurrently
when supported. QA owns executable gates and Reviewer does not rerun them. Root
`npm run check` uses bounded independent process concurrency; do not add a
composite check to its own command list. Reuse final verification only when the
exact tested tree, base `HEAD`, approved path set, command definitions, and setup
fingerprint match its attestation.
