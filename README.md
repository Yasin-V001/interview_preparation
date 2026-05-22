# TalentEval AI Agent

A production-quality talent intelligence framework built with CrewAI Flow. The system synthesizes your resume, job descriptions, and targeted corporate research to generate specialized candidate profiling briefs and positioning strategies.

## What It Does

The system takes three inputs:
- Your resume text
- A job description
- A company name
- (Optional) A session ID for RAG context from ingested documents

It then:
1. Analyzes your resume to identify strengths, relevant experience, and talking points
2. Analyzes the job description to extract requirements, expectations, and interview themes
3. Researches the company to find interview-relevant context and recent trends (with optional RAG context)
4. Synthesizes everything into a structured interview-preparation summary

The final output includes:
- Candidate profile summary
- Role summary
- Company summary with recent trends
- Candidate-role fit assessment
- Candidate-company fit context
- Likely interview focus areas
- Expected questions and suggested talking points
- Risks and gaps to prepare for
- A prompt-ready summary paragraph

### RAG Knowledge Base

The system includes a RAG (Retrieval-Augmented Generation) module using LlamaIndex and ChromaDB for enhanced company research:

- **PDF Ingestion**: Upload PDF documents (company reports, product docs, etc.) to build a knowledge base
- **Wikipedia Ingestion**: Load Wikipedia pages for company and industry context
- **ChromaDB Storage**: Persistent vector database for efficient storage and retrieval
- **Append Mode**: New documents are appended to existing knowledge base without rebuilding
- **Metadata Filtering**: Query results are filtered by session_id for isolation
- **Duplicate Prevention**: Uses source_id to prevent duplicate document ingestion
- **Context Retrieval**: Retrieved context is automatically integrated into the company research stage
- **Query Interface**: Test the knowledge base with natural language queries

## Architecture

The system uses CrewAI Flow for orchestration with a clean, modular architecture:

- **Flow**: `InterviewPrepFlow` orchestrates the pipeline with shared state
- **Crews**: Four focused crews handle each major reasoning stage
- **Models**: Pydantic models provide structured contracts between stages
- **YAML Configs**: Agent and task configurations are externalized
- **Tools**: Abstracted company research interface for future integrations

### Folder Structure

```
interview_prep_agent/
├── .env.example
├── pyproject.toml
├── README.md
└── src/
    └── interview_prep/
        ├── __init__.py
        ├── main.py              # FastAPI entry point
        ├── flow.py              # InterviewPrepFlow orchestration
        ├── models.py            # Pydantic models for structured outputs
        ├── settings.py          # Configuration management
        ├── utils.py             # Helper functions
        ├── crews/
        │   ├── __init__.py
        │   ├── resume_analysis_crew.py
        │   ├── jd_analysis_crew.py
        │   ├── company_research_crew.py
        │   └── summary_synthesis_crew.py
        ├── config/
        │   ├── agents.yaml      # Agent configurations
        │   └── tasks.yaml       # Task configurations
        ├── rag/
        │   ├── __init__.py
        │   ├── config.py        # RAG configuration
        │   ├── loaders.py      # PDF and Wikipedia loaders
        │   ├── vector_store.py  # ChromaDB vector store management
        │   ├── index_manager.py # Vector index management with ChromaDB
        │   ├── retriever.py     # Context retrieval with metadata filtering
        │   └── service.py       # High-level RAG service
        ├── routes/
        │   └── knowledge.py     # Knowledge API endpoints
        └── schemas/
            └── knowledge.py     # Knowledge request/response models
└── frontend/                  # Next.js frontend
    └── ...
```

## Setup

1. Clone the repository and navigate to the project directory
2. Install dependencies:
   ```bash
   pip install -e ".[dev]"
   ```
3. Copy `.env.example` to `.env` and add your API keys:
   ```bash
   cp .env.example .env
   ```
