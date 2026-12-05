"""FastAPI endpoints for health checks and the research pipeline."""

import base64
import logging
from fastapi import APIRouter, HTTPException
from starlette.concurrency import run_in_threadpool

from core.config import get_settings
from models.schemas import HealthResponse, QueryReq, ResearchResponse
from services.agent import run_research_pipeline

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/health", response_model=HealthResponse, tags=["System"])
async def health_check() -> HealthResponse:
    """Return service status and non-secret runtime configuration."""
    settings = get_settings()
    return HealthResponse(
        status="ok",
        service="ai-research-assistant",
        version=settings.app_version,
        gemini_configured=settings.gemini_configured,
        search_provider=settings.search_provider,
        model=settings.genie_model,
    )


@router.post("/research", response_model=ResearchResponse, tags=["Research"])
async def research(req: QueryReq) -> ResearchResponse:
    """Run web search, content extraction, Gemini summarization, and PDF generation."""
    logger.info("Starting research pipeline for query=%r (num_results=%d)", req.query, req.num_results)
    try:
        result = await run_in_threadpool(run_research_pipeline, req.query, req.num_results)
        logger.info("Research pipeline completed successfully")
        pdf_b64 = base64.b64encode(result["pdf_bytes"]).decode("utf-8")
        return ResearchResponse(
            results=result["results"],
            consolidated=result["consolidated"],
            bullets=result["bullets"],
            per_source=result["per_source"],
            references=result["references"],
            llm_raw=result["llm_raw"],
            pdf_b64=pdf_b64,
        )
    except HTTPException:
        raise
    except Exception as exc:
        logger.exception("Error in /research pipeline")
        raise HTTPException(
            status_code=500,
            detail=f"Research pipeline error: {type(exc).__name__}: {exc}",
        ) from exc
