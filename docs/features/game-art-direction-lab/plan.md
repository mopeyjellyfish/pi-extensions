---
status: accepted
---

# Game art skills and Fold Room

**Outcome:** Ship the portable game art skills to `main`. Then use the shipped
skills in a fresh context to build and play a separate Fold Room demo. Evaluate
skill usefulness separately from browser performance. One run demonstrates
capability, not a causal improvement over the old skills.

**Superseding decision:** Fold Room replaces Signal Garden. The skills-only
PR comes first. Do not build or test the demo until the skills have shipped
to `main` and the user has chosen a Fold Room direction on the design board.
Do not add demo content or a demo recipe to the skills or the skills PR.

**Mode and authority:** Work serially at checkpoints. The parent handles Git
for the skills-only PR from `feat/game-art-direction-lab` to `main`. Rebase
merge only after the required verification and review gates. This does not
authorize a separate release or deployment. Keep the future demo local
unless the user grants further publication authority. Go specification
review is not applicable. No optional external adviser was used.

## 001 — Ship the skills first

Add `game-art-direction`, `threejs-environment-art`, and `game-vfx` to
`packages/games`. Expand material look development, first play and quality
tiers, the Rust snapshot bridge, and visual validation in their existing
owners. Update routing and documentation. Keep Rust optional. Use original,
portable guidance and examples unrelated to the demo.

Load the worktree package in a clean Pi session. Verify discovery, live
reload, and representative routing. Review prose directly, not with wording
tests. Freeze and verify the skills-only diff. The parent handles the PR and
rebase merge after its required gates, then confirms the shipped revision on
`main` before the demo checkpoint can begin.

## 002 — Choose and build Fold Room locally

After 001 has shipped, present two to eight inspectable image-backed Fold
Room directions on a verified design board. Get the user's choice before
starting the demo. The choice sets the direction, not publication authority.

Use a separate worktree from the verified `main` revision and a fresh
implementation context. Give the new writer the shipped skills, the accepted
board direction, the player brief, and proof obligations. Do not transfer
the skills author's solution or notes. Confirm the skills writer has stopped
before handing off write ownership.

Keep Fold Room a private standalone example, not a production package. Use
the accepted Fold Room brief for its loop. Prove one complete player action,
visible response, outcome, and reset in the browser before adding detail.
Support keyboard and touch. Preserve essential cues in reduced motion.
Provide reproducible local launch instructions.

## 003 — Measure and show the result

Record cold time to control and median and p95 frame intervals across repeated
normal and stress runs. Record the browser, renderer, resolution, sample count,
and device limitations. Do not infer hardware GPU results from software
rendering. If the accepted demo includes a JS and Rust/Wasm comparison, hold
seeded input, workload, fixed steps, and renderer settings constant. Check
output parity first. Exercise memory growth and tab resume, then time release
simulation and snapshot transfer separately. No speedup is a valid result.

Capture the accepted Fold Room milestones in motion and as stills. Report
what the shipped skills supplied, where the builder had to improvise, and
which visual or performance targets were missed. Deliver a playable local
example, viewing instructions, captures, and a results table. Do not commit
generated evidence artifacts or publish the demo without further authority.

## Verification and review

For the skills PR, run focused checks, fresh Pi reload acceptance,
`npm run smoke:source`, and `npm run check`. Run dependency security checks
if installation requirements change. Review one frozen skills-only diff and
repair and recheck affected gates. The parent may rebase merge to `main`
only after the required checks and review are complete.

For the local demo, verify the browser evidence independently. Do not claim
mobile hardware performance from a resized desktop browser. Demo evidence
does not gate the already shipped skills PR or grant publication authority.
