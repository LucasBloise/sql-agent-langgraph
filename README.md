# New SQL Agent

A LangGraph-based SQL agent that converts natural language questions into SQL queries and executes them against a SQLite database. Built with Python 3.14 and UV package manager.

## Features

- **Natural Language to SQL**: Ask questions in plain English and get SQL results
- **LangGraph Workflow**: State-based agent architecture with conditional routing
- **Custom Tools**: Schema inspection, SQL execution, and table listing tools
- **Persistent Memory**: Conversation checkpointing with MemorySaver
- **Comprehensive Logging**: Detailed transition and state logging
- **Security**: Read-only SQL execution (SELECT queries only)
- **Streaming Output**: Real-time results as the agent processes queries

## Architecture

```
┌─────────────┐     ┌─────────────┐     ┌─────────────┐
│   START     │────▶│  agent_node │────▶│   END       │
└─────────────┘     └─────────────┘     └─────────────┘
                           │
                           ▼
                    ┌─────────────┐
                    │    tools    │
                    │  (ToolNode) │
                    └─────────────┘
```

The agent uses a LangGraph StateGraph with:
- **Agent Node**: LLM-powered decision making with tool calling
- **Tool Node**: Unified execution of custom database tools
- **Conditional Routing**: Dynamic flow based on user intent
- **Memory Saver**: Persistent checkpointing for multi-turn conversations

## Project Structure

```
.
├── agent/
│   ├── __init__.py          # Main exports and agent creation
│   ├── configuration.py     # Config, model initialization
│   ├── prompts.py           # System prompts
│   ├── schemas.py           # Pydantic schemas
│   ├── state.py             # AgentState TypedDict
│   ├── tools.py             # Custom @tool decorators
│   └── graph/
│       ├── __init__.py      # Graph exports
│       ├── graph.py         # StateGraph definition
│       └── nodes.py         # Agent node and routing logic
├── database.py              # Database download and setup
├── logger.py                # Transition and state logging
├── main.py                  # Entry point
├── .env                     # Environment variables
├── pyproject.toml           # UV project configuration
└── uv.lock                  # UV lock file
```

## Prerequisites

- Python 3.14+
- [UV](https://docs.astral.sh/uv/) package manager
- OpenAI API key

## Setup

### 1. Install UV

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh

# Windows
powershell -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Clone and Setup Project

```bash
# Clone the repository
git clone <repository-url>
cd new_sql_agent

# UV will automatically use the Python version from .python-version
# Install dependencies
uv sync
```

### 3. Configure Environment

Create a `.env` file in the project root:

```env
OPENAI_API_KEY=your_openai_api_key_here
LANGSMITH_TRACING=true
LANGSMITH_API_KEY=your_langsmith_api_key_here  # Optional
```

## Usage

### Run the Agent

```bash
# Run with UV
uv run main.py
```

The agent will:
1. Download the Chinook sample database (if not present)
2. Initialize the LangGraph SQL agent
3. Run an example query

### Interactive Mode

To start an interactive session, uncomment the following line in `main.py`:

```python
# Uncomment below to run interactive session
run_interactive_session(agent, thread_id=THREAD_ID)
```

### Example Queries

```python
# Single query
from agent import create_sql_agent, run_agent_query
from database import setup_database

db = setup_database()
agent = create_sql_agent(db)

run_agent_query(agent, "Which genre has the longest tracks on average?")
run_agent_query(agent, "List all artists with more than 10 albums")
run_agent_query(agent, "What are the top 5 best-selling tracks?")
```

## Available Tools

### schema_inspector
Inspect database schema to understand table structures.

```python
schema_inspector(table_names="Artist,Album")  # Specific tables
schema_inspector()  # All tables
```

### sql_executor
Execute SELECT queries against the database.

```python
sql_executor(query="SELECT * FROM Artist LIMIT 5", limit=10)
```

### list_tables
List all available tables in the database.

```python
list_tables()
```

## Configuration

Edit `agent/configuration.py` to customize:

| Variable        | Description                    | Default           |
| --------------- | ------------------------------ | ----------------- |
| `MODEL_NAME`    | OpenAI model to use            | `gpt-5.2`         |
| `TOP_K_RESULTS` | Default query result limit     | `5`               |
| `THREAD_ID`     | Default conversation thread ID | `"1"`             |
| `DB_URL`        | Database download URL          | Chinook sample DB |
| `DB_LOCAL_PATH` | Local database file path       | `Chinook.db`      |

## Development

### Adding New Tools

1. Define a new tool in `agent/tools.py`:

```python
from langchain_core.tools import tool

@tool
def my_custom_tool(param: str) -> str:
    """Tool description for the LLM."""
    return f"Result: {param}"
```

2. Add to `ALL_TOOLS` list in `agent/tools.py`

3. The tool is automatically available in the agent

### Running Tests

```bash
# Add test dependencies to pyproject.toml
uv add --dev pytest

# Run tests
uv run pytest
```

### Updating Dependencies

```bash
# Add a new dependency
uv add package-name

# Add a dev dependency
uv add --dev package-name

# Update lock file
uv lock
```

## Database

The agent uses the [Chinook](https://github.com/lerocha/chinook-database) sample database, which includes:

- **Artists** - Musical artists
- **Albums** - Albums by artist
- **Tracks** - Individual songs with metadata
- **Genres** - Music genres
- **Playlists** - User playlists
- **Customers** - Customer information
- **Invoices** - Purchase records
- **InvoiceItems** - Individual line items
- **Employees** - Staff information
- **MediaTypes** - Audio formats

## Environment Variables

| Variable            | Required | Description                               |
| ------------------- | -------- | ----------------------------------------- |
| `OPENAI_API_KEY`    | Yes      | Your OpenAI API key                       |
| `LANGSMITH_TRACING` | No       | Enable LangSmith tracing (`true`/`false`) |
| `LANGSMITH_API_KEY` | No       | LangSmith API key for tracing             |

## License

[Add your license here]

## Contributing

[Add contribution guidelines here]
