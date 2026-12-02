/** Decoder assets relative to the selected Three.js build module (including r184). */
export const DRACO_PATH = "../examples/jsm/libs/draco/gltf/";
export const BASIS_PATH = "../examples/jsm/libs/basis/";

/**
 * Configures the same local package or pinned CDN used by the import map.
 * @param {object} loader
 * @param {object} decoders
 * @param {string} threeModule
 * @returns {object}
 */
export function configureDecoders(
  loader,
  { DRACOLoader, KTX2Loader, MeshoptDecoder, renderer },
  threeModule,
) {
  return loader
    .setDRACOLoader(new DRACOLoader().setDecoderPath(new URL(DRACO_PATH, threeModule).href))
    .setMeshoptDecoder(MeshoptDecoder)
    .setKTX2Loader(
      new KTX2Loader()
        .setTranscoderPath(new URL(BASIS_PATH, threeModule).href)
        .detectSupport(renderer),
    );
}
