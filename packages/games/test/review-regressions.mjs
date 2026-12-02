import assert from "node:assert/strict";
import { spawnSync } from "node:child_process";
import { mkdtemp, mkdir, readFile, writeFile, rm, symlink, link, readdir } from "node:fs/promises";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath, pathToFileURL } from "node:url";
import { runInNewContext } from "node:vm";
import { startServer } from "../skills/threejs-model-inspect/scripts/render.mjs";
import { inspect } from "../skills/threejs-model-inspect/scripts/inspect.mjs";

const root = fileURLToPath(new URL("../", import.meta.url));
const optimizer = join(root, "skills/threejs-model-optimize/scripts/optimize.mjs");
const fixture = {
  asset: { version: "2.0" },
  scene: 0,
  scenes: [{ nodes: [0] }],
  nodes: [
    { name: "Assembly", children: [1] },
    { name: "Panel", mesh: 0 },
  ],
  meshes: [{ name: "PanelMesh", primitives: [{ attributes: {}, material: 0 }] }],
  materials: [{ name: "Paint" }, { name: "Trim" }],
};
const temporary = () => mkdtemp(join(root, "test/.review-"));

async function optimization(dir, result, { windows = false, npmAvailable = true } = {}) {
  const input = join(dir, "source model.gltf");
  const output = join(dir, "destination.glb");
  await writeFile(input, JSON.stringify(fixture));
  await writeFile(output, "prior destination");
  const runtime = join(dir, "runtime");
  await mkdir(join(runtime, "node_modules/npm/bin"), { recursive: true });
  if (npmAvailable)
    await writeFile(join(runtime, "node_modules/npm/bin/npm-cli.js"), "// controlled npm boundary");
  const preload = join(dir, "process-boundary.mjs");
  await writeFile(
    preload,
    `import assert from "node:assert/strict";
    import childProcess from "node:child_process";
    import { writeFileSync } from "node:fs";
    import { syncBuiltinESMExports } from "node:module";
    ${windows ? `Object.defineProperty(process, "platform", { value: "win32" }); Object.defineProperty(process, "execPath", { value: ${JSON.stringify(join(runtime, "node.exe"))} });` : ""}
    childProcess.spawnSync = (command, args, options) => {
      assert.equal(options.shell, false);
      ${windows ? `assert.equal(command, process.execPath); assert.equal(args[0], ${JSON.stringify(join(runtime, "node_modules/npm/bin/npm-cli.js"))});` : "assert.equal(command, 'npx');"}
      const target = args[args.indexOf("optimize") + 2];
      writeFileSync(target, ${JSON.stringify(JSON.stringify(result))});
      return { status: 0 };
    };
    syncBuiltinESMExports();`,
  );
  const run = spawnSync(
    process.execPath,
    ["--import", pathToFileURL(preload).href, optimizer, input, output, "--preset", "configurator"],
    { encoding: "utf8", timeout: 5000 },
  );
  return { run, input, output };
}

test("Windows optimizer uses the Node npm CLI without a shell and fails closed when absent", async () => {
  for (const npmAvailable of [true, false]) {
    const dir = await temporary();
    try {
      const { run, input, output } = await optimization(dir, fixture, {
        windows: true,
        npmAvailable,
      });
      assert.equal(run.status, npmAvailable ? 0 : 1, run.stderr);
      assert.equal(await readFile(input, "utf8"), JSON.stringify(fixture));
      assert.equal(
        await readFile(output, "utf8"),
        npmAvailable ? JSON.stringify(fixture) : "prior destination",
      );
    } finally {
      await rm(dir, { recursive: true, force: true });
    }
  }
});

