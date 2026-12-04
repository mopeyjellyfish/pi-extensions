import { fileURLToPath } from "node:url";

import { afterEach, expect, it, vi } from "vitest";

import antigravityBridge from "../src/index.ts";

import type {
  ExtensionAPI,
  ExtensionToolContext,
  ToolDefinition,
} from "@earendil-works/pi-coding-agent";

type Update = NonNullable<Parameters<ToolDefinition["execute"]>[3]>;

const fixture = fileURLToPath(new URL("fixtures/agy.mjs", import.meta.url));
const cwd = fileURLToPath(new URL("../src", import.meta.url));

function register(
  on = vi.fn<(event: string, handler: () => Promise<void>) => void>(),
): ToolDefinition {
  const registerTool = vi.fn<ExtensionAPI["registerTool"]>();
  antigravityBridge({ registerTool, on } as unknown as ExtensionAPI);
  expect(registerTool).toHaveBeenCalledTimes(1);
  const tool = registerTool.mock.calls[0]?.[0];
  if (tool === undefined) throw new Error("AskAgy was not registered.");
  expect(tool.name).toBe("AskAgy");
  return tool;
}

function run(
  input: { prompt: string; mode?: "read" | "full"; model?: string },
  signal?: AbortSignal,
  update?: Update,
) {
  return register().execute("ask-1", input, signal, update, { cwd } as ExtensionToolContext);
}

function textOf({ content }: Parameters<Update>[0]): string {
  const first = content[0];
  if (first?.type !== "text") throw new Error("Expected a text result.");
  return first.text;
}

afterEach(() => vi.unstubAllEnvs());

it("registers only AskAgy and returns the headless answer and usage", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const tool = register();

  const result = await tool.execute("ask-1", { prompt: "answer" }, undefined, undefined, {
    cwd,
  } as ExtensionToolContext);

  expect(textOf(result)).toBe("The fake answer.\nagy usage: 10 in, 5 out, 3 thinking, 2 cached");
  expect(result.usage).toEqual({
    input: 8,
    output: 8,
    reasoning: 3,
    cacheRead: 2,
    cacheWrite: 0,
    totalTokens: 18,
    cost: { input: 0, output: 0, cacheRead: 0, cacheWrite: 0, total: 0 },
  });
  expect(result.details).toMatchObject({
    conversationId: "fake-conversation",
    status: "SUCCESS",
    durationSeconds: 6.88,
    usage: {
      inputTokens: 10,
      outputTokens: 5,
      thinkingTokens: 3,
      cacheReadTokens: 2,
      totalTokens: 18,
    },
  });
});

it("streams status and accumulated text, skipping malformed events and preserving split UTF-8", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const updates: string[] = [];
  const result = await run({ prompt: "stream" }, undefined, (partial) =>
    updates.push(textOf(partial)),
  );

  expect(updates).toEqual(["agy step: checkpoint", "✅ Hello", "✅ Hello world"]);
  expect(textOf(result)).toBe("Final answer.");
  expect(result).not.toHaveProperty("usage");
});

it.each([
  { input: { prompt: "inspect; $(not-a-command)" }, flags: ["plan"] },
  { input: { prompt: "inspect", mode: "read" } as const, flags: ["plan"] },
  {
    input: { prompt: "edit", mode: "full", model: "gemini-fake" } as const,
    flags: ["accept-edits", "--model", "gemini-fake"],
  },
])("uses the expected argv, cwd and closed stdin for $input", async ({ input, flags }) => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);

  expect(JSON.parse(textOf(await run(input)))).toEqual({
    args: ["-p", input.prompt, "--output-format", "stream-json", "--mode", ...flags],
    cwd,
    stdin: "",
  });
});

it("waits for a child that ignores SIGTERM to exit on abort and never returns its answer", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const controller = new AbortController();
  let pid = 0;
  let wasLive = false;
  const pending = run({ prompt: "abort" }, controller.signal, (partial) => {
    pid = Number(textOf(partial));
    wasLive = process.kill(pid, 0);
    controller.abort();
  });

  await expect(pending).rejects.toThrow("AskAgy was cancelled.");
  expect(pid).toBeGreaterThan(0);
  expect(wasLive).toBe(true);
  expect(() => process.kill(pid, 0)).toThrow(/ESRCH/u);
});

function readPids(partial: Parameters<Update>[0]): { leader: number; descendant: number } {
  const [leader, descendant] = textOf(partial).split(":").map(Number);
  if (!leader || !descendant) throw new Error("Expected fixture PIDs.");
  return { leader, descendant };
}

