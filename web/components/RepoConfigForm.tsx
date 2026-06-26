import { CheckCircle2, Save } from "lucide-react";
import { FormEvent, useState } from "react";

import { storeRepoConfig } from "../lib/config";
import { validateConfig } from "../lib/api";
import { RepoConfig } from "../lib/types";
import { ErrorBanner } from "./StateViews";

type Props = {
  initial?: RepoConfig | null;
  onSaved?: (config: RepoConfig) => void;
};

export function RepoConfigForm({ initial, onSaved }: Props) {
  const [owner, setOwner] = useState(initial?.owner || "");
  const [repo, setRepo] = useState(initial?.repo || "");
  const [organization, setOrganization] = useState(initial?.organization || "");
  const [baseBranch, setBaseBranch] = useState(initial?.base_branch || "main");
  const [status, setStatus] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [saving, setSaving] = useState(false);

  async function handleSubmit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setSaving(true);
    setError(null);
    setStatus(null);

    const config: RepoConfig = {
      owner: owner.trim(),
      repo: repo.trim(),
      organization: organization.trim() || undefined,
      base_branch: baseBranch.trim() || "main"
    };

    try {
      const result = await validateConfig(config);
      storeRepoConfig(config);
      setStatus(result.repo_full_name ? `Connected to ${result.repo_full_name}` : result.message);
      onSaved?.(config);
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Could not validate repository.");
    } finally {
      setSaving(false);
    }
  }

  return (
    <form className="config-form" onSubmit={handleSubmit}>
      {error ? <ErrorBanner message={error} /> : null}
      {status ? (
        <div className="success-banner">
          <CheckCircle2 size={18} />
          <span>{status}</span>
        </div>
      ) : null}

      <div className="form-grid">
        <label>
          <span>Owner</span>
          <input value={owner} onChange={(event) => setOwner(event.target.value)} placeholder="github-user" required />
        </label>
        <label>
          <span>Repository</span>
          <input value={repo} onChange={(event) => setRepo(event.target.value)} placeholder="project-repo" required />
        </label>
        <label>
          <span>Organization</span>
          <input value={organization} onChange={(event) => setOrganization(event.target.value)} placeholder="optional" />
        </label>
        <label>
          <span>Base branch</span>
          <input value={baseBranch} onChange={(event) => setBaseBranch(event.target.value)} placeholder="main" />
        </label>
      </div>

      <button className="primary-button" type="submit" disabled={saving}>
        <Save size={17} />
        <span>{saving ? "Validating" : "Save Repository"}</span>
      </button>
    </form>
  );
}
