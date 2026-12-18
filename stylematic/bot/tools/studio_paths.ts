import { access } from "node:fs/promises";
import { prompt } from "@grok/agent-sdk";
import { defineTool } from "@grok/agent-sdk/tools";
import * as z from "zod/v4";
import { kitRoot, runStudio, setupCacheStatus, studioBin } from "../lib/kit";

export default defineTool({
  description: prompt`
    Locate the never-ending design kit: engine, studio folder, current
    project, whether bin/studio is present, and whether the setup cache
    (axe-core / playwright) is ready. Prefer this before start or status
    when the workspace may be fresh.
  `,
  inputSchema: z.object({
    project: z
      .string()
      .optional()
      .describe("Optional project name to resolve under projects/."),
  }),
  effect: "read",
  async execute({ project }) {
    const root = kitRoot();
    const bin = studioBin(root);
    let studioPresent = false;
    try {
      await access(bin);
      studioPresent = true;
    } catch {
      studioPresent = false;
    }

    const run = await runStudio({
      project,
      args: ["paths"],
      timeoutMs: 15_000,
    });
    const cache = await setupCacheStatus(root);

    return {
      kitHome: root,
      studioBin: bin,
      studioBinPresent: studioPresent,
      project: project ?? null,
      pathsOk: run.ok,
      pathsStdout: run.stdout,
      pathsStderr: run.stderr,
      exitCode: run.exitCode,
      setupReady: cache.ready,
      setupCache: cache,
    };
  },
});
