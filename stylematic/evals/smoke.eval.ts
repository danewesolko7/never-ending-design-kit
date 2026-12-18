import { defineEval } from "@grok/agent-sdk/evals";

export default defineEval({
  tags: ["smoke"],
  description: "studio_paths reports the kit home and studio binary.",
  async test(t) {
    await t.send(
      "Call the studio_paths tool (no project) and briefly say whether the studio binary is present.",
    );
    t.succeeded();
    t.calledTool("studio_paths");
  },
});
