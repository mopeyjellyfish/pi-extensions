# Antigravity bridge

`AskAgy` delegates one task from Pi to Google's Antigravity CLI (`agy`). The CLI
runs its own agent and tools in the Pi session directory. Pi shows progress and
returns the final answer. The tool details include the conversation ID, status,
duration, token usage, and any actions the CLI reports as denied.

## Install

Install the Antigravity CLI, make sure `agy` is on `PATH`, and sign in with the
CLI before you use the tool. Then install the Pi package:

```sh
pi install npm:@mopeyjellyfish/pi-antigravity-bridge
```

To try the package from a checkout of this repository, run
`pi -e ./packages/antigravity-bridge` from the repository root.

To use a specific CLI executable, set `PI_ANTIGRAVITY_AGY_PATH` to its absolute
path before you start Pi. If you do not set it, the bridge finds `agy` on `PATH`.

## Use `AskAgy`

- `prompt` (required): Give the subagent one self-contained task.
- `model` (optional): Choose an Antigravity model ID. Omit it to use the CLI default.
- `mode` (optional): Use `read` (default) to inspect and plan, or `full` to allow edits.

`read` uses `agy --mode plan`. It prevents writes to the workspace. The CLI can
write a plan artifact in its own state directory and ask for approval in its
answer. `full` uses `agy --mode accept-edits` and can write workspace files. Use
it only when the user authorizes edits. The CLI can deny shell commands in a
headless run because no one can approve them. `AskAgy` reports denied actions in
the answer. It does not skip permission checks.

On POSIX systems, cancellation and session shutdown stop `agy` and descendants
in its process group. The bridge also stops remaining group members when `agy`
exits. On Windows, the bridge can stop only `agy` itself. Subprocesses can keep
running there.

The tool reports failures as errors, not partial answers. It does not send CLI
diagnostics from standard error to the parent model. For full diagnostics, run
the same `agy -p` command in a terminal. An answer can be truncated to Pi's
tool-output limit. A single CLI record above 8 MiB stops the run instead.

When the CLI reports token counts, `AskAgy` includes them in the answer and tool
details. If the counts agree with the reported total, Pi also counts them as tool
usage, separate from the parent model. The bridge does not report a per-token cost.

## Quota and terms

Calls count against your Antigravity plan quota. To prevent overage use of
Google AI credits, keep `useG1Credits` set to `false` in your Antigravity
settings. The bridge does not change this setting.

Our reading of Google's Antigravity terms is that they permit running the
unmodified Antigravity harness through supported interfaces, including headless
use as a subagent. Read the terms yourself before you rely on this. The bridge does
not read Antigravity credentials, call Google model APIs directly, or use the
CLI as a raw model proxy. Antigravity owns sign-in, permissions, and the agent
loop.
