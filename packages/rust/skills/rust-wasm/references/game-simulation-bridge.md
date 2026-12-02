# Browser game simulation snapshots

Use this reference only for a game that has selected Rust/Wasm simulation.
Keep the browser in charge of input, scheduling, and presentation. Keep the
simulation in charge of the game state. A JavaScript loop can remain the
right choice at the target load. Check comparable behavior and actual costs
before replacing it.

## Define the contract before exposing memory

- Assign inputs to simulation ticks. Queue edges such as press and release
  separately from held state. Deliver one ordered batch and a fixed step
  count per browser update instead of one export call per entity.
- Accumulate time in the browser and advance with a fixed tick duration. Cap
  catch-up and document what excess time is dropped. For a local game that
  pauses while hidden, clear the accumulator and reset the time origin on
  resume. Handle stale input and clear interpolation history. Do not apply
  that policy to a network timeline without its own resync rules.
- Publish one packed snapshot pair after each batch that advances the
  simulation. Use a versioned descriptor with `previous` and `current`
  entries. Each entry describes its own tick, count, and data locations or
  owned buffers. Rust retains the last two adjacent tick states. A batch that
  advances from tick 7 to 10 publishes ticks 9 and 10, not 7 and 10. A frame
  with zero ticks keeps the existing pair. Update only the browser's
  interpolation fraction when history is valid. On initialization or reset,
  publish the new current state with no previous state until a new tick
  produces an adjacent pair.
- Choose fields for rendering, not a mirror of the ECS. For example, each
  state has a `u32` ID array and an `f32` array with `[x, y, heading]` records.
  Include generation or equivalent identity when IDs can be recycled.
  Document units, stride, and ordering. Interpolate matched identities only.
  Use the current pose for new identities or discontinuities. Never blend
  across reset, despawn, or reused storage.

## Choose copy or borrow based on evidence

Start with a bulk copy into browser-owned reusable buffers if it meets the
budget. It makes ownership and history clear. Inspect the generated binding
for hidden allocations and copies. If copying is measured as a bottleneck,
expose a read-only-by-contract view over storage Rust owns. JavaScript typed
arrays do not enforce read-only access, so keep the view inside the adapter.
Treat each borrow as valid only for synchronous consumption before an export,
callback, or await that may mutate the data. Do not store it on an object that
Three.js uploads later. Copy into a renderer-owned buffer in that case.

Example for a single-threaded bridge: on a frame with one or more ticks,
call `stepBatch` once. Make it the last mutating export before reading the
pair descriptor. On a zero-tick frame, skip `stepBatch` and read the same
published pair through the non-mutating accessor. For each state descriptor,
use its own `count` and the byte offsets `idsPtr` and `posesPtr` to build a
`Uint32Array` of length `count` and a `Float32Array` of length `count * 3`
over the instance's current `memory.buffer`. Verify the layout version, both
states' counts, alignment, and bounds. If `previous` is present, require
`previous.tick + 1 === current.tick`. If absent, use only `current`.

Re-read the pair descriptor and buffer after mutations. Memory growth can
replace the buffer, and Rust can move either state's storage without a
buffer change. Never cache a view keyed only by buffer identity. Copy data
that outlives the synchronous borrow into browser-owned storage before the
next mutation. Concurrent readers need a separate synchronization contract.

## Prove parity before timing

Replay one seed and tick-indexed input stream through the JavaScript baseline
and the release Rust/Wasm build. Fix counts, tick duration, camera, and renderer
settings. Compare state and event order at checkpoints. Set a justified float
tolerance for poses and check invariant outcomes exactly. Compare by stable
ID rather than incidental ECS iteration order. Verify that a multi-tick frame
publishes the final two adjacent ticks and that a zero-tick frame keeps both
unchanged. Cover entity insertion, removal, and reset. Force storage
reallocation and Wasm memory growth in the browser test, and check that the
next snapshot pair still renders correctly. Hide and resume the tab. Verify
that no unbounded catch-up or interpolation jump occurs under the declared policy.

Record cold time to control (including glue and Wasm initialization), fixed-step
simulation, snapshot packing/copying, renderer update/submission, and median
and p95 frame intervals over repeated normal and stress runs. Record counts,
settings, browser, device, warm-up, and sample size. Do not combine simulation
and transfer into a claimed simulation gain. A smaller simulation time with
larger transfer or startup cost may not improve the playable result.
