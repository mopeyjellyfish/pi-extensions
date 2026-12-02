# Rust skills

An independently installable Pi skill package for Rust WebAssembly. It ships
`rust-wasm` and task-specific references. It adds no runtime extension, compiler,
agent, or dependency on the game package.

## Install and use

From a reviewed local checkout:

```sh
pi install ./packages/rust
```

When published, install `npm:@mopeyjellyfish/pi-rust`. Start a fresh Pi session
or use `/reload` after changing installed skills. Disable duplicate personal
copies of `rust-wasm` if necessary.

```text
/skill:rust-wasm debug wasm-bindgen initialization in this browser app
/skill:rust-wasm reduce this Rust WASI component's size
```

Pi discovers metadata first and reads full instructions only when selected.
Use this skill for actual Rust-to-WebAssembly work: `wasm32-*` Rust targets,
`wasm-pack`, `wasm-bindgen`, WASI, host integration, or explicit work on that
boundary. Native Rust, a browser game, a JavaScript `WebAssembly` call, or a
third-party `.wasm` file alone is not enough evidence. Non-game Rust Wasm work
uses this skill directly and needs no game methods.

The optional `game-development` entry in `pi-games` resolves `rust-wasm` by
installed name for an existing or selected Rust/Wasm boundary. A stated
CPU-heavy simulation requirement in a new unconstrained web game is affirmative
design evidence for that preferred route before `.rs` files exist. Lightweight
games do not need Rust. Missing companions use a reported, bounded
target-repository fallback, not a hard package dependency or a guessed local
path. A fresh implementation writer receives only selected resolved skill paths.

## References and prerequisites

The skill links to target setup, JavaScript hosts, asynchronous hosts, WASI,
panic/error handling, and size/optimizer references. Read only the references
needed for the current task. For a browser game with Rust simulation, read
[game simulation snapshots](skills/rust-wasm/references/game-simulation-bridge.md)
for ownership, fixed steps, packed snapshots, and parity and timing evidence.

Follow the target repository's Rust toolchain and host contracts. `rustup`,
Rust targets, `wasm-pack`, `wasm-bindgen`, Wasmtime, and optimizers are optional
task-specific tools, not installed by this package.
Review commands before installing tools or downloading targets.

This is a text-only package. Package validation and Pi source/packed discovery
check installation; no document-content unit tests are added.

## License and provenance

Package integration and original documentation, including the game simulation
snapshot reference: MIT (`LICENSE`). Imported `rust-wasm` guidance and its
original references: BSD-3-Clause, Copyright (c) 2026, Nikita Pochaev.
The intact upstream license is in `skills/rust-wasm/LICENSE`.
See [third-party notices](THIRD_PARTY_NOTICES.md) for the pinned source commit.
The package license is `MIT AND BSD-3-Clause`.
