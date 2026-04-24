# Interview Preparation Agent

A production-quality interview preparation system built with CrewAI Flow. The system analyzes your resume, job descriptions, and company research to generate targeted interview preparation briefs.

## What It Does

The system takes three inputs:
- Your resume text
- A job description
- A company name

It then:
1. Analyzes your resume to identify strengths, relevant experience, and talking points
2. Analyzes the job description to extract requirements, expectations, and interview themes
3. Researches the company to find interview-relevant context and recent trends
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
        ├── main.py              # Entry point for local execution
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
        └── tools/
            ├── __init__.py
            └── company_research_tool.py
└── tests/
    ├── test_models.py
    ├── test_flow.py
    └── test_crews_smoke.py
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
4. Edit `.env` to add your OpenRouter API key (required for LLM operations):
   ```bash
   OPENROUTER_API_KEY=your_openrouter_api_key_here
   ```
   
   **Getting OpenRouter API Key:**
   - Sign up at [OpenRouter.ai](https://openrouter.ai/)
   - Navigate to API Keys section
   - Create a new API key
   - Add the key to your `.env` file

## Running Locally

### Option 1: CLI (Original)

Run the main entrypoint:

```bash
uv run --project . -- python -m interview_prep.main
```

This will execute the flow with sample resume, job description, and company inputs. You can modify `main.py` to use your own inputs.

### Option 2: Web UI (New)

The project now includes a web frontend with a FastAPI backend.

#### Backend Setup

1. Install backend dependencies:
```bash
pip install -e ".[dev]"
```

2. Ensure your `.env` file has the required API keys:
```bash
OPENROUTER_API_KEY=your_openrouter_api_key_here
```

3. Start the FastAPI server:
```bash
uv run --project . -- uvicorn interview_prep.api.app:app --app-dir src --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

#### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd frontend
```

2. Install frontend dependencies:
```bash
npm install
```

3. Create environment file:
```bash
cp .env.example .env.local
```

4. Start the Next.js development server:
```bash
npm run dev
```

The frontend will be available at `http://localhost:3000`

#### API Endpoints

- `GET /api/health` - Health check endpoint
- `POST /api/interview-prep` - Run interview preparation workflow

#### Running Both Services

For development, run both the backend and frontend in separate terminals:

Terminal 1 (Backend):
```bash
uv run --project . -- uvicorn interview_prep.api.app:app --app-dir src --reload --host 0.0.0.0 --port 8000
```

Terminal 2 (Frontend):
```bash
cd frontend
npm run dev
```

## How It Works

### Flow Orchestration

The `InterviewPrepFlow` uses CrewAI Flow to manage the pipeline:

1. **prepare_inputs**: Normalizes and validates inputs (start method)
2. **analyze_resume**: Calls ResumeAnalysisCrew (parallel branch)
3. **analyze_jd**: Calls JDAnalysisCrew (parallel branch)
4. **research_company**: Calls CompanyResearchCrew (parallel branch)
5. **synthesize_summary**: Calls SummarySynthesisCrew (waits for all branches)

The three analysis branches run in parallel after input preparation for efficiency.

### Crews

Each crew is small and focused with one main agent and task:

- **ResumeAnalysisCrew**: Extracts interview-relevant insights from your resume
- **JDAnalysisCrew**: Maps job requirements and interview themes
- **CompanyResearchCrew**: Researches company context relevant to the role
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

- Add real web search integration for company research
- Build a web UI or REST API endpoint
- Add interview question generation based on specific focus areas
- Support multiple resume versions for A/B testing
- Add historical interview data tracking
- Implement caching for repeated company research
- Add support for multiple LLM providers
- Create specialized crews for technical vs behavioral interviews
- Add interview simulation mode

## Design Principles

- **Clean architecture**: Separation of concerns with clear boundaries
- **Type safety**: Comprehensive type hints and Pydantic validation
- **Testability**: Modular design enables unit and integration testing
- **Extensibility**: Easy to add new crews, tools, or integrations
- **Production-ready**: Logging, error handling, and configuration management
- **No magic**: Explicit, readable code with clear data flow

## License

MIT License - feel free to use this for your interview preparation.
