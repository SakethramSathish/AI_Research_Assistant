"""Google Gemini LLM integration for multi-document research summarization."""

import json
import logging
import time
from typing import Any, Dict, List, Optional
from core.config import get_settings

logger = logging.getLogger(__name__)

try:
    import google.generativeai as genai
except Exception:
    genai = None


def call_gemini(
    prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_output_tokens: int = 2048,
    retry: int = 2,
) -> str:
    """Call Google Gemini API with retries."""
    if genai is None:
        raise RuntimeError("google-generativeai is not installed.")

    settings = get_settings()
    if not settings.gemini_api_key:
        raise RuntimeError("GEMINI_API_KEY is not configured in environment.")

    genai.configure(api_key=settings.gemini_api_key)
    target_model = model or settings.genie_model

    last_exc = None
    for attempt in range(retry + 1):
        try:
            model_obj = genai.GenerativeModel(target_model)
            generation_config = genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_output_tokens,
                top_p=0.95,
                top_k=40,
            )
            resp = model_obj.generate_content(prompt, generation_config=generation_config)
            if hasattr(resp, "text") and resp.text:
                text = resp.text.strip()
                logger.info("Gemini returned %d chars", len(text))
                return text
            return str(resp)
        except Exception as exc:
            last_exc = exc
            logger.warning("Gemini attempt %d failed: %s: %s", attempt + 1, type(exc).__name__, exc)
            time.sleep(1 + attempt * 1.5)
    raise RuntimeError(f"Gemini call failed after retries. Last error: {repr(last_exc)}")


def call_llm_raw(
    prompt: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_output_tokens: int = 2048,
) -> str:
    """Wrapper returning raw model text."""
    return call_gemini(
        prompt=prompt,
        model=model,
        temperature=temperature,
        max_output_tokens=max_output_tokens,
    )


def _parse_json_response(raw: str) -> Optional[Dict[str, Any]]:
    """Parse JSON from LLM output, stripping markdown fences when present."""
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip() == "```":
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    try:
        parsed = json.loads(cleaned)
        if isinstance(parsed, dict):
            return parsed
    except json.JSONDecodeError:
        pass

    json_start = cleaned.find("{")
    json_end = cleaned.rfind("}") + 1
    if json_start != -1 and json_end > json_start:
        try:
            parsed = json.loads(cleaned[json_start:json_end])
            if isinstance(parsed, dict):
                return parsed
        except json.JSONDecodeError:
            pass
    return None


def summarize_documents(
    docs: List[Dict[str, Any]],
    query: str,
    model: Optional[str] = None,
    temperature: float = 0.7,
    max_tokens: int = 3000,
) -> Dict[str, Any]:
    """Summarize collected web documents using Gemini API."""
    if not docs:
        return {
            "per_source": [],
            "consolidated": "No documents provided.",
            "bullets": [],
            "references": [],
            "raw": "",
        }

    doc_entries = []
    for i, doc in enumerate(docs, 1):
        text = doc.get("text") or ""
        if len(text) > 800:
            text = text[:800] + "..."

        title = doc.get("title") or "Untitled"
        url = doc.get("url") or ""
        doc_entries.append(
            f"Document {i}:\nTitle: {title}\nURL: {url}\nContent: {text}\n---"
        )

    docs_text = "\n\n".join(doc_entries)
    prompt = f"""Analyze these documents about "{query}" and return ONLY a JSON object (no markdown, no extra text).

{docs_text}

Return this JSON structure:
{{
  "consolidated": "Write a 3-4 sentence summary of ALL documents combined",
  "bullets": ["Key insight 1", "Key insight 2", "Key insight 3", "Key insight 4", "Key insight 5"],
  "per_source": [
    {{"url": "url1", "title": "title1", "summary": "1-2 sentence summary of document 1"}},
    {{"url": "url2", "title": "title2", "summary": "1-2 sentence summary of document 2"}}
  ],
  "references": [
    {{"url": "url1", "title": "title1"}},
    {{"url": "url2", "title": "title2"}}
  ]
}}

Now generate the JSON:"""

    logger.info("Sending prompt to LLM (%d chars)", len(prompt))
    raw = call_llm_raw(prompt, model=model, temperature=temperature, max_output_tokens=max_tokens)
    parsed = _parse_json_response(raw)

    if parsed is None:
        logger.warning("Using fallback summary (LLM response was invalid JSON)")
        parsed = {
            "consolidated": (
                f"These documents discuss {query}. "
                + " ".join([(d.get("text") or "")[:100] for d in docs[:2]])
                + "..."
            ),
            "bullets": [
                f"Topic: {query}",
                f"Sources analyzed: {len(docs)} documents",
                "Key content: " + ((docs[0].get("text") or "")[:80] if docs else "N/A"),
                "Additional perspectives from multiple sources",
                "Comprehensive research material available",
            ],
            "per_source": [
                {
                    "url": d.get("url", ""),
                    "title": d.get("title") or "Untitled",
                    "summary": (d.get("text") or "")[:150] or "Content available at source.",
                }
                for d in docs
            ],
            "references": [
                {"url": d.get("url", ""), "title": d.get("title") or ""}
                for d in docs
            ],
        }

    return {
        "per_source": parsed.get("per_source", []),
        "consolidated": parsed.get("consolidated", ""),
        "bullets": parsed.get("bullets", []),
        "references": parsed.get("references", []),
        "raw": raw,
    }
