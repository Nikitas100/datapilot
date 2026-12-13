# DataPilot

**An MCP-powered AI data analyst combining RAG, natural-language SQL, and intelligent tool orchestration.**

DataPilot is a Python-based AI data analyst designed to help users explore datasets, ask questions in natural language, retrieve relevant data context, and generate analytical insights.

## Project Goals

- Upload and analyze structured CSV datasets.
- Query data using natural-language questions.
- Execute analytical SQL through DuckDB.
- Expose database operations through a real MCP server.
- Use RAG to retrieve relevant dataset context.
- Generate clear, explainable analytical responses.
- Evaluate agent responses and tool execution.

## Architecture

```text
Streamlit Interface
        |
        v
Agent Orchestrator (OpenAI API)
        |
        +------ RAG Retrieval
        |
        +------ MCP Client
                    |
                    v
                MCP Server
                    |
                    v
                  DuckDB
```

## Technology Stack

| Component | Technology |
|---|---|
| Language | Python |
| AI integration | OpenAI Python SDK |
| Tool protocol | Model Context Protocol (MCP) |
| Analytical database | DuckDB |
| Data processing | Pandas, NumPy |
| Retrieval | Scikit-learn |
| Interface | Streamlit |
| Visualization | Plotly |
| Testing | Pytest |

## Project Structure

```text
datapilot/
├── agent/
├── app/
├── database/
├── evaluation/
├── mcp_server/
├── rag/
├── tests/
├── data/
│   └── sample/
├── docs/
├── main.py
├── requirements.txt
├── .env.example
└── README.md
```

## Development Status

DataPilot is currently under active development. The initial milestone focuses on project setup, dependency management, and establishing a modular architecture.

## Getting Started

### 1. Clone the repository

```bash
git clone https://github.com/Nikitas100/datapilot.git
cd datapilot
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Copy `.env.example` to `.env` and add your own OpenAI API key.

Never commit your `.env` file or expose your API key.

### 5. Run the application

Run instructions will be added as the application components are implemented.

## Security

- API keys are stored in environment variables.
- Local databases and private datasets are excluded from version control.
- Database query execution will use appropriate safety restrictions.

## License

License to be determined.
