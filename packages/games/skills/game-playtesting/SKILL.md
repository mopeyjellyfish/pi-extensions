---
name: game-playtesting
description: Observe an unfamiliar human's first session with a playable build. Use to learn what a player notices, understands, can do, and wants to repeat without coaching. Not for automated browser QA, visual regression, or level metrics.
---

# Game playtesting

Watch an unfamiliar person play the build for the first time. An automated
replay can prove that a door opened. It cannot tell you whether the player
noticed the door, understood why it opened, or wanted to continue.

## Prepare one first session

1. Choose one playable build and one question about the player experience.
   Note the build, starting state, and device so you can repeat the setup.
2. Give one neutral task. Explain controls only if control discovery is outside
   the test question. Record what you explained. Do not point out the target,
   route, or solution.
3. Choose one or two questions before the session. Ask them after the attempt
   so they do not give away the answer. For example: "What changed after your
   last action?" and "What would you try next?"

Do not coach. If the player needs help to continue, note where the unassisted
attempt ended. Keep anything that follows separate from first-session evidence.

## Observe, classify, and retest

Write down the first action the player tries, where they hesitate, and what
they say happened. Note each failure and how the player recovers. Record
whether they choose to retry or continue. Keep observations separate from
possible explanations.

Give each finding one class. These classes require different fixes. Resolve
only the installed skill that owns the observed problem:

| Finding                                  | Where to look first                                                                                                                                                                       |
| ---------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Could not see what to do                 | `game-art-direction` for the target, `game-vfx` for a world cue, `level-design` for the route, or `game-ui-ux` for the HUD.                                                               |
| Understood but could not do it           | `input-systems` for controls, `game-feel` for response, or `level-design` for a route the player cannot traverse.                                                                         |
| Did it but did not understand the result | `game-vfx` for event confirmation, `game-art-direction` for persistent world state, or `game-ui-ux` for HUD feedback.                                                                     |
| Understood but did not want to repeat it | Ask what made the action not worth repeating. Use `game-feel` for an unsatisfying response or `level-design` for pacing. If the issue is the action itself, take it back to the director. |

Change one thing before the next test. Use a fresh player for a first-discovery
question. The first player now knows the answer. If no fresh player is
available, report which discovery claim remains unverified.

## Report three separate verdicts

Record the build, task, participant type, instructions given, observations,
finding class, and next change or retest. Give each verdict its own evidence
or mark it unverified. Do not count anything you explained as discovery.

- **Runtime:** Did the action cause the expected state change and response?
- **Director:** Did the human director accept the revision against the requested intent?
- **Player:** For this test, what did an unfamiliar person discover or understand without coaching?

If nobody can play, report "No human playtest ran." An agent or model verdict
never replaces a human playtest.

If no unfamiliar player is available but the user knows the game and can try
the build, label the result "Proxy by a person who knows the game." For example:
"Start from a reset. What cue do you notice before you act? After one action,
what tells you it worked?" Use these answers to guide a fix. Leave the player
verdict unverified.

## Worked example: lighthouse lens puzzle

The task is "Send a beam out to sea." The facilitator shows which keys to use
(arrows to move, Space to interact) because the test is about the result.
The player first tries the window, then turns the lens. The beam reaches the
water and the round completes, but the player says nothing happened and turns
the lens again. The runtime passes. The director accepts the quiet treatment.
The player did not understand the result. Control discovery was not tested.
Keep the controls and pace. Add one steady light on the beam's destination and
ask a fresh player to try the same task without pointing out the light.

## Companions and limits

Use installed `game-loop-and-visual-critic` for repeatable runtime evidence and
`game-art-direction` for a director's visual comparison. If a companion is
missing, name it and report the evidence you could not get. Small samples
expose problems. They do not establish how often those problems occur. This
skill does not authorize telemetry, recruiting, recording, or external services.
