import { execFile } from "node:child_process";
import { access, readFile } from "node:fs/promises";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { promisify } from "node:util";

const execFileAsync = promisify(execFile);

/** Agent project root (`stylematic/`). */
export const agentDir = path.resolve(
  path.dirname(fileURLToPath(import.meta.url)),
  "../..",
);

/**
 * Kit checkout root (parent of `stylematic/`), or `KIT_HOME` /
 * `STYLEMATIC_KIT_ROOT` when set.
 */
export function kitRoot(): string {
  return (
    process.env.STYLEMATIC_KIT_ROOT?.trim() ||
    process.env.KIT_HOME?.trim() ||
    path.resolve(agentDir, "..")
  );
}

export function studioBin(root = kitRoot()): string {
  return path.join(root, "bin", "studio");
}

export type SetupCacheStatus = {
  kitHome: string;
  nodePointer: string | null;
  nodeModules: string | null;
  axeCore: boolean;
  playwright: boolean;
  ready: boolean;
  hint: string;
};

/**
 * Read-only check of the kit setup cache (`KIT_HOME/.node` → axe-core /
 * playwright). Matches what `kitcheck.sh` expects before `--no-setup` status.
 */
export async function setupCacheStatus(
  root = kitRoot(),
): Promise<SetupCacheStatus> {
  const pointerFile = path.join(root, ".node");
  let nodeModules: string | null = null;
  try {
    const raw = (await readFile(pointerFile, "utf8")).trim();
    nodeModules = raw || null;
  } catch {
    nodeModules = null;
  }

  let axeCore = false;
  let playwright = false;
  if (nodeModules) {
    try {
      await access(path.join(nodeModules, "axe-core"));
      axeCore = true;
    } catch {
      axeCore = false;
    }
    try {
      await access(path.join(nodeModules, "playwright"));
      playwright = true;
    } catch {
      playwright = false;
    }
  }

  const ready = Boolean(nodeModules && axeCore && playwright);
  return {
    kitHome: root,
    nodePointer: pointerFile,
    nodeModules,
    axeCore,
    playwright,
    ready,
    hint: ready
      ? "Setup cache ready."
      : "Setup cache missing. Run studio_setup (or: KIT_HOME=<kit> bash engine/tools/setup.sh).",
  };
}

export type StudioRunResult = {
  ok: boolean;
  exitCode: number;
  stdout: string;
  stderr: string;
  kitHome: string;
  project: string | null;
  command: string[];
};

export type StudioRunOptions = {
  project?: string;
  args: string[];
  /** Default 120s. */
  timeoutMs?: number;
};

/**
 * Run `bin/studio` with `KIT_HOME` pointed at the kit workspace.
 * `KIT_PROJECT` is set when `project` is provided.
 */
export async function runStudio(
  options: StudioRunOptions,
): Promise<StudioRunResult> {
  const kitHome = kitRoot();
  const bin = studioBin(kitHome);
  try {
    await access(bin);
  } catch {
    return {
      ok: false,
      exitCode: 127,
      stdout: "",
      stderr: `studio binary not found at ${bin}`,
      kitHome,
      project: options.project ?? null,
      command: [bin, ...options.args],
    };
  }

  const env: NodeJS.ProcessEnv = {
    ...process.env,
    KIT_HOME: kitHome,
  };
  if (options.project?.trim()) {
    env.KIT_PROJECT = options.project.trim();
  }

  const command = [bin, ...options.args];
  try {
    const { stdout, stderr } = await execFileAsync(bin, options.args, {
      env,
      cwd: kitHome,
      timeout: options.timeoutMs ?? 120_000,
      maxBuffer: 8 * 1024 * 1024,
      encoding: "utf8",
    });
    return {
      ok: true,
      exitCode: 0,
      stdout: stdout.trimEnd(),
      stderr: stderr.trimEnd(),
      kitHome,
      project: options.project ?? null,
      command,
    };
  } catch (err) {
    const e = err as {
      code?: number | string;
      stdout?: string;
      stderr?: string;
      message?: string;
      killed?: boolean;
    };
    const exitCode =
      typeof e.code === "number" ? e.code : e.killed ? 124 : 1;
    return {
      ok: false,
      exitCode,
      stdout: (e.stdout ?? "").trimEnd(),
      stderr: (e.stderr ?? e.message ?? String(err)).trimEnd(),
      kitHome,
      project: options.project ?? null,
      command,
    };
  }
}
