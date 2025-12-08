from search_tools import search
from extractor import fetch_page, extract_text
from llm_client import summarize_documents
from pdf_report import generate_pdf_bytes
from typing import List, Dict

def run_research_pipeline(query: str, num_results: int = 5) -> Dict:
    results = search(query, num_results=num_results)
    docs = []
    for r in results:
        url = r.get("link")
        fetched = fetch_page(url)
        if fetched.get("html"):
            meta = extract_text(url, fetched["html"])
            docs.append({"url": url, "title": meta.get("title"), "text": meta.get("text")})
        else:
            docs.append({"url": url, "title": r.get("title"), "text": r.get("snippet", "")})
    
    # Summarize via LLM
    llm_output = summarize_documents(docs, query)
    
    # Extract actual LLM results (not placeholders)
    consolidated = llm_output.get("consolidated", "No consolidated summary available.")
    per_source = llm_output.get("per_source", [])
    bullets = llm_output.get("bullets", [])
    references = llm_output.get("references", [])
    
    # Generate PDF with actual content
    pdf_bytes = generate_pdf_bytes(
        title=f"Research: {query}", 
        query=query, 
        per_source=per_source, 
        consolidated=consolidated, 
        bullets=bullets, 
        references=references
    )

    return {
        "results": results, 
        "docs": docs, 
        "llm_raw": llm_output.get("raw"),
        "consolidated": consolidated,
        "per_source": per_source,
        "bullets": bullets,
        "references": references,
        "pdf_bytes": pdf_bytes
    }
