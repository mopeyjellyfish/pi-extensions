import assert from "node:assert/strict";
import { execFileSync, spawnSync } from "node:child_process";
import { mkdtemp, mkdir, writeFile, rm, readFile, readdir, copyFile } from "node:fs/promises";
import { tmpdir } from "node:os";
import { join } from "node:path";
import { test } from "node:test";
import { fileURLToPath } from "node:url";
import { runInNewContext } from "node:vm";

import { inspect } from "../skills/threejs-model-inspect/scripts/inspect.mjs";
import { startServer } from "../skills/threejs-model-inspect/scripts/render.mjs";

const root = fileURLToPath(new URL("../", import.meta.url));
const cli = (relative, args = []) =>
  execFileSync(process.execPath, [join(root, "skills", relative), ...args], {
    encoding: "utf8",
    timeout: 10_000,
  });

for (const helper of [
  "threejs-camera-direction/scripts/camera-solve.mjs",
  "threejs-lighting-and-gi/scripts/sun-sky.mjs",
]) {
  test(`${helper} recovers known synthetic values`, () => {
    assert.match(cli(helper, ["--self-test"]), /self-test passed/);
  });
}

test("camera and sun helpers work when installed at a path containing spaces", async () => {
  const dir = await mkdtemp(join(tmpdir(), "game skill "));
  try {
    for (const name of [
      "threejs-camera-direction/scripts/camera-solve.mjs",
      "threejs-lighting-and-gi/scripts/sun-sky.mjs",
    ]) {
      const target = join(dir, name.split("/").at(-1));
      await copyFile(join(root, "skills", name), target);
      assert.match(
        execFileSync(process.execPath, [target, "--self-test"], { encoding: "utf8" }),
        /self-test passed/,
      );
    }
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
});

test("a missing browser executable rejects and removes its temporary profile", async () => {
  const dir = await mkdtemp(join(tmpdir(), "game-launch-"));
  try {
    const moduleUrl = new URL("../skills/threejs-model-inspect/scripts/render.mjs", import.meta.url)
      .href;
    const script = `import { launch } from ${JSON.stringify(moduleUrl)};
      try { await launch("missing-game-test-browser"); process.exitCode = 1; }
      catch (error) { if (error.code !== "ENOENT") throw error; }`;
    execFileSync(process.execPath, ["--input-type=module", "-e", script], {
      env: { ...process.env, TMPDIR: dir },
      timeout: 5000,
    });
    assert.deepEqual(await readdir(dir), []);
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
});

test("browser CLI startup failure closes its local server and profile", async () => {
  const dir = await mkdtemp(join(tmpdir(), "game-cli-failure-"));
  try {
    const model = join(dir, "model.gltf");
    const page = join(dir, "index.html");
    const profiles = join(dir, "profiles");
    await mkdir(profiles);
    await writeFile(model, '{"asset":{"version":"2.0"}}');
    await writeFile(page, "<html></html>");
    for (const [helper, target] of [
      ["threejs-model-inspect/scripts/render.mjs", model],
      ["threejs-scene-doctor/scripts/doctor.mjs", page],
    ]) {
      // Node is a controlled failing executable, not a browser launch.
      const result = spawnSync(process.execPath, [join(root, "skills", helper), target], {
        env: { ...process.env, CHROME_PATH: process.execPath, TMPDIR: profiles },
        timeout: 2000,
      });
      assert.equal(result.status, 1, result.stderr.toString());
      assert.deepEqual(await readdir(profiles), []);
    }
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
});

test("model inspection reports transformed bounds, triangles, and decoder requirements", async () => {
  const dir = await mkdtemp(join(tmpdir(), "game-inspect-"));
  try {
    const model = join(dir, "triangle.gltf");
    await writeFile(
      model,
      JSON.stringify({
        asset: { version: "2.0" },
        scene: 0,
        scenes: [{ nodes: [0] }],
        nodes: [{ name: "Hero", mesh: 0, translation: [3, 0, 0] }],
        meshes: [{ primitives: [{ attributes: { POSITION: 0 } }] }],
        accessors: [
          { componentType: 5126, type: "VEC3", count: 3, min: [0, 0, 0], max: [1, 2, 0] },
        ],
        extensionsUsed: ["KHR_draco_mesh_compression"],
      }),
    );
    const report = await inspect(model);
    assert.equal(report.scene.triangles, 1);
    assert.equal(report.scene.drawCalls, 1);
    assert.equal(report.decoders[0].name, "DRACOLoader");
    assert.equal(report.tree[0].threeName, "Hero");
    assert.deepEqual(report.bounds, {
      min: [3, 0, 0],
      max: [4, 2, 0],
      size: [1, 2, 0],
      center: [3.5, 1, 0],
    });
    const json = JSON.parse(cli("threejs-model-inspect/scripts/inspect.mjs", [model, "--json"]));
    assert.equal(json.scene.triangles, 1);
    const dryRun = cli("threejs-model-optimize/scripts/optimize.mjs", [
      model,
      "--preset",
      "configurator",
      "--dry-run",
    ]);
    assert.match(dryRun, /--flatten false/);
    assert.match(dryRun, /--compress meshopt/);
  } finally {
    await rm(dir, { recursive: true, force: true });
  }
});

test("render harness serves mounted assets and does not expose sibling directories", async () => {
  const dir = await mkdtemp(join(tmpdir(), "game-server-"));
  const assets = join(dir, "assets");
  const privateDir = join(dir, "assets-private");
  await mkdir(assets);
  await mkdir(privateDir);
  await writeFile(join(assets, "mesh.gltf"), '{"asset":{"version":"2.0"}}');
  await writeFile(join(privateDir, "secret.txt"), "not public");
  const server = await startServer({ mounts: { "/a/": assets }, three: null });
  try {
    const response = await fetch(`${server.origin}/a/mesh.gltf`);
    assert.equal(response.status, 200);
    assert.match(response.headers.get("content-type"), /model\/gltf/);
    assert.equal((await fetch(`${server.origin}/a/..%2fassets-private/secret.txt`)).status, 404);
    assert.equal((await fetch(`${server.origin}/unknown`)).status, 404);
    assert.equal(
      (await fetch(`${server.origin}/a/%ZZ`, { signal: AbortSignal.timeout(500) })).status,
      404,
    );
  } finally {
    await server.close();
    await rm(dir, { recursive: true, force: true });
  }
});

test("runtime doctor installs once and reports an absent renderer", async () => {
  const source = await readFile(
    join(root, "skills/threejs-scene-doctor/assets/scene-doctor.js"),
    "utf8",
  );
  const window = {};
  const context = {
    window,
    globalThis: window,
    EventTarget,
    performance,
    console,
    setTimeout,
    requestAnimationFrame: (fn) => fn(performance.now() + 50),
  };
  runInNewContext(source, context);
  const doctor = window.threejsDoctor;
  runInNewContext(source, context);
  assert.equal(window.threejsDoctor, doctor);
  const result = await doctor.report({ silent: true, sampleMs: 0 });
  assert.ok(result.findings.some((entry) => entry.code === "nothing-captured"));
});

test("browser CLI usage can be inspected without launching a browser", () => {
  assert.match(cli("threejs-model-inspect/scripts/render.mjs", ["--help"]), /Usage:/);
  // doctor requires a positional target even in help mode; it must not open it.
  assert.match(
    cli("threejs-scene-doctor/scripts/doctor.mjs", ["http://127.0.0.1:9", "--help"]),
    /Usage:/,
  );
});
