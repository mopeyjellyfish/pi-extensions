---
name: game-ui-ux
description: Design or fix game HUDs, pause/settings menus, inventory overlays, responsive safe areas, screen flow, focus, and accessibility. Use for controller-navigable menus or unreadable game UI. Not for raw bindings or hit feedback.
license: Apache-2.0
---

# Game UI/UX

Modified by `pi-games` from `awesome-gamedev-agent-skills`. See the package's
[third-party notices](../../THIRD_PARTY_NOTICES.md) for the pinned source.

Make a player journey work from start to play and back. Start with the smallest
complete route, such as title → play → pause → settings → resume, on the
intended input device. Inspect the game's UI layer and pause model before
changing widgets. A game menu is not a separate general-purpose website.

## Keep the interface out of the player's way

- Decide what the player must read during play, what is available on demand,
  and what belongs in a menu. Use screen-space UI for essential information.
  If a world-space label can be obscured or leave the screen, give the player
  an alternate cue for critical state.
- Anchor HUD groups to the safe edges and use containers for spacing. Use one
  scaling policy and state its aspect rule: expand and reflow, or letterbox only
  when the game requires a fixed frame. If the viewport changes, recompute the
  insets. Keep decorative art outside the safe area only where it can be clipped.
- In browser games, prefer semantic DOM controls for menus unless the project
  already supplies accessible engine UI. Apply CSS safe-area insets where
  supported, retain visible keyboard focus, and let interactive overlays receive
  pointer input without intercepting the entire play area. Apply equivalent
  constraints in engine layouts. Never use fixed screen coordinates alone.
- Let the layout accommodate localized text, larger text, and right-to-left
  reading order. Do not communicate urgency or success by color alone. Add a
  label, shape, icon, or audible cue as appropriate. For text and key visuals,
  use the [Xbox contrast guidance](https://learn.microsoft.com/en-us/xbox/accessibility/xbox-accessibility-guidelines/102)
  as a starting point. Check readability over bright and dark gameplay. Keep
  text and hit areas usable at the intended viewing distance.

## Give each screen one input owner

1. Push an overlay onto a screen stack. Suspend focus and interaction behind
   it. Keep menu input alive during a gameplay pause. If the game cannot pause
   a live session, keep the menu modal without implying the world has stopped.
2. Focus a usable default control when the screen opens. Keep directional
   navigation predictable and show focus separately from hover. If the engine
   guesses wrong, set only the neighbors it cannot infer. Do not let mouse
   movement leave controller users without a focused control.
3. Trap focus inside a modal. If a button closes the modal, restore focus to
   that button. If it is gone, use the underlying screen's default. Back or
   cancel pops exactly one layer. Do not send the same action through to the game.
4. Read initial HUD state on attach, then subscribe to changes such as health,
   score, or inventory. Unsubscribe on replacement or teardown. Interpolate
   visual feedback separately from authoritative state. A continuously moving
   reticle can update each frame without polling every static HUD widget.

For a browser modal, native `<dialog>` with `showModal()` makes the rest of the
page inert. Still verify focus restoration, gamepad action routing, and the game
loop's input guard. For canvas or engine-only widgets, provide the target's
keyboard and assistive-technology equivalents. The rendering surface alone does
not provide accessible controls.

## Verify the player journey

- Play through the chosen route with no mouse. Open and close one nested modal.
  Verify focus never escapes, is restored on back, and reaches every control.
- Repeat with keyboard, pointer, or touch where supported. On controller switch,
  confirm the correct prompts and no accidental gameplay action. Use
  `input-systems` only when the binding layer changes.
- Check the target's narrow and wide viewports, safe-area/orientation change,
  large text, and a longer translation. Confirm the HUD never hides required
  game information. Use rendered screenshots for layout and a runnable input
  sequence for focus. Report physical-device checks that did not run.
