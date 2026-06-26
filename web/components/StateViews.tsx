import { AlertTriangle, Loader2 } from "lucide-react";
import Link from "next/link";

export function LoadingState({ label = "Loading" }: { label?: string }) {
  return (
    <div className="state-panel">
      <Loader2 className="spin" size={22} />
      <span>{label}</span>
    </div>
  );
}

export function ErrorBanner({ message }: { message: string }) {
  return (
    <div className="error-banner">
      <AlertTriangle size={18} />
      <span>{message}</span>
    </div>
  );
}

export function EmptyState({ title, actionHref }: { title: string; actionHref?: string }) {
  return (
    <div className="state-panel">
      <span>{title}</span>
      {actionHref ? <Link href={actionHref}>Open configuration</Link> : null}
    </div>
  );
}
