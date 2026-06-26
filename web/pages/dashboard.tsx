import { ExternalLink } from "lucide-react";
import Link from "next/link";

import { Layout } from "../components/Layout";
import { PageGuard } from "../components/PageGuard";
import { StatusBadge } from "../components/StatusBadge";
import { ErrorBanner, LoadingState, EmptyState } from "../components/StateViews";
import { SummaryStrip } from "../components/SummaryStrip";
import { useAsyncData } from "../hooks/useAsyncData";
import { getPulls, getSummary } from "../lib/api";
import { RepoConfig } from "../lib/types";

function DashboardContent({ config }: { config: RepoConfig }) {
  const summary = useAsyncData(() => getSummary(config), [config.owner, config.repo, config.base_branch]);
  const pulls = useAsyncData(() => getPulls(config), [config.owner, config.repo, config.base_branch]);

  if (pulls.loading || summary.loading) return <LoadingState label="Loading dashboard" />;
  if (pulls.error) return <ErrorBanner message={pulls.error} />;
  if (!pulls.data || pulls.data.length === 0) return <EmptyState title="No pull requests found." />;

  return (
    <>
      {summary.data ? (
        <SummaryStrip
          items={[
            { label: "Open PRs", value: summary.data.open_prs },
            { label: "Merged PRs", value: summary.data.merged_prs },
            { label: "Branches", value: summary.data.branches },
            { label: "Contributors", value: summary.data.contributors }
          ]}
        />
      ) : null}

      <section className="table-panel">
        <div className="table-scroll">
          <table>
            <thead>
              <tr>
                <th>PR</th>
                <th>Author</th>
                <th>Branches</th>
                <th>Status</th>
                <th>Review</th>
                <th>Checks</th>
                <th>Files</th>
                <th>Commits</th>
                <th>Updated</th>
                <th>Link</th>
              </tr>
            </thead>
            <tbody>
              {pulls.data.map((pull) => (
                <tr key={pull.number}>
                  <td>
                    <Link href={`/pulls/${pull.number}`} className="strong-link">
                      #{pull.number} {pull.title}
                    </Link>
                    <div className="label-row">
                      {pull.labels.map((label) => (
                        <StatusBadge key={label} label={label} />
                      ))}
                    </div>
                  </td>
                  <td>{pull.author}</td>
                  <td>
                    <code>{pull.source_branch}</code>
                    <span className="muted"> to </span>
                    <code>{pull.target_branch}</code>
                  </td>
                  <td>{pull.is_merged ? "merged" : pull.state}</td>
                  <td><StatusBadge label={pull.review_state} /></td>
                  <td><StatusBadge label={pull.check_state} /></td>
                  <td>{pull.changed_files}</td>
                  <td>{pull.commits_count}</td>
                  <td>{formatDate(pull.updated_at)}</td>
                  <td>
                    <a className="icon-link" href={pull.html_url} target="_blank" rel="noreferrer" aria-label={`Open PR ${pull.number} on GitHub`}>
                      <ExternalLink size={17} />
                    </a>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </>
  );
}

function formatDate(value?: string) {
  if (!value) return "Unknown";
  return new Intl.DateTimeFormat(undefined, { dateStyle: "medium", timeStyle: "short" }).format(new Date(value));
}

export default function DashboardPage() {
  return (
    <Layout title="Pull Requests">
      <PageGuard>{(config) => <DashboardContent config={config} />}</PageGuard>
    </Layout>
  );
}
