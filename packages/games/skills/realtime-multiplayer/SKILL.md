---
name: realtime-multiplayer
description: Plan, implement, or diagnose small-room real-time online games with responsive local movement, remote prediction, transport fallback, measurable netcode, and reconnectable rounds. Use for live rooms, synchronization, or remote player lag and jitter. Not for turn-based games, local-only multiplayer, or large persistent worlds.
license: MIT
---

# Real-time multiplayer

Start with two players joining by code or invite link and taking one observable
action together. Preserve the game's stack and local responsiveness. Aim for no
added network wait for local movement in the casual design, not zero latency or
perfect agreement between screens. Measure what remote players actually see.

## Map the game before changing it

Read the target's instructions, game loop, physics, input, state model, tests,
UI, identity, and deployment boundaries. Write a short plan with:

- Player entity, shared objects, state owners, fairness needs, and outcomes the
  server must decide. Name the visible action two players will prove first.
- Simulation, send, and render rates. Name the wire state, its time domain,
  prediction policy, available transports, and relay or hosting constraints.
- Room size, contact policy, round and end conditions, reconnect behavior, and
  what does not apply. Ask only about decisions that change the design.
- The first local proof, measurable budgets, and later staging and rollout
  gates. Separate implementation permission from hosting, deployment, and data
  collection permission.

Use responsive local movement and bounded predict-to-now for casual games
with momentum. If motion is erratic, compare against a measured delay buffer.
If competitive fairness or tight shared physics changes the authority model,
resolve that choice before implementation. For frame-exact fighting games,
consider input delay and rollback only with proven cross-target replay. Do not
stretch this design to turn-based games or MMO-scale simulation.

## Read the references in the order needed

| Need                                                                  | Reference                                                        |
| --------------------------------------------------------------------- | ---------------------------------------------------------------- |
| Genre, authority, transport, framing, pacing, and validation          | [Topology and protocol](references/topology-and-protocol.md)     |
| Clock sync, restamping, prediction, buffering, and displayed contacts | [Timing and presentation](references/timing-and-presentation.md) |
| Seeded network scenarios, metrics, comparison, and acceptance         | [Netcode bench](references/netcode-bench.md)                     |
| Room lifecycle, rounds, draining deploys, and telemetry               | [Rooms and operations](references/rooms-and-operations.md)       |

## Deliver one playable slice first

1. Put wire encoding, clock mapping, prediction, correction decay, and lag
   simulation in testable netcode with fake time and seeded inputs. Keep
   rendering, UI, and sockets out of that module.
2. Add a local server room with membership, reliable control, state relay
   with restamping, and the minimum round flow. Drive the real modules in the
   headless bench and record a baseline before tuning.
3. Connect the playable client and prove join → act → observe → recover or
   finish on two clients through the server path. Add direct links and relay
   fallback only when needed. Verify transition gaps and reconnects.
4. Add draining and a rollout flag in later approved work. Deploy, use external
   services, or send telemetry only with separate authorization. If the target
   workflow requires approval before implementation, obtain it first. Report
   evidence from tests, bots, and two clients with induced lag and loss. Name
   what remains unverified.
