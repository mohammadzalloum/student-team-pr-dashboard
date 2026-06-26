import { RepoConfig } from "./types";

const STORAGE_KEY = "student-team-pr-dashboard:repo-config";

export function getStoredRepoConfig(): RepoConfig | null {
  if (typeof window === "undefined") return null;
  const raw = window.localStorage.getItem(STORAGE_KEY);
  if (!raw) return null;
  try {
    const parsed = JSON.parse(raw) as RepoConfig;
    if (!parsed.owner || !parsed.repo) return null;
    return {
      owner: parsed.owner,
      repo: parsed.repo,
      organization: parsed.organization,
      base_branch: parsed.base_branch || "main"
    };
  } catch {
    return null;
  }
}

export function storeRepoConfig(config: RepoConfig): void {
  if (typeof window === "undefined") return;
  window.localStorage.setItem(STORAGE_KEY, JSON.stringify(config));
}

export function clearRepoConfig(): void {
  if (typeof window === "undefined") return;
  window.localStorage.removeItem(STORAGE_KEY);
}

export function configToQuery(config: RepoConfig): string {
  const params = new URLSearchParams({
    owner: config.owner,
    repo: config.repo,
    base_branch: config.base_branch || "main"
  });
  if (config.organization) params.set("organization", config.organization);
  return params.toString();
}