function processIsLive(pid: number): boolean {
  try {
    return process.kill(pid, 0);
  } catch {
    return false;
  }
}

function killFixture(pid: number | undefined): void {
  if (pid !== undefined && processIsLive(pid)) process.kill(pid, "SIGKILL");
}

it.each(["tree", "orphaned-tree"])("stops descendants on abort: %s", async (prompt) => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const controller = new AbortController();
  let pids: ReturnType<typeof readPids> | undefined;
  const pending = run({ prompt }, controller.signal, (partial) => {
    pids = readPids(partial);
  });
  const outcome = Promise.allSettled([pending]);
  try {
    const started = await vi.waitFor(() => {
      if (pids === undefined) throw new Error("Process tree has not started.");
      if (prompt === "orphaned-tree" && processIsLive(pids.leader))
        throw new Error("Leader has not exited.");
      return pids;
    });
    controller.abort();
    expect(await outcome).toEqual([
      { status: "rejected", reason: new Error("AskAgy was cancelled.") },
    ]);
    await vi.waitFor(() => {
      expect(processIsLive(started.descendant)).toBe(false);
    });
  } finally {
    controller.abort();
    killFixture(pids?.descendant);
    await outcome;
  }
});

it("stops the process group on normal completion even if no pipe remains open", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  let pids: ReturnType<typeof readPids> | undefined;
  try {
    const result = await run({ prompt: "completed-tree" }, undefined, (partial) => {
      pids = readPids(partial);
    });
    expect(textOf(result)).toBe("Tree finished.");
    const descendant = pids?.descendant;
    if (descendant === undefined) throw new Error("Expected a fixture descendant PID.");
    await vi.waitFor(() => {
      expect(processIsLive(descendant)).toBe(false);
    });
  } finally {
    killFixture(pids?.descendant);
  }
});

it("cancels active process groups during session shutdown", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const on = vi.fn<(event: string, handler: () => Promise<void>) => void>();
  const tool = register(on);
  const shutdown = on.mock.calls.find(([event]) => event === "session_shutdown")?.[1];
  expect(shutdown).toBeTypeOf("function");
  if (shutdown === undefined) return;

  let pids: ReturnType<typeof readPids> | undefined;
  const pending = tool.execute(
    "ask-1",
    { prompt: "tree" },
    undefined,
    (partial) => {
      pids = readPids(partial);
    },
    { cwd } as ExtensionToolContext,
  );
  const outcome = Promise.allSettled([pending]);
  try {
    const started = await vi.waitFor(() => {
      if (pids === undefined) throw new Error("Process tree has not started.");
      return pids;
    });
    await shutdown();
    expect(await outcome).toEqual([
      { status: "rejected", reason: new Error("AskAgy was cancelled.") },
    ]);
    expect(processIsLive(started.leader)).toBe(false);
    await vi.waitFor(() => {
      expect(processIsLive(started.descendant)).toBe(false);
    });
  } finally {
    await shutdown();
    killFixture(pids?.descendant);
  }
});

it("does not start the process when already aborted", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", `${fixture}.missing`);

  await expect(run({ prompt: "answer" }, AbortSignal.abort())).rejects.toThrow(
    "AskAgy was cancelled.",
  );
});

it("reports a missing executable with install and sign-in help", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", `${fixture}.missing`);

  await expect(run({ prompt: "answer" })).rejects.toThrow(
    /Could not find agy.*Install.*PATH.*sign in/u,
  );
});

it("rejects a relative executable override", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", "../test/fixtures/agy.mjs");
  await expect(run({ prompt: "answer" })).rejects.toThrow(
    "PI_ANTIGRAVITY_AGY_PATH must be an absolute path.",
  );
});

it("reports permission errors at process startup", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fileURLToPath(new URL("../LICENSE", import.meta.url)));

  await expect(run({ prompt: "answer" })).rejects.toThrow("Could not start agy.");
});

it.each([
  ["auth", /authentication required.*Sign in.*terminal/u],
  ["signal", "agy exited with signal SIGTERM"],
  ["failed", "agy reported an unsuccessful result. Task refused."],
  ["failed-without-message", "agy reported an unsuccessful result."],
  ["missing", "agy did not return a valid result event."],
  ["missing-answer", "agy did not return an answer in its result event."],
  ["oversized", "agy sent an oversized JSON record."],
])("rejects a failed %s run instead of returning partial success", async (prompt, message) => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);

  await expect(run({ prompt })).rejects.toThrow(message);
});

