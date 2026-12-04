import { readdir, stat } from "node:fs/promises";
import { basename, join, relative, resolve } from "node:path";

import { glob } from "glob";
import { SemVer } from "semver";

import {
  isRecord,
  pathExists,
  readJsonFile,
  repositoryRoot,
  stringArray,
  stringRecord,
  toPosixPath,
} from "./repository.ts";

const HOST_PACKAGE = "@earendil-works/pi-coding-agent";
const REPOSITORY_URL = "git+https://github.com/mopeyjellyfish/pi-extensions.git";
const MINIMUM_NODE_VERSION = "22.20.0";
const REQUIRED_ENGINE = `>=${MINIMUM_NODE_VERSION}`;
const REQUIRED_FILES = ["LICENSE", "README.md"];
const REQUIRED_PRODUCTION_FILES = ["CHANGELOG.md"];
const REQUIRED_KEYWORDS = ["pi-package"];
const FORBIDDEN_PACKED_PATH_COMPONENTS = new Set([
  ".pi",
  ".pi-subagents",
  ".worktree",
  ".worktrees",
  "coverage",
  "sessions",
]);

const PACKAGE_LICENSE_EXCEPTIONS: Readonly<Record<string, string>> = {
  "@mopeyjellyfish/pi-frontend-developer": "MIT AND Apache-2.0",
  "@mopeyjellyfish/pi-engineering": "MIT AND Apache-2.0",
  "@mopeyjellyfish/pi-games": "MIT AND Apache-2.0",
  "@mopeyjellyfish/pi-grafana-skills": "Apache-2.0",
  "@mopeyjellyfish/pi-rust": "MIT AND BSD-3-Clause",
};
const DEFAULT_PACKAGE_LICENSE = "MIT";

export interface PackageDescriptor {
  readonly kind: "fixture" | "production";
  readonly manifest: Record<string, unknown>;
  readonly root: string;
}

interface PackageResources {
  readonly extensions: readonly string[];
  readonly prompts: readonly string[];
  readonly skills: readonly string[];
}

interface RootProfile extends PackageResources {
  readonly subagents: { readonly agents: readonly string[] };
}

function packageResources(manifest: Record<string, unknown>): PackageResources {
  const pi = manifest["pi"];
  return {
    extensions: (isRecord(pi) ? stringArray(pi["extensions"]) : undefined) ?? [],
    prompts: (isRecord(pi) ? stringArray(pi["prompts"]) : undefined) ?? [],
    skills: (isRecord(pi) ? stringArray(pi["skills"]) : undefined) ?? [],
  };
}

