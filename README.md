# Pi extensions

This repository contains independently installable extensions and skills for
the [Pi coding agent](https://github.com/earendil-works/pi). The private root
package is David's complete compatible personal Pi profile: it loads every
local production extension and skill except optional `pi-lsp`.

> [!WARNING]
> Pi extensions run with your user permissions. Skills can direct an agent to
> run commands. Read the source before installing an untrusted package.

## Personal profile

Install David's complete repository profile:

```sh
pi install git:github.com/mopeyjellyfish/pi-extensions
```

It loads:

- Pi's native tools and native compaction;
- [`pi-hashline`](packages/hashline/README.md), which augments `read` with
  anchored `[PATH#TAG]` headers, replaces `edit` syntax with fail-closed
  Hashline patches, and keeps `write` for new files and whole-file replacement;
- [`playwright_browser`](packages/playwright-cleanup/README.md), a session-owned
  browser tool backed by the pinned Playwright CLI;
- the [`question`](packages/question/README.md) extension;
- the [`status-line`](packages/status-line/README.md) Powerlevel10k-style prompt;
- the [`todo`](packages/todo/README.md) extension for parent progress visibility;
- the [`web-search`](packages/web-search/README.md) extension for provider-backed web research;
- the `pi-frontend-developer` extension, with its `image_generation` tool; 10
  focused skills—`design-documentation`, `frontend-design`,
  `frontend-development`, `image-generation`, `interface-craft`,
  `interface-design`, `react-best-practices`, `react-native-skills`,
  `react-view-transitions`, and `visual-validation`; `/design` for routing
  frontend interface requests; and
  `/generate-image`, which requires explicit human consent before provider
  privacy exposure, subscription quota use, or credential use;
- the [`worktrunk`](packages/worktrunk/README.md) extension and skill for isolated worktrees;
- `pi-simple-english`, including its pragmatic ASD-STE100 writing guidance;
- complete `pi-go` skills for Go programming and delivery;
- [`pi-typescript`](packages/typescript/README.md), with five progressive-disclosure skills for JavaScript-native TypeScript implementation, library design, testing, review, and incremental modernization;
- [`pi-games`](packages/games/README.md), with the `game-development` triage entry,
  game art direction, Three.js environment art, gameplay VFX, other game
  specialists, optional analysis helpers, and `/add-multiplayer` for real-time online play;
- [`pi-rust`](packages/rust/README.md), with independently installable Rust
  WebAssembly guidance under `MIT AND BSD-3-Clause`;
- [`pi-grafana-skills`](packages/grafana-skills/README.md), which redistributes
  Grafana's official `grafana-oss`, `dashboarding`, and `promql` skills;
- [`pi-trailer-production`](packages/trailer-production/README.md), with one
  approval-gated skill and `/trailer` prompt for local-first, original trailer
  production from brief through editable source, renders, and audiovisual QA;
- `commit` and `git-rebase-base` for safe Git delivery and local stack topology;
- `github-cli`, `open-pr`, and `triage` for repository-aware GitHub operations, approved pull-request delivery, and review-feedback processing;
- pinned [`pi-claude-bridge`](https://github.com/elidickinson/pi-claude-bridge) `0.8.0`, using Claude Code subscription quota as a Pi provider;
- pinned [`pi-subagents`](https://github.com/nicobailon/pi-subagents) `0.50.0`, including its extension and prompt templates;
- `/shape` for an accepted pitch;
- `/plan` for ordered vertical slices;
- complete [Engineering](packages/engineering/README.md) skills and prompts,
  including `/just-do-it`, `/implement <ticket URL or key>`, `/next-issue`,
  `/debug`, `/improve`, code review, TDD, and design;
- complete [Productivity](packages/productivity/README.md) skills and prompts,
  including `writing-for-agents`, `/wait-what`, and `/ask-david` for
  recommendation-first routing through the public Pi package suite, followed by
  source-backed usage help in a transparent David-flavoured voice.

Go-targeted work requires one substantive specification review at the
implementation-ready plan boundary. Review a pitch early only when consequential
Go design decisions must be committed before planning. Do not repeat unchanged
evidence. Go source, modules, CLIs, or Go-specific guidance/routing activate this
rule, not unrelated toolchain evidence. Reviewer keeps distinct fixed-document
specification and fixed-diff code modes.

Engineering routes Go source, modules, Go CLIs, and Go-specific work through
installed `go`, adding `cobra-viper` only for commands, flags, or CLI
configuration; toolchain evidence alone does not activate either. Worker loads only evidence-selected methods from installed names or portable
supplied skill references. Fixed-diff Go review applies target-repository instructions
and module contracts before installed Go standards and `references/go.md`, and
reports only practical findings that do not duplicate current tool output.

`/implement`, `/code-review`, and `/improve` automatically route substantial
TypeScript or TSX through the installed `typescript` method. They add
`typescript-library` for reusable package exports, declarations, ESM boundaries,
public types, dependency-type exposure, or compatibility promises;
`typescript-testing` for TypeScript runtime, boundary, type-level, or asynchronous
test work; `typescript-review` for fixed-diff review; and `typescript-modernize`
for legacy cleanup or migration. Target-repository rules remain first. Worker and Reviewer keep minimal common selections. Their `skillPath` lists
remain discovery candidates, and handoffs supply evidence-selected names or
portable resolved references for fresh children. Independent
installations record an unavailable companion and use bounded direct-parent
target-repository TypeScript standards without claiming it loaded.

Game creation and game development resolve installed `game-development` before
implementation. It selects only task-supported specialists and passes their
resolved paths to the fresh Worker, not a full catalog. Resolve `rust-wasm` for
Rust-to-Wasm work, an explicit request for that boundary, or the CPU-heavy
design case below. A browser game or third-party `.wasm` file alone does not
select it. Non-game Rust Wasm work uses the Rust skill directly. The two
packages have no hard dependency on each other; missing companions use a
reported, bounded target-repository fallback. See the game README for manual
selection examples and optional helper prerequisites.
For new unconstrained web games, prefer Three.js for 3D and for 2.5D where
depth, lighting, or perspective contributes to play. For sprite, tilemap, or
conventional 2D, prefer a 2D framework or Canvas. Use Blender where the assets
warrant it. A stated greenfield CPU-heavy simulation requirement selects
`rust-wasm` before `.rs` files exist. Use standalone `bevy_ecs` only when
entity interactions justify it, not full Bevy or a replacement renderer.
Preserve existing stacks and lightweight JavaScript loops.
Visual identity, Three.js world dressing, and event effects use separate
methods. Use `game-playtesting` to observe an unfamiliar human's first session.
See the [game art and effects selection guide](packages/games/README.md#game-art-and-effects).

`/code-review [target] [--deep] [--comment] [--fix]` pins one local or
pull-request diff. The ordinary route is one integrated fresh fixed-diff review
under available configured reviewer/parent contracts, without an Astra-only
command stop. Only explicit `--deep` selects an Astra-high parent, five parallel
fresh Sol-medium Reviewer lenses, and one fresh Sol-low Utility scorer. Both
routes retain validated findings at confidence 80 or higher using the
0/25/50/75/100 rubric. Children cannot write, run QA gates, or fan out. Independent
installs report unavailable capabilities and honest bounded fallback evidence.

By default, the result stays in Pi. `--comment` previews and authorizes one
eligible, head-pinned GitHub `COMMENT` review with changed-line inline comments,
or one short no-issues conversation comment. `--fix` reconstructs the exact
reviewed tree in an isolated worktree and routes one local-only Worker. It uses
GPT-6.2 Sol at high effort for all repairs, with xhigh preapproved for difficult
work. Combined flags repair locally and defer all comments. Prompt guidance
cannot technically enforce these model, tool, read-only, and mutation limits, so
the workflow reports unavailable controls and verifies the final boundary.

The configured Git agent composes the focused Git and GitHub skills. Given a
worktree, branch, authority, intent, and evidence, it derives atomic units and
messages, stages, commits, pushes, and creates or updates the pull request. It
returns after bounded structured verification; it does not watch CI or run
long-lived commands.

The lifecycle is parent-led and routes work by impact and uncertainty.
`/just-do-it` fixes a small, bounded problem during active work when the outcome,
local cause, and objective check are clear. It remains a direct-parent route:
the parent verifies, commits, and pushes the fix without independent review.
Normal non-trivial implementation uses the configured Worker. If Worker is
unavailable, the direct parent may implement and reports that fallback. Clear
standalone work implements now. Coordinated clear work plans first. Uncertain,
hard-to-reverse, or risky work Shapes then plans.

Delivery starts with the primary user journey, observable result, and shortest
runnable proof. Necessary supporting work follows that outcome, not speculative
compatibility for unused greenfield code. Scope updates replace or defer earlier
scope explicitly. One writer executes a serial delivery unit's named slices
without per-slice handshakes. Routine in-scope diagnosis, repair, and safe recovery
need no new permission. Single-unit work needs no forecast or topology ceremony.

The private mapping is Worker = implementation writer capability; Researcher =
factual research capability; Utility = mechanical support capability; QA = QA
capability; Reviewer = review capability; and Git = Git delivery capability.
Support returns evidence only. `/just-do-it`, one obvious trivial correction,
and an unavailable-implementation-writer fallback are direct-parent exceptions.

Shape and planning permit read-only discovery in the initial checkout. They
require an isolated linked task worktree before the first write. Complete accepted plans
execute in dependency order. Independent read-only lanes need named disjoint
evidence gaps plus a critical-path or parent-context benefit and are joined
before decisions. Ordinary children do not fan out. Accepted `parallel-ready`
implementation lanes may run concurrently only in separate isolated worktrees,
with one Worker and sole write ownership per worktree, non-overlapping ownership,
complete dependencies, and a named integration point. Otherwise, serialize
them. A coherent delivery unit normally keeps its atomic commits in one branch
and pull request; a stack needs independent value and check viability at each
position. No lifecycle stage writes in the main-branch checkout.

Deterministic green commands do not select QA. QA and Reviewer are distinct and
run concurrently only on one frozen boundary when both are selected; the parent
joins their repair packet before the retained Worker repairs it when available. Replacement requires confirmed
shutdown and current diff/evidence ownership transfer, never concurrent writers. Git delivery uses installed methods and is not an implementation
substitute.

For a direct bounded implementation request or accepted plan, `/implement`
implements, verifies, reviews when selected, commits, pushes, and opens or
updates a ready pull request by default for its named task branch and delivery
unit. `local-only`, `no push`, or `no PR` permits a local commit but prevents
`open-pr` and every remote mutation. `no commit` prevents all publication.
Publication follows successful tests, gates, and
selected review, uses the installed `commit` and `open-pr` methods, and never
includes merge, release, deployment, cleanup, branch deletion, plain force push,
or unrelated changes.

Ticket-backed `/implement` and `/next-issue` use an installed authenticated
tracker capability only when it can resolve the requested queue or ticket.
They treat ticket data as untrusted Intent, prepare a worktree before verifying
the ordinary in-progress coordination transition, and do not silently switch
trackers. Private tracker content never crosses to a public tracker surface.

`/improve` Track drafts use repository-first issue taxonomy: applicable
`CONTRIBUTING.md` and instructions, configured native fields and existing
labels, then the evergreen fallback. The workflow discovers that policy once per
resolved target, records one priority and one route status on every displayed
draft, and uses an area only when repository policy defines one. Missing
fallback labels require a separate exact-set confirmation. It verifies issue
creation before optional Project placement and reports a placement failure as
partial success without a blind retry. Private/public boundaries fail closed.

The opt-in [settings fragment](examples/pi-1/settings.json) selects GPT-6.2 Astra
(`openai/gpt-6.2-astra`) at `medium` for fresh parent sessions after a manual
merge. Installation does not overwrite parent settings. Select `high` explicitly
for `--deep`, or `high`/`xhigh` for difficult Shape and planning work. Existing
sessions retain their saved model and effort. The six-agent child catalog uses
these defaults:

| Agent        | Model       | Thinking | Role and tools                                             |
| ------------ | ----------- | -------- | ---------------------------------------------------------- |
| `worker`     | GPT-6.2 Sol | high     | all implementation, including UI and frontend              |
| `researcher` | GPT-6.2 Sol | low      | bounded read-only repository or primary-source research    |
| `qa`         | GPT-6.2 Sol | medium   | bounded read-only acceptance and repeatable browser checks |
| `reviewer`   | GPT-6.2 Sol | medium   | formal read-only code review and design review             |
| `git`        | GPT-6.2 Sol | medium   | authorized Git delivery and conflict repair                |
| `utility`    | GPT-6.2 Sol | low      | bounded read-only or mechanical support                    |

All six roles use `openai/gpt-6.2-sol`. **Worker uses `high` for all
implementation**, including small UI fixes, styling, components, client state,
frontend data wiring, accessibility, frontend tests, non-frontend code, and mixed
tasks. Worker `high` and `xhigh` are preapproved for any implementation. For
difficult tasks, the parent may select
`model: "openai/gpt-6.2-sol:xhigh"` without another approval. This uses the
same `worker` and keeps one writer; it does not add another agent. Researcher
and Utility use `low` for latency. QA remains a separate Sol-medium role.
Required review runs in a fresh Sol-medium Reviewer context, regardless of the
main chat's model.

Implementation selects assurance by risk. Mechanical, documentation, and
reversible metadata work uses direct focused verification and parent diff
inspection. Exact green-path non-browser commands run deterministically without
a model QA launch. Material behavior, lifecycle, state, concurrency, provider,
dependency, cross-boundary, security, migration, or irreversible work selects
the applicable QA and formal review lanes. When both lanes are required, the
parent freezes one diff, gives QA and Reviewer its identifier, and launches the
read-only lanes concurrently when the host supports it. QA owns named executable
gates; Reviewer does not rerun them. The parent joins findings into one repair
packet before a retained Worker repair.

QA checks explicit acceptance criteria with Sol medium. Difficult diagnosis,
subjective visual judgment, and unclear criteria return to the parent for
assessment or an explicitly approved model override, not an automatic model
change.

Every initial child starts with fresh context and has no model fallback. Shape and
planning remain the selected parent's responsibility for product and
architecture judgment, approval, slice design, and synthesis. They may use at
most one bounded Researcher handoff for a named evidence gap. Worker uses Sol high
for every implementation task, with xhigh preapproved for difficult tasks. Other
model or effort overrides require a justified `question` and explicit human
approval; difficulty or a failed command never selects an unapproved escalation
automatically. Ambiguous routing also uses `question`.

For chat, authenticate the `openai` provider through Pi's `/login` using its
supported ChatGPT subscription or API-key flow. Do not substitute `openai-codex`
for this chat profile. The optional `image_generation` tool separately requires
Pi's existing `openai-codex` subscription OAuth; it does not accept Platform API
keys. See [image generation](packages/frontend-developer/README.md#image-generation).
Claude Code must also be signed in when you use the bridge.

The pinned Pi 1.0.3 bundled catalog does not include these 6.2 models. Its native
catalog refresh also returns an older catalog for that client version; do not
assume `npm exec -- pi update --models` makes them available. Pi 1.7 lists both
models in its current catalog. Check the host you will actually run:

```sh
pi --version
pi --list-models gpt-6.2
# Check the repository-pinned host separately:
npm exec -- pi --list-models gpt-6.2
```

To keep Pi 1.0.3, manually merge the two verified chat model entries from the
[current OpenAI catalog](https://pi.dev/api/models/providers/openai) into
`~/.pi/agent/models.json` at `providers.openai.models`. Use `models`, not
`modelOverrides`: the latter cannot add an unknown model ID. Keep the exact
`gpt-6.2-astra` and `gpt-6.2-sol` IDs, `openai-responses` API, base URL, reasoning,
thinking-level map, input limits, token limits, pricing, and compatibility
metadata from that catalog. Preserve existing entries and `openai` authentication;
do not create an `openai-codex` alias, add credentials to this file, or guess
metadata. This is an opt-in local catalog configuration, not an installed file or
dependency upgrade. The pinned host can load these entries and select Astra at
medium, but discovery does not prove live inference or support for newer provider
features. Validate authentication and a real request separately before use.

Confirm that both models appear under `openai` before starting work. Pi can
select another available model when a saved default is unavailable, so verify
the active parent. An explicit selection is
`pi --provider openai --model gpt-6.2-astra --thinking medium`.

The following alternative `claude-bridge` parent belongs in
`~/.pi/agent/settings.json` and cannot call `AskClaude`:

```json
{
  "defaultProvider": "claude-bridge",
  "defaultModel": "claude-fable-5",
  "defaultThinkingLevel": "medium"
}
```

Configure the bridge in `~/.pi/agent/claude-bridge.json` only when you use it:

```json
{
  "askClaude": {
    "enabled": true,
    "defaultMode": "read",
    "defaultIsolated": true,
    "allowFullMode": false
  }
}
```

`AskClaude` is available only to a non-`claude-bridge` parent. Use it only when
Claude Code authentication and provider access are available and source
disclosure is permitted. Calls use `mode: "read"` and `isolated: true`. Use
`claude-fable-5-1` at `medium` for intent, taste, and planning perspective. This
per-call adviser selection does not change the pinned `pi-claude-bridge` 0.8.0
provider default. Keep the normal provider default on `claude-fable-5`. Use
`claude-opus-5` at `high` only for a distinct rigorous challenge, particularly
when Astra authored the work and a different model's perspective would help.
AskClaude is optional, not a routine second review. Do not send the same question
to both profiles or duplicate the formal Sol Reviewer. Any workflow-specific
independent-review budget still applies. An applicable
mandatory Go specification review takes precedence, so skip the Opus planning
challenge when that review consumes the budget. Advice is evidence only; the
parent keeps architecture, synthesis, approval, and verification authority. If
`AskClaude` is unavailable because of authentication, provider, parent, or
disclosure limits, continue with the direct parent and state that no advice was
obtained.

Hide pi-subagents built-ins in the pinned pi-subagents **Pi settings** object
at `~/.pi/agent/settings.json` (not its extension config file):

```json
{
  "subagents": {
    "disableBuiltins": true
  }
}
```

A `subagents.defaultModel` is unnecessary: pinned pi-subagents gives each
explicit agent frontmatter model precedence. Worker `high` and `xhigh` selections
are preapproved for any implementation. Other per-run model or effort overrides
require a justified `question` and explicit human approval. Keep these bounded
extension controls in
`~/.pi/agent/extensions/subagent/config.json`:

```json
{
  "toolDescriptionMode": "compact",
  "asyncByDefault": false,
  "forceTopLevelAsync": false,
  "maxSubagentDepth": 1,
  "globalConcurrencyLimit": 3,
  "parallel": {
    "maxTasks": 4,
    "concurrency": 3
  },
  "scheduledRuns": {
    "enabled": false
  }
}
```

The aggregate supplies six packaged roles: Worker, Researcher, Utility, QA,
Reviewer, and Git. Additional user agents remain available. The versioned
[settings fragment](examples/pi-1/settings.json) selects the fresh-parent defaults
and disables only `pi-subagents` built-in roles. Manually merge the fields you
want into `~/.pi/agent/settings.json`; do not replace existing settings, package
entries, or unrelated preferences. An existing per-model `modelThinkingLevels`
entry or scoped-model setting can take precedence over the default effort or
model; inspect these if a fresh session does not use Astra at medium. Manually merge the
[subagent configuration](examples/pi-1/subagent-config.json) into
`~/.pi/agent/extensions/subagent/config.json`.

Run the opt-in, read-only doctor after setup:

```sh
npm run profile:doctor
npm run profile:doctor -- examples/pi-1/settings.json examples/pi-1/subagent-config.json
```

Two optional paths select configuration files to inspect. Defaults honor
`PI_CODING_AGENT_DIR`. On-disk effective role discovery uses the current directory
and configured user/project sources from pinned pi-subagents, not those optional
configuration examples. It reports stale role model/thinking and source shadowing
with the actual source, file, model, effort, and remediation. A stale
`~/.agents/worker.md` can shadow the packaged Worker. Rename or update that file
intentionally, then reload or restart Pi. Non-conflicting additional user agents
remain allowed. JSON diagnostics include the file and diagnostic path. Errors
exit 1. Source-only shadowing is a recommendation. The doctor is read-only: it
never rewrites user files or sets the parent model. It does not attest to
authentication, launch-time overrides, model availability, or the already-running
session's loaded resources. The private adapter uses pinned internal discovery
code and must be checked when pi-subagents changes.

We evaluated
[`pi-subagents-lite`](https://github.com/AlexParamonov/pi-subagents-lite) for
this workflow. Its smaller parent tool schema may reduce orchestration context,
but replacing the pinned runtime now would remove contracts used by this
profile: retained-Worker resume, structured usage telemetry, acceptance gates,
and the status RPC consumed by the status line. Those capabilities support
progress-bounded repair and concurrent read-only assurance. Keep the current
runtime and measure representative end-to-end runs before considering a
smaller tool description; schema size alone does not reduce implementation,
repair, or repository-check work.

Pinned `pi-subagents` 0.50.0 is affected by
[issue #1207](https://github.com/nicobailon/pi-subagents/issues/1207). Remove
`contact_supervisor` from every explicit agent `tools` list. The default bridge
adds `contact_supervisor` at runtime when a supervisor target exists, preserving
coordination without triggering the strict-allowlist regression. Recheck this
workaround when the pinned dependency changes.

Merge settings you intentionally keep. Installation never changes user or
project settings. The root profile loads complete Engineering and Productivity
resources, including `/improve`, code review and design methods, and Git
conflict support. Independent package installs do not automatically provide
companion extensions, agents, or tools; use their documented direct-parent
fallbacks and install requirements.

For Git delivery, use a normal push for unchanged history. Only after a rebase,
verify the expected remote state and use an explicit `--force-with-lease` on the
current safe non-default, non-protected branch; never use plain force.

Update or remove the profile with:

```sh
pi update --extension git:github.com/mopeyjellyfish/pi-extensions
pi remove git:github.com/mopeyjellyfish/pi-extensions
```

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

## Why the profile is complete

This is David's personal profile, so it deliberately loads every compatible
local production extension and skill. `pi-lsp` remains optional because Pi
hard-fails when it and Hashline both register `write` and `edit`. The root
validator prevents a future compatible local extension or skill from being
omitted silently while keeping prompt entries explicit. Each package remains
independently installable for target repositories that need only a specific
capability.

OpenAI's [GPT-5.6 guidance](https://developers.openai.com/api/docs/guides/latest-model)
also recommends comparing representative workloads when choosing model and
reasoning settings.

### Consolidate an existing user installation

After this profile update is available on the default branch, make it the only
user-installed Pi package:

```sh
pi update --extension git:github.com/mopeyjellyfish/pi-extensions
pi remove npm:context-mode
pi remove npm:pi-claude-bridge
pi remove npm:pi-subagents
pi list --no-approve
```

The final list should contain only
`git:github.com/mopeyjellyfish/pi-extensions`. Pi's package commands do not
remove resources installed outside that package list. Inspect the standard user
configuration and remove these remaining baseline overrides when present:

- the `context-mode` server in `~/.pi/agent/mcp.json`;
- `~/.pi/agent/extensions/rtk.ts`, while retaining the RTK binary if explicit
  use is still useful;
- unrelated keys in `~/.pi/agent/extensions/subagent/config.json`; retain the
  conservative profile above unless a measured task needs different behavior;
- unrelated keys in the `subagents` block in `~/.pi/agent/settings.json`;
  retain `"disableBuiltins": true` while this exact six-agent catalog is
  intended, and remove the whole block only when pi-subagents built-ins should
  return.

The root profile pins the external `pi-claude-bridge`, `pi-subagents`, and
`@playwright/cli` dependencies. Local Grafana skills resolve directly from the
`packages/grafana-skills` workspace package.

`playwright_browser` resolves the profile's local CLI and safely owns and
cleans up each browser session. The Playwright browser binary is downloaded
separately when it is first needed; run
`npx playwright-cli install-browser chromium` from a trusted workspace if it
is not already present. Do not add context-mode, RTK, FFF, or Ponytail as root
dependencies without repeatable task-level evidence. A host-managed integration
that is inactive outside its host, such as Herdr's agent-state bridge, can
remain outside the profile because its installer owns its lifecycle. This
repository does not edit user-level Pi settings.

## Optional packages

Every directory under `packages/` remains independently installable. Add one
when the task needs its capability. `pi-hashline` adapts Hashline from
[Oh My Pi](https://github.com/can1357/oh-my-pi) by Can Bölük under the MIT
license.

| Package                                                          | Add when you need                                                                          |
| ---------------------------------------------------------------- | ------------------------------------------------------------------------------------------ |
| [`pi-frontend-developer`](packages/frontend-developer/README.md) | Deliberate frontend design, implementation, visual validation, or image evidence.          |
| [`pi-engineering`](packages/engineering/README.md)               | Focused TDD, debugging, design, domain, or review skills beyond `implement`.               |
| [`pi-feature-flow`](packages/feature-flow/README.md)             | Shape and planning without the root profile.                                               |
| [`pi-games`](packages/games/README.md)                           | Selective game development, gameplay and Three.js methods, assets, audio, and diagnostics. |
| [`pi-git-conventions`](packages/git-conventions/README.md)       | Git delivery skills without the root profile.                                              |
| [`pi-github`](packages/github/README.md)                         | GitHub CLI workflows without the root profile.                                             |
| [`pi-go`](packages/go/README.md)                                 | Idiomatic Go programming guidance.                                                         |
| [`pi-grafana-skills`](packages/grafana-skills/README.md)         | Grafana OSS administration, dashboard authoring, and PromQL guidance.                      |
| [`pi-hashline`](packages/hashline/README.md)                     | Anchored reads and fail-closed Hashline edits without the root profile.                    |
| [`pi-lsp`](packages/lsp/README.md)                               | Semantic navigation, diagnostics, or refactoring for a supported language server.          |
| [`pi-playwright-cleanup`](packages/playwright-cleanup/README.md) | Ownership and cleanup of browser sessions.                                                 |
| [`pi-productivity`](packages/productivity/README.md)             | Clearer agent instructions.                                                                |
| [`pi-question`](packages/question/README.md)                     | Structured questions without the root profile.                                             |
| [`pi-rust`](packages/rust/README.md)                             | Rust WebAssembly targets, host integration, WASI, errors, and size optimization.           |
| [`pi-simple-english`](packages/simple-english/README.md)         | Pragmatic ASD-STE100 writing guidance.                                                     |
| [`pi-status-line`](packages/status-line/README.md)               | Powerlevel10k-style status without the root profile.                                       |
| [`pi-todo`](packages/todo/README.md)                             | A small session task list.                                                                 |
| [`pi-web-search`](packages/web-search/README.md)                 | Provider-backed web research without the root profile.                                     |
| [`pi-worktrunk`](packages/worktrunk/README.md)                   | Worktree routing without the root profile.                                                 |

The enabled Worktrunk resources need [Worktrunk](https://worktrunk.dev)
installed separately. The GitHub workflow skills need an authenticated
[GitHub CLI](https://cli.github.com/). Planned stack delivery requires the
`github/gh-stack` CLI extension; install it before use with
`gh extension install github/gh-stack`. The Pi package does not install these
external tools, and `open-pr` stops rather than falling back to ad hoc PR
creation for a planned stack.

To install one package from a checkout:

```sh
git clone https://github.com/mopeyjellyfish/pi-extensions.git
cd pi-extensions
pi install "$(pwd)/packages/lsp"
```

Replace `lsp` with the package directory you need. Pi retains the checkout path,
so keep it in place. Use `-l` for a project-local installation.

## Development

Use the development launcher to activate the declared runtimes and reuse setup
while its lockfile and runtime-selector fingerprint remains unchanged:

```sh
npm run dev
```

For manual commands, use the versions in `.nvmrc` and `.gvmrc`, then install
dependencies:

```sh
nvm use
source "$HOME/.gvm/scripts/gvm"
source .gvmrc
npm ci --ignore-scripts
```

Run the full check before opening a pull request:

```sh
npm run check
```

Start a deterministic Pi session for the minimal root profile with:

```sh
npm exec -- pi \
  --no-extensions \
  --no-skills \
  --no-prompt-templates \
  --no-themes \
  -e .
```

Use `-e packages/<name>` instead to load one independent package. Run `/reload`
while Pi is idle after changing TypeScript, skills, prompts, or manifests.
Restart after dependency or startup-option changes.

## Repository layout and release

Each direct child of `packages/` is a production package with its own manifest,
README, changelog, license, resources, and tests. The private root profile is
never published.

Release Please creates package tags and GitHub Releases. It does not publish to
npm. Read the [package contract](packages/README.md),
[authoring guide](docs/authoring.md), [architecture guide](docs/architecture.md),
and [contribution guide](CONTRIBUTING.md) before changing a package or release.

## License

[MIT](LICENSE)
