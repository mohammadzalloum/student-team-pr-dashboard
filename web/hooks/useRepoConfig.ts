import { useSyncExternalStore } from "react";

import { getStoredRepoConfig, storeRepoConfig } from "../lib/config";
import { RepoConfig } from "../lib/types";

const CONFIG_EVENT = "student-team-pr-dashboard:repo-config-change";

function subscribe(callback: () => void) {
  if (typeof window === "undefined") return () => undefined;
  window.addEventListener("storage", callback);
  window.addEventListener(CONFIG_EVENT, callback);
  return () => {
    window.removeEventListener("storage", callback);
    window.removeEventListener(CONFIG_EVENT, callback);
  };
}

function serverSnapshot() {
  return null;
}

export function useRepoConfig() {
  const config = useSyncExternalStore(subscribe, getStoredRepoConfig, serverSnapshot);

  function setConfig(nextConfig: RepoConfig) {
    storeRepoConfig(nextConfig);
    if (typeof window !== "undefined") {
      window.dispatchEvent(new Event(CONFIG_EVENT));
    }
  }

  return { config, loaded: true, setConfig };
}
