import { prompt } from "@grok/agent-sdk";
import { defineTool } from "@grok/agent-sdk/tools";
import * as z from "zod/v4";
import { runStudio } from "../lib/kit";

const decideSchema = z.object({
  gate: z.string().min(1).describe("Gate id, e.g. G0 or G3a."),
  outcome: z.enum(["approve", "pick", "fixes", "stop"]),
  pick: z.number().int().positive().optional(),
  fixes: z.string().optional().describe("Semicolon-separated fix list."),
  note: z.string().optional(),
  last: z
    .boolean()
    .optional()
    .describe("True when this is the last G8 batch (triggers packaging)."),
});

export default defineTool({
  description: prompt`
    Creative-director gate actions for a studio project: ready (hand
    packet to CD), status, checklist, or decide (approve / pick / fixes
    / stop). Call decide ONLY with the human CD's exact choice — never
    invent a decision. Decide calls require human approval.
  `,
  inputSchema: z.object({
    project: z.string().min(1).describe("Project under projects/."),
    action: z.enum(["ready", "status", "checklist", "decide", "reopen"]),
    decide: decideSchema.optional(),
  }),
  effect: ({ action }) => (action === "status" || action === "checklist" ? "read" : "write"),
  needsApproval: ({ action }) => action === "decide",
  dryRunResult: ({ project, action }) => ({
    dryRun: true,
    project,
    action,
    ok: false,
    exitCode: 0,
    stdout: "",
    stderr: "Dry run: studio gate not executed.",
  }),
  async execute({ project, action, decide }) {
    let args: string[];
    if (action === "ready") {
      args = ["gate", "--ready"];
    } else if (action === "status") {
      args = ["gate", "--status"];
    } else if (action === "checklist") {
      args = ["gate", "--checklist"];
    } else if (action === "reopen") {
      args = ["gate", "--reopen"];
    } else {
      if (!decide) {
        return {
          ok: false,
          exitCode: 2,
          project,
          action,
          stdout: "",
          stderr: "decide action requires a decide object.",
        };
      }
      args = ["gate", "--decide", decide.gate];
      if (decide.outcome === "approve") args.push("--approve");
      else if (decide.outcome === "stop") args.push("--stop");
      else if (decide.outcome === "pick") {
        if (decide.pick == null) {
          return {
            ok: false,
            exitCode: 2,
            project,
            action,
            stdout: "",
            stderr: "pick outcome requires decide.pick.",
          };
        }
        args.push("--pick", String(decide.pick));
      } else {
        if (!decide.fixes?.trim()) {
          return {
            ok: false,
            exitCode: 2,
            project,
            action,
            stdout: "",
            stderr: "fixes outcome requires decide.fixes.",
          };
        }
        args.push("--fixes", decide.fixes);
      }
      if (decide.note?.trim()) args.push("--note", decide.note);
      if (decide.last) args.push("--last");
    }

    const run = await runStudio({
      project,
      args,
      timeoutMs: 120_000,
    });
    return {
      project,
      action,
      ok: run.ok,
      exitCode: run.exitCode,
      stdout: run.stdout,
      stderr: run.stderr,
      kitHome: run.kitHome,
      command: run.command,
    };
  },
});
