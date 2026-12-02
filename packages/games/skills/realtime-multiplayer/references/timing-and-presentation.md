# Timing and presentation

Keep clock error, packet staleness, prediction error, and display correction
separable. Measure them before changing the predictor.

## Map time before drawing remote entities

1. Use monotonic clocks for elapsed time. Warm up client-to-server clock sync
   with pings every **250 ms** for about **16 samples**, then every **2 s**.
   Favor the lowest round-trip time (RTT) samples. Do not guess exact one-way
   latency from half the RTT on an asymmetric link. Slew small offset changes.
   Step the estimate on first sync or confirmed discontinuity, then reset
   prediction and interpolation history. Show a syncing state rather than a
   remote transform until the time mapping is usable.
2. Stamp the sample at its own simulation or frame time. Record actual send,
   receive, and callback processing times separately where available. A
   main-thread hitch between sampling and send must not make old data appear
   new. Keep room countdowns on a mapped server clock.
3. Estimate the clock mapping from independent timing probes, never from
   `arrival time - state sample time`. Time spent waiting to send state is
   part of sample age, not clock offset. Use a four-timestamp exchange: probe
   send and reply receipt on the initiator, and probe receipt and reply send
   on the responder. Estimate responder-minus-initiator offset as the midpoint
   of `responder receipt - initiator send` and `responder send - initiator receipt`.
   Favor low-RTT probes after accounting for responder processing time. Use
   about **15 s** of recent samples to track drift and about **1 min** of probe
   history as a low-RTT baseline. Asymmetry can bias the estimate even at low
   RTT. Track uncertainty under asymmetric delay and clock skew. Slew small
   changes by only **a few ms per s**. Reset on a confirmed discontinuity, not
   a jitter spike. Do not use a mapping for prediction or failover if its
   uncertainty exceeds the timing budget.
4. Preserve the original sample timestamp, sender epoch, and sequence on
   both paths. For client-owned state through the server, map the original
   sample into server time using the probe-based mapping and include that
   mapped sample time. The receiver converts it from server time once. For
   direct or TURN receipt, map the original sample with the independent peer
   timing exchanges. For server-authored state, map its original server tick
   or sample stamp directly. Age is render time minus the mapped sample time.
   It includes any time the snapshot waited to be sent or relayed. Never use
   arrival or forward time as capture time. Check the two paths at the same
   render time in the [pre-send delay bench](netcode-bench.md#run-scenarios-that-separate-likely-failures).

## Start with predict-to-now for momentum

Evaluate usable state at the current render time. From the freshest valid
sample, advance position and orientation by its mapped age, with bounded
velocity, acceleration, and turn rate. For a time inside the buffer, use the
surrounding samples. Try Hermite positions where reliable endpoint velocities
help and use shortest-path orientation interpolation. Avoid overshoot at
contact and never interpolate across teleports or room epochs. Vehicles,
ships, and other momentum-driven entities are better candidates for longer
prediction than characters that reverse instantly.

- Cap the second-order forecast near **300 ms** initially, shorter for
  erratic movers. After the cap, continue with constant velocity and turn rate
  only for a bounded interval, for example up to about **1 s** of total
  forecast. Avoid freezing a fast entity at the first missed packet. Make it
  translucent and remove local collision after about **500 ms** without fresh
  arrivals. Hide it after about **2 s** without fresh arrivals. Use elapsed
  time since the last useful arrival for those visibility thresholds, not
  sender time or arrival of a duplicate. Reset on valid recovery.
- On a correction, rebase the old drawn pose against the new prediction at
  the **same render time**. Draw predicted pose plus the resulting position
  offset. Apply an equivalent rotation offset. Decay the offset with elapsed
  time, starting around a **0.15 s time constant**. This smooths corrections
  without continuously chasing a smoothed target. Snap on respawn, explicit
  teleport, or a correction beyond the agreed teleport threshold. Do not feed
  visual offsets back into simulation or the authoritative history.
- For client-owned presentation with both peer and server relay paths, prefer
  the path carrying newer valid state, not the one whose packet most recently
  arrived. When both paths work, require roughly **30 ms of sample time** ahead
  to switch. During an outage, keep the last valid peer sample until server
  fallback provides newer data. Do not insist on the full margin once the old
  path is unhealthy. Use the sequence to avoid switching between copies of
  the same snapshot. Verify that failover does not regress time.

Use [State Synchronization](https://gafferongames.com/post/state_synchronization/)
for background on extrapolation, jitter, and correction offsets. Its
simulated replicas differ from this profile's lightweight remote prediction.
A smooth result does not establish exact agreement about contacts or finish
order.

## Compare a deliberate buffer where prediction may be worse

Start with present-time prediction for casual, momentum-driven play. For
erratic or contact-heavy motion, or when jitter defeats the predictor, measure
buffered snapshot interpolation on exactly the same traces. It deliberately
draws at `now - buffer delay` so two samples can bracket that time. More buffer
can reduce corrections and underruns at the cost of later visible motion.
Choose delay based on snapshot spacing and measured jitter/loss rather than a
universal 100 ms buffer. Gaffer's
[Snapshot Interpolation](https://gafferongames.com/post/snapshot_interpolation/)
shows this trade-off with non-linear rigid-body motion. Its measurements are
not a ready-made delay budget for this game.

For both modes, compare each drawn pose with ground truth at the **same true
render time**. Separately report the age of the timeline chosen for drawing,
including any intentional buffer. For the buffered variant, also report
the residual pose error against truth at its delayed target. Low error against
past truth does not establish that the pose is close to the current one. Do
not reuse local simulation render interpolation as a substitute for this
network policy. Use installed `physics-tuning` for local fixed-step details
when needed. See the [bench](netcode-bench.md) for the comparison protocol.

## Make displayed contact legible without making it authoritative

Use the drawn transform for any local contact preview or collision against a
remote visual proxy. Do not show contact on an invisible collider. If a player
just appeared or was corrected by more than about one entity width, make the
proxy non-collidable for about **400 ms**. Keep respawns ghosted or invulnerable
until clear. If collisions are disabled, show pass-through consistently.

Local ghosting and proxy contact affect presentation and approved local
interaction, not score, damage, server-authorized contact, or results. Keep
server-side spawn protection and validation explicit. If server hit validation
uses the rendered-view timeline, account for its accepted prediction or
buffer policy when deciding what historical sample to query. Do not rewind
again by a generic RTT estimate on top of a measured view delay. Use capped,
server-controlled history and make confirmed outcomes distinguishable from
local previews. If the design needs consistent competitive contact, use a
single authority and prove the correction behavior with two clients.
