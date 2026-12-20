
# DataPilot

**A local-first AI data analyst built with Python, Ollama, Qwen3, MCP, RAG and DuckDB.**

DataPilot is an AI-powered data analysis application that lets users upload CSV datasets and ask questions in natural language. A locally running LLM interprets questions, discovers and invokes analytical tools through the Model Context Protocol (MCP), retrieves relevant dataset documentation, and generates answers grounded in database results.

The project explores local LLM orchestration, tool integration, retrieval-augmented generation, and natural-language analytics without relying on paid cloud AI APIs.

## Key Features

### Implemented

- **Local LLM inference:** Run Qwen3 4B locally through Ollama.
- **MCP integration:** Discover and invoke analytical tools through an MCP client and server.
- **CSV ingestion:** Load structured CSV datasets into DuckDB.
- **Natural-language analytics:** Ask questions and let the agent select analytical tools.
- **SQL execution:** Execute analytical SELECT queries against DuckDB.
- **RAG retrieval:** Retrieve relevant dataset documentation using TF-IDF and cosine similarity.
- **Interactive interface:** Explore data through a Streamlit chat interface.
- **Multiple datasets:** Maintain separately named datasets in the local database.

### Planned Improvements

- Dataset profiling and interactive previews.
- SQL transparency and query-result inspection.
- Dynamic charts and analytical visualisations.
- Stronger SQL validation and execution safeguards.
- Agent evaluation and automated reliability tests.
- Improved conversation context and follow-up questions.

## Architecture

```text
                  USER
                   |
                   v
          +-------------------+
          |   Streamlit UI    |
          | Chat / CSV Upload |
          +-------------------+
                   |
                   v
          +-------------------+
          | Agent Orchestrator|
          | Tool Selection    |
          | Execution Loop    |
          +-------------------+
                   |
          +--------+---------+
          |                  |
          v                  v
 +----------------+  +----------------+
 | Ollama Runtime |  |   MCP Client   |
 |   Qwen3 4B     |  | Tool Discovery |
 | Local Inference|  | Tool Invocation|
 +----------------+  +----------------+
                            |
                            v
                   +----------------+
                   |   MCP Server   |
                   +----------------+
                            |
                +-----------+-----------+
                |                       |
                v                       v
        +---------------+      +----------------+
        |    DuckDB     |      |  RAG Retrieval |
        | CSV / SQL     |      | TF-IDF Search  |
        | Data Analysis |      | Documentation  |
        +---------------+      +----------------+
```

### Agent Workflow

1. The user submits a natural-language question.
2. The orchestrator sends the question and available MCP tool definitions to Qwen3 through Ollama.
3. The model decides whether an analytical tool is needed.
4. The MCP client invokes the selected tool on the MCP server.
5. The server executes the corresponding database or documentation operation.
6. The tool result is returned to the model.
7. The model generates a final response based on the returned information.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| Local LLM runtime | Ollama |
| Language model | Qwen3 4B |
| Agent orchestration | Custom Python orchestrator |
| Tool integration | Model Context Protocol (MCP) |
| Analytical database | DuckDB |
| Data processing | Pandas |
| Retrieval | Scikit-learn TF-IDF |
| User interface | Streamlit |
| Visualisation | Plotly |
| Testing | Pytest |

## Project Structure

```text
datapilot/
|
+-- agent/
|   +-- local_llm.py
|   +-- orchestrator.py
|   +-- prompts.py
|   +-- tools.py
|
+-- app/
|   +-- dashboard.py
|   +-- components/
|
+-- database/
|   +-- connection.py
|   +-- query_engine.py
|
+-- evaluation/
|   +-- evaluate.py
|
+-- mcp_server/
|   +-- server.py
|   +-- database_tools.py
|   +-- test_client.py
|
+-- rag/
|   +-- documents.py
|   +-- ingestion.py
|   +-- retrieval.py
|
+-- tests/
|
+-- data/
|   +-- sample/
|       +-- sales.csv
|
+-- docs/
|
+-- main.py
+-- requirements.txt
+-- .env.example
+-- .gitignore
+-- README.md
```

## Getting Started

### Prerequisites

- Python 3.12
- Git
- Ollama installed and running
- Qwen3 4B model downloaded

### 1. Clone the repository

```bash
git clone https://github.com/Nikitas100/datapilot.git
cd datapilot
```

### 2. Create and activate a virtual environment

Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Install and start the local model

Install Ollama from:

https://ollama.com/

Download Qwen3 4B:

```bash
ollama pull qwen3:4b
```

Verify the installed model:

```bash
ollama list
```

Make sure the Ollama service is running locally.

### 5. Run DataPilot

```bash
python -m streamlit run app/dashboard.py
```

Open:

http://localhost:8501

Upload a CSV dataset and start asking questions.

## Example Questions

Using the sample sales dataset:

- Which region generated the highest revenue?
- What are the top-selling products?
- Compare total sales across regions.
- Show monthly sales trends.

## Engineering Considerations

### Local-first inference

The application uses Ollama to run Qwen3 locally instead of relying on a paid hosted LLM API.

### Tool orchestration

The agent uses MCP to discover and invoke external analytical tools rather than directly executing database operations through the language model.

### Retrieval-augmented generation

TF-IDF vectorisation and cosine similarity are used to retrieve relevant dataset documentation. This is a lightweight lexical retrieval approach, not an embedding-based semantic search system.

### Analytical grounding

Numerical analysis is performed through DuckDB queries. The agent is instructed to base numerical answers on actual tool results rather than invented figures.

### Security and limitations

- Local database files and private uploaded datasets are excluded from version control.
- Environment files containing local configuration or secrets should not be committed.
- SQL validation currently uses basic restrictions and requires further hardening before production use.
- Local inference performance depends on available hardware and model size.
- The project is a portfolio prototype, not a production-secured multi-user analytics service.

## Current Development Status

DataPilot currently supports local Qwen3 inference, MCP-based tool orchestration, CSV ingestion, DuckDB analytics, TF-IDF documentation retrieval, and an interactive Streamlit interface.

Further work focuses on improving analytical reliability, dataset exploration, visualisation, evaluation, and user experience.

## Author

**Nikita Singh**

- GitHub: https://github.com/Nikitas100
- LinkedIn: https://www.linkedin.com/in/nikita-singh-aa252b247/

## License

To be determined.
