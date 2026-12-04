---
status: accepted
---

# Plan: Antigravity bridge

Source of intent: the accepted pitch in
[`pitch.md`](./pitch.md). Its boundaries, no-gos, and reshape triggers apply to
every slice.

## Review evidence

- **Applicability:** `not applicable`. The package has no Go source.
- **Fixed document:** `not applicable`.
- **Status:** `not applicable`.
- **Invalidation:** `not applicable`.

The optional planning adviser was not used. The parent is a `claude-bridge`
model, so repository instructions do not permit `AskClaude` here.

## Outcome and shortest proof

David selects an `antigravity/…` model in Pi, sends a prompt, and gets a
streamed answer in which the model uses Pi tools. A parent model on another
provider can call `AskAgy`. Usage comes from the normal `agy` plan quota.

The shortest proof is slice 001: one real `AskAgy` call from the pinned Pi
that returns an `agy` answer. The shortest proof for the provider is slice
002: one real text prompt to a selected `antigravity` model.

Decisions that this plan adds to the pitch:

- **No new runtime dependencies.** ACP and MCP are newline-delimited JSON-RPC.
  The package has one small line codec for both. The spike did both protocols
  without a library.
- **MCP transport:** stdio relay. `session/new` names a relay script that the
  package ships. `agy` starts the relay. The relay connects to a local socket
  that the extension owns, in a private temporary directory, with a random
  token in its environment. No TCP port is opened. Windows named-pipe support
  is not verified in this plan.
- **Model list:** the provider uses `refreshModels` to get the list from
  `agy`, with the abort signal. The extension factory starts no process.
- **Tool round trip:** one Pi tool call for each assistant message. More
  calls that arrive while one is open wait in a queue.
- **Built-in tool activity:** `agy` built-in tool calls appear in the
  thinking content of the assistant message as a title and status.
- **Session directory:** the `agy` session directory is the Pi session
  directory (`ctx.cwd`). Slice 003 first checks for a supported per-process
  method (a custom agent through `--agent`, or per-session permission rules)
  that stops built-in write and command tools without a change to the user's
  `agy` settings. If one exists, the bridge uses it by default. If none
  exists, the appended prompt directs the model to host tools, and the README
  documents the user-owned deny rules.
- **Cost:** provider messages report token counts from `agy` and a cost of
  zero, because use is plan quota and not billed per token.
- **`AskAgy` availability:** registered by default. From slice 005 it is not
  active when the session model is an `antigravity` model.
- **`AskAgy` modes:** `full` uses the `agy` accept-edits mode. No surface
  uses `--dangerously-skip-permissions`.

Real acceptance runs use David's `agy` sign-in. Forecast: at most 5 headless
runs for delivery unit 1 and at most 15 provider prompts for delivery unit 2.
Each run is a short prompt.

## Execution mode

Accept-all implementation, as David selected. Approval of this whole plan
confirms accept-all authority for this named plan only. It does not authorize
release, deployment, destructive cleanup, or unrelated work.

Merge is a separate authority: on 2026-12-04 David instructed that this work
ships to `main`. The parent merges each delivery-unit pull request with a
rebase merge only after required checks pass and review findings are closed.

## Delivery topology (multiple units only)

| Delivery unit | Topology | Stack position | Branch                      | Pull request base         | Dependencies | Checks                                                                   | Ownership                                                      | Integration point | CI fan-out | Cascade cost                                      |
| ------------- | -------- | -------------- | --------------------------- | ------------------------- | ------------ | ------------------------------------------------------------------------ | -------------------------------------------------------------- | ----------------- | ---------- | ------------------------------------------------- |
| 1             | stack    | 1/2            | `feat/antigravity-bridge`   | `main`                    | none         | focused tests, `npm run smoke:source`, `npm run check`, `security:check` | worktree `pi-extensions.feat-antigravity-bridge`, one Worker   | `main`            | 1          | a repair after unit 2 starts rebases unit 2       |
| 2             | stack    | 2/2            | `feat/antigravity-provider` | `feat/antigravity-bridge` | unit 1       | focused tests, `npm run smoke:source`, `npm run check`                   | a new worktree from the unit 1 branch, one Worker after unit 1 | `main`            | 1          | none after unit 1 merges; then the base is `main` |

The pitch and this plan publish with delivery unit 1. The split has merge
value: `AskAgy` can ship if the provider meets a reshape trigger.

## Critical path, dependencies, and lanes (multiple units only)

The path is serial: 001, then 002, 003, 004, 005. There are no parallel
lanes. There are two pull requests and one integration point (`main`). The
expensive gate is `npm run check`, run one time for each delivery unit after
its final edit, and again after a review repair.

Invalidation map:

- A change in `src/jsonrpc.ts` or the fake `agy` fixture invalidates the
  focused tests of every slice that is done.
- A change to the package manifest or root manifest invalidates
  `npm run smoke:source` and `npm run check`.
