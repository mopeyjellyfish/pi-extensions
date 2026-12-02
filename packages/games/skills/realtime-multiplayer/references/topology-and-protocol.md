# Topology and protocol

Use this reference for genre fit, authority, transport, and wire pacing. Rate
and size values are starting points from the casual real-time profile. Measure
on the target platform before making them acceptance limits.

## Choose one authority for each outcome

- **Casual movement:** let each client simulate and respond to its own
  player immediately. Send the result without waiting for the server. The
  server retains accepted states, checks gross errors, and decides room state,
  scores, shared outcomes, and results. Peers predict only their local view of
  other players. Movement checks are a guardrail, not anti-cheat.
- **Shared objects:** give the server authority over balls, crates, NPCs,
  pickups, and doors by default. If a casual game needs host or nearby-player
  ownership on contact, let the server grant a handoff at an agreed tick with
  a new ownership epoch. Reject updates from the old owner after the change.
  Multiple clients may predict the object. Only one may commit its state.
- **Contacts and rounds:** consider local contact for racing or sports and
  pass-through for hangouts or co-op. Agree on a single authority if a contact
  affects both players or changes a shared outcome. Decide whether a room has
  a race, match, level, or persistent play. Use ready/start only where a round
  exists. A fast title can start at 60 Hz for simulation and state sends, while
  slower motion may work at 20–30 Hz. Measure them separately. Solver substeps,
  display callbacks, and network cadence are not the same clock.
- **Hits and fairness:** for games with hits and damage, the server validates
  against bounded history using its mapping of the shot time and the allowed
  view timeline. Measure the player's view delay, cap rewind, and use the
  same policy across players. Do not trust a client-claimed hit, time, target
  position, or unbounded offset. The server owns health, deaths, and score.
  If client-owned movement can compromise fairness or shared physics, choose
  authoritative simulation and reconcile local prediction. Local prediction
  can still feel responsive. Do not add rollback to ordinary casual movement
  without a reason.
- **Frame-exact play:** input delay and rollback are a separate design for
  fighting games and other frame-sensitive cases. Prove that save/restore and
  re-simulation agree on all supported targets. Gaffer's
  [Deterministic Lockstep](https://gafferongames.com/post/deterministic_lockstep/)
  describes the input-only bandwidth advantage and the cost of waiting for
  unavailable inputs. Lockstep is not rollback. Fixed `dt` alone does not prove
  deterministic replay.

## Separate pure logic from room and client code

Keep packet codecs, clock estimators, prediction, correction decay, and the
lag simulator independent of graphics, UI, sockets, and platform time. Pass in
clock readings and inputs. Use the same pure code in the client, room server,
and headless bench. Use the target's import boundary check or runner to prove
that the module loads without browser, renderer, or native engine services.

Keep authentication, rooms, round control, signalling, and relay in the
server. Keep local input and simulation glue, rendering, room UI, and session
state in the client. A shared netcode module does not mean that both sides
have equal authority.

## Start with the application-server path

1. Use an authenticated, reliable, ordered connection to the server for
   joins, ready/start, reconnect, results, and signalling. For client-owned
   movement, keep sending current state to the server for checks and fallback.
   For server-authoritative movement, send tick-indexed inputs to the server.
   Reconcile local prediction from server corrections and draw remote entities
   from server snapshots. Never suppress or replace either authoritative feed
   on account of peer receipt. On a reliable-only WebSocket/TCP path, coalesce
   only unsent replaceable snapshots and bound queues. Bytes already in the
   transport can block later data. Measure that path under stalls.
2. Use P2P state links only for presentation of client-owned movement. Use
   server signalling. The lower room slot initiates for each connection generation.
   For WebRTC, request unordered delivery with zero retransmissions on the
   state data channel. On a native datagram transport, use the platform's
   traversal and security support. Keep control on the server.
3. Distinguish the paths: direct peer, TURN-relayed peer, and application
   server relay. TURN carries the peer transport through a relay when the
   direct route fails. It still uses the peer data channel and is not the
   server's copy of game state. If neither peer route is available or healthy,
   stay on or return to the server path. Do not assume a relayed peer path is
   faster than the server. Measure availability, delay, and cost.
4. Suppress only the server's copy of client-owned presentation state, per
   recipient and sender, and only after recent usable receipt over the peer
   path. Keep server ingest active. Renew suppression while the alternate path
   remains healthy, and expire it if data stops. Resume relay promptly on
   outage. Deduplicate copies of the same client-owned sample and reject old
   connection generations. Do not apply this path-selection rule to server
   corrections or authoritative remote snapshots.

Record transport and platform constraints. Use secure transports and verify
memberships before signalling or relaying state. Direct peers can learn network
address information through connection setup. If the privacy model disallows
that, choose a server path or an approved relay-only peer configuration. TURN,
relay infrastructure, and public matchmaking are not implicit requirements.

## Define a paced, bounded wire format

- Schedule sends from the previous **due time**, not the last send time. Do
  not burst stale snapshots to pay back missed sends. Send the latest eligible
  state at a due opportunity and keep the cadence. Stamp when that state was
  sampled or committed, not when a later socket call happens.
- Start near **60 bytes of payload** for fast movement. Keep position at the
  project's useful full precision. Budget half-float velocities where range
  and error allow, acceleration for second-order prediction, and turn rate
  where it helps. Include a monotonic sample timestamp, sequence, and only the
  inputs, animation/audio flags, or other state remote clients need. Use one
  angle for 2D orientation. For 3D, a 32-bit smallest-three quaternion can use
  two bits for the omitted component index and ten for each retained value.
  Omit the largest-magnitude component, normalize sign, and reconstruct it
  from unit length. Validate range and decoded rotation error. Gaffer's
  [Snapshot Compression](https://gafferongames.com/post/snapshot_compression/)
  uses a different precision budget. Choose one for the target and measure
  encoded size, quantization error, and transport overhead.
- Define endianness, sizes, units, field ranges, sequence wrap and epochs. Use
  one wire-protocol version and bump it for wire changes. Exchange a separate
  simulation/rules version. Reject mismatches before play with an actionable
  `Update required` message. Use self-contained snapshots first. If a measured
  bandwidth need justifies delta encoding, use acknowledged baselines and a
  recovery path when the receiver loses access to the base state.
- Bind state to the sender's authenticated slot and current epoch. Reject
  malformed, non-finite, out-of-range, stale, or inapplicable data. For a
  casual movement check, start near **1.5× the send rate** with allowance for
  bursts. Flag gross overspeed or displacement greater than about **2×** top
  speed multiplied by the bounded arrival gap, plus measured slack. Bunched
  packets and server-authorized respawns need explicit handling. Do not treat
  this loose envelope as evidence that movement is fair.

Use Gaffer's [State Synchronization](https://gafferongames.com/post/state_synchronization/)
for a contrasting approach when both sides advance a physics replica. It
motivates measuring the velocity and angular-velocity fields, how frequently
entities update, and quantization if decoded state feeds back into simulation.
It does not imply persisting smoothed render poses as gameplay state.
