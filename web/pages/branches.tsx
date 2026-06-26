import { Layout } from "../components/Layout";
import { PageGuard } from "../components/PageGuard";
import { StatusBadge } from "../components/StatusBadge";
import { ErrorBanner, EmptyState, LoadingState } from "../components/StateViews";
import { useAsyncData } from "../hooks/useAsyncData";
import { getBranches } from "../lib/api";
import { RepoConfig } from "../lib/types";

function BranchesContent({ config }: { config: RepoConfig }) {
  const { data, error, loading } = useAsyncData(() => getBranches(config), [config.owner, config.repo, config.base_branch]);
  if (loading) return <LoadingState label="Loading branches" />;
  if (error) return <ErrorBanner message={error} />;
  if (!data || data.length === 0) return <EmptyState title="No branches found." />;

  return (
    <section className="table-panel">
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Branch</th>
              <th>Last commit</th>
              <th>Committer</th>
              <th>Open PR</th>
              <th>Stale</th>
              <th>Ahead</th>
              <th>Behind</th>
            </tr>
          </thead>
          <tbody>
            {data.map((branch) => (
              <tr key={branch.name}>
                <td><code>{branch.name}</code></td>
                <td>{formatDate(branch.last_commit_date)}</td>
                <td>{branch.last_committer || "Unknown"}</td>
                <td>{branch.has_open_pr ? <StatusBadge label="Ready to review" /> : "No"}</td>
                <td>{branch.stale ? <StatusBadge label="Stale branch" /> : "No"}</td>
                <td>{branch.ahead_by ?? "Unknown"}</td>
                <td>{branch.behind_by ?? "Unknown"}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </section>
  );
}

function formatDate(value?: string) {
  if (!value) return "Unknown";
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(new Date(value));
}

export default function BranchesPage() {
  return (
    <Layout title="Branches">
      <PageGuard>{(config) => <BranchesContent config={config} />}</PageGuard>
    </Layout>
  );
}
