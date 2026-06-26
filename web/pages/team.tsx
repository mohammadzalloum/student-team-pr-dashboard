import { Layout } from "../components/Layout";
import { PageGuard } from "../components/PageGuard";
import { ErrorBanner, EmptyState, LoadingState } from "../components/StateViews";
import { useAsyncData } from "../hooks/useAsyncData";
import { getTeam } from "../lib/api";
import { RepoConfig } from "../lib/types";

function TeamContent({ config }: { config: RepoConfig }) {
  const { data, error, loading } = useAsyncData(() => getTeam(config), [config.owner, config.repo, config.base_branch]);
  if (loading) return <LoadingState label="Loading team summary" />;
  if (error) return <ErrorBanner message={error} />;
  if (!data || data.length === 0) return <EmptyState title="No contributor activity found." />;

  return (
    <section className="table-panel">
      <div className="table-scroll">
        <table>
          <thead>
            <tr>
              <th>Member</th>
              <th>PRs opened</th>
              <th>PRs merged</th>
              <th>Commits</th>
              <th>Files changed</th>
              <th>Reviews</th>
              <th>Branches</th>
              <th>Latest activity</th>
            </tr>
          </thead>
          <tbody>
            {data.map((member) => (
              <tr key={member.username}>
                <td>{member.username}</td>
                <td>{member.prs_opened}</td>
                <td>{member.prs_merged}</td>
                <td>{member.commits}</td>
                <td>{member.files_changed}</td>
                <td>{member.reviews_submitted}</td>
                <td>{member.branches_owned.length ? member.branches_owned.join(", ") : "None detected"}</td>
                <td>{formatDate(member.latest_activity)}</td>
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

export default function TeamPage() {
  return (
    <Layout title="Team Summary">
      <PageGuard>{(config) => <TeamContent config={config} />}</PageGuard>
    </Layout>
  );
}
