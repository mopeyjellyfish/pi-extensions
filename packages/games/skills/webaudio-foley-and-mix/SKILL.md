---
name: webaudio-foley-and-mix
description: "Realtime WebAudio & game audio synthesis, multi-sample foley layering, bus hierarchy, sidechain ducking, space convolution, look-ahead AudioWorklet limiting, and visual/quantitative WAV diagnostics (`scripts/render_audio_diagnostics.py`). Use when building or debugging engines, footsteps, weapons, impacts, ambience, UI audio, or master mix chains."
---

# WebAudio Foley, Synthesis & Mix Discipline

Resolve `$SKILL_DIR` from this installed skill's location. Apply the selected
audio methods to the accepted sound direction, not as a requirement to replace
intentional chiptune or minimal audio. Use the host's available image reader
to inspect diagnostics; no specific tool name is required.

Coding agents are deaf at runtime: if WebAudio compiles without throwing an exception, agents routinely ship raw `OscillatorNode` sawtooth buzzsaws, unmodulated white noise, dry anechoic impacts, and `Math.tanh()` master waveshapers that turn bass + transient collisions into intermodulation fuzz.

This skill enforces production game-audio architecture and pairs it with `scripts/render_audio_diagnostics.py`, which turns any `.wav` render (`OfflineAudioContext` or browser capture) into a **visual spectrogram + waveform PNG** and a **JSON mix gate report** so agents can see and measure audio defects directly.

---

## 1. Source Authoring Rules (Ban Raw Oscillator Buzzsaws)

1. **Never Expose an Unfiltered `OscillatorNode` (`sawtooth` / `square` / `triangle`) Directly to a Bus:**
   - Raw geometric waveforms have static, ruler-flat harmonic decay ($1/n$) with zero cycle-to-cycle micro-variation, reading immediately as an 8-bit buzzer.
   - **Preferred (Sample-Hybrid):** Crossfade 3–5 pitched loop layers across the intensity/RPM/speed axis using **equal-power curves** (`gainA = cos(t * pi/2)`, `gainB = sin(t * pi/2)`), layered with velocity-scaled mechanical/surface noise.
   - **Procedural Fallback (Formant + Jitter):** Sum phase-staggered band-limited pulse/harmonic partials with `0.3–0.8%` Perlin/filtered pitch jitter, routed through **2–3 parallel resonant `BiquadFilterNode` bandpass/peaking formants** + transient noise bursts.

2. **Layer Every Physical Event into 3 Time Scales:**
   - **onset (`0–25 ms`):** Crisp broadband click/snap/crunch transient (`1.5–6 kHz`) selling material hardness.
   - **body (`25–250 ms`):** Pitch-dropping fundamental thump/resonator (`60–400 Hz`) selling mass & momentum transfer.
   - **tail (`250–1200 ms`):** Debris scatter, scrape rattle, or environmental slapback selling world scale.
   - Randomize pitch (`±6–10%`) and micro-timing (`0–12 ms`) on repeated events to prevent machine-gun comb filtering.

3. **Continuous Speed & World Presence Beds:**
   - Silence between discrete events makes a 3D world feel dead. Layer continuous, velocity-mapped environmental beds: boundary-layer wind shear (bandpass noise whose cutoff & gain scale with $v^2$), surface rolling texture, and Doppler-shifted pass-bys as world objects or walls whip past the listener.

---

## 2. Bus Routing, Space & Master Protection

```text
[Hero / Player] ──┐
[Impacts / VFX] ──┼──► (Sidechain Ducking Trigger)
[World / NPCs ] ──┼──► [Duck Gain] ──► [Submix + IR Send] ──► [Glue Comp] ──► [Look-Ahead Limiter (-1 dBFS)] ──► Destination
[Ambience/Wind] ──┘
```

1. **Ban `WaveShaperNode` (`Math.tanh`) on the Master Bus:**
   - Memoryless `tanh` clipping on a full mix intermodulates sub-bass (`60 Hz`) with mid/high transients (`2 kHz`), shredding clarity whenever big events overlap. Keep waveshapers strictly on isolated distortion FX sends.
2. **Use a True Look-Ahead `AudioWorkletNode` Brickwall Limiter on Master:**
   - Delay audio by `3–5 ms` (`144–240` samples @ `48 kHz`), track peak envelope with instant look-ahead attack and smooth `80–150 ms` release, and clamp ceiling to `-1.0 dBFS`.
3. **Sidechain Priority Ducking:**
   - Crucial impacts, danger cues, or hero abilities should duck continuous beds (`World`, `Ambience`, rival loops) by `4–6 dB` (`10 ms` attack, `180 ms` exponential release) so peaks punch through without raising master peak level.
4. **Environmental Space (`ConvolverNode`):**
   - Synthesize or load compact stereo impulse responses (`0.4–1.2 s` shaped exponentially decaying Velvet/filtered noise with early reflections at `12–35 ms`) and modulate wet send by enclosure/tunnel/canyon proximity.

---

## 3. Offline Render & Visual Diagnostics (`scripts/render_audio_diagnostics.py`)

Expose an offline render hook (e.g. `OfflineAudioContext(2, 48000 * seconds, 48000)` exercising idle -> full intensity -> heavy impact -> space tail -> recovery) that exports a `.wav`, then run:

```bash
python3 "$SKILL_DIR/scripts/render_audio_diagnostics.py" \
  capture.wav --out-png capture_diag.png --out-json capture_report.json
```

**Always open `--out-png` with an available image reader to inspect the spectrogram visually!**

- **Healthy mix:** Textured broadband energy on impacts, smooth formant tracks curving with speed/action, visible dynamic valleys (`crest_factor_db >= 6.0 dB`), zero flat horizontal buzzsaw combs, zero clipped sample runs.
- **Gate failures (Exit Code `2`):** Silent render (`rms_dbfs < -55`), brickwalled/clipped master (`clipped_runs > 0` or `crest_factor_db < 4.0`), DC offset (`> 0.02`), or dead high-end (`centroid_hz < 180`).

Self-test:

```bash
python3 "$SKILL_DIR/scripts/render_audio_diagnostics.py" --self-test
```