- A change to provider session logic invalidates the real acceptance evidence
  of slices 002 to 004.
- A review repair in unit 1 after unit 2 starts requires a rebase of unit 2
  and its focused tests.

Setup evidence for the unit 1 worktree: `npm ci --ignore-scripts` completed
on 2026-12-04. Note for every child: on this machine a `mise` Node comes
before the `nvm` Node on `PATH`, so `nvm use` alone does not select the
`.nvmrc` version. Verify `node -v` against `.nvmrc` before the first test.

## [ ] 001 — `AskAgy` returns a headless `agy` answer

### Outcome and requirement trace

A parent model calls `AskAgy` and gets the `agy` answer, progress, and token
usage. Abort, missing binary, missing sign-in, and failed runs give bounded
errors. Trace: AC-001, AC-002, AC-009, AC-010.

### Seam and files

Public seam: the extension factory and the registered `AskAgy` tool.

- `packages/antigravity-bridge/package.json`, `tsconfig.json`, `README.md`,
  `CHANGELOG.md`, `LICENSE`
- `packages/antigravity-bridge/src/index.ts` (factory and registration)
- `packages/antigravity-bridge/src/ask-agy.ts` (process run and event parse)
- `packages/antigravity-bridge/src/jsonrpc.ts` is not needed yet; the NDJSON
  line reader that this slice adds must be reusable by slice 002
- `packages/antigravity-bridge/test/` with a fake `agy` executable fixture
- `release-please-config.json`, `.release-please-manifest.json`, root
  `package.json` (`pi.extensions` entry and workspace lockfile), and the
  extension list in `AGENTS.md`

### Dependencies

None.

### Execution lane and ownership

`serial`. One Worker in the unit 1 worktree.

### Red proof

A test that loads the factory with a fake `agy` on `PATH`, calls the
`AskAgy` tool, and expects the fake answer and usage. It fails because the
package does not exist.

### Green proof and checks

- Focused tests with the fake `agy`: answer and usage, streamed progress,
  abort stops the child process, missing binary, `authentication required`
  on standard error, non-success status, malformed NDJSON lines, and output
  truncation to Pi's limits.
- Real proof by the parent: `agy` plan mode with a prompt that asks for a
  file write, to show that `read` prevents writes. If plan mode does not
  prevent writes and no other supported restriction does, stop and report to
  David.
- Real proof by the parent: one `AskAgy` call from the pinned Pi with only
  this package loaded.
- `npm --workspace @mopeyjellyfish/pi-antigravity-bridge test`,
  `npm run smoke:source`, `npm run check`, `npm run security:check`.

### Atomic commit and pull request

Commit: `feat(pi-antigravity-bridge): add AskAgy tool`. Delivery unit 1, pull
request base `main`, stack position 1/2. One fixed-diff Reviewer pass runs
before publication.

### Done when

The checks pass on the final tree, both real proofs are recorded, review
findings are closed, and the pull request is open through `open-pr`.

## [ ] 002 — A selected `antigravity` model answers a text prompt

### Outcome and requirement trace

Pi lists `antigravity` models from `agy`. A prompt to a selected model
streams an answer. Abort and shutdown stop the `agy acp` process. Trace:
AC-003, AC-007, AC-009.

### Seam and files

Public seam: `pi.registerProvider("antigravity", …)` with `streamSimple` and
`refreshModels`, and the `session_shutdown` handler.

- `src/jsonrpc.ts` (line codec, request and response matching)
- `src/acp-client.ts` (`initialize`, `session/new`, `session/prompt`,
  `session/cancel`, update events)
- `src/provider.ts` (assistant message stream, usage, errors)
- `src/models.ts` (model list from `agy`)
- `test/` with a fake `agy acp` fixture

### Dependencies

Slice 001.

### Execution lane and ownership

`serial`. One Worker in the unit 2 worktree, created from the unit 1 branch.

### Red proof

A test that registers the provider with a fake `agy acp`, runs one stream
call, and expects `start`, text deltas, and `done` with usage. It fails
because the provider is not registered.

### Green proof and checks

- Focused tests: ordinary and empty text, thinking content, usage with zero
  cost, abort gives an aborted result and sends `session/cancel`, process
  exit mid-turn gives an error result, `Authentication required` gives a
  bounded error, malformed lines, Unicode split across chunks, model list
  refresh and its cancellation, and no process after `session_shutdown`.
- The stream honors `options.onPayload`, `options.onResponse`, and
  `options.onProviderStreamEvent` where they apply to a process transport.
- Real proof by the parent: `pi --list-models` shows `antigravity` models,
  and one prompt streams an answer.

### Atomic commit and pull request

Commit: `feat(pi-antigravity-bridge): add antigravity provider`. Starts
delivery unit 2, pull request base `feat/antigravity-bridge`, stack position
2/2.

### Done when

The focused tests pass and the real proof is recorded.

## [ ] 003 — The model calls a Pi tool through MCP

### Outcome and requirement trace

