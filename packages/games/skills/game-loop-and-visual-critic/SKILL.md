---
name: game-loop-and-visual-critic
description: "Model-agnostic gameplay core-loop verification and 4-stage anti-Goodhart visual/motion critic (`scripts/analyze_filmstrip.py`). Prevents tech-demo syndrome, catches binary visual/camera defects, evaluates multi-frame motion filmstrips quantitatively, and structures pairwise A/B critique solo or with any user-selected reviewer model."
---

# Game Loop & Visual/Motion Critic (Model-Agnostic)

Apply checks to the accepted game and its genre. Do not add opposition,
resources, 3D assets, or audio solely to satisfy this checklist. A puzzle or
minimal 2D game can prove its own goal, consequence, and reset without racer
mechanics. Select only diagnostics for surfaces that exist. Follow the host's
delegation, model-selection, and approval rules; the roles below do not grant
authority to spawn agents or change models. Resolve `$SKILL_DIR` to this
installed skill directory before running bundled scripts.

AI game builds fail in two predictable ways when the builder grades its own work from a single still screenshot:

1. **"Tech Demo Without a Game":** Rendering and physics run, yet there is no closed 30-second risk-reward loop, no active opposition/hazard pressure, and no meaningful consequence on failure or impact.
2. **Goodhart `8/10` Score Inflation:** Asking an LLM to rate a single frame `1–10` reliably yields polite `8/10` scores even when the camera clips inside a wall, meshes have inverted black normals, shadows are detached, or motion smears across frames.

This skill is **100% engine-agnostic and model-agnostic**: it never hardcodes specific AI model names. Execute its roles sequentially in clean solo passes or delegate any role (`Builder`, `Systems Auditor`, `Visual/Feel Critic`) to whichever subagent or peer model the user prefers.

---

## Part 1: The 30-Second Core Loop Gate (Before Polish!)

Before tuning post-processing or minor shaders, verify all 5 pillars of a playable loop exist and are exercised in an automated playthrough:

1. **Immediate Goal & Telemetry:** Within 2 seconds of spawning, the player can read what they are pursuing (position/objective/score/timer) and their current state without clutter.
2. **Coupled Risk-Reward Resource:** Risky play (near-misses, precision timing, aggression, exposure, drift/combo) feeds an empowering resource (boost/stamina/charge/multiplier) that directly changes speed or capability.
3. **Active Opposition / World Agency:** Rivals, enemies, or dynamic world hazards actively contest space using distinct archetypes — not passive targets following an identical rail.
4. **Visceral Consequence State:** Major hits, takedowns, or failures trigger an unmistakable multi-sensory state change (hitstop/time-dilation, physics consequence, camera framing, audio ducking + impact, brief recovery/reset) — never silent pass-through!
5. **Pacing Contrast:** Alternates high-compression danger zones with wide, readable recovery/execution stretches.

---

## Part 2: The 4-Stage Anti-Goodhart Visual & Motion Gate

Never sign off a milestone from a single still image! Capture at least **1 motion filmstrip** (`6–12` frames spaced `50–100 ms` apart across a high-speed turn, jump, or collision) plus **3 canonical camera angles** (player gameplay view, close 3/4 hero inspection, wide environment vista).

### Stage 1 — Binary Defect Blockers (Automatic FAIL, Zero Numeric Score Allowed)

Inspect every captured frame and contact sheet for these hard blockers. **Any single hit fails the gate immediately:**

- [ ] Camera near-plane clipping inside terrain, walls, cliffs, or actor meshes.
- [ ] Pitch-black / inverted-normal faces or missing interior backing (see-through silhouette holes).
- [ ] Dynamic actors floating without grounded contact shadows / AO.
- [ ] Unconditioned programmer boxes (`box_score.py` FAIL) in the near/mid field.
- [ ] Temporal ghosting / smearing on stationary geometry (`TRAANode` / `VelocityNode` mismatch).
- [ ] Broken HUD overlap, unreadable contrast, or NaN/placeholder text.

### Stage 2 — Quantitative Filmstrip & Histogram Gate (`scripts/analyze_filmstrip.py`)

Run `analyze_filmstrip.py` on the captured gameplay sequence to verify exposure, dynamic range, color vitality, temporal stability, and contact-sheet generation:

```bash
python3 "$SKILL_DIR/scripts/analyze_filmstrip.py" \
  artifacts/qa/filmstrip_*.png \
  --sheet artifacts/qa/filmstrip_sheet.png \
  --out-json artifacts/qa/filmstrip_metrics.json
```

Open `filmstrip_sheet.png` directly to inspect motion progression across frames!

### Stage 3 — Pairwise Reference A/B Critique (Never Unanchored `1–10`!)

Compare `(A) Previous Baseline` vs `(B) Current Build`, and `(B) Current Build` vs `(Ref) Target Art / Genre Benchmark` (`threejs-visual-validation/scripts/measure.py` for region metrics). Force a binary winner (`A`, `B`, or `Tie`) with concrete pixel evidence on 5 axes:

1. **Silhouette & Focal Readability** (Can you squint at 25% scale and separate player, rivals/hazards, and playable path in 0.5s?)
2. **Lighting Key-to-Fill & Value Range** (Crisp directional key + sky/IBL fill vs washed-out gray midtone soup)
3. **Material & Surface Response** (Clearcoat/metal/roughness separation, grounded contact, surface wear/wetness)
4. **Motion, Weight & Speed Cues** (Peripheral parallax, particle/trail continuity, camera composure, deformation/impact read)
5. **World Framing & Sightlines** (Foreground framing, mid-ground density, distant landmark horizon)

### Stage 4 — Pluggable Role Sign-Off

Whether working solo or in a multi-agent workspace, separate **implementation** from **critique**:

- **Role 1 — Builder:** Implements changes and runs unit/determinism gates.
- **Role 2 — Systems & Continuity Auditor:** Runs `audit_sim_trace.py`, `box_score.py`, and `render_audio_diagnostics.py` without trusting code comments.
- **Role 3 — Visual & Feel Critic:** Inspects `filmstrip_sheet.png` and pairwise A/B sheets (using any vision-capable model chosen by the user, or a fresh critic checklist pass) and lists top 3 remaining concrete defects before approving.
