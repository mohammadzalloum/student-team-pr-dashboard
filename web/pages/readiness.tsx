import { CheckCircle2, XCircle } from "lucide-react";

import { Layout } from "../components/Layout";
import { PageGuard } from "../components/PageGuard";
import { ErrorBanner, LoadingState } from "../components/StateViews";
import { useAsyncData } from "../hooks/useAsyncData";
import { getReadiness } from "../lib/api";
import { RepoConfig } from "../lib/types";

function ReadinessContent({ config }: { config: RepoConfig }) {
  const { data, error, loading } = useAsyncData(() => getReadiness(config), [config.owner, config.repo, config.base_branch]);
  if (loading) return <LoadingState label="Loading readiness" />;
  if (error) return <ErrorBanner message={error} />;
  if (!data) return null;

  return (
    <>
      <section className={data.ready ? "readiness-banner pass" : "readiness-banner fail"}>
        {data.ready ? <CheckCircle2 size={22} /> : <XCircle size={22} />}
        <strong>{data.ready ? "Ready" : "Not ready"}</strong>
      </section>

      <section className="readiness-list">
        {data.items.map((item) => (
          <article className="readiness-item" key={item.key}>
            {item.passed ? <CheckCircle2 className="pass-icon" size={22} /> : <XCircle className="fail-icon" size={22} />}
            <div>
              <h3>{item.label}</h3>
              <p>{item.detail}</p>
            </div>
          </article>
        ))}
      </section>
    </>
  );
}

export default function ReadinessPage() {
  return (
    <Layout title="Readiness Checklist">
      <PageGuard>{(config) => <ReadinessContent config={config} />}</PageGuard>
    </Layout>
  );
}
