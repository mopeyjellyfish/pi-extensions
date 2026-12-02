// Clean MIT / first-principles TSL wet-surface response helper for Three.js WebGPU
// Couples porous darkening, roughness compression, and dual-cone procedural raindrop ripples.

import {
  Fn,
  float,
  vec2,
  vec3,
  mix,
  smoothstep,
  fract,
  floor,
  sin,
  dot,
  length,
  normalWorld,
  time,
} from "three/tsl";

const hash22 = Fn(([p]) => {
  const q = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3)));
  return fract(sin(q).mul(43_758.5453));
});

/**
 * Evaluates procedural raindrop ring normal perturbation on upward-facing puddles.
 * @param {Node} worldXZ - vec2 world XZ coordinates in meters
 * @param {Node} puddleMask - float [0..1] standing-water mask
 * @param {Node} rainIntensity - float [0..1] active rainfall rate
 */
export const puddleRippleNormalTSL = Fn(([worldXZ, puddleMask, rainIntensity]) => {
  const uv = worldXZ.mul(2.5);
  const cell = floor(uv);
  const local = fract(uv).sub(0.5);
  const rnd = hash22(cell);
  const phase = fract(time.mul(1.4).add(rnd.x));
  const delta = local.sub(rnd.sub(0.5).mul(0.5));
  const dist = length(delta);
  const ring = sin(dist.mul(28).sub(phase.mul(18)))
    .mul(smoothstep(0.45, 0.05, dist))
    .mul(float(1).sub(phase));
  const strength = puddleMask.mul(rainIntensity).mul(0.18);
  const grad = delta.div(dist.add(1e-4)).mul(ring).mul(strength);
  return vec3(grad.x, float(1), grad.y).normalize();
});

/**
 * Applies physically grounded porous darkening + puddle roughness flattening.
 * Porous dielectrics (asphalt, concrete, brick, soil) darken by 35-55% when wet due to
 * internal total reflection before standing water forms specular puddles.
 */
export const applySurfaceWetnessTSL = Fn(([baseAlbedo, baseRoughness, wetness, puddleMask]) => {
  const upward = normalWorld.y.saturate();
  const damp = wetness.mul(upward);
  const puddle = puddleMask.mul(damp);
  const darkenedAlbedo = baseAlbedo.mul(mix(float(1), float(0.48), damp));
  const wetRoughness = mix(mix(baseRoughness, baseRoughness.mul(0.38), damp), float(0.05), puddle);
  return { albedo: darkenedAlbedo, roughness: wetRoughness };
});