async function errorFrom(pending: Promise<unknown>): Promise<Error> {
  try {
    await pending;
  } catch (error) {
    if (error instanceof Error) return error;
    throw error;
  }
  throw new Error("Expected a failed run.");
}

it("rejects a nonzero exit without exposing a secret from stderr", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const error = await errorFrom(run({ prompt: "exit" }));

  expect(error.message).toContain("agy exited with code 2.");
  expect(error.message).toContain("terminal for diagnostics");
  expect(error.message).not.toContain("Synthetic secret from stderr.");
  expect(error.message).not.toContain("An old diagnostic.");
});

it("accepts a successful result despite an authentication warning", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  expect(textOf(await run({ prompt: "auth-success" }))).toBe("Signed in for this run.");
});

it("stops the CLI and its descendant after an oversized record", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  let pids: ReturnType<typeof readPids> | undefined;
  try {
    await expect(
      run({ prompt: "oversized-tree" }, undefined, (partial) => {
        pids = readPids(partial);
      }),
    ).rejects.toThrow("agy sent an oversized JSON record.");
    if (pids === undefined) throw new Error("Expected fixture PIDs.");
    const { leader, descendant } = pids;
    expect(processIsLive(leader)).toBe(false);
    await vi.waitFor(() => {
      expect(processIsLive(descendant)).toBe(false);
    });
  } finally {
    killFixture(pids?.descendant);
  }
});

it("accounts for cache reads when the CLI reports them separately from input", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const result = await run({ prompt: "usage-uncached-input" });
  expect(result.usage).toMatchObject({
    input: 2189,
    output: 5509,
    reasoning: 100,
    cacheRead: 10_449,
    totalTokens: 18_147,
  });
});

it.each([
  ["usage-incomplete-total", "42 total"],
  ["usage-unreconciled", "1 in, 2 out"],
])("shows %s counts without inventing a Pi usage total", async (prompt, line) => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const result = await run({ prompt });
  expect(textOf(result)).toBe(`Usage sample.\nagy usage: ${line}`);
  expect(result).not.toHaveProperty("usage");
  expect(result.details).toMatchObject({ usage: { totalTokens: 42 } });
});

it("keeps long answers and streamed progress within their line limits", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const updates: string[] = [];
  const result = await run({ prompt: "long-lines" }, undefined, (partial) =>
    updates.push(textOf(partial)),
  );
  const text = textOf(result);

  expect(result.details).toMatchObject({ truncated: true });
  expect(text).toContain("[Output truncated.]");
  expect(text.split("\n").length).toBeLessThanOrEqual(2000);
  expect(updates).toHaveLength(2);
  expect(updates[1]).toMatch(/\[Output truncated\.\]\nagy step: checkpoint$/u);
  expect(
    updates.every(
      (update) => update.split("\n").length <= 100 && Buffer.byteLength(update) <= 8192,
    ),
  ).toBe(true);
});

it("truncates an oversized UTF-8 line without losing the denied-action notice", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const result = await run({ prompt: "long-bytes" });
  const text = textOf(result);

  expect(result.details).toMatchObject({ truncated: true });
  expect(Buffer.byteLength(text)).toBeLessThanOrEqual(50 * 1024);
  expect(text).toMatch(
    /^✅+\n\[Output truncated\.\]\nagy denied: Bash \(command\)\nagy usage: 10 in, 5 out, 3 thinking, 2 cached$/u,
  );
});

it("reports denied actions without trusting malformed entries or adding extra lines", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const result = await run({ prompt: "denied" });

  expect(textOf(result)).toBe(
    "I could not run the command.\nagy denied: Bash Tool (command), Read\nagy usage: 0 in",
  );
  expect(result.details).toMatchObject({
    deniedActions: [
      { action: "command", displayName: "Bash Tool" },
      { action: "", displayName: "Read" },
    ],
    usage: { inputTokens: 0, thinkingTokens: undefined, totalTokens: undefined },
  });
});

it("bounds the denied actions in the answer and details", async () => {
  expect.hasAssertions();
  vi.stubEnv("PI_ANTIGRAVITY_AGY_PATH", fixture);
  const result = await run({ prompt: "many-denied" });
  const text = textOf(result);

  expect(text).toMatch(/^Restricted run\.\nagy denied: .*more actions omitted\nagy usage: /u);
  expect(text.split("\n", 2)[1]?.length).toBeLessThan(500);
  expect(result.details).toHaveProperty("deniedActions.length", 5);
});
