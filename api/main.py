from __future__ import annotations

from typing import Optional

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from .config import Settings, get_settings
from .github_client import GitHubAPIError, GitHubClient
from .models import (
    BranchInfo,
    ErrorResponse,
    PullDetail,
    PullOverview,
    ReadinessResponse,
    RepoConfig,
    RepoSummary,
    TeamMemberSummary,
    ValidateConfigRequest,
    ValidateConfigResponse,
)
from .services import DashboardService


def create_app() -> FastAPI:
    app = FastAPI(
        title="Student Team PR Dashboard API",
        description="Live GitHub PR, branch, review, check, and team readiness dashboard.",
        version="0.1.0",
        responses={500: {"model": ErrorResponse}},
    )

    settings = get_settings()
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.get("/healthz")
    async def healthz() -> dict[str, str]:
        return {"status": "ok"}

    @app.get("/readyz")
    async def readyz(settings: Settings = Depends(get_settings)) -> dict[str, str]:
        if not settings.github_token:
            raise HTTPException(status_code=503, detail="GITHUB_TOKEN is not configured.")
        return {"status": "ready"}

    @app.get("/api/repo/summary", response_model=RepoSummary)
    async def repo_summary(config: RepoConfig = Depends(repo_config), service: DashboardService = Depends(service_dep)) -> RepoSummary:
        return await service.get_summary(config)

    @app.get("/api/pulls", response_model=list[PullOverview])
    async def pulls(config: RepoConfig = Depends(repo_config), service: DashboardService = Depends(service_dep)) -> list[PullOverview]:
        return await service.list_pulls(config)

    @app.get("/api/pulls/{number}", response_model=PullDetail)
    async def pull_detail(number: int, config: RepoConfig = Depends(repo_config), service: DashboardService = Depends(service_dep)) -> PullDetail:
        return await service.get_pull_detail(config, number)

    @app.get("/api/branches", response_model=list[BranchInfo])
    async def branches(config: RepoConfig = Depends(repo_config), service: DashboardService = Depends(service_dep)) -> list[BranchInfo]:
        return await service.list_branches(config)

    @app.get("/api/team", response_model=list[TeamMemberSummary])
    async def team(config: RepoConfig = Depends(repo_config), service: DashboardService = Depends(service_dep)) -> list[TeamMemberSummary]:
        return await service.team_summary(config)

    @app.get("/api/readiness", response_model=ReadinessResponse)
    async def readiness(config: RepoConfig = Depends(repo_config), service: DashboardService = Depends(service_dep)) -> ReadinessResponse:
        return await service.readiness(config)

    @app.post("/api/config/validate", response_model=ValidateConfigResponse)
    async def validate_config(
        payload: ValidateConfigRequest,
        service: DashboardService = Depends(service_dep),
    ) -> ValidateConfigResponse:
        return await service.validate_config(payload)

    @app.exception_handler(GitHubAPIError)
    async def github_error_handler(_, exc: GitHubAPIError):
        return JSONResponse(status_code=exc.status_code, content={"detail": exc.message})

    @app.exception_handler(ValueError)
    async def value_error_handler(_, exc: ValueError):
        return JSONResponse(status_code=400, content={"detail": str(exc)})

    return app


def service_dep(settings: Settings = Depends(get_settings)) -> DashboardService:
    return DashboardService(GitHubClient(settings), settings)


def repo_config(
    owner: Optional[str] = Query(default=None),
    repo: Optional[str] = Query(default=None),
    organization: Optional[str] = Query(default=None),
    base_branch: Optional[str] = Query(default=None),
    service: DashboardService = Depends(service_dep),
) -> RepoConfig:
    return service.resolve_config(owner=owner, repo=repo, organization=organization, base_branch=base_branch)


app = create_app()
