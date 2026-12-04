---
status: accepted
---

# Shape: Antigravity bridge

## Problem and evidence

David has a Google AI plan that includes the Antigravity CLI (`agy`). He wants
to use its models in Pi in the same two ways that `pi-claude-bridge` gives for
Claude: as a model that he selects in Pi, and as a tool that another parent
model can call.

The primary journey is: select an `antigravity/…` model in Pi, send a prompt,
and get a streamed answer in which the model uses Pi tools. The usage must come
from the normal plan quota.

Evidence from a spike on 2026-12-03 with `agy` 1.5.22 (scripts kept outside the
repository):

- `agy acp` accepted a client-supplied stdio MCP server in `session/new`,
  listed its tool, called it, and returned the tool result in its answer.
- `agy` sent `session/request_permission` to the client before the MCP tool
  call, with Allow and Deny options.
- `session/new` returned the model list for the account. `initialize`
  advertised `systemPrompt.append` and session `resume`, `load`, `list`, and
  `close`. It did not advertise a session fork.
- `agy -p "/usage" --output-format json` returned the quota buckets as data
  and used no tokens.
- One ACP prompt of about 24,900 tokens moved the Gemini weekly bucket from
  61.9079% to 61.9056% remaining and the five-hour bucket from 99.9910% to
  99.9819%. ACP use is metered against the same plan buckets as interactive
  use.

The Antigravity terms permit "running the unmodified Antigravity harness
through its supported interfaces", and name ACP wrapping, use as a tool or
subagent from another harness, headless mode, and MCP servers. They prohibit
"repurposing the Antigravity harness to act as a raw model proxy for an
external agent loop or inference backend" and use of its credentials outside
the official runtime. This pitch treats those sentences as design constraints.
It is our reading of the terms, not a ruling from Google.

## Proposed solution

Add one package, `packages/antigravity-bridge`
(`@mopeyjellyfish/pi-antigravity-bridge`), with one extension that registers
two surfaces. The package does not depend on `pi-claude-bridge`.

### `AskAgy` tool

A Pi tool that runs one `agy -p --output-format stream-json` process for each
call. `agy` runs its own loop with its own tools and returns the result.

- Parameters: `prompt`, optional `model`, and `mode` (`read` by default, or
  `full`). `read` uses the `agy` plan mode. The plan must prove that this mode
  prevents writes, or select a different supported restriction.
- The tool streams bounded progress, passes Pi's abort signal to the process,
  bounds final output to Pi's tool limits, and reports token usage.
- The tool is registered only when the session model is not an `antigravity`
  provider model.

### `antigravity` provider

A Pi provider whose models come from the `agy` model list, not from a
hard-coded list. Each Pi session owns at most one `agy acp` process. The
process starts on the first provider call and stops in `session_shutdown`.

- **Loop:** `agy` owns the agent loop, the system prompt, and the sign-in. Pi
  context (Pi system prompt and project instructions) is added through
  `systemPrompt.append` only.
- **Pi tools:** the extension exposes the active Pi tools to `agy` as one MCP
  server. When `agy` calls a tool, the provider ends the Pi assistant message
  with that tool call. Pi runs the tool, and the next provider call returns
  the result to the waiting MCP call.
- **Permissions:** the bridge allows permission requests for the Pi MCP
  server, because Pi owns those tools. It shows requests for `agy` built-in
  tools to the user through Pi. Without a UI, it denies them.
- **Built-in tools:** `agy` built-in tools stay on. The appended prompt tells
  the model to prefer host tools for file changes and commands. The bridge
  does not edit the user's `agy` settings. The README documents the supported
  `agy` deny rules for a user who wants Pi tools to be the only writers.
- **History:** when Pi history only grows, the bridge continues the live `agy`
  session. When Pi history diverges (fork, compaction, edited or aborted
  turns, or a switch from another provider), the bridge starts a new `agy`
  session and sends the Pi transcript as prompt context. It never writes
  `agy` conversation files.
- **Usage:** a `/agy-usage` command shows the quota buckets from
  `agy -p "/usage"`.

### Vertical slices

1. `AskAgy` returns an answer from a headless `agy` run, with streaming,
   cancellation, failure, and truncation behavior.
2. A selected `antigravity` model answers one text prompt over ACP, with
   streaming, cancellation, and process cleanup on shutdown and reload.
3. The model calls a Pi tool through MCP and uses its result. Permission
   requests follow the rule above.
4. A diverged Pi history starts a new `agy` session with the transcript as
   context.
5. `/agy-usage` shows the quota buckets.

Automated tests use a fake `agy` executable at the process boundary. Real
acceptance uses David's existing `agy` sign-in.

### Delivery

Two delivery units are recommended, because `AskAgy` has value without the
provider:

1. The package with `AskAgy`, its release metadata, and its entry in the root
   aggregate (slice 1).
2. The provider and `/agy-usage` (slices 2 to 5).

