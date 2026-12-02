# Netcode bench and playable evidence

Build the bench before tuning. A video can show an error, but cannot identify
clock bias, a bad predictor, stale data, or correction decay on its own.

## Drive production logic with virtual time

1. Run two clients and the server room in one process with one virtual truth
   clock. Drive the real game simulation, netcode, and room logic. Swap only
   clocks, transport delivery, and presentation output collection at their
   boundaries. Do not compare a replacement toy predictor with itself.
2. Give each client an offset and a drifting clock derived from truth. Run
   scripted or recorded inputs. Model the main thread independently of the
   network: frame interval, late sends, queued callbacks, and hitches. Record
   the pose the game actually presents, including corrections and visibility.
3. Use a seeded network schedule with delay, asymmetry, jitter, loss, bursts,
   stalls, and path outages. Preserve order on reliable channels. Model
   waiting behind retransmissions instead of making reliable control packets
   vanish. Allow unordered and droppable state where the real transport allows
   it. Run the same inputs and network traces for both rendering strategies.
4. Unit-test packing and version checks, malformed input rejection, timing,
   correction decay, stale motion, and path switching using fake time. Test the
   server for reconnect, conflicting sessions, and round handshakes as well as
   send/relay behavior. Include underflow and clock-resync cases.
   In server-authoritative mode, verify that peer traffic or loss never
   suppresses or replaces server corrections or authoritative remote snapshots.

## Run scenarios that separate likely failures

Use **20, 50, and 100 ms one-way** direct links. Include **1%** state loss,
Wi-Fi stalls and bursts, long-tail jitter, **50 ppm** clock drift, asymmetric
links, a peer outage and recovery, server-only delivery, main-thread hitches,
a **30 FPS** client with late sends, round start, and contact or shared-object
handoff. Add genre cases such as braking, abrupt reversals, and respawn. Include
an approved relay-path run when the target uses TURN. Record the seed, simulated
length, send rate, transport setup, and actual delay distribution. Use a quick
CI subset and a longer reproducible run for tuning, such as two virtual minutes.

Add a persistent **20 ms delay** between state capture and send, without
adding it to the timing probes. Compare the same sample with and without the
delay. At receipt, its mapped age must increase by 20 ms within the timing
budget, with no matching shift in estimated clock offset. Check this on the
peer path and the application-server relay. When comparing paths, evaluate
the same sample at the same render time. Repeat with clock skew and
asymmetric forward and reverse delays. Report offset and age error against
virtual truth. Set explicit error limits. If the mapping's estimated
uncertainty exceeds the budget, verify the receiver holds or resyncs.
Unseen asymmetry can still bias an estimate. Report that limit rather than
crediting smoothing with fixing it.

## Measure current-pose error and delay separately

At each truth time `t`, record the pose drawn by the receiving client. Compare
it against the owning simulation's pose at `t` for **both** predict-to-now and
buffered interpolation. For contested outcomes, log the authoritative result
separately. Record the requested presentation time, the time represented by
the chosen bracket, held sample, or capped forecast, and the latest useful
arrival, path, and visibility. Report the configured buffer and the realized
timeline delay (`t` minus the represented time). Correction blend can change
pose error without changing the chosen timeline.
A predicted pose can have near-zero timeline delay and still be wrong. For
buffered interpolation, also compare against truth at the delayed target
(`t - buffer delay`) to show interpolation residual without the intentional
lag. Label freezes, underruns, ghosts, and hidden frames so excluding them from
pose-error summaries cannot hide a bad run.

Output one row per scenario and strategy. Include:

- Along-track and lateral error (`p50`, `p95`, max), signed mean bias, and
  orientation error where it matters. Use the truth velocity as the travel
  direction and report stationary samples separately if that direction is
  undefined. Define the jump threshold in game units or entity lengths.
- Wobble (RMS of the high-frequency error above **2 Hz**), forward/backward
  reversals per minute, large jumps per minute, time beyond the prediction
  cap, and stale, hidden, and buffer-underrun fractions. Separate expected
  respawn/teleport discontinuities from unexpected snaps.
- Clock mapping bias and slew rate, and the server-versus-peer gap at the same
  snapshot or render time. Record local input-to-visible response separately
  from remote delay. Quantify the change in timing, predictor, staleness, and
  smoothing error rather than assigning every gap to packet latency.

Run ablations with one component made ideal at a time: exact RTT, true sender
clock, and true receiver clock. Use separate comparisons for perfect sample
times, prediction, and smoothing if needed. Do not assume influences add
linearly. Export diagnostic traces for plotting without live room identifiers
or secrets. Give the actual thresholds and outcomes, not just a video.

## Gate delivery with a game proof

- First tune the **50 ms one-way direct** baseline so `p95` same-time error is
  well under one entity length with no unexpected large jumps. Agree on the
  entity length and numerical guardrail for this game before declaring a
  pass. Show the measured trade-off if a different motion or fairness profile
  needs a different acceptance target. Avoid optimizing only one scenario.
- At each applicable stage, build and run focused tests, play against a local
  server with bots, and play through two real client instances. Exercise the
  lag simulator with a stress case such as **150 ms and 5% loss**. Record
  whether the injected delay is one-way or RTT. Test join, action, result or
  recovery, round start if applicable, and reconnect. Include real devices for
  target device or sleep behavior that simulated clients cannot establish.
- Keep a debug-only lag switch and an overlay for remote correction,
  prediction age, and jitter. Do not expose them as player controls in
  production. Fill the agreed room size with headless bots that join, load,
  ready, and play. Measure CPU, queue depth, and bandwidth on the server path
  and agreed peer modes. Report missing path, staging, or real-device proof.
- If authorized, play a real multiplayer round on staging before enabling the
  rolled-out flag. Passing the bench or opening a room does not prove a real
  round, and a local proof does not authorize deployment.
