# Rooms, rounds, and operations

Start with two people joining and playing in one room. Preserve the existing
identity and menu contracts. Add services, public deployment, and telemetry
only within separately authorized scope.

## Join, reconnect, and find a host

- Generate a **six-character** room code from an alphabet without `0/O` or
  `1/I/L`. Handle collisions and expire rooms under the target's policy.
  Use existing identity or server-verified anonymous accounts. Let players
  update a display name, and rate-limit join attempts. The short code locates
  the room. It is not a credential.
- Distinguish **unlisted join-by-code** (no public listing, but an eligible
  authenticated player with the locator can join) from **private invite-only**.
  For a private room, require a server-validated, room-scoped admission grant
  or approved equivalent, such as a server-managed allowlist, before creating
  membership. An invite link for a private room needs an admission grant or a
  way to obtain one through the approved flow. A valid identity and the room
  locator alone must not admit the player. Withhold room state and peer
  signalling until membership exists.
- Cap rooms by measured bandwidth and game design. In an all-to-all room,
  each of `N` players can receive `N - 1` states per send tick. With server-only
  fan-out that is up to `N × (N - 1)` relayed updates per tick, before overhead.
  Check both client uplink for direct peers and worst-case server fallback.
- Start with the first member as host. On explicit leave or expiration of the
  held seat, choose the longest-present eligible member. Let the server own the
  election. Hold a disconnected player's seat for about **20 s**. Keep the
  client's slot and show `Connection lost. Reconnecting...`. Disable host
  controls until the server confirms the new connection. Redraw on status
  transitions. Give authentication/token refresh a timeout and bounded retry.
  A second authenticated session for the same player replaces the first and
  invalidates its connection generation.
- Keep the room in the main menu. Show a large, copyable code, **Share** (native
  share sheet where available), **Copy link**, and each player's color,
  readiness/loading state, and host tag. If the room is invite-only, make clear
  that copying the code alone does not admit another player. Use placeholders
  until the server answers and labels as well as colors. If the game uses
  rounds, keep gameplay audio silent until the round starts.

## Make round transitions server-driven

1. **Lobby:** Start loading while the room opens from the main menu. Report
   completion to the server and show progress on Ready. The host selects
   allowed settings. Require every participant to be loaded and ready before
   accepting Start.
2. **In position:** The server assigns start positions. Clients acknowledge
   being in position for this round ID. Use a timeout and define how to retry
   or remove a stalled client without pretending it is ready.
3. **Countdown → go → playing:** Use a server-clock start instant and explicit
   round identity so a delayed old message cannot start a new round. Apply the
   configured round limit and show a warning near expiry. Require all
   connected players to agree to a restart vote for that round.
4. **Recovery:** Choose the nearest valid recovery spot, not always the start.
   Reset the player facing the right way at a safe speed. Use the agreed
   protection until the player clears overlap. When stuck, wrong-way, out of
   bounds, or off the level, show a central reset hint for the active keyboard,
   gamepad, or touch input. Keep protected presentation consistent with the
   authoritative rules.
5. **Results → lobby:** Save results on the server. Apply the agreed loss or
   did-not-finish rule to mid-round departure. Do not treat a player as leaving
   while an eligible reconnect is still pending unless the rules require it.
   Return players to the lobby. For persistent play, omit the round stages and
   use an explicit session handoff plan instead.

Rehearse delayed ready/start, a slow load, timed-out token refresh, same-account
replacement, host leave/expiry, and return from sleep. Use the actual room UI
and server state, not only a successful socket connection.

Verify that an eligible authenticated player with only the correct locator can
join an unlisted join-by-code room but cannot join a private invite-only room.
Check that the private rejection creates no membership and exposes no state
or signalling. Repeat with a valid grant for that room and verify admission.

## Drain and stage only when authorized

On planned shutdown, advertise draining in room status and health. Refuse new
starts, tell room users the server is updating, and allow active rounds to
finish. A persistent world needs a handoff instead. Then close with the
protocol's going-away status and let clients reconnect to the new instance.
Set host shutdown grace to at least the longest possible remaining round
plus the room's finish and close overhead. Expose configured grace and drain
state through a bounded health response without room or player data. Check the
host actually supports the required grace. If it cannot, agree on an alternate
host or handoff before claiming no interrupted rounds.

If explicitly approved, configure automatic deployment from the main branch
only after required tests pass. Ask before creating or spending on hosting or
TURN resources, changing credentials, deploying to staging or production, or
exposing public endpoints. Rehearse drain and reconnect in the approved
environment. Keep multiplayer behind a flag until at least one real
multiplayer round succeeds on staging, and follow the project's rollout and
rollback authority. Do not infer publication or rollout authority from this
skill or from `/add-multiplayer`.

## Collect only approved funnel data

If approved, emit one deduplicated event per player and step (or distinct
occurrence for repeatable events). Use a pseudonymous room identifier, mode,
arrival route (created, joined by code, invite link), player count, and phase.
This sequence gives a usable funnel without implying every field is needed:

| Stage   | Events and useful measurements                                                                      |
| ------- | --------------------------------------------------------------------------------------------------- |
| Reach   | Room joined (join time), game loaded (load time), ready, invite shared (code, link, or share sheet) |
| Start   | Start clicked, start handshake done (wait time), round started                                      |
| Finish  | Round finished (placing or outcome), back in room, restart vote                                     |
| Recover | Left (button or closed app), reconnected (downtime), connection failed (bounded error category)     |

A server can infer some ungraceful exits, but a closed client may not deliver a
final event. Preserve unknown status rather than fabricating telemetry. Agree
on purpose, consent, event fields, retention, access, regions, and destination
before enabling export. Do not log invite URLs/codes, credentials, display
names, raw addresses or ICE data, or captured payloads for analytics. Keep
local diagnostic traces separate and redact or avoid identifiers. Without
approval, use synthetic fixtures and local measurements only.
