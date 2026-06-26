import { ExternalLink } from "lucide-react";
import { useRouter } from "next/router";

import { Layout } from "../../components/Layout";
import { PageGuard } from "../../components/PageGuard";
import { StatusBadge } from "../../components/StatusBadge";
import { ErrorBanner, LoadingState } from "../../components/StateViews";
import { SummaryStrip } from "../../components/SummaryStrip";
import { useAsyncData } from "../../hooks/useAsyncData";
import { getPull } from "../../lib/api";
import { RepoConfig } from "../../lib/types";

function PullContent({ config, number }: { config: RepoConfig; number: number }) {
  const { data, error, loading } = useAsyncData(() => getPull(config, number), [config.owner, config.repo, config.base_branch, number]);

  if (loading) return <LoadingState label="Loading PR details" />;
  if (error) return <ErrorBanner message={error} />;
  if (!data) return null;

  return (
    <>
      <section className="detail-header">
        <div>
          <h2>#{data.number} {data.title}</h2>
          <p>{data.body || "No description provided."}</p>
          <div className="label-row">
            {data.labels.map((label) => <StatusBadge key={label} label={label} />)}
          </div>
        </div>
        <a className="primary-button link-button" href={data.html_url} target="_blank" rel="noreferrer">
          <ExternalLink size={17} />
          <span>Open GitHub</span>
        </a>
      </section>

      <SummaryStrip
        items={[
          { label: "Author", value: data.author },
          { label: "Merge", value: data.merge_status },
          { label: "Comments", value: data.comments_count },
          { label: "Files", value: data.changed_files },
          { label: "Commits", value: data.commits_count }
        ]}
      />

      <section className="two-column">
        <div className="workspace-panel">
          <h3>Reviewers</h3>
          <ul className="compact-list">
            {data.reviewers_requested.map((reviewer) => <li key={reviewer}>{reviewer}</li>)}
            {data.review_decisions.map((review) => (
              <li key={`${review.reviewer}-${review.submitted_at}`}>
                {review.reviewer} <StatusBadge label={review.state.toLowerCase()} />
              </li>
            ))}
            {data.reviewers_requested.length === 0 && data.review_decisions.length === 0 ? <li>No review activity.</li> : null}
          </ul>
        </div>
        <div className="workspace-panel">
          <h3>Timeline</h3>
          <ul className="compact-list">
            {data.timeline_summary.map((line) => <li key={line}>{line}</li>)}
          </ul>
        </div>
      </section>

      <section className="table-panel">
        <h3>Checks</h3>
        <div className="table-scroll">
          <table>
            <thead><tr><th>Name</th><th>Status</th><th>Conclusion</th><th>Completed</th></tr></thead>
            <tbody>
              {data.checks.map((check) => (
                <tr key={`${check.name}-${check.started_at}`}>
                  <td>{check.html_url ? <a href={check.html_url} target="_blank" rel="noreferrer">{check.name}</a> : check.name}</td>
                  <td>{check.status}</td>
                  <td><StatusBadge label={check.conclusion || "unknown"} /></td>
                  <td>{formatDate(check.completed_at)}</td>
                </tr>
              ))}
              {data.checks.length === 0 ? <tr><td colSpan={4}>No check runs found.</td></tr> : null}
            </tbody>
          </table>
        </div>
      </section>

      <section className="table-panel">
        <h3>Changed Files</h3>
        <div className="table-scroll">
          <table>
            <thead><tr><th>File</th><th>Status</th><th>Additions</th><th>Deletions</th><th>Changes</th></tr></thead>
            <tbody>
              {data.files.map((file) => (
                <tr key={file.filename}>
                  <td><code>{file.filename}</code></td>
                  <td>{file.status}</td>
                  <td className="positive">+{file.additions}</td>
                  <td className="negative">-{file.deletions}</td>
                  <td>{file.changes}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>

      <section className="table-panel">
        <h3>Commits</h3>
        <div className="table-scroll">
          <table>
            <thead><tr><th>SHA</th><th>Message</th><th>Author</th><th>Date</th></tr></thead>
            <tbody>
              {data.commits.map((commit) => (
                <tr key={commit.sha}>
                  <td><code>{commit.sha.slice(0, 7)}</code></td>
                  <td>{commit.html_url ? <a href={commit.html_url} target="_blank" rel="noreferrer">{commit.message}</a> : commit.message}</td>
                  <td>{commit.author}</td>
                  <td>{formatDate(commit.date)}</td>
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

export default function PullDetailPage() {
  const router = useRouter();
  const number = Number(router.query.number);
  return (
    <Layout title="PR Details">
      <PageGuard>{(config) => Number.isFinite(number) ? <PullContent config={config} number={number} /> : null}</PageGuard>
    </Layout>
  );
}
