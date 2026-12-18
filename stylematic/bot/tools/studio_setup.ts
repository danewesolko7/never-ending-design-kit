import { prompt } from "@grok/agent-sdk";
import { defineTool } from "@grok/agent-sdk/tools";
import * as z from "zod/v4";
import { runStudio, setupCacheStatus } from "../lib/kit";

export default defineTool({
  description: prompt`
    First-run kit setup: install pinned axe-core / playwright (and Chromium)
    into the shared cache, or check whether that cache is ready. Call with
    checkOnly before studio_status / studio_start --check on a fresh
    checkout. Does not invent kit tools — wraps studio tool setup.
  `,
  inputSchema: z.object({
    checkOnly: z
      .boolean()
      .optional()
      .describe(
        "If true, only report whether .node / axe-core / playwright are ready.",
      ),
    project: z
      .string()
      .optional()
      .describe(
        "Optional project name (sets KIT_PROJECT for font installs during setup).",
      ),
  }),
  effect: ({ checkOnly }) => (checkOnly ? "read" : "write"),
  dryRunResult: ({ checkOnly, project }) => ({
    dryRun: true,
    checkOnly: checkOnly ?? false,
    project: project ?? null,
    ok: false,
    exitCode: 0,
    stdout: "",
    stderr: "Dry run: studio setup not executed.",
    cache: null,
  }),
  async execute({ checkOnly, project }) {
    const before = await setupCacheStatus();
    if (checkOnly) {
      return {
        checkOnly: true,
        project: project ?? null,
        ok: before.ready,
        exitCode: before.ready ? 0 : 1,
        stdout: before.ready
          ? "setup: cache ready (check only)"
          : before.hint,
        stderr: "",
        kitHome: before.kitHome,
        cache: before,
      };
    }

    const run = await runStudio({
      project,
      args: ["tool", "setup"],
      timeoutMs: 600_000,
    });
    const after = await setupCacheStatus();
    return {
      checkOnly: false,
      project: project ?? null,
      ok: run.ok && after.ready,
      exitCode: run.ok && after.ready ? 0 : run.exitCode || 1,
      stdout: run.stdout,
      stderr: run.stderr,
      kitHome: run.kitHome,
      cache: after,
      command: run.command,
    };
  },
});
