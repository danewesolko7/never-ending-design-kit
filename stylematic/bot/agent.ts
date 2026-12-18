import path from "node:path";
import { fileURLToPath } from "node:url";
import { defineAgent } from "@grok/agent-sdk";

const agentDir = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");
const kitHome =
  process.env.STYLEMATIC_KIT_ROOT?.trim() ||
  process.env.KIT_HOME?.trim() ||
  path.resolve(agentDir, "..");

export default defineAgent({
  name: "stylematic",
  description:
    "Automated front-end style guide studio: runs the never-ending design kit from brief to living system and package, with human creative-director gates.",
  model: {
    id: "grok-4.7",
    params: [
      { id: "reasoning_effort", value: "high" },
      { id: "fast", value: "true" },
    ],
  },
  // Shared kit workspace so studio/, projects/, and engine stay visible.
  local: {
    workspaceDir: kitHome,
  },
});
