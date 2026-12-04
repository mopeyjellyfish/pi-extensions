import { spawn } from "node:child_process";
import { isAbsolute } from "node:path";
import { setTimeout as delay } from "node:timers/promises";
import { stripVTControlCharacters } from "node:util";

import { truncateTail } from "@earendil-works/pi-coding-agent";

import { NdjsonRecordLimitError, readNdjson } from "./ndjson.ts";

import type { ChildProcess } from "node:child_process";

const STOP_GRACE_MS = 250;
const AUTH_REQUIRED =
  "agy reported authentication required. Sign in with the Antigravity CLI and try again.";
const MAX_DENIED_ACTIONS = 5;

function fail(message: string): never {
  throw new Error(`${message} Run the same agy -p command in a terminal for diagnostics.`);
}

interface AskAgyOptions {
  readonly prompt: string;
  readonly model?: string;
  readonly mode?: "read" | "full";
  readonly cwd: string;
  readonly signal: AbortSignal | undefined;
  readonly onProgress: ((kind: "text" | "status", text: string) => void) | undefined;
}

interface DeniedAction {
  readonly action: string;
  readonly displayName: string;
}

function isRecord(value: unknown): value is Record<string, unknown> {
  return typeof value === "object" && value !== null && !Array.isArray(value);
}

function shortLabel(value: unknown): string {
  return typeof value === "string"
    ? stripVTControlCharacters(value).replaceAll(/\s+/gu, " ").trim().slice(0, 80)
    : "";
}

function nonnegativeNumber(value: unknown): number | undefined {
  return typeof value === "number" && Number.isFinite(value) && value >= 0 ? value : undefined;
}

function readUsage(value: unknown) {
  if (!isRecord(value)) return;
  const usage = value;
  return {
    inputTokens: nonnegativeNumber(usage["input_tokens"]),
    outputTokens: nonnegativeNumber(usage["output_tokens"]),
    thinkingTokens: nonnegativeNumber(usage["thinking_tokens"]),
    cacheReadTokens: nonnegativeNumber(usage["cache_read_tokens"]),
    totalTokens: nonnegativeNumber(usage["total_tokens"]),
  };
}

function readDenials(value: unknown): { actions: DeniedAction[]; extraActions: boolean } {
  const actions: DeniedAction[] = [];
  if (Array.isArray(value)) {
    for (const item of value) {
      if (!isRecord(item)) continue;
      const action = shortLabel(item["action"]);
      const displayName = shortLabel(item["display_name"]);
      if (action === "" && displayName === "") continue;
      if (actions.length === MAX_DENIED_ACTIONS) return { actions, extraActions: true };
      actions.push({ action, displayName });
    }
  }
  return { actions, extraActions: false };
}

interface AgyResult {
  readonly response: string;
  readonly conversationId: string;
  readonly status: "SUCCESS";
  readonly durationSeconds: number | undefined;
  readonly usage: ReturnType<typeof readUsage>;
  readonly deniedActions: DeniedAction[];
  readonly moreDeniedActions: boolean;
}

function readResult(result: Record<string, unknown> | undefined, needsSignIn: boolean): AgyResult {
  const status = result?.["status"];
  if (result === undefined || typeof status !== "string")
    return fail(needsSignIn ? AUTH_REQUIRED : "agy did not return a valid result event.");
  if (status !== "SUCCESS") {
    const error = result["error"];
    const detail =
      typeof error === "string"
        ? truncateTail(
            stripVTControlCharacters(error)
              .replaceAll(/\p{Cc}/gu, " ")
              .trim(),
            { maxBytes: 1024 },
          ).content
        : "";
    return fail(`agy reported an unsuccessful result.${detail === "" ? "" : ` ${detail}`}`);
  }
  const response = result["response"];
  if (typeof response !== "string")
    return fail(needsSignIn ? AUTH_REQUIRED : "agy did not return an answer in its result event.");
  const { actions, extraActions } = readDenials(result["denied_actions"]);
  return {
    response: stripVTControlCharacters(response),
    conversationId: shortLabel(result["conversation_id"]),
    status,
    durationSeconds: nonnegativeNumber(result["duration_seconds"]),
    usage: readUsage(result["usage"]),
    deniedActions: actions,
    moreDeniedActions: extraActions,
  };
}

function progressFrom(step: unknown, update: AskAgyOptions["onProgress"]): void {
  if (!isRecord(step) || update === undefined) return;
  const type = step["step_type"];
  if (typeof type !== "string") return;
  if (type === "agent_response") {
    const delta = step["text_delta"];
    if (typeof delta === "string") update("text", stripVTControlCharacters(delta));
  } else {
    update("status", `agy step: ${shortLabel(type).slice(0, 24)}`);
  }
}

