type BadgeTone = "neutral" | "success" | "warning" | "danger" | "info";

const toneByLabel: Record<string, BadgeTone> = {
  "Ready to merge": "success",
  Merged: "success",
  "Checks failing": "danger",
  "Merge conflict": "danger",
  "Needs reviewer": "warning",
  "Stale branch": "warning",
  "Draft PR": "info",
  "Ready to review": "info",
  passing: "success",
  failing: "danger",
  pending: "warning",
  approved: "success",
  changes_requested: "danger",
  needs_review: "warning"
};

export function StatusBadge({ label }: { label: string }) {
  const tone = toneByLabel[label] || "neutral";
  return <span className={`status-badge ${tone}`}>{humanize(label)}</span>;
}

export function humanize(value?: string | number | null) {
  if (value === undefined || value === null || value === "") return "Unknown";
  return String(value).replace(/_/g, " ");
}
