import { prompt } from "@grok/agent-sdk";
import { defineTool } from "@grok/agent-sdk/tools";
import * as z from "zod/v4";
import { runStudio } from "../lib/kit";

const ALLOWED = new Set([
  "pass",
  "pass.py",
  "refs",
  "refs.py",
  "uniq",
  "uniq.py",
  "build",
  "build.py",
  "milestone",
  "milestone.py",
  "policy",
  "policy.py",
  "comply",
  "comply.py",
  "fontcheck",
  "fontcheck.py",
  "greek",
  "greek.py",
  "seed",
  "seed.py",
  "tells",
  "tells.py",
  "designmd",
  "designmd.py",
  "pack",
  "pack.py",
  "shot",
  "shot.js",
  "setup",
  "setup.sh",
  "kitcheck",
  "kitcheck.sh",
]);

export default defineTool({
  description: prompt`
    Run one never-ending design kit engine tool via studio tool <name>.
    Allowed: pass, refs, uniq, build, milestone, policy, comply,
    fontcheck, greek, seed, tells, designmd, pack, shot, setup, kitcheck
    (with or without extension). Use for craft checks and stage helpers
    after reading the stage prompt.
  `,
  inputSchema: z.object({
    project: z.string().min(1),
    tool: z.string().min(1).describe("Engine tool name, e.g. pass.py or refs."),
    args: z
      .array(z.string())
      .optional()
      .describe("Arguments passed after the tool name."),
  }),
  effect: "write",
  dryRunResult: ({ project, tool, args }) => ({
    dryRun: true,
    project,
    tool,
    args: args ?? [],
    ok: false,
    exitCode: 0,
    stdout: "",
    stderr: "Dry run: studio tool not executed.",
  }),
  async execute({ project, tool, args }) {
    const name = tool.trim();
    if (!ALLOWED.has(name)) {
      return {
        ok: false,
        exitCode: 2,
        project,
        tool: name,
        args: args ?? [],
        stdout: "",
        stderr: `Tool not allowed: ${name}. Allowed: ${[...ALLOWED].join(", ")}`,
      };
    }
    const run = await runStudio({
      project,
      args: ["tool", name, ...(args ?? [])],
      timeoutMs: 600_000,
    });
    return {
      project,
      tool: name,
      args: args ?? [],
      ok: run.ok,
      exitCode: run.exitCode,
      stdout: run.stdout,
      stderr: run.stderr,
      kitHome: run.kitHome,
    };
  },
});
