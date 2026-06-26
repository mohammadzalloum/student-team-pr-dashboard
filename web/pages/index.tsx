import { useState } from "react";

import { Layout } from "../components/Layout";
import { RepoConfigForm } from "../components/RepoConfigForm";
import { SummaryStrip } from "../components/SummaryStrip";
import { useRepoConfig } from "../hooks/useRepoConfig";
import { RepoConfig } from "../lib/types";

export default function HomePage() {
  const { config, loaded, setConfig } = useRepoConfig();
  const [savedConfig, setSavedConfig] = useState<RepoConfig | null>(null);
  const activeConfig = savedConfig || config;

  return (
    <Layout title="Repository Configuration">
      <section className="workspace-panel">
        <RepoConfigForm
          initial={loaded ? activeConfig : null}
          onSaved={(nextConfig) => {
            setSavedConfig(nextConfig);
            setConfig(nextConfig);
          }}
        />
      </section>

      {activeConfig ? (
        <SummaryStrip
          items={[
            { label: "Owner", value: activeConfig.owner },
            { label: "Repository", value: activeConfig.repo },
            { label: "Base", value: activeConfig.base_branch || "main" }
          ]}
        />
      ) : null}
    </Layout>
  );
}