The model calls a Pi tool, Pi shows and runs it, and the answer uses the
result. Permission requests follow the pitch rule. Trace: AC-004, AC-005,
AC-009.

### Seam and files

Public seam: tool-call and tool-result content in the provider stream.

- `src/mcp-relay.ts` (stdio process that `agy` starts; forwards to the
  extension socket)
- `src/mcp-host.ts` (socket server, `tools/list` from the current Pi tools,
  waiting `tools/call` entries)
- `src/provider.ts` (tool-call message end, result delivery, queue)
- `src/permissions.ts` (allow Pi server requests; ask or deny built-in
  requests)
- `README.md` (built-in tools and deny rules)

### Dependencies

Slice 002.

### Execution lane and ownership

`serial`. Same Worker and worktree as 002.

### Red proof

A test in which the fake `agy acp` calls a relay tool mid-turn. It expects an
assistant message that ends with one tool call, and after a tool result, a
second message with the final text. It fails because no MCP server is
supplied.

### Green proof and checks

- First step, before code: the Worker records which supported per-process
  method, if any, restricts `agy` built-in write and command tools. The
  default follows the decision in "Outcome and shortest proof".
- Focused tests: tool schema list matches the Pi tools in the context, one
  call for each message, queued second call, tool error result, image or
  non-text result reduced to supported content, abort while a call waits,
  relay with a wrong token is refused, permission request for a Pi tool is
  allowed without UI, permission request for a built-in tool asks through
  the UI and is denied without a UI, and socket and temporary directory
  removal on shutdown.
- A timing test with the real `agy`: a Pi tool that takes 3 minutes still
  returns its result. A failure here is a pitch reshape trigger.
- Real proof by the parent: a prompt that makes the model call a Pi tool.

### Atomic commit and pull request

Commit: `feat(pi-antigravity-bridge): expose Pi tools to antigravity models`.
Delivery unit 2.

### Done when

The focused tests pass, the timing result is recorded, and the real proof is
recorded.

## [ ] 004 — A diverged Pi history starts a new `agy` session

### Outcome and requirement trace

After a fork, compaction, edited or aborted turn, or a switch from another
provider, the next answer shows knowledge of the retained Pi history. The
bridge writes no `agy` conversation file. Trace: AC-006, AC-009.

### Seam and files

Public seam: provider behavior across successive stream calls.

- `src/session-sync.ts` (record of the Pi messages that the `agy` session has
  seen; continue or restart decision; transcript text)
- `src/provider.ts`

### Dependencies

Slice 003.

### Execution lane and ownership

`serial`. Same Worker and worktree.

### Red proof

A test that sends two stream calls where the second context drops a message
that the first contained. It expects a second `session/new` and a prompt that
contains the retained transcript. It fails because the provider continues the
old session.

### Green proof and checks

- Focused tests: append-only history continues the session, a changed
  earlier message restarts it, a first call with prior messages from another
  provider sends a transcript, a new system prompt goes through
  `systemPrompt.append`, an oversized transcript is bounded with a stated
  truncation marker, and the old session is closed.
- Real proof by the parent: a fork or compaction in Pi, then a question about
  earlier content.

### Atomic commit and pull request

Commit: `feat(pi-antigravity-bridge): restart agy session when history diverges`.
Delivery unit 2.

### Done when

The focused tests pass and the real proof is recorded.

## [ ] 005 — `/agy-usage` and `AskAgy` gating

### Outcome and requirement trace

`/agy-usage` shows the quota buckets. `AskAgy` is not active when the session
model is an `antigravity` model. Trace: AC-001, AC-008, AC-010.

### Seam and files

Public seam: the `/agy-usage` command and tool activation on model change.

- `src/usage.ts`, `src/index.ts`, `README.md`

### Dependencies

Slice 002.

### Execution lane and ownership

`serial`. Same Worker and worktree.

### Red proof

A test that runs the command with a fake `agy` that returns usage JSON and
expects a notification with each bucket and reset time. It fails because the
command is not registered.

### Green proof and checks

- Focused tests: bucket rendering, failed or malformed usage output,
  non-interactive behavior, and `AskAgy` activation for each provider case.
- Real proof by the parent for AC-008: `/agy-usage` before and after a
  provider prompt, with a lower Gemini bucket after.
- Final gates for delivery unit 2: package tests, `npm run smoke:source`,
  `npm run check`, and the manual `/reload` acceptance steps from the
  repository instructions for AC-007.
- One fixed-diff Reviewer pass on the frozen unit 2 diff. QA runs on the same
  frozen diff only if a real acceptance step needs diagnosis.

### Atomic commit and pull request

Commit: `feat(pi-antigravity-bridge): add agy usage command`. Completes
delivery unit 2. Publication through `open-pr` with `gh stack`.

### Done when

All acceptance criteria have recorded evidence, the checks pass on the final
tree, review findings are closed, and both pull requests are merged to
`main` by rebase.
