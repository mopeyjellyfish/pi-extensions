import { execFile } from "node:child_process";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

import { describe, expect, it } from "vitest";

const execute = promisify(execFile);
const packageRoot = fileURLToPath(new URL("../", import.meta.url));

const pythonHelpers = [
  "blender-game-asset-pipeline/scripts/box_score.py",
  "blender-game-asset-pipeline/scripts/fetch_polyhaven_cc0.py",
  "game-loop-and-visual-critic/scripts/analyze_filmstrip.py",
  "sim-feel-and-continuity-lab/scripts/audit_sim_trace.py",
  "threejs-visual-validation/scripts/measure.py",
  "webaudio-foley-and-mix/scripts/render_audio_diagnostics.py",
];

describe("shipped game helpers", () => {
  it.each(pythonHelpers)("verifies synthetic pass/fail behavior: %s", async (helper) => {
    expect.hasAssertions();
    const result = await execute("python3", [`skills/${helper}`, "--self-test"], {
      cwd: packageRoot,
      timeout: 15_000,
      env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1" },
    });
    expect(result.stdout).toMatch(/self-test passed/iu);
    expect(result.stderr).toBe("");
  });

  it("exercises Node CLI, model inspection, static serving, and runtime diagnostics", async () => {
    expect.hasAssertions();
    const result = await execute(
      process.execPath,
      ["--test", "--test-reporter=tap", "test/helpers.mjs", "test/review-regressions.mjs"],
      {
        cwd: packageRoot,
        timeout: 15_000,
      },
    );
    expect(result.stdout).toContain("# fail 0");
    expect(result.stderr).toBe("");
  });

  it.each(["convert_blender_test.py", "review_regressions_test.py"])(
    "exercises offline Python process boundaries: %s",
    async (script) => {
      expect.hasAssertions();
      const result = await execute("python3", [`test/${script}`], {
        cwd: packageRoot,
        timeout: 15_000,
        env: { ...process.env, PYTHONDONTWRITEBYTECODE: "1" },
      });
      expect(result.stderr).toContain("OK");
    },
  );
});
