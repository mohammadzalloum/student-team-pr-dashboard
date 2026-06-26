from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

import httpx

from .config import Settings


class GitHubAPIError(Exception):
    def __init__(self, message: str, status_code: int = 502) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code


class MissingGitHubTokenError(GitHubAPIError):
    def __init__(self) -> None:
        super().__init__(
            "GITHUB_TOKEN is not configured on the API server. Add it to your .env file.",
            status_code=500,
        )


class GitHubClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.base_url = settings.github_api_url.rstrip("/")

    def _headers(self) -> dict[str, str]:
        if not self.settings.github_token:
            raise MissingGitHubTokenError()
        return {
            "Accept": "application/vnd.github+json",
            "Authorization": f"Bearer {self.settings.github_token}",
            "X-GitHub-Api-Version": "2022-11-28",
            "User-Agent": "student-team-pr-dashboard",
        }

    async def _request(
        self,
        method: str,
        path: str,
        params: Optional[dict[str, Any]] = None,
    ) -> tuple[Any, httpx.Headers]:
        url = f"{self.base_url}{path}"
        try:
            async with httpx.AsyncClient(timeout=20.0) as client:
                response = await client.request(
                    method,
                    url,
                    headers=self._headers(),
                    params=params,
                )
        except httpx.RequestError as exc:
            raise GitHubAPIError(
                "Unable to reach GitHub API. Check your network connection and GitHub status.",
                status_code=503,
            ) from exc

        if response.status_code >= 400:
            message = self._friendly_error(response)
            raise GitHubAPIError(message, status_code=self._map_status(response.status_code))

        if response.status_code == 204:
            return None, response.headers
        return response.json(), response.headers

    def _friendly_error(self, response: httpx.Response) -> str:
        try:
            body = response.json()
        except ValueError:
            body = {}
        message = body.get("message") or response.text or "GitHub API request failed."
        if response.status_code == 401:
            return "GitHub token is invalid or missing required permissions."
        if response.status_code == 403:
            reset = response.headers.get("X-RateLimit-Reset")
            if response.headers.get("X-RateLimit-Remaining") == "0" and reset:
                reset_time = datetime.fromtimestamp(int(reset), tz=timezone.utc).isoformat()
                return f"GitHub API rate limit exceeded. It resets at {reset_time}."
            return "GitHub API permission denied. Check token scopes and repository access."
        if response.status_code == 404:
            return "Repository or resource was not found. Check owner, repo name, and token access."
        return f"GitHub API error: {message}"

    def _map_status(self, status_code: int) -> int:
        if status_code in {401, 403, 404, 422}:
            return status_code
        if status_code == 429:
            return 429
        return 502

    async def get_repo(self, owner: str, repo: str) -> tuple[dict[str, Any], httpx.Headers]:
        return await self._request("GET", f"/repos/{owner}/{repo}")

    async def get_pulls(
        self,
        owner: str,
        repo: str,
        state: str = "all",
        base: Optional[str] = None,
    ) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"state": state, "per_page": 100, "sort": "updated", "direction": "desc"}
        if base:
            params["base"] = base
        return await self._get_all_pages(f"/repos/{owner}/{repo}/pulls", params=params)

    async def get_pull(self, owner: str, repo: str, number: int) -> dict[str, Any]:
        data, _ = await self._request("GET", f"/repos/{owner}/{repo}/pulls/{number}")
        return data

    async def get_pull_files(self, owner: str, repo: str, number: int) -> list[dict[str, Any]]:
        return await self._get_all_pages(f"/repos/{owner}/{repo}/pulls/{number}/files")

    async def get_pull_commits(self, owner: str, repo: str, number: int) -> list[dict[str, Any]]:
        return await self._get_all_pages(f"/repos/{owner}/{repo}/pulls/{number}/commits")

    async def get_pull_reviews(self, owner: str, repo: str, number: int) -> list[dict[str, Any]]:
        return await self._get_all_pages(f"/repos/{owner}/{repo}/pulls/{number}/reviews")

    async def get_branches(self, owner: str, repo: str) -> list[dict[str, Any]]:
        return await self._get_all_pages(f"/repos/{owner}/{repo}/branches")

    async def get_branch(self, owner: str, repo: str, branch: str) -> dict[str, Any]:
        data, _ = await self._request("GET", f"/repos/{owner}/{repo}/branches/{branch}")
        return data

    async def compare(self, owner: str, repo: str, base: str, head: str) -> dict[str, Any]:
        data, _ = await self._request("GET", f"/repos/{owner}/{repo}/compare/{base}...{head}")
        return data

    async def get_commit(self, owner: str, repo: str, ref: str) -> dict[str, Any]:
        data, _ = await self._request("GET", f"/repos/{owner}/{repo}/commits/{ref}")
        return data

    async def get_check_runs(self, owner: str, repo: str, ref: str) -> list[dict[str, Any]]:
        data, _ = await self._request("GET", f"/repos/{owner}/{repo}/commits/{ref}/check-runs")
        return data.get("check_runs", [])

    async def get_actions_runs(self, owner: str, repo: str, branch: Optional[str] = None) -> list[dict[str, Any]]:
        params: dict[str, Any] = {"per_page": 50}
        if branch:
            params["branch"] = branch
        data, _ = await self._request("GET", f"/repos/{owner}/{repo}/actions/runs", params=params)
        return data.get("workflow_runs", [])

    async def path_exists(self, owner: str, repo: str, path: str, ref: Optional[str] = None) -> bool:
        params = {"ref": ref} if ref else None
        try:
            await self._request("GET", f"/repos/{owner}/{repo}/contents/{path}", params=params)
            return True
        except GitHubAPIError as exc:
            if exc.status_code == 404:
                return False
            raise

    async def _get_all_pages(
        self,
        path: str,
        params: Optional[dict[str, Any]] = None,
        max_pages: int = 5,
    ) -> list[dict[str, Any]]:
        all_items: list[dict[str, Any]] = []
        page = 1
        while page <= max_pages:
            request_params = dict(params or {})
            request_params.setdefault("per_page", 100)
            request_params["page"] = page
            data, headers = await self._request("GET", path, params=request_params)
            if not isinstance(data, list):
                return all_items
            all_items.extend(data)
            link = headers.get("Link", "")
            if 'rel="next"' not in link:
                break
            page += 1
        return all_items
