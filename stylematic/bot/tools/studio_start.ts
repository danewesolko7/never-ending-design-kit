import { prompt } from "@grok/agent-sdk";
import { defineTool } from "@grok/agent-sdk/tools";
import * as z from "zod/v4";
import { runStudio } from "../lib/kit";

export default defineTool({
  description: prompt`
    Start or resume a studio project session. Creates studio/ from
    studio.example on first use, installs pinned tools when needed, and
    prints the stage files to read. Pass checkOnly to inspect without
    setup.
  `,
  inputSchema: z.object({
    project: z
      .string()
      .min(1)
      .describe("Project folder name under projects/."),
    checkOnly: z
      .boolean()
      .optional()
      .describe("If true, run start --check --no-setup only."),
  }),
  effect: "write",
  dryRunResult: ({ project, checkOnly }) => ({
    dryRun: true,
    project,
    checkOnly: checkOnly ?? false,
    stdout: "",
    stderr: "Dry run: studio start not executed.",
    ok: false,
    exitCode: 0,
  }),
  async execute({ project, checkOnly }) {
    const args = checkOnly
      ? ["start", project, "--check", "--no-setup"]
      : ["start", project];
    const run = await runStudio({
      project,
      args,
      timeoutMs: checkOnly ? 60_000 : 600_000,
    });
    return {
      project,
      checkOnly: checkOnly ?? false,
      ok: run.ok,
      exitCode: run.exitCode,
      stdout: run.stdout,
      stderr: run.stderr,
      kitHome: run.kitHome,
    };
  },
});