export function findForbiddenPackedPaths(paths: readonly string[]): string[] {
  return paths.filter((path) => {
    const normalized = toPosixPath(path).replace(/^\.\//u, "");
    const components = normalized.split("/");
    return (
      normalized.startsWith("/") ||
      /^[A-Za-z]:\//u.test(normalized) ||
      components.some((component) => FORBIDDEN_PACKED_PATH_COMPONENTS.has(component))
    );
  });
}

export async function discoverProductionPackages(
  root = repositoryRoot,
): Promise<PackageDescriptor[]> {
  const packagesRoot = join(root, "packages");
  const entries = await readdir(packagesRoot, { withFileTypes: true });
  const descriptors: PackageDescriptor[] = [];
  for (const entry of entries) {
    if (!entry.isDirectory()) {
      continue;
    }
    const packageRoot = join(packagesRoot, entry.name);
    const manifestPath = join(packageRoot, "package.json");
    if (!pathExists(manifestPath)) {
      throw new Error(`Workspace directory packages/${entry.name} is missing package.json.`);
    }
    const value = await readJsonFile(manifestPath);
    if (!isRecord(value)) {
      throw new Error(`packages/${entry.name}/package.json must contain a JSON object.`);
    }
    descriptors.push({ kind: "production", manifest: value, root: packageRoot });
  }
  return descriptors.sort((left, right) => left.root.localeCompare(right.root));
}

export async function loadFixturePackage(root = repositoryRoot): Promise<PackageDescriptor> {
  const fixtureRoot = join(root, "test", "fixtures", "minimal-extension");
  const value = await readJsonFile(join(fixtureRoot, "package.json"));
  if (!isRecord(value)) {
    throw new Error("The minimal extension fixture package.json must contain a JSON object.");
  }
  return { kind: "fixture", manifest: value, root: fixtureRoot };
}

function requireString(manifest: Record<string, unknown>, key: string, errors: string[]): string {
  const value = manifest[key];
  if (typeof value !== "string" || value.trim() === "") {
    errors.push(`${key} must be a non-empty string.`);
    return "";
  }
  return value;
}

function isSemanticVersion(value: string): boolean {
  if (value.trim() !== value || !/^\d/u.test(value)) {
    return false;
  }
  try {
    return new SemVer(value).raw === value;
  } catch {
    return false;
  }
}

function validateHostDependency(
  dependency: string,
  range: string,
  section: string,
  errors: string[],
): void {
  const hostProvided = dependency.startsWith("@earendil-works/pi-") || dependency === "typebox";
  if (!hostProvided) {
    return;
  }
  if (section !== "peerDependencies") {
    errors.push(`${dependency} is host-provided and must be a peerDependency.`);
  } else if (range !== "*") {
    errors.push(`${dependency} must use the "*" peerDependency range.`);
  }
}

function validateDependencyPlacement(
  manifest: Record<string, unknown>,
  resources: PackageResources,
  errors: string[],
): void {
  const sections = ["dependencies", "devDependencies", "optionalDependencies", "peerDependencies"];
  const seen = new Map<string, string>();
  for (const section of sections) {
    const dependencies = stringRecord(manifest[section]);
    if (manifest[section] !== undefined && dependencies === undefined) {
      errors.push(`${section} must map package names to string versions.`);
      continue;
    }
    for (const dependency of Object.keys(dependencies ?? {})) {
      const previous = seen.get(dependency);
      if (previous !== undefined) {
        errors.push(`${dependency} is declared in both ${previous} and ${section}.`);
      }
      seen.set(dependency, section);
      validateHostDependency(dependency, dependencies?.[dependency] ?? "", section, errors);
    }
  }

  const peers = stringRecord(manifest["peerDependencies"]);
  if (resources.extensions.length > 0 && peers?.[HOST_PACKAGE] === undefined) {
    errors.push(`${HOST_PACKAGE} must be declared as a peerDependency.`);
  }
}

async function resolveExtensionPatterns(
  packageRoot: string,
  patterns: readonly string[],
): Promise<string[]> {
  const resolved: string[] = [];
  for (const pattern of patterns) {
    const matches = await glob(pattern, { cwd: packageRoot, nodir: true });
    if (matches.length === 0) {
      throw new Error(`${pattern} does not match an extension entrypoint.`);
    }
    for (const match of matches) {
      const absolute = resolve(packageRoot, match);
      const packageRelative = relative(packageRoot, absolute);
      if (packageRelative.startsWith("..")) {
        throw new Error(`${pattern} resolves outside its package.`);
      }
      resolved.push(toPosixPath(absolute));
    }
  }
  return [...new Set(resolved)].sort((left, right) => left.localeCompare(right));
}

function validateIdentity(descriptor: PackageDescriptor, errors: string[]): void {
  const { kind, manifest } = descriptor;
  const name = requireString(manifest, "name", errors);
  const version = requireString(manifest, "version", errors);
  requireString(manifest, "description", errors);
  if (!isSemanticVersion(version)) {
    errors.push("version must be a semantic version.");
  }
  if (manifest["type"] !== "module") {
    errors.push('type must be "module".');
  }
  const requiredLicense = PACKAGE_LICENSE_EXCEPTIONS[name] ?? DEFAULT_PACKAGE_LICENSE;
  if (manifest["license"] !== requiredLicense) {
    errors.push(`license must be "${requiredLicense}".`);
  }
  if (kind === "production" && manifest["private"] !== undefined && manifest["private"] !== false) {
    errors.push("production package private must be absent or false.");
  }
  if (kind === "fixture" && manifest["private"] !== true) {
    errors.push("test fixture packages must be private.");
  }
  if (kind === "production" && !name.startsWith("@mopeyjellyfish/pi-")) {
    errors.push("production package names must start with @mopeyjellyfish/pi-.");
  }
  if (stringRecord(manifest["engines"])?.["node"] !== REQUIRED_ENGINE) {
    errors.push(`engines.node must be ${REQUIRED_ENGINE}.`);
  }
}

function validateManifestLists(descriptor: PackageDescriptor, errors: string[]): void {
  const resources = packageResources(descriptor.manifest);
  const files = stringArray(descriptor.manifest["files"]);
  const requiredFiles = [
    ...REQUIRED_FILES,
    ...(descriptor.kind === "production" ? REQUIRED_PRODUCTION_FILES : []),
    ...(resources.extensions.length > 0 ? ["src/"] : []),
    ...(resources.prompts.length > 0 ? ["prompts/"] : []),
    ...(resources.skills.length > 0 ? ["skills/"] : []),
  ];
  for (const requiredFile of requiredFiles) {
    if (!files?.includes(requiredFile)) {
      errors.push(`files must include ${requiredFile}.`);
    }
  }
  const keywords = stringArray(descriptor.manifest["keywords"]);
  const requiredKeywords = [
    ...REQUIRED_KEYWORDS,
    ...(resources.extensions.length > 0 ? ["pi-extension"] : []),
  ];
  for (const keyword of requiredKeywords) {
    if (!keywords?.includes(keyword)) {
      errors.push(`keywords must include ${keyword}.`);
    }
  }
}

async function resolveSkillPatterns(
  packageRoot: string,
  patterns: readonly string[],
): Promise<string[]> {
  const resolved: string[] = [];
  for (const pattern of patterns) {
    const matches = await glob(pattern, { cwd: packageRoot, nodir: false });
    if (matches.length === 0) {
      throw new Error(`${pattern} does not match a skill entrypoint.`);
    }
    for (const match of matches) {
      const absolute = resolve(packageRoot, match);
      const packageRelative = relative(packageRoot, absolute);
      if (packageRelative.startsWith("..")) {
        throw new Error(`${pattern} resolves outside its package.`);
      }
      const information = await stat(absolute);
      if (information.isDirectory()) {
        const skills = await glob(["*.md", "**/SKILL.md"], { absolute: true, cwd: absolute });
        resolved.push(...skills.map((skill) => toPosixPath(resolve(skill))));
      } else if (absolute.endsWith(".md")) {
        resolved.push(toPosixPath(absolute));
      }
    }
  }
  if (resolved.length === 0) {
    throw new Error("pi.skills must resolve to at least one Markdown skill entrypoint.");
  }
  return [...new Set(resolved)].sort((left, right) => left.localeCompare(right));
}

async function resolvePromptPatterns(
  packageRoot: string,
  patterns: readonly string[],
): Promise<string[]> {
  const resolved: string[] = [];
  for (const pattern of patterns) {
    const matches = await glob(pattern, { cwd: packageRoot, nodir: false });
    if (matches.length === 0) {
      throw new Error(`${pattern} does not match a prompt entrypoint.`);
    }
    for (const match of matches) {
      const absolute = resolve(packageRoot, match);
      if (relative(packageRoot, absolute).startsWith("..")) {
        throw new Error(`${pattern} resolves outside its package.`);
      }
      const information = await stat(absolute);
      if (information.isDirectory()) {
        const prompts = await glob("*.md", { absolute: true, cwd: absolute, nodir: true });
        resolved.push(...prompts.map((prompt) => toPosixPath(resolve(prompt))));
      } else if (absolute.endsWith(".md")) {
        resolved.push(toPosixPath(absolute));
      }
    }
  }
  if (resolved.length === 0) {
    throw new Error("pi.prompts must resolve to at least one Markdown prompt entrypoint.");
  }
  return [...new Set(resolved)].sort((left, right) => left.localeCompare(right));
}

async function validatePiResources(descriptor: PackageDescriptor, errors: string[]): Promise<void> {
  const resources = packageResources(descriptor.manifest);
  if (
    resources.extensions.length === 0 &&
    resources.prompts.length === 0 &&
    resources.skills.length === 0
  ) {
    errors.push("pi must declare at least one extension, prompt, or skill entrypoint.");
    return;
  }
  try {
    await Promise.all([
      ...(resources.extensions.length === 0
        ? []
        : [resolveExtensionPatterns(descriptor.root, resources.extensions)]),
      ...(resources.prompts.length === 0
        ? []
        : [resolvePromptPatterns(descriptor.root, resources.prompts)]),
      ...(resources.skills.length === 0
        ? []
        : [resolveSkillPatterns(descriptor.root, resources.skills)]),
    ]);
  } catch (error) {
    errors.push(error instanceof Error ? error.message : String(error));
  }
}

async function validateRequiredPaths(
  descriptor: PackageDescriptor,
  errors: string[],
): Promise<void> {
  const resources = packageResources(descriptor.manifest);
  const requiresTests =
    resources.extensions.length > 0 ||
    stringRecord(descriptor.manifest["scripts"])?.["test"] !== undefined;
  const requiredPaths = [
    "LICENSE",
    "README.md",
    "package.json",
    ...(resources.extensions.length > 0 ? ["src/index.ts"] : []),
    ...(resources.prompts.length > 0 ? ["prompts"] : []),
    ...(resources.skills.length > 0 ? ["skills"] : []),
  ];
  if (descriptor.kind === "production") {
    requiredPaths.push("CHANGELOG.md", ...(requiresTests ? ["test"] : []));
    if (resources.extensions.length > 0) {
      requiredPaths.push("tsconfig.json");
    }
  }
  for (const requiredPath of requiredPaths) {
    if (!pathExists(join(descriptor.root, requiredPath))) {
      errors.push(`${requiredPath} is required.`);
    }
  }
  if (descriptor.kind === "production" && requiresTests) {
    const tests = await glob("test/**/*.test.ts", { cwd: descriptor.root, nodir: true });
    if (tests.length === 0) {
      errors.push("at least one test/**/*.test.ts file is required.");
    }
  }
}

function validateRepositoryMetadata(descriptor: PackageDescriptor, errors: string[]): void {
  if (descriptor.kind !== "production") {
    return;
  }
  const repository = descriptor.manifest["repository"];
  if (!isRecord(repository) || repository["type"] !== "git") {
    errors.push("repository.type must be git.");
  }
  if (!isRecord(repository) || repository["url"] !== REPOSITORY_URL) {
    errors.push(`repository.url must be ${REPOSITORY_URL}.`);
  }
  const expectedDirectory = toPosixPath(relative(repositoryRoot, descriptor.root));
  if (!isRecord(repository) || repository["directory"] !== expectedDirectory) {
    errors.push(`repository.directory must be ${expectedDirectory}.`);
  }
  const scripts = stringRecord(descriptor.manifest["scripts"]);
  const resources = packageResources(descriptor.manifest);
  const requiredScripts = resources.extensions.length > 0 ? ["test", "typecheck"] : [];
  for (const script of requiredScripts) {
    if (scripts?.[script] === undefined) {
      errors.push(`scripts.${script} is required.`);
    }
  }
}

export async function validatePackage(descriptor: PackageDescriptor): Promise<string[]> {
  const errors: string[] = [];
  const resources = packageResources(descriptor.manifest);
  validateIdentity(descriptor, errors);
  validateManifestLists(descriptor, errors);
  await validatePiResources(descriptor, errors);
  validateDependencyPlacement(descriptor.manifest, resources, errors);
  await validateRequiredPaths(descriptor, errors);
  validateRepositoryMetadata(descriptor, errors);
  return errors.map((error) => `${basename(descriptor.root)}: ${error}`);
}

export async function resolvePackageEntrypoints(descriptor: PackageDescriptor): Promise<string[]> {
  const extensions = packageResources(descriptor.manifest).extensions;
  if (extensions.length === 0) {
    return [];
  }
  return await resolveExtensionPatterns(descriptor.root, extensions);
}

export async function resolvePackagePrompts(descriptor: PackageDescriptor): Promise<string[]> {
  const prompts = packageResources(descriptor.manifest).prompts;
  if (prompts.length === 0) {
    return [];
  }
  return await resolvePromptPatterns(descriptor.root, prompts);
}

export async function resolvePackageSkills(descriptor: PackageDescriptor): Promise<string[]> {
  const skills = packageResources(descriptor.manifest).skills;
  if (skills.length === 0) {
    return [];
  }
  return await resolveSkillPatterns(descriptor.root, skills);
}

function nodeTypesMatchMinimumRuntime(value: unknown): boolean {
  if (typeof value !== "string" || !isSemanticVersion(value)) {
    return false;
  }
  const minimum = new SemVer(MINIMUM_NODE_VERSION);
  const nodeTypes = new SemVer(value);
  return minimum.major === nodeTypes.major && minimum.minor === nodeTypes.minor;
}

function validateRootRuntime(value: Record<string, unknown>, errors: string[]): void {
  if (stringRecord(value["engines"])?.["node"] !== REQUIRED_ENGINE) {
    errors.push(`Root engines.node must be ${REQUIRED_ENGINE}.`);
  }
  const nodeTypes = stringRecord(value["devDependencies"])?.["@types/node"];
  if (!nodeTypesMatchMinimumRuntime(nodeTypes)) {
    const minimum = new SemVer(MINIMUM_NODE_VERSION);
    errors.push(
      `Root @types/node must remain on the ${String(minimum.major)}.${String(minimum.minor)}.x minimum-runtime line.`,
    );
  }
}

const ROOT_PROFILE: RootProfile = {
  extensions: [
    "./packages/antigravity-bridge/src/index.ts",
    "./packages/frontend-developer/src/index.ts",
    "./packages/hashline/src/index.ts",
    "./packages/playwright-cleanup/src/index.ts",
    "./packages/question/src/index.ts",
    "./packages/simple-english/src/index.ts",
    "./packages/status-line/src/index.ts",
    "./packages/todo/src/index.ts",
    "./packages/web-search/src/index.ts",
    "./packages/worktrunk/src/index.ts",
    "./node_modules/pi-claude-bridge/src/index.ts",
    "./node_modules/pi-subagents/index.ts",
  ],
  skills: [
    "./packages/feature-flow/skills",
    "./packages/engineering/skills",
    "./packages/productivity/skills",
    "./packages/simple-english/skills",
    "./packages/git-conventions/skills",
    "./packages/github/skills",
    "./packages/worktrunk/skills",
    "./packages/frontend-developer/skills",
    "./packages/go/skills",
    "./packages/grafana-skills/skills",
    "./packages/typescript/skills",
    "./packages/trailer-production/skills",
    "./packages/games/skills",
    "./packages/rust/skills",
  ],
  prompts: [
    "./packages/feature-flow/prompts/shape.md",
    "./packages/feature-flow/prompts/plan.md",
    "./packages/engineering/prompts",
    "./packages/productivity/prompts",
    "./packages/frontend-developer/prompts/design.md",
    "./packages/frontend-developer/prompts/improve-ui.md",
    "./packages/frontend-developer/prompts/generate-image.md",
    "./packages/trailer-production/prompts/trailer.md",
    "./packages/games/prompts/add-multiplayer.md",
    "./node_modules/pi-subagents/prompts",
  ],
  subagents: { agents: ["./agents"] },
};
const ROOT_EXTENSION_EXCEPTIONS: Readonly<Record<string, string>> = {
  "./packages/lsp/src/index.ts":
    "Pi hard-fails because pi-lsp and Hashline both register write and edit.",
};
const ROOT_DEPENDENCIES = {
  "@playwright/cli": "0.1.18",
  "pi-claude-bridge": "0.8.0",
  "pi-subagents": "0.50.0",
};

function rootProfileResourcePath(
  root: string,
  descriptor: PackageDescriptor,
  entry: string,
): string {
  return `./${toPosixPath(join(relative(root, descriptor.root), entry))}`;
}

async function validateRootProfileCompleteness(
  root: string,
  configuredProfile: PackageResources,
  errors: string[],
): Promise<void> {
  if (!pathExists(join(root, "packages"))) {
    return;
  }
  try {
    const packages = await discoverProductionPackages(root);
    for (const resource of ["extensions", "skills"] as const) {
      const required = new Set(
        packages.flatMap((descriptor) =>
          packageResources(descriptor.manifest)[resource].map((entry) =>
            rootProfileResourcePath(root, descriptor, entry),
          ),
        ),
      );
      const configured = new Set(
        configuredProfile[resource].filter((entry) => entry.startsWith("./packages/")),
      );
      const exceptions = resource === "extensions" ? ROOT_EXTENSION_EXCEPTIONS : {};
      for (const [entry, reason] of Object.entries(exceptions)) {
        if (configured.has(entry)) {
          errors.push(`Root pi.extensions must omit ${entry}: ${reason}`);
        }
        const lspPackage = packages.find(
          (descriptor) => descriptor.manifest["name"] === "@mopeyjellyfish/pi-lsp",
        );
        if (lspPackage !== undefined && !required.has(entry)) {
          errors.push(
            `Root extension exception for ${entry} is stale: @mopeyjellyfish/pi-lsp no longer declares that resource.`,
          );
        }
      }
      const missing = [...required].filter(
        (entry) => !configured.has(entry) && !Object.hasOwn(exceptions, entry),
      );
      const additional = [...configured].filter(
        (entry) => !required.has(entry) && !Object.hasOwn(exceptions, entry),
      );
      if (missing.length > 0) {
        errors.push(
          `Root pi.${resource} must include every local production ${resource.slice(0, -1)}: ${missing.join(", ")}.`,
        );
      }
      if (additional.length > 0) {
        errors.push(
          `Root pi.${resource} must not include undeclared local production ${resource.slice(0, -1)}: ${additional.join(", ")}.`,
        );
      }
    }
  } catch (error) {
    errors.push(
      `Unable to discover local production resources: ${error instanceof Error ? error.message : String(error)}`,
    );
  }
}

function validateRootSubagents(pi: Record<string, unknown>, errors: string[]): void {
  const subagents = pi["subagents"];
  if (
    !isRecord(subagents) ||
    JSON.stringify(stringArray(subagents["agents"]) ?? []) !==
      JSON.stringify(ROOT_PROFILE.subagents.agents) ||
    Object.keys(subagents).some((key) => key !== "agents")
  ) {
    errors.push(`Root pi.subagents must equal ${JSON.stringify(ROOT_PROFILE.subagents)}.`);
  }
}

function validateRootManifest(value: Record<string, unknown>, errors: string[]): void {
  if (value["private"] !== true) {
    errors.push("Root package.json must remain private.");
  }
  validateRootRuntime(value, errors);
  const workspaces = stringArray(value["workspaces"]);
  if (workspaces?.length !== 1 || workspaces[0] !== "packages/*") {
    errors.push('Root workspaces must be exactly ["packages/*"].');
  }
  const resources = packageResources(value);
  for (const key of ["extensions", "skills", "prompts"] as const) {
    if (JSON.stringify(resources[key]) !== JSON.stringify(ROOT_PROFILE[key])) {
      errors.push(`Root pi.${key} must equal ${JSON.stringify(ROOT_PROFILE[key])}.`);
    }
  }
  const pi = value["pi"];
  if (isRecord(pi)) {
    validateRootSubagents(pi, errors);
  }
  if (
    !isRecord(pi) ||
    Object.keys(pi).some((key) => !["extensions", "skills", "prompts", "subagents"].includes(key))
  ) {
    errors.push("Root pi may contain only extensions, skills, prompts, and subagents.");
  }
  const dependencies = stringRecord(value["dependencies"]) ?? {};
  if (JSON.stringify(dependencies) !== JSON.stringify(ROOT_DEPENDENCIES)) {
    errors.push(`Root dependencies must equal ${JSON.stringify(ROOT_DEPENDENCIES)}.`);
  }
}

export async function validateRootProfile(root = repositoryRoot): Promise<string[]> {
  const value = await readJsonFile(join(root, "package.json"));
  if (!isRecord(value)) {
    return ["Root package.json must contain a JSON object."];
  }
  const errors: string[] = [];
  validateRootManifest(value, errors);
  await validateRootProfileCompleteness(root, packageResources(value), errors);
  return errors;
}
