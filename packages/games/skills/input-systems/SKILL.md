---
name: input-systems
description: Design or fix game actions, keyboard/gamepad/touch bindings, analog deadzones, buffered presses, and rebinding. Use for dropped taps, device switching, stick drift, or accessible controls. Not for platformer jump rules or menu focus.
license: Apache-2.0
---

# Input systems

Modified by `pi-games` from `awesome-gamedev-agent-skills`. See the package's
[third-party notices](../../THIRD_PARTY_NOTICES.md) for the pinned source.

Make one player action work through the whole input path before adding more
bindings. Start with a tap between simulation ticks. It must arrive once, be
visible in the game, and work after rebinding.

## Keep devices outside gameplay

1. Find raw device reads, target devices, existing bindings, action contexts,
   and the game or UI loop that consumes input. Preserve the engine's input
   mapper when it provides the needed behavior.
2. Name actions by intent (`move`, `look`, `interact`, `pause`). Resolve device
   bindings in one adapter. The simulation reads normalized actions, not key
   codes, device IDs, or DOM events. If Rust owns simulation, batch those
   actions across the Wasm boundary with the tick or command order.
3. Read held state or an analog value for continuous movement. Capture discrete
   transitions as events or buffer them at the frame-to-tick boundary. A press
   and release between ticks must not vanish because the key is now up. Ignore
   operating-system key repeat for one-shot actions.
4. Keep separate menu, gameplay, and rebind contexts. Only the active owner
   consumes an action. On pause, respawn, focus loss, or device disconnect,
   clear or release the appropriate pending and held actions. Releasing one
   binding must not clear an action still held by another active binding.

## Shape analog input

For a 2D stick `v`, let `m = length(v)`. Return zero for `m <= deadzone`.
Otherwise return `(v / m) * clamp((m - deadzone) / (1 - deadzone), 0, 1)^curve`.
Require `0 <= deadzone < 1`, `curve > 0`, and finite values. A radial deadzone
preserves direction. Per-axis deadzones create diagonal discontinuities. Keep
sensitivity separate from the curve. Normalize digital movement diagonals too.

On the web, poll gamepads and derive transitions from current and previous
samples. Do not apply the deadzone again if the existing engine adapter already
applies it. Ignore idle drift when choosing the last-used device for prompts.
Use layout-aware labels for keyboard prompts. Use generic position labels if
the game cannot identify a controller's actual glyph family.

## Buffer, rebind, and recover

- For an action that can fire after a short recovery, store the press in game
  time with an expiry. Start around 100–200 ms for a dodge or attack, then tune
  with play. Fire only when legal, consume once, and discard expired entries.
  Resolve competing actions in explicit priority order. Do not accumulate
  repeated actions unless the mechanic calls for a queue. Keep platformer jump
  eligibility and its grace windows in the jump controller.
- During rebind capture, suppress gameplay actions. Ignore releases, repeats,
  and axis noise. Keep bindings scoped by context and device type. For spatial
  keys such as movement, store the physical key (`KeyboardEvent.code` on the
  web), but display its local label. For character-based shortcuts, preserve
  the target's layout-specific policy.
- Detect conflicts within contexts that can overlap. Offer reject, swap, or
  cancel before saving. Restore defaults without trapping the player in the
  capture screen. Keep a set of usable cancel and navigation controls after
  any remap. Reapply saved bindings before gameplay starts.
- Route touch through the same actions. Use roomy targets and avoid required
  multi-touch chords. Where the mechanic permits, offer toggle/hold, remaps,
  sensitivity, inversion, and timing adjustments.

## Verify the action

Use the target test runner to hit deadzone edges, diagonals, a fast tap between
steps, an expired press, and a paused or disconnected device. Then play with each
target device: trigger the action, rebind it, switch devices, restart, and trigger
it again. Verify the prompt changes without stray actions. Report which devices
were tested. A simulated gamepad does not prove physical controller behavior.
