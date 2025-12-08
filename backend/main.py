from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from agent import run_research_pipeline
import base64
import traceback
import logging

app = FastAPI(title="AI Research Assistant (Dev Version)")

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class QueryReq(BaseModel):
    query: str
    num_results: Optional[int] = 5

@app.post("/research")
async def research(req: QueryReq):
    logger.info(f"Starting research pipeline for query: {req.query}")
    try:
        r = run_research_pipeline(req.query, num_results=req.num_results)
        logger.info("Research pipeline completed successfully")
        pdf_b64 = base64.b64encode(r["pdf_bytes"]).decode("utf-8")
        return {
            "results": r["results"],
            "consolidated": r["consolidated"],
            "bullets": r["bullets"],
            "per_source": r["per_source"],
            "references": r["references"],
            "llm_raw": r["llm_raw"],
            "pdf_b64": pdf_b64
        }
    except Exception as e:
        tb = traceback.format_exc()
        logger.error("Error in /research:\n%s", tb)
        raise HTTPException(status_code=500, detail=tb)