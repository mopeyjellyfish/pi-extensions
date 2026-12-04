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

1. **"Tech Demo Without a Game":** Rendering and physics run, but the player cannot act on a readable goal, see a consequence, or reach an outcome and start again or continue.
2. **Goodhart `8/10` Score Inflation:** Asking an LLM to rate a single frame `1–10` reliably yields polite `8/10` scores even when the camera clips inside a wall, meshes have inverted black normals, shadows are detached, or motion smears across frames.

This skill is **100% engine-agnostic and model-agnostic**: it never hardcodes specific AI model names. Execute its roles sequentially in clean solo passes or delegate any role (`Builder`, `Systems Auditor`, `Visual/Feel Critic`) to whichever subagent or peer model the user prefers.

---

## Part 1: Prove the Core Loop Before Polish

Before tuning shaders or post-processing, run one short playthrough. Check
these requirements for every genre:

1. **Readable goal and state:** The game presents what the player is trying to do and the state relevant to that goal.
2. **Player action:** The player can take an action that serves the goal.
3. **Observable consequence:** The action changes the game and the game communicates the change.
4. **Outcome:** The loop reaches a recognizable result. Verify success and failure where the game has them.
5. **Reset or continue:** The player can start again or move on as the game intends.

A quiet puzzle can pass on readable cues, consequence, and reset. Check the
following only when the accepted game and genre call for them:

- **Risk-reward resource:** A near miss or precise drift earns boost that changes what a driver can do.
- **Active opposition:** Rivals, enemies, or dynamic hazards contest space in distinct ways.
- **Visceral consequence:** A major hit or takedown has a clear response, such as hit-stop, a physics reaction, or a recovery beat.
- **Pacing contrast:** High-pressure sections give way to readable stretches where the player can recover or execute.

### Evidence from a browser replay

Before running the check, name the game states and viewports to capture. For
example, choose `ready`, `lever-pulled`, and `gate-open` at the minimum supported
viewport. Replay a short recorded input sequence. Prefer the target's existing
test runner and browser tools before adding hooks. If a development-only step
hook is available, use it to advance time in controlled steps.

Wait for the game to present each named state. If a state never arrives, report
the missing transition. Capture a screenshot and a compact state description at
the same held, rendered checkpoint. Otherwise, record the rendered frame or
tick ID with the screenshot and verify that it matches the state description's
ID. Check cause, intermediate state, and outcome, not only the last frame.
If the state changed but the cue is invisible, fix presentation. If the
animation played but state never changed, trace the action and game rules.

Keep any step or read-only state hooks out of production builds. Stepped time
is not performance evidence. Software rendering does not establish timing on
target hardware. This is runtime evidence, not director acceptance or a human
playtest. For first-session evidence, resolve installed `game-playtesting`
and report if it is unavailable.

---

## Part 2: The 4-Stage Anti-Goodhart Visual & Motion Gate

Never sign off a milestone from a single still image! Capture a motion
filmstrip of a representative action from the actual player view. For fast
movement under review, capture `6–12` frames at `50–100 ms` intervals across
a turn, jump, collision, or comparable action. For 3D surfaces under review,
add a close 3/4 hero view for relevant assets and a wide vista for relevant
environments.

### Stage 1 — Binary Defect Blockers (Automatic FAIL, Zero Numeric Score Allowed)

Inspect every captured frame and contact sheet for applicable blockers. **Any single hit fails the gate immediately:**

- [ ] Camera near-plane clipping inside terrain, walls, cliffs, or actor meshes.
- [ ] Pitch-black / inverted-normal faces or missing interior backing (see-through silhouette holes).
- [ ] Dynamic actors floating without grounded contact shadows / AO.
- [ ] Unintended near- or mid-field graybox geometry (`box_score.py` FAIL). Do not fail an accepted geometric style for its intended silhouettes.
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

When a baseline exists, compare `(A) Previous Baseline` vs `(B) Current Build`.
When a target reference exists, compare `(B) Current Build` vs `(Ref) Target Art / Genre Benchmark`.
For Three.js region metrics, resolve installed `threejs-visual-validation` and
use its `scripts/measure.py`. Give a verdict (`A`, `B`, or `Tie`) with concrete
pixel evidence for each applicable axis:

1. **Silhouette & Focal Readability** (Can you squint at 25% scale and separate player, rivals/hazards, and playable path in 0.5s?)
2. **Lighting Key-to-Fill & Value Range** (Crisp directional key + sky/IBL fill vs washed-out gray midtone soup)
3. **Material & Surface Response** (Clearcoat/metal/roughness separation, grounded contact, surface wear/wetness)
4. **Motion, Weight & Speed Cues** (Peripheral parallax, particle/trail continuity, camera composure, deformation/impact read)
5. **World Framing & Sightlines** (Foreground framing, mid-ground density, distant landmark horizon)

### Stage 4 — Pluggable Role Sign-Off

Whether working solo or in a multi-agent workspace, separate **implementation** from **critique**:

- **Role 1 — Builder:** Implements changes and runs unit/determinism gates.
- **Role 2 — Systems & Continuity Auditor:** Run only the helpers for the surfaces under review. Resolve each script from its owning skill by installed name:
  - `audit_sim_trace.py` from `sim-feel-and-continuity-lab` for simulation continuity.
  - `box_score.py` from `blender-game-asset-pipeline` for uncompressed or decoded geometry.
  - `render_audio_diagnostics.py` from `webaudio-foley-and-mix` for audio.

  Report missing companions and any checks that remain unverified.

- **Role 3 — Visual & Feel Critic:** Inspect `filmstrip_sheet.png` and applicable A/B sheets in a fresh checklist pass or with a vision-capable model chosen by the user. Report up to three remaining concrete defects and give a visual QA verdict only. This is not evidence of player comprehension or director acceptance.