test("optimizer rejects regular source aliases before invoking an optimizer", async () => {
  const dir = await temporary();
  try {
    const input = join(dir, "source.gltf");
    await writeFile(input, JSON.stringify(fixture));
    for (const [name, makeAlias] of [
      ["linked.gltf", link],
      ["symbolic.gltf", symlink],
    ]) {
      const output = join(dir, name);
      await makeAlias(input, output);
      const run = spawnSync(process.execPath, [optimizer, input, output, "--dry-run"], {
        encoding: "utf8",
        timeout: 2000,
      });
      assert.equal(run.status, 1, run.stdout);
      assert.match(run.stderr, /source|input/);
      assert.equal(await readFile(input, "utf8"), JSON.stringify(fixture));
    }
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
});

test("configurator verifies structure before publishing and preserves an existing destination on failure", async () => {
  const removedNode = structuredClone(fixture);
  removedNode.nodes = [{ name: "Panel", mesh: 0 }];
  const mergedMaterial = structuredClone(fixture);
  mergedMaterial.materials = [{ name: "Paint" }];
  for (const result of [fixture, removedNode, mergedMaterial]) {
    const dir = await temporary();
    try {
      const { run, input, output } = await optimization(dir, result);
      assert.equal(run.status, result === fixture ? 0 : 1, run.stderr);
      assert.equal(
        await readFile(output, "utf8"),
        result === fixture ? JSON.stringify(fixture) : "prior destination",
      );
      assert.equal(await readFile(input, "utf8"), JSON.stringify(fixture));
      assert((await readdir(dir)).every((name) => !name.startsWith(".gltf-optimize-")));
    } finally {
      await rm(dir, { recursive: true, force: true });
    }
  }
});

test("static mounts follow their real root, serve regular files, and omit wildcard CORS", async () => {
  const dir = await temporary();
  let server;
  try {
    const assets = join(dir, "assets");
    await mkdir(assets);
    await writeFile(join(assets, "mesh.gltf"), "model");
    await writeFile(join(dir, "unmounted.txt"), "not a mounted asset");
    await symlink(join(dir, "unmounted.txt"), join(assets, "reference.txt"));
    await symlink(join(assets, "mesh.gltf"), join(assets, "local-reference.gltf"));
    await symlink(assets, join(dir, "mounted-assets"));
    server = await startServer({
      mounts: { "/models/": join(dir, "mounted-assets") },
      three: null,
    });
    for (const file of ["mesh.gltf", "local-reference.gltf"]) {
      const response = await fetch(`${server.origin}/models/${file}`);
      assert.equal(response.status, 200);
      assert.equal(await response.text(), "model");
      assert.equal(response.headers.get("access-control-allow-origin"), null);
    }
    assert.equal((await fetch(`${server.origin}/models/reference.txt`)).status, 404);
    assert.equal((await fetch(`${server.origin}/models/`)).status, 404);
  } finally {
    await server?.close();
    await rm(dir, { recursive: true, force: true });
  }
});

test("viewer decoder setup and inspection recipes use the selected Three.js decoder assets", async () => {
  const server = await startServer({ mounts: {}, three: null });
  const dir = await temporary();
  try {
    const response = await fetch(`${server.origin}/decoder-paths.mjs`);
    assert.equal(response.status, 200);
    const { configureDecoders } = await import(
      `data:text/javascript,${encodeURIComponent(await response.text())}`
    );
    const html = await (await fetch(`${server.origin}/viewer.html`)).text();
    const module = /<script type="module">([\s\S]*?)<\/script>/.exec(html)[1];
    const bootstrap = module
      .slice(0, module.indexOf(";", module.indexOf("const loader =")) + 1)
      .split("\n")
      .filter((line) => !line.trimStart().startsWith("import "))
      .join("\n")
      .replaceAll('import.meta.resolve("three")', "threeModule");
    const model = join(dir, "compressed.gltf");
    await writeFile(
      model,
      JSON.stringify({
        ...fixture,
        extensionsUsed: ["KHR_draco_mesh_compression", "KHR_texture_basisu"],
      }),
    );
    const report = await inspect(model);
    for (const base of [
      "http://127.0.0.1:1234/three/",
      "https://cdn.jsdelivr.net/npm/three@0.184.0/",
      "https://cdn.jsdelivr.net/npm/three@0.186.1/",
    ]) {
      class Decoder {
        setDecoderPath(path) {
          this.path = path;
          return this;
        }
        setTranscoderPath(path) {
          this.path = path;
          return this;
        }
        detectSupport(renderer) {
          this.renderer = renderer;
          return this;
        }
      }
      const loader = {
        setDRACOLoader(value) {
          this.draco = value;
          return this;
        },
        setKTX2Loader(value) {
          this.ktx2 = value;
          return this;
        },
        setMeshoptDecoder(value) {
          this.meshopt = value;
          return this;
        },
      };
      configureDecoders(
        loader,
        {
          DRACOLoader: Decoder,
          KTX2Loader: Decoder,
          MeshoptDecoder: "meshopt",
          renderer: "renderer",
        },
        `${base}build/three.module.js`,
      );
      assert.equal(loader.draco.path, `${base}examples/jsm/libs/draco/gltf/`);
      assert.equal(loader.ktx2.path, `${base}examples/jsm/libs/basis/`);
      assert.equal(loader.meshopt, "meshopt");
      delete loader.draco;
      delete loader.ktx2;
      delete loader.meshopt;
      runInNewContext(bootstrap, {
        configureDecoders,
        GLTFLoader: class {
          constructor() {
            return loader;
          }
        },
        DRACOLoader: Decoder,
        KTX2Loader: Decoder,
        MeshoptDecoder: "meshopt",
        THREE: {
          WebGLRenderer: class {},
          Scene: class {},
          PerspectiveCamera: class {},
          PMREMGenerator: class {
            fromScene() {
              return { texture: {} };
            }
          },
        },
        RoomEnvironment: class {},
        URLSearchParams,
        window: {},
        location: { search: "" },
        document: { body: { classList: { add() {} } } },
        threeModule: `${base}build/three.module.js`,
      });
      assert.equal(loader.draco.path, `${base}examples/jsm/libs/draco/gltf/`);
      assert.equal(loader.ktx2.path, `${base}examples/jsm/libs/basis/`);
      for (const decoder of report.decoders) {
        runInNewContext(decoder.wiring.replaceAll("import.meta.resolve('three')", "threeModule"), {
          loader,
          DRACOLoader: Decoder,
          KTX2Loader: Decoder,
          renderer: "renderer",
          URL,
          threeModule: `${base}build/three.module.js`,
        });
      }
      assert.equal(loader.draco.path, `${base}examples/jsm/libs/draco/gltf/`);
      assert.equal(loader.ktx2.path, `${base}examples/jsm/libs/basis/`);
    }
  } finally {
    await server.close();
    await rm(dir, { recursive: true, force: true });
  }
});
