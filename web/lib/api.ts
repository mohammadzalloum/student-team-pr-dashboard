import { configToQuery } from "./config";
import {
  BranchInfo,
  PullDetail,
  PullOverview,
  ReadinessResponse,
  RepoConfig,
  RepoSummary,
  TeamMemberSummary,
  ValidateConfigResponse
} from "./types";

const API_BASE_URL = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

export class ApiError extends Error {
  status: number;

  constructor(message: string, status: number) {
    super(message);
    this.status = status;
  }
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...init,
    headers: {
      "Content-Type": "application/json",
      ...(init?.headers || {})
    }
  });

  if (!response.ok) {
    let message = "Request failed.";
    try {
      const body = await response.json();
      message = body.detail || body.message || message;
    } catch {
      message = response.statusText || message;
    }
    throw new ApiError(message, response.status);
  }

  return response.json() as Promise<T>;
}

export function validateConfig(config: RepoConfig): Promise<ValidateConfigResponse> {
  return request<ValidateConfigResponse>("/api/config/validate", {
    method: "POST",
    body: JSON.stringify(config)
  });
}

export function getSummary(config: RepoConfig): Promise<RepoSummary> {
  return request<RepoSummary>(`/api/repo/summary?${configToQuery(config)}`);
}

export function getPulls(config: RepoConfig): Promise<PullOverview[]> {
  return request<PullOverview[]>(`/api/pulls?${configToQuery(config)}`);
}

export function getPull(config: RepoConfig, number: number): Promise<PullDetail> {
  return request<PullDetail>(`/api/pulls/${number}?${configToQuery(config)}`);
}

export function getBranches(config: RepoConfig): Promise<BranchInfo[]> {
  return request<BranchInfo[]>(`/api/branches?${configToQuery(config)}`);
}

export function getTeam(config: RepoConfig): Promise<TeamMemberSummary[]> {
  return request<TeamMemberSummary[]>(`/api/team?${configToQuery(config)}`);
}

export function getReadiness(config: RepoConfig): Promise<ReadinessResponse> {
  return request<ReadinessResponse>(`/api/readiness?${configToQuery(config)}`);
}
