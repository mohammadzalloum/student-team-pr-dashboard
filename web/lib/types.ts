export type RepoConfig = {
  owner: string;
  repo: string;
  organization?: string;
  base_branch: string;
};

export type ValidateConfigResponse = {
  valid: boolean;
  message: string;
  repo_full_name?: string;
  default_branch?: string;
  private?: boolean;
};

export type RepoSummary = {
  owner: string;
  repo: string;
  full_name: string;
  default_branch: string;
  open_prs: number;
  merged_prs: number;
  closed_prs: number;
  branches: number;
  contributors: number;
  latest_activity?: string;
  rate_limit_remaining?: number;
  rate_limit_reset?: string;
};

export type PullOverview = {
  number: number;
  title: string;
  author: string;
  source_branch: string;
  target_branch: string;
  state: string;
  is_draft: boolean;
  is_merged: boolean;
  html_url: string;
  created_at: string;
  updated_at: string;
  changed_files: number;
  commits_count: number;
  review_state: string;
  mergeable_state?: string;
  check_state: string;
  labels: string[];
};

export type ReviewSummary = {
  reviewer: string;
  state: string;
  submitted_at?: string;
  html_url?: string;
};

export type CheckSummary = {
  name: string;
  status: string;
  conclusion?: string;
  html_url?: string;
  started_at?: string;
  completed_at?: string;
};

export type ChangedFile = {
  filename: string;
  status: string;
  additions: number;
  deletions: number;
  changes: number;
  patch?: string;
};

export type CommitSummary = {
  sha: string;
  message: string;
  author: string;
  date?: string;
  html_url?: string;
};

export type PullDetail = PullOverview & {
  body?: string;
  reviewers_requested: string[];
  review_decisions: ReviewSummary[];
  files: ChangedFile[];
  commits: CommitSummary[];
  checks: CheckSummary[];
  comments_count: number;
  merged_at?: string;
  merge_status: string;
  timeline_summary: string[];
};

export type BranchInfo = {
  name: string;
  last_commit_sha: string;
  last_commit_date?: string;
  last_committer?: string;
  has_open_pr: boolean;
  stale: boolean;
  ahead_by?: number;
  behind_by?: number;
  html_url?: string;
};

export type TeamMemberSummary = {
  username: string;
  prs_opened: number;
  prs_merged: number;
  commits: number;
  files_changed: number;
  latest_activity?: string;
  branches_owned: string[];
  reviews_submitted: number;
};

export type ReadinessItem = {
  key: string;
  label: string;
  passed: boolean;
  detail: string;
};

export type ReadinessResponse = {
  ready: boolean;
  items: ReadinessItem[];
};