interface ProcessExit {
  readonly code: number | null;
  readonly exitSignal: NodeJS.Signals | null;
  readonly error: NodeJS.ErrnoException | undefined;
}

function verifyExit({ code, exitSignal, error }: ProcessExit, needsSignIn: boolean): void {
  if (error?.code === "ENOENT")
    fail("Could not find agy. Install the Antigravity CLI, add it to PATH, and sign in.");
  if (error !== undefined) fail("Could not start agy.");
  if (exitSignal !== null) fail(`agy exited with signal ${exitSignal}.`);
  if (code !== 0) fail(needsSignIn ? AUTH_REQUIRED : `agy exited with code ${String(code)}.`);
}

async function stopProcessTree(child: ChildProcess, grouped: boolean): Promise<void> {
  const pid = child.pid;
  if (pid === undefined) return;
  function send(target: number, signal: NodeJS.Signals): boolean {
    // Windows has no POSIX process groups. Stop only the direct child there.
    if (!grouped) {
      return child.exitCode === null && child.signalCode === null && child.kill(signal);
    }
    try {
      return process.kill(-target, signal);
    } catch (error) {
      if (isRecord(error) && error["code"] === "ESRCH") return false;
      throw error;
    }
  }
  if (send(pid, "SIGTERM")) {
    await delay(STOP_GRACE_MS);
    send(pid, "SIGKILL");
  }
}

function executablePath(): string {
  const override = process.env["PI_ANTIGRAVITY_AGY_PATH"];
  if (override === undefined) return "agy";
  if (!isAbsolute(override)) throw new Error("PI_ANTIGRAVITY_AGY_PATH must be an absolute path.");
  return override;
}

export async function runAgy(options: AskAgyOptions): Promise<AgyResult> {
  const { cwd, signal, onProgress } = options;
  function checkCancelled(): void {
    if (signal?.aborted === true) throw new Error("AskAgy was cancelled.");
  }
  checkCancelled();

  const args = [
    "-p",
    options.prompt,
    "--output-format",
    "stream-json",
    "--mode",
    options.mode === "full" ? "accept-edits" : "plan",
  ];
  if (options.model !== undefined) args.push("--model", options.model);
  const grouped = process.platform !== "win32";
  const child = spawn(executablePath(), args, {
    cwd,
    detached: grouped,
    stdio: ["ignore", "pipe", "pipe"],
  });

  let processError: NodeJS.ErrnoException | undefined;
  const state = { closed: false };
  const closed = new Promise<ProcessExit>((resolve) => {
    child.on("error", (error: NodeJS.ErrnoException) => {
      processError = error;
    });
    child.once("close", (code, exitSignal) => {
      state.closed = true;
      resolve({ code, exitSignal, error: processError });
    });
  });

  let stderrOverlap = "";
  let needsSignIn = false;
  child.stderr.setEncoding("utf8").on("data", (chunk: string) => {
    const combined = stderrOverlap + stripVTControlCharacters(chunk);
    needsSignIn ||= /authentication required/iu.test(combined);
    stderrOverlap = combined.slice(-32);
  });

  let stopping: Promise<void> | undefined;
  function stopTree(): void {
    if (stopping !== undefined) return;
    stopping = stopProcessTree(child, grouped);
    void stopping.catch(() => {
      // Cleanup awaits the same promise. Observe an early rejection until then.
    });
  }
  child.once("exit", stopTree);
  function stop(): void {
    stopTree();
    child.stdout.destroy();
    child.stderr.destroy();
  }
  signal?.addEventListener("abort", stop, { once: true });

  let result: Record<string, unknown> | undefined;
  let exit: ProcessExit;
  try {
    for await (const event of readNdjson(child.stdout)) {
      checkCancelled();
      if (!isRecord(event)) continue;
      if (event["event"] === "step_update") progressFrom(event["step_update"], onProgress);
      if (event["event"] === "result" && isRecord(event["result"])) result = event["result"];
    }
    exit = await closed;
  } catch (error) {
    checkCancelled();
    if (error instanceof NdjsonRecordLimitError) fail("agy sent an oversized JSON record.");
    fail("Could not read agy output.");
  } finally {
    if (!state.closed) {
      stop();
      await closed;
    }
    signal?.removeEventListener("abort", stop);
    await stopping;
  }
  checkCancelled();
  verifyExit(exit, needsSignIn);
  return readResult(result, needsSignIn);
}
