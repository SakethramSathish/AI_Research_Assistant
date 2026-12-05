# AI Research Studio

An intelligent research automation workbench that performs live web discovery, extracts readable source content, synthesizes insights with Google Gemini, and compiles downloadable PDF research dossiers — built with **FastAPI**, **Streamlit**, and a custom **Neo-Brutalist Design System** featuring full **Light & Dark** mode support.

## Features

- **Automated Web Research Pipeline**: Searches via SerpAPI (with `googlesearch-python` fallback), extracts clean text with optional `newspaper3k` and built-in `BeautifulSoup4` parsing.
- **Gemini Synthesis**: Produces a consolidated executive summary, extracted key insights, per-source analyses, and organized references.
- **Instant PDF & JSON Export**: Generates XML-safe A4 PDF reports with ReportLab plus structured JSON downloads.
- **Neo-Brutalist UI System**:
  - Centralized design tokens (`frontend/styles/tokens.css`) and component rules (`frontend/styles/neo_brutalism.css`).
  - **Light ("Warm Newsprint") & Dark ("Graphite Pressroom") Theme Toggle** with `localStorage` persistence and OS `prefers-color-scheme` detection.
  - Multi-view navigation: **Research Studio**, **Session History** (with modal clear confirmation), and **System & API Diagnostics**.
  - Responsive layout across desktop, tablet, and mobile viewports with reduced-motion support.

## Tech Stack

- **Backend (`backend/`)**: FastAPI, Uvicorn, Pydantic v2, Requests, BeautifulSoup4, ReportLab, Google Generative AI (`google-generativeai`), `googlesearch-python`, `python-dotenv`.
- **Frontend (`frontend/`)**: Streamlit, Requests, custom CSS token architecture.

## Project Structure

```
AI Research Assistant/
├── .env.example                 # Environment variable template
├── .gitignore                   # Git ignore rules (.env, caches, venv)
├── README.md                    # Documentation
├── backend/
│   ├── main.py                  # FastAPI entrypoint & CORS configuration
│   ├── requirements.txt         # Backend dependencies
│   ├── api/
│   │   └── routes.py            # GET /health and POST /research endpoints
│   ├── core/
│   │   └── config.py            # Centralized environment settings
│   ├── models/
│   │   └── schemas.py           # Pydantic request/response contracts
│   ├── services/
│   │   ├── agent.py             # End-to-end research pipeline orchestration
│   │   ├── extractor.py         # Page retrieval & HTML text extraction
│   │   ├── llm_client.py        # Gemini API client & resilient JSON parsing
│   │   ├── pdf_report.py        # ReportLab PDF generation
│   │   └── search_tools.py      # SerpAPI & googlesearch fallback
│   └── tests/
│       └── test_api.py          # Backend unit & API tests
└── frontend/
    ├── .streamlit/
    │   └── config.toml          # Streamlit base configuration
    ├── app.py                   # Streamlit main entry & view router
    ├── requirements.txt         # Frontend dependencies
    ├── components/              # Modular Neo-Brutalist UI views & primitives
    │   ├── common.py
    │   ├── history_view.py
    │   ├── layout.py
    │   ├── report_view.py
    │   ├── research_form.py
    │   └── system_view.py
    ├── client/
    │   └── api_client.py        # Typed FastAPI HTTP client
    ├── styles/
    │   ├── tokens.css           # Light & Dark design tokens
    │   └── neo_brutalism.css    # Component & responsive stylesheets
    ├── utils/
    │   └── theme.py             # Theme state & browser persistence bridge
    └── tests/
        └── test_frontend.py     # Frontend utility & token tests
```

## Quick Start

### 1. Configure Environment Variables

Copy `.env.example` to `.env` in the repository root (or inside `backend/`):

```env
GEMINI_API_KEY=your_google_gemini_api_key
SERPAPI_KEY=your_serpapi_key_optional
GENIE_MODEL=gemini-2.5-flash
BACKEND_URL=http://localhost:8000
```

### 2. Install Dependencies

```bash
pip install -r backend/requirements.txt
pip install -r frontend/requirements.txt
```

### 3. Run the Backend Server

From `backend/`:

```bash
cd backend
uvicorn main:app --reload --port 8000
```

Or from the repository root:

```bash
uvicorn backend.main:app --reload --port 8000
```

### 4. Run the Frontend

From `frontend/`:

```bash
cd frontend
streamlit run app.py
```

Open `http://localhost:8501` in your browser.

## API Endpoints

- `GET /health`: Returns service health, active Gemini model, Gemini key configuration status (`true`/`false`), and active search provider (`serpapi` or `googlesearch-fallback`).
- `POST /research`: Accepts `{"query": "...", "num_results": 5}` (`num_results` between `1` and `10`) and returns `results`, `consolidated`, `bullets`, `per_source`, `references`, `llm_raw`, and `pdf_b64`.

## Running Tests

```bash
pytest backend/tests frontend/tests -v
```
