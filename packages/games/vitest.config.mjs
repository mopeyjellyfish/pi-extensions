import { defineConfig } from "vitest/config";

// Keep helper tests runnable from this independent package, without root-relative globs.
export default defineConfig({
  test: {
    include: ["test/**/*.test.ts"],
    testTimeout: 20_000,
  },
});
