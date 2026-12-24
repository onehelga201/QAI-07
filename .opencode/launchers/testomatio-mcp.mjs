// Launcher for the testomat.io MCP server (@testomatio/mcp).
//
// OpenCode does not load the project .env file itself, so this script reads
// TESTOMATIO_* values from .env (process environment wins) and starts the
// official package over stdio.

import { spawn } from "node:child_process";
import { existsSync, readFileSync } from "node:fs";
import { dirname, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const projectRoot = resolve(dirname(fileURLToPath(import.meta.url)), "..", "..");
const envPath = resolve(projectRoot, ".env");

function readDotEnv(path) {
  const values = {};
  if (!existsSync(path)) return values;

  for (const rawLine of readFileSync(path, "utf8").split(/\r?\n/)) {
    const line = rawLine.trim();
    if (!line || line.startsWith("#")) continue;
    const eq = line.indexOf("=");
    if (eq === -1) continue;

    const key = line.slice(0, eq).trim();
    let value = line.slice(eq + 1).trim();
    if (
      value.length >= 2 &&
      ((value.startsWith('"') && value.endsWith('"')) ||
        (value.startsWith("'") && value.endsWith("'")))
    ) {
      value = value.slice(1, -1);
    }
    if (key) values[key] = value;
  }
  return values;
}

const env = { ...readDotEnv(envPath), ...process.env };

env.TESTOMATIO_PROJECT_ID ||= "qai_07";
env.TESTOMATIO_BASE_URL ||= "https://app.testomat.io";

if (!env.TESTOMATIO_PROJECT_TOKEN && !env.TESTOMATIO_API_TOKEN) {
  console.error(
    "testomatio-mcp launcher: TESTOMATIO_PROJECT_TOKEN is not set. " +
      "Add it to .env in the project root."
  );
  process.exit(1);
}

const child = spawn("npx", ["-y", "@testomatio/mcp@latest"], {
  cwd: projectRoot,
  env,
  stdio: "inherit",
  shell: process.platform === "win32",
});

child.on("error", (error) => {
  console.error(`testomatio-mcp launcher: failed to start npx: ${error.message}`);
  process.exit(1);
});

child.on("exit", (code, signal) => {
  if (signal) process.kill(process.pid, signal);
  else process.exit(code ?? 1);
});