Planning confirms the grouping. The pitch and plan publish with delivery
unit 1 and need no separate review.

## Boundaries and no-gos

- No direct calls to Google model APIs. No reading, copying, or storing of
  `agy` credentials or tokens.
- No replacement or removal of the `agy` system prompt. No Pi-owned loop that
  uses `agy` for single completions.
- No writes to `agy` conversation or state files.
- No spoofed client identity to obtain models that `agy` does not offer to
  this client. The provider lists only what the session reports.
- No changes to the user's `agy` sign-in method, permission rules, or
  `useG1Credits` setting.
- No Go helper. The package is TypeScript only.
- No support for the Antigravity SDK, remote agents, or the browser agent.
- Acceptable cuts, in order: `/agy-usage`, the `model` parameter of `AskAgy`,
  and follow-up turns for `AskAgy` (not in scope now).
- Reshape triggers:
  - `agy` stops a waiting MCP tool call before a long Pi tool can finish, and
    no supported setting changes that limit.
  - The appended prompt cannot be supplied through a supported interface.
  - Google changes the terms or the ACP surface so that a constraint above
    cannot hold.

## Decision-changing research and risks

- **`pi-claude-bridge` session method is not reusable.** That bridge rebuilds
  the Claude Code session by writing session files. The same method here is
  outside the "unmodified harness" wording, so this pitch uses a new session
  with transcript context. The cost is more input tokens after each
  divergence.
- **Two tool sets.** With built-in tools on, `agy` can change files in its
  session directory without a permission request. Pi can route work to a
  different worktree after the session starts. The plan must give the rule
  that keeps the `agy` session directory equal to Pi's routed directory, and
  prove it.
- **MCP transport.** The spike used a stdio MCP server. An HTTP MCP server
  needs the `--process-per-session` flag. The plan selects the transport that
  lets the in-process extension answer tool calls.
- **Thinking level.** `agy` model IDs include the effort level, for example
  `gemini-4-neon-high`. The first version lists the IDs as `agy` reports
  them. A mapping from Pi's thinking level is a later decision.
- **Third-party models.** The ACP documentation says that third-party models
  are offered only to named clients. The provider can therefore show fewer
  models than `agy models`.
- **Credits.** The spike did not read the AI credits balance. The README must
  tell the user how to keep `useG1Credits` off.
- **Model list at startup.** `agy models` makes a network call. The extension
  factory must stay bounded, so the plan must define when the list is
  fetched and how it is cached.

## Review evidence

- **Applicability:** `not applicable`. The package has no Go source.
- **Fixed document:** `not applicable`.
- **Status:** `not applicable`.
- **Invalidation:** `not applicable`.

## Authority

The parent owns product and architecture decisions, synthesis, final diff
inspection, and verification. Approval of this pitch authorizes its bounded
commit on `feat/antigravity-bridge` and later pull-request publication with
the implementation delivery unit. On 2026-12-04 David also authorized merge
of the delivery-unit pull requests to `main` after checks and review pass. It
does not authorize release or changes to David's `agy` account or settings.

Real acceptance runs use David's `agy` sign-in and plan quota. Each run is
small, and the plan states the expected number of runs.

Execution mode: accept-all implementation (David's preference). It is not
implementation authority until whole-plan approval.

## Observable acceptance criteria

- **AC-001 — AskAgy answer:** From a parent model on another provider, a call
  to `AskAgy` returns the `agy` answer and token usage, and shows progress
  while it runs.
- **AC-002 — AskAgy cancellation and failure:** An abort stops the `agy`
  process. A missing `agy`, a missing sign-in, or a failed run gives a bounded
  error and no partial success result.
- **AC-003 — Model selection:** After the package loads, Pi lists
  `antigravity` models that match the `agy` model list, and a prompt to a
  selected model streams an answer.
- **AC-004 — Pi tool use:** With an `antigravity` model selected, the model
  calls a Pi tool, Pi shows and runs that tool call, and the answer uses the
  result.
- **AC-005 — Permission rule:** A request for an `agy` built-in tool is shown
  to the user in an interactive session and is denied in a non-interactive
  session. A request for a Pi tool is not shown a second time by the bridge.
- **AC-006 — History divergence:** After a Pi fork or compaction, the next
  answer shows knowledge of the retained Pi history, and the bridge did not
  write an `agy` conversation file.
- **AC-007 — Lifecycle:** After `session_shutdown` or `/reload`, no `agy acp`
  process from the old runtime remains, and the next prompt works.
- **AC-008 — Plan quota:** A real acceptance run shows the `/agy-usage`
  buckets before and after a provider prompt, and the Gemini buckets decrease.
- **AC-009 — Terms constraints:** The final diff contains no direct Google
  model API call, no credential read, no `agy` state-file write, and no
  system-prompt replacement.
- **AC-010 — Package contract:** The package passes manifest, release
  metadata, root aggregate, packed-install, and smoke checks, and
  `npm run check` passes.