4. Edit `.env` to add your API key (required for LLM operations):
   ```bash
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   ```
   
   **Getting OpenRouter API Key:**
   - Sign up at [OpenRouter.ai](https://openrouter.ai/)
   - Navigate to API Keys section
   - Create a new API key
   - Add the key to your `.env` file
   
   Note: OpenRouter is used for both LLM operations and RAG embeddings, so only one API key is required.
   
   **ChromaDB Storage:**
   - ChromaDB is used as the persistent vector database for the RAG system
   - Vector data is stored in `backend/storage/chroma/`
   - The collection name is `interview_prep_knowledge`
   - No additional configuration is needed for ChromaDB

## Running Locally

### Backend (FastAPI)

Run the FastAPI server:

```bash
python -m src.interview_prep.main
```

The API will be available at `http://localhost:8000`.

### Frontend (Next.js)

Navigate to the frontend directory and run:

```bash
cd frontend
npm install
npm run dev
```

The frontend will be available at `http://localhost:3000`.

## API Endpoints

### Health Check

```bash
curl http://localhost:8000/api/health
```

### Interview Preparation

```bash
curl -X POST "http://localhost:8000/api/interview-prep" \
  -H "Content-Type: application/json" \
  -d '{
    "resume_text": "Your resume text here...",
    "job_description": "Job description here...",
    "company_name": "Company Name",
    "session_id": "optional-session-id"
  }'
```

### RAG Knowledge Base Endpoints

#### Ingest Wikipedia Pages

```bash
curl -X POST "http://localhost:8000/api/knowledge/ingest/wiki" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "demo-procore",
    "company_name": "Procore",
    "pages": ["Procore", "Construction management software"]
  }'
```

#### Ingest PDF Files

```bash
curl -X POST "http://localhost:8000/api/knowledge/ingest/pdf" \
  -F "files=@document1.pdf" \
  -F "files=@document2.pdf" \
  -F "session_id=demo-procore" \
  -F "company_name=Procore"
```

Note: PDFs are stored in `backend/storage/uploads/{session_id}/` and vectors are stored in ChromaDB at `backend/storage/chroma/`. Subsequent uploads with the same session_id will append to the existing knowledge base.

#### Query Knowledge Base

```bash
curl -X POST "http://localhost:8000/api/knowledge/query" \
  -H "Content-Type: application/json" \
  -d '{
    "session_id": "demo-procore",
    "query": "What should I know before interviewing with Procore?",
    "top_k": 5
  }'
```

## How It Works

### Flow Orchestration

The `InterviewPrepFlow` uses CrewAI Flow to manage the pipeline:

1. **prepare_inputs**: Normalizes and validates inputs (start method)
2. **retrieve_rag_context**: Retrieves context from knowledge base if session_id provided (parallel branch)
3. **analyze_resume**: Calls ResumeAnalysisCrew (parallel branch)
4. **analyze_jd**: Calls JDAnalysisCrew (parallel branch)
5. **research_company**: Calls CompanyResearchCrew with RAG context (parallel branch)
6. **synthesize_summary**: Calls SummarySynthesisCrew (waits for all branches)

The analysis branches run in parallel after input preparation for efficiency. RAG context retrieval also runs in parallel with the analysis stages.

### Crews

Each crew is small and focused with one main agent and task:

- **ResumeAnalysisCrew**: Extracts interview-relevant insights from your resume
- **JDAnalysisCrew**: Maps job requirements and interview themes
- **CompanyResearchCrew**: Researches company context relevant to the role (with optional RAG context)
- **SummarySynthesisCrew**: Combines all analyses into a cohesive brief

### Models

Pydantic models enforce structured outputs:
- `ResumeSummary`: Candidate background, strengths, experience, talking points, gaps
- `JDSummary`: Role title, skills, responsibilities, expectations, focus areas
- `CompanySummary`: Overview, products, industry context, trends, role context
- `InterviewSummary`: Final synthesis with all interview prep elements
- `InterviewPrepState`: Flow state holding all intermediate results

### Company Research Tool

The `company_research_tool.py` provides a clean abstraction for company research. Currently implemented as a stub for the MVP, it's designed for easy integration with:
- Web search APIs (e.g., Serper, Bing)
- News APIs (e.g., NewsAPI)
- Custom scraping adapters
- Knowledge base connectors

See the tool's docstrings for integration guidance.

## Extending the Company Research Tool

To integrate a real search provider:

1. Implement the search logic in `company_research_tool.py`
2. Add API keys to `.env` and `settings.py`
3. Update the `search_company_context` method to return structured data
4. The crew will automatically use the enhanced tool

Example integration points are marked in the tool file.

## Future Roadmap

- Add real web search integration for company research (beyond Wikipedia)
- Support more document types (Word, web pages, etc.)
- Add interview question generation based on specific focus areas
- Support multiple resume versions for A/B testing
- Add historical interview data tracking
- Implement caching for repeated company research
- Add support for multiple LLM providers
- Create specialized crews for technical vs behavioral interviews
- Add interview simulation mode
- Implement collaborative knowledge bases for teams

## Design Principles

- **Clean architecture**: Separation of concerns with clear boundaries
- **Type safety**: Comprehensive type hints and Pydantic validation
- **Testability**: Modular design enables unit and integration testing
- **Extensibility**: Easy to add new crews, tools, or integrations
- **Production-ready**: Logging, error handling, and configuration management
- **No magic**: Explicit, readable code with clear data flow
- **RAG-first**: Knowledge base integration for enhanced context retrieval

## License

MIT License - feel free to use this for your interview preparation.
