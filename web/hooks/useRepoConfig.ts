import { useCallback, useEffect, useState } from "react";

import { getStoredRepoConfig, storeRepoConfig } from "../lib/config";
import { RepoConfig } from "../lib/types";

const CONFIG_EVENT = "student-team-pr-dashboard:repo-config-change";

export function useRepoConfig() {
  const [config, setConfigState] = useState<RepoConfig | null>(null);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    function refreshConfig() {
      setConfigState(getStoredRepoConfig());
    }

    refreshConfig();
    setLoaded(true);

    window.addEventListener("storage", refreshConfig);
    window.addEventListener(CONFIG_EVENT, refreshConfig);

    return () => {
      window.removeEventListener("storage", refreshConfig);
      window.removeEventListener(CONFIG_EVENT, refreshConfig);
    };
  }, []);

  const setConfig = useCallback((nextConfig: RepoConfig) => {
    storeRepoConfig(nextConfig);
    setConfigState(nextConfig);

    if (typeof window !== "undefined") {
      window.dispatchEvent(new Event(CONFIG_EVENT));
    }
  }, []);

  return { config, loaded, setConfig };
}
