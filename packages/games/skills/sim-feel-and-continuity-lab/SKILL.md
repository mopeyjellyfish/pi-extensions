---
name: sim-feel-and-continuity-lab
description: "Enforces C1-continuous gameplay physics, kinematic solver integrity, sim-vs-cosmetic rig separation, velocity-feedforward chase cameras, live ?tune=1 parameter loops, and automated tick-trace auditing (`scripts/audit_sim_trace.py`). Use whenever implementing or debugging vehicle handling, character controllers, rigid/soft-body solvers, gameplay assists, or follow cameras in any engine."
---

# Simulation Feel & Continuity Lab

Resolve `$SKILL_DIR` from this installed skill's location. Apply these methods
to the selected controller or solver; preserve the target engine's contracts.
Do not add a runtime tuning UI or rewrite a physics engine when a smaller
accepted change and deterministic trace provide the required proof.

Coding agents cannot "feel" controller latency, micro-teleports, or boolean force snaps by reading source code. A simulation can pass unit tests while feeling buggy, twitchy, or weightless to a human player. This skill enforces mathematical continuity rules and provides a generic CLI tick-trace auditor (`scripts/audit_sim_trace.py`) to catch discontinuities numerically.

---

## The 5 Iron Laws of Gameplay Simulation Continuity

### 1. Zero Kinematic Position Teleports (`pos +=` Ban)

Never resolve gameplay contacts, wall scrapes, ground clamping, or separation constraints by mutating world position directly (`pos += normal * penetration`) without updating velocity or marking an explicit respawn frame.

- **Why:** Direct position projection teleports the actor across screen space in 1 tick (`16.7 ms`), breaking motion vectors, camera velocity trackers, and contact friction.
- **Pattern:** Resolve contacts via Baumgarte velocity bias or XPBD sub-stepping where velocity is derived consistently (`|p_t - p_{t-1} - 0.5 * (v_t + v_{t-1}) * dt| <= eps_pos`), and cap maximum depenetration velocity (`v_depen <= 4.0 m/s`).

### 2. $C^1$-Continuous Envelopes on Every Force, Torque & Assist

Never gate a force, torque, drag multiplier, yaw damper, gravity scale, or traction boost behind a raw `if (metric > threshold)` boolean switch!

- **Why:** A boolean threshold creates a $C^0$ step jump in acceleration (`jerk -> infinity`), felt immediately by the player as an artificial "rail" kicking in or snapping off, and frequently causes limit-cycle state hunting across the threshold.
- **Pattern:** Blend every gameplay assist and regime transition through `smoothstep(edge0, edge1, metric)` or a slew-rate filter (`current += clamp(target - current, -maxRate * dt, +maxRate * dt)`), with explicit hysteresis when discrete state labels are needed for UI/audio.

### 3. Strict Separation of Simulation Rig vs Cosmetic Rig

Visual juice (body pitch/roll exaggeration, landing squash-and-stretch, hitstop, visual recoil, camera shake) must **never** feed back into simulation transforms or physics query origins.

- **Bug:** Applying cosmetic roll/pitch or squash to the physics body's transform rotates ground-probe raycasts, suspension mounts, or weapon origins, injecting positive-feedback oscillation into the solver!
- **Pattern:** Keep `SimPose` (authoritative rigid/character state) strictly isolated from `CosmeticOffset` (visual-only child node in the scene graph).

### 4. Velocity Feedforward in Follow & Chase Cameras

A naive exponential position lerp `camPos += (idealPos - camPos) * (1 - exp(-k * dt))` lags behind a target moving at speed $v$ by a steady-state distance error of:
$$e_{\text{ss}} = \frac{v}{k}$$
At high speeds, this stretches the target toward the screen edge or shrinks its apparent size just when the action peaks, and surges forward violently on sudden deceleration!

- **Pattern:** Track relative offset in a target-anchored or velocity-feedforward frame (`predTarget = targetPos + targetVel * leadTime`, critically damped spring-damper with bounded max lag distance `<= maxLagMeters`), and resolve environment occlusion via **sphere-cast / multi-ray clearance** (`hitPoint + hitNormal * radius`), never a zero-margin single ray to camera center.

### 5. Zero-Rebuild Live `?tune=1` Parameter Loop

Never tune physics, handling, or camera feel by editing magic literals in compiled code and rebuilding.

- Expose a serializable `TuningConfig` struct/JSON at runtime (`?tune=1` overlay or hot-reloaded JSON) with live sliders, A/B preset switching, JSON export back to source defaults, and a 1-key **Dump Tick Trace** button that writes the last `N` simulation ticks for `audit_sim_trace.py`.

---

## Automated Tick-Trace Verification (`scripts/audit_sim_trace.py`)

Before signing off on any controller, vehicle, projectile, or camera change, dump a deterministic simulation trace (`JSON`, `JSONL`, or `CSV` — `>= 300` ticks covering launch, hard turn/maneuver, obstacle contact, and recovery) and run:

```bash
python3 "$SKILL_DIR/scripts/audit_sim_trace.py" \
  trace.json --dt 0.0166667 --json
```

### Accepted Trace Schema (Engine-Agnostic)

Either a JSON array of frame records, `{"dt": 0.0166667, "frames": [...]}`, JSON Lines, or CSV columns:

```json
{
  "dt": 0.0166667,
  "frames": [
    {
      "tick": 0,
      "id": "player",
      "pos": [0.0, 0.5, 0.0],
      "vel": [0.0, 0.0, 12.0],
      "yaw": 0.0,
      "ang_vel": [0.0, 0.0, 0.0],
      "state": "grounded",
      "respawn": false
    }
  ]
}
```

_(2D traces with `[x, y]` work identically.)_

### What `audit_sim_trace.py` Catches Automatically (Exit Code `2` on Failure)

1. **Non-Finite State (`NaN` / `Inf`)** in any position, velocity, or angular field.
2. **Kinematic Position Teleports:** `| (p_t - p_{t-1}) - 0.5 * (v_t + v_{t-1}) * dt | > --max-teleport` (default `0.08 m` per tick when `respawn != true`).
3. **$C^0$ Velocity / Impulse Snaps:** Single-tick acceleration spikes `|v_t - v_{t-1}| / dt > --max-accel` outside tagged high-energy impacts (`impact: true`), or unsmoothed step jumps in yaw rate (`|w_t - w_{t-1}| / dt > --max-ang-accel`).
4. **High-Frequency Sign-Flip Chattering:** Acceleration or angular-acceleration alternating sign `>= --max-sign-flips` consecutive ticks (classic symptom of boolean assist thresholds, stiff penalty springs, or cosmetic-to-sim feedback!).
5. **Discrete State Hunting:** `state` string toggling back and forth `>= 4` times within a `0.5 s` window (missing hysteresis).

Run `--self-test` at any time to verify the auditor against synthetic smooth vs buggy traces:

```bash
python3 "$SKILL_DIR/scripts/audit_sim_trace.py" --self-test
```
