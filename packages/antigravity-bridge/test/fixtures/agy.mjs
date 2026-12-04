#!/usr/bin/env node

import { spawn } from "node:child_process";
import { once } from "node:events";
import { readFileSync } from "node:fs";
import { setTimeout as delay } from "node:timers/promises";
import { fileURLToPath } from "node:url";

function emit(event) {
  process.stdout.write(`${JSON.stringify(event)}\n`);
}

function result(response, fields = {}) {
  emit({
    event: "result",
    result: {
      conversation_id: "fake-conversation",
      status: "SUCCESS",
      response,
      duration_seconds: 6.88,
      usage: {
        input_tokens: 10,
        output_tokens: 5,
        thinking_tokens: 3,
        cache_read_tokens: 2,
        total_tokens: 18,
      },
      ...fields,
    },
  });
}

function step(step_type, text_delta) {
  return { event: "step_update", step_update: { step_type, text_delta, state: "ACTIVE" } };
}

const args = process.argv.slice(2);
switch (args[1]) {
  case "answer": {
    result("The fake answer.");
    break;
  }
  case "usage-uncached-input": {
    result("Usage sample.", {
      usage: {
        input_tokens: 2189,
        output_tokens: 5409,
        thinking_tokens: 100,
        cache_read_tokens: 10_449,
        total_tokens: 18_147,
      },
    });
    break;
  }
  case "stream": {
    emit({ event: "init", conversation_id: "fake-conversation" });
    emit({ event: "future_event", extra: true });
    emit({ event: "step_update" });
    emit({ event: "step_update", step_update: {} });
    emit(step("agent_response", 42));
    process.stdout.write("not JSON\nnull\n[]\n");
    emit(step("checkpoint"));
    const line = Buffer.from(`${JSON.stringify(step("agent_response", "✅ Hello"))}\r\n`);
    const split = line.indexOf(Buffer.from("✅")) + 1;
    process.stdout.write(line.subarray(0, split));
    await delay(25);
    process.stdout.write(line.subarray(split));
    emit(step("agent_response", " world"));
    process.stdout.write(
      JSON.stringify({ event: "result", result: { status: "SUCCESS", response: "Final answer." } }),
    );
    break;
  }
  case "abort": {
    process.on("SIGTERM", () => {});
    result("A result before process exit is not a success.");
    emit(step("agent_response", String(process.pid)));
    await delay(4000);
    break;
  }
  case "tree":
  case "orphaned-tree":
  case "oversized-tree":
  case "completed-tree": {
    const descendant = spawn(
      process.execPath,
      [fileURLToPath(import.meta.url), "-p", "descendant"],
      {
        stdio:
          args[1] === "completed-tree"
            ? ["ignore", "ignore", "ignore", "ipc"]
            : ["ignore", "inherit", "inherit", "ipc"],
      },
    );
    await once(descendant, "message");
    descendant.disconnect();
    descendant.unref();
    emit(step("agent_response", `${String(process.pid)}:${String(descendant.pid)}`));
    if (args[1] === "oversized-tree") process.stdout.write("x".repeat(8 * 1024 * 1024 + 1));
    if (args[1] === "tree" || args[1] === "oversized-tree") await delay(4000);
    result("Tree finished.", { usage: undefined });
    break;
  }
  case "descendant": {
    process.on("SIGTERM", () => {});
    process.send("ready");
    await delay(4500);
    break;
  }
  case "auth": {
    process.stderr.write("Authentication ");
    await delay(25);
    process.stderr.write("required: no session.\n");
    process.exitCode = 1;
    break;
  }
  case "auth-success": {
    process.stderr.write("authentication required for optional integration\n");
    result("Signed in for this run.", { usage: undefined });
    break;
  }
  case "oversized": {
    process.stdout.write("x".repeat(8 * 1024 * 1024 + 1));
    result("Do not return this answer.");
    break;
  }
  case "exit": {
    process.stderr.write(
      `An old diagnostic.\n${"•".repeat(3000)}\nSynthetic secret from stderr.\n`,
    );
    result("Not a successful run.");
    process.exitCode = 2;
    break;
  }
  case "signal": {
    process.kill(process.pid, "SIGTERM");
    break;
  }
  case "failed": {
    result(undefined, { status: "FAILED", error: "Task refused." });
    break;
  }
  case "failed-without-message": {
    result(undefined, { status: "FAILED" });
    break;
  }
  case "missing": {
    emit(step("agent_response", "Only a delta."));
    break;
  }
  case "missing-answer": {
    result();
    break;
  }
  case "long-lines": {
    const text = "visible line\n".repeat(2100);
    emit(step("agent_response", text));
    emit(step("agent_response", "Ignore this after truncation."));
    emit(step("checkpoint"));
    result(text);
    break;
  }
  case "long-bytes": {
    result("✅".repeat(20_000), { denied_actions: [{ action: "command", display_name: "Bash" }] });
    break;
  }
  case "denied": {
    result("I could not run the command.", {
      denied_actions: [
        null,
        {},
        { action: "command", display_name: "Bash\nTool" },
        { display_name: "Read" },
      ],
      usage: { input_tokens: 0, thinking_tokens: -1, total_tokens: "10" },
    });
    break;
  }
  case "usage-incomplete-total": {
    result("Usage sample.", { usage: { total_tokens: 42 } });
    break;
  }
  case "usage-unreconciled": {
    result("Usage sample.", { usage: { input_tokens: 1, output_tokens: 2, total_tokens: 42 } });
    break;
  }
  case "many-denied": {
    result("Restricted run.", {
      denied_actions: Array.from({ length: 25 }, () => ({
        action: "command",
        display_name: "L".repeat(1000),
      })),
    });
    break;
  }
  default: {
    result(JSON.stringify({ args, cwd: process.cwd(), stdin: readFileSync(0, "utf8") }), {
      usage: undefined,
    });
  }
}
