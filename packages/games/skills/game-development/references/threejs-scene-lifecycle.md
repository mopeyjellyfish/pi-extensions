# Three.js scene lifecycle

Use this reference when a playable Three.js scene must load, play, reach an
outcome, restart, and tear down. These are ownership rules for one scene, not a
framework or a project template.

## Give each resource one owner

| Resource            | Owner and lifetime                                                                                                                                                                        |
| ------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Frame loop          | The scene host starts exactly one loop. Restarting a round does not start another. Use the framework's existing loop, or `renderer.setAnimationLoop` if the scene host owns the renderer. |
| Input listeners     | The scene's input adapter binds once and removes its listeners on teardown. It clears held and buffered input on reset and pause.                                                         |
| Pending asset loads | The scene's loader owns each request and decides whether a result still belongs to the active scene or round.                                                                             |
| Round state         | Game rules own the starting state, actions, and outcome. The renderer presents that state. It does not decide if a round ends.                                                            |
| GPU resources       | The scene owner releases the resources it created. Shared assets stay with their cache or other owner until no scene needs them.                                                          |

## Load, play, and restart

Load the assets needed for play before enabling round actions. Route input to
the game rules and present the result. Show the outcome and let the player
restart. For a local-only round, pause simulation while the tab is hidden.
On return, clear accumulated time and reset the frame timestamp. Do not catch
up on hidden time.

An authoritative online round continues while the client tab is hidden. On
return, use the game's network resync policy, not just a timestamp reset.
Resolve installed `realtime-multiplayer` for timing and reconnect guidance.

A **round reset** keeps the scene and loaded assets. Restore game state and
clear transient presentation, such as active effects and pending feedback.
Keep the same loop and listeners. A **scene rebuild** tears down the old
instance, then creates a new scene and loads its assets.

A load started before restart must not write into the new round. Capture a
round generation token at the start of a round-specific load. Increment the
token on reset and teardown. Before applying a result, check that the token
still matches and the scene is live. Abort stale requests where supported.
Discard stale results and release any resources they own. If the new round
still needs a pending asset, request it for the new generation. Scene-wide
assets can enter a shared cache without changing round state.

On teardown, stop the owned loop or unregister the scene from the shared loop.
Remove listeners, invalidate pending loads, and release owned GPU resources.
Do not dispose of a shared renderer or assets owned elsewhere. Resolve installed
`threejs-performance` for resource disposal details.

## Prove restart and teardown

Run the same start, action, and outcome sequence before and after restart.
Check that one press causes one action and that the same outcome appears once.
Repeat with a restart during an asset load. Let the old request finish and
check that it cannot change the new round. Hide and restore the tab. In a local
round, check that simulation time does not jump. In an online round, check that
the client resyncs to the current round state. Exit the scene and check that
its callbacks no longer run. Use installed `game-loop-and-visual-critic` for
reset proof. If a companion is unavailable, name it and report which checks
you could not run.
