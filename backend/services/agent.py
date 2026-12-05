"""Research pipeline orchestration service."""

from typing import Dict

from services.extractor import extract_text, fetch_page
from services.llm_client import summarize_documents
from services.pdf_report import generate_pdf_bytes
from services.search_tools import search


def run_research_pipeline(query: str, num_results: int = 5) -> Dict:
    """Execute search, extraction, LLM summarization, and PDF generation."""
    results = search(query, num_results=num_results)
    docs = []
    for result in results:
        url = result.get("link")
        if not url:
            continue
        fetched = fetch_page(url)
        if fetched.get("html"):
            meta = extract_text(url, fetched["html"])
            docs.append(
                {
                    "url": url,
                    "title": meta.get("title") or result.get("title"),
                    "text": meta.get("text") or result.get("snippet", ""),
                }
            )
        else:
            docs.append(
                {
                    "url": url,
                    "title": result.get("title"),
                    "text": result.get("snippet", "") or "",
                }
            )

    llm_output = summarize_documents(docs, query)

    consolidated = llm_output.get("consolidated", "No consolidated summary available.")
    per_source = llm_output.get("per_source", [])
    bullets = llm_output.get("bullets", [])
    references = llm_output.get("references", [])

    pdf_bytes = generate_pdf_bytes(
        title=f"Research: {query}",
        query=query,
        per_source=per_source,
        consolidated=consolidated,
        bullets=bullets,
        references=references,
    )

    return {
        "results": results,
        "docs": docs,
        "llm_raw": llm_output.get("raw"),
        "consolidated": consolidated,
        "per_source": per_source,
        "bullets": bullets,
        "references": references,
        "pdf_bytes": pdf_bytes,
    }
