# AI Research Assistant

An intelligent research automation tool that leverages AI to perform comprehensive web research, summarize findings, and generate professional PDF reports.

## 🌟 Features

- **Automated Web Research**: Search the web for relevant information on any topic
- **Intelligent Summarization**: Uses Google Gemini API to generate concise, meaningful summaries
- **Per-Source Analysis**: Individual summaries for each document with key insights
- **Consolidated Reports**: High-level overview combining information from all sources
- **PDF Generation**: Professional PDF reports with research summaries and references
- **Interactive UI**: User-friendly Streamlit interface for easy interaction
- **Bullet Points**: Automatically extracted key findings and insights
- **Reference Management**: Organized list of sources with direct links

## 📋 Tech Stack

### Backend
- **FastAPI**: Modern, fast web framework for building APIs
- **Python 3.8+**: Core language
- **Google Generative AI**: LLM for intelligent text summarization
- **BeautifulSoup4 & Newspaper3k**: Web scraping and content extraction
- **ReportLab**: PDF generation
- **SerpAPI/Google Search**: Web search integration

### Frontend
- **Streamlit**: Rapid development framework for data applications
- **Python 3.8+**: Core language

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- API Keys:
  - [Google Gemini API Key](https://aistudio.google.com/app/apikey)
  - [SerpAPI Key](https://serpapi.com/) (optional, for enhanced search)

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd AI Research Assistant
```

2. **Create and activate virtual environment**
```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # macOS/Linux
```

3. **Install backend dependencies**
```bash
cd backend
pip install -r requirements.txt
```

4. **Install frontend dependencies**
```bash
cd ../frontend
pip install -r requirements.txt
```

5. **Configure environment variables**

Create a `.env` file in the `backend` folder:
```env
GEMINI_API_KEY=your_google_gemini_api_key
SERPAPI_KEY=your_serpapi_key_optional
GENIE_MODEL=gemini-2.5-flash
```

### Running the Application

**Terminal 1 - Start Backend Server:**
```bash
cd backend
uvicorn main:app --reload --port 8000
```

**Terminal 2 - Start Frontend:**
```bash
cd frontend
streamlit run app.py
```

The application will open at `http://localhost:8501`

## 📖 Usage

1. **Enter a Research Query**: Type any topic or question in the search box
2. **Set Number of Results**: Adjust the slider to fetch 1-10 search results
3. **Run Research**: Click "Run research" to start the pipeline
4. **View Results**: 
   - Read the consolidated research summary
   - Review key points/bullets
   - Explore per-source summaries
   - Check all references
5. **Download PDF**: Export the complete research report as a PDF

### Example Queries
- "Machine Learning Transformers"
- "Climate Change Solutions 2024"
- "Artificial Intelligence in Healthcare"
- "Quantum Computing Breakthroughs"

## 🏗️ Project Structure

```
AI Research Assistant/
├── backend/
│   ├── main.py              # FastAPI server and endpoints
│   ├── agent.py             # Research pipeline orchestration
│   ├── llm_client.py        # Google Gemini API integration
│   ├── search_tools.py      # Web search functionality
│   ├── extractor.py         # Web scraping and text extraction
│   ├── pdf_report.py        # PDF generation
│   ├── requirements.txt     # Python dependencies
│   └── __pycache__/
├── frontend/
│   ├── app.py               # Streamlit application
│   └── requirements.txt     # Frontend dependencies
├── .env                     # Environment variables (create this)
└── README.md                # This file
```

## 🔄 How It Works

1. **Search Phase**: User query is sent to search engine (SerpAPI or Google Search)
2. **Extraction Phase**: Web pages are fetched and text content is extracted
3. **Analysis Phase**: Content is processed by Google Gemini API
4. **Summarization Phase**: 
   - Individual source summaries are generated
   - Consolidated summary combining all sources
   - Key bullet points are extracted
5. **Report Generation**: Professional PDF is created with all findings
6. **Delivery**: Results displayed in Streamlit UI and available for download

## 📊 API Endpoints

### POST `/research`
Performs complete research pipeline on a query.

**Request Body:**
```json
{
  "query": "string (required)",
  "num_results": "integer (1-10, default: 5)"
}
```

**Response:**
```json
{
  "results": [],
  "consolidated": "string",
  "bullets": ["string"],
  "per_source": [
    {
      "url": "string",
      "title": "string",
      "summary": "string"
    }
  ],
  "references": [
    {
      "url": "string",
      "title": "string"
    }
  ],
  "llm_raw": "string",
  "pdf_b64": "string (base64 encoded PDF)"
}
```

## ⚙️ Configuration

### Environment Variables
- `GEMINI_API_KEY`: Your Google Gemini API key (required)
- `SERPAPI_KEY`: SerpAPI key for web search (optional)
- `GENIE_MODEL`: Model to use (default: `gemini-1.5-pro`)

### Customization

**Modify number of search results:**
- Edit the slider range in `frontend/app.py` (line 12)

**Change LLM model:**
- Update `GENIE_MODEL` in `.env` file

**Adjust PDF styling:**
- Modify `backend/pdf_report.py` for custom formatting

## 🐛 Troubleshooting

### "API_KEY not found" Error
- Ensure `.env` file exists in the `backend` folder
- Verify `GEMINI_API_KEY` is set correctly
- Restart the backend server after updating `.env`

### Empty Search Results
- Check internet connection
- Verify SerpAPI or Google Search is available
- Try a different, more specific query

### PDF Download Fails
- Ensure ReportLab is installed: `pip install reportlab`
- Check available disk space
- Verify backend is running and responding

### LLM Response Issues
- Check API rate limits on Google Gemini
- Verify API key has appropriate permissions
- Review backend terminal for detailed error messages

## 🔐 Security Notes

- Never commit `.env` file with real API keys to version control
- Store API keys securely
- Add `.env` to `.gitignore`
- Consider using environment variable management tools for production

## 📈 Performance Tips

- Limit searches to 5-7 results for faster processing
- Use specific, detailed queries for better summaries
- Content extraction is slower for JavaScript-heavy websites
- PDF generation time scales with report length

## 🤝 Contributing

Contributions are welcome! Please feel free to:
- Report bugs and issues
- Suggest new features
- Submit pull requests
- Improve documentation

## 📝 License

This project is available under the MIT License. See LICENSE file for details.

## 🙋 Support

For issues, questions, or suggestions:
1. Check the Troubleshooting section
2. Review existing issues on GitHub
3. Create a new issue with detailed description

## 🔮 Future Enhancements

- [ ] Support for multiple LLM providers (OpenAI, Anthropic, etc.)
- [ ] Advanced filtering and search operators
- [ ] Research history and saved searches
- [ ] Collaborative research features
- [ ] Multi-language support
- [ ] Citation formatting (APA, MLA, Chicago)
- [ ] Export to multiple formats (DOCX, HTML, Markdown)
- [ ] Custom report templates

## 📚 Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Streamlit Documentation](https://docs.streamlit.io/)
- [Google Generative AI](https://ai.google.dev/)
- [ReportLab Documentation](https://www.reportlab.com/)
- [BeautifulSoup4 Documentation](https://www.crummy.com/software/BeautifulSoup/)

---

**Made with ❤️ for research automation**
