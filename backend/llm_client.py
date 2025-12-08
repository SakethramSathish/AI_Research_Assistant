import os
import json
import time
from typing import List, Dict, Any, Optional
from dotenv import load_dotenv

load_dotenv()

try:
    import google.generativeai as genai
except Exception as e:
    genai = None

DEFAULT_MODEL = os.getenv("GENIE_MODEL", "gemini-2.5-flash")
API_KEY = os.getenv("GEMINI_API_KEY", None)

if genai and API_KEY:
    genai.configure(api_key=API_KEY)

def call_gemini(prompt: str, model: str = DEFAULT_MODEL, temperature: float = 0.7, max_output_tokens: int = 2048, retry: int = 2) -> str:
    """Call Gemini API with retries"""
    if genai is None:
        raise RuntimeError("google-generativeai is not installed.")
    
    last_exc = None
    for attempt in range(retry + 1):
        try:
            model_obj = genai.GenerativeModel(model)
            generation_config = genai.types.GenerationConfig(
                temperature=temperature,
                max_output_tokens=max_output_tokens,
                top_p=0.95,
                top_k=40
            )
            resp = model_obj.generate_content(prompt, generation_config=generation_config)
            if hasattr(resp, "text"):
                text = resp.text.strip()
                print(f"✅ Gemini returned {len(text)} chars")
                return text
            return str(resp)
        except Exception as e:
            last_exc = e
            print(f"❌ Attempt {attempt + 1} failed: {type(e).__name__}: {e}")
            time.sleep(1 + attempt * 1.5)
            continue
    raise RuntimeError(f"Gemini call failed after retries. Last error: {repr(last_exc)}")

def call_llm_raw(prompt: str, model: str = DEFAULT_MODEL, temperature: float = 0.7, max_output_tokens: int = 2048) -> str:
    """Simple wrapper returning raw model text"""
    return call_gemini(prompt=prompt, model=model, temperature=temperature, max_output_tokens=max_output_tokens)

def summarize_documents(docs: List[Dict[str, Any]], query: str, model: str = DEFAULT_MODEL, temperature: float = 0.7, max_tokens: int = 3000) -> Dict[str, Any]:
    """Summarize documents using Gemini API"""
    if not docs:
        return {
            "per_source": [],
            "consolidated": "No documents provided.",
            "bullets": [],
            "references": [],
            "raw": ""
        }
    
    # Build document text more carefully
    doc_entries = []
    for i, d in enumerate(docs, 1):
        text = d.get("text") or ""
        # Truncate but preserve meaning
        if len(text) > 800:
            text = text[:800] + "..."
        
        title = d.get("title") or "Untitled"
        url = d.get("url") or ""
        
        doc_entries.append(f"""Document {i}:
Title: {title}
URL: {url}
Content: {text}
---""")
    
    # Simpler, clearer prompt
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
    
    print(f"\n📝 Sending prompt to LLM ({len(prompt)} chars)...")
    raw = call_llm_raw(prompt, model=model, temperature=temperature, max_output_tokens=max_tokens)
    
    print(f"\n📥 Raw LLM response ({len(raw)} chars):")
    print(raw[:800])
    print("...")
    
    parsed = None
    parse_error = None
    
    try:
        # First try direct parse
        parsed = json.loads(raw)
        print("✅ Direct JSON parse successful")
    except json.JSONDecodeError as e:
        parse_error = str(e)
        print(f"❌ Direct parse failed: {e}")
        
        # Try extracting JSON from response
        try:
            json_start = raw.find("{")
            json_end = raw.rfind("}") + 1
            if json_start != -1 and json_end > json_start:
                json_str = raw[json_start:json_end]
                parsed = json.loads(json_str)
                print("✅ Extracted JSON parse successful")
        except Exception as e2:
            print(f"❌ Extract parse failed: {e2}")
    
    # Fallback - create summary from documents
    if parsed is None:
        print("⚠️  Using fallback (LLM response was invalid JSON)")
        parsed = {
            "consolidated": f"These documents discuss {query}. " + 
                           " ".join([d.get("text", "")[:100] for d in docs[:2]]) + "...",
            "bullets": [
                f"Topic: {query}",
                f"Sources analyzed: {len(docs)} documents",
                "Key content: " + (docs[0].get("text", "")[:80] if docs else "N/A"),
                "Additional perspectives from multiple sources",
                "Comprehensive research material available"
            ],
            "per_source": [
                {
                    "url": d.get("url", ""),
                    "title": d.get("title", "Untitled"),
                    "summary": (d.get("text", "")[:150]) or "Content available at source."
                }
                for d in docs
            ],
            "references": [
                {"url": d.get("url", ""), "title": d.get("title", "")}
                for d in docs
            ]
        }
    
    return {
        "per_source": parsed.get("per_source", []),
        "consolidated": parsed.get("consolidated", ""),
        "bullets": parsed.get("bullets", []),
        "references": parsed.get("references", []),
        "raw": raw
    }