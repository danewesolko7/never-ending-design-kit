import { prompt } from "@grok/agent-sdk";
import { defineTool } from "@grok/agent-sdk/tools";
import * as z from "zod/v4";
import { runStudio } from "../lib/kit";

export default defineTool({
  description: prompt`
    Show where a studio project stands: stage, pending gate, last
    decisions, open items, and budget. Runs gate --status and
    start --check --no-setup.
  `,
  inputSchema: z.object({
    project: z
      .string()
      .min(1)
      .describe("Project folder name under projects/."),
  }),
  effect: "read",
  async execute({ project }) {
    const status = await runStudio({
      project,
      args: ["gate", "--status"],
      timeoutMs: 60_000,
    });
    const check = await runStudio({
      project,
      args: ["start", project, "--check", "--no-setup"],
      timeoutMs: 60_000,
    });
    return {
      project,
      statusOk: status.ok,
      statusExitCode: status.exitCode,
      statusStdout: status.stdout,
      statusStderr: status.stderr,
      checkOk: check.ok,
      checkExitCode: check.exitCode,
      checkStdout: check.stdout,
      checkStderr: check.stderr,
    };
  },
});
