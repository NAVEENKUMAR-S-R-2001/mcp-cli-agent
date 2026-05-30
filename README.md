# MCP Chat Agent

MCP Chat Agent is a command-line interface application that enables interactive chat capabilities with AI models through multiple LLM providers. The application supports both **OpenAI** and **Claude (Anthropic)** APIs, document retrieval, command-based prompts, and extensible tool integrations via the MCP (Model Context Protocol) architecture.

## Features

- **Dual LLM Support**: Switch between OpenAI (GPT-4, GPT-4o-mini) and Claude (Anthropic) models
- **MCP Integration**: Support for Model Context Protocol architecture for extensible tools
- **Document Retrieval**: Query documents using the @ symbol
- **Command Execution**: Execute MCP server commands with / prefix
- **Interactive CLI**: User-friendly command-line interface with auto-complete
- **Async Operations**: Built with asyncio for non-blocking I/O

## Prerequisites

- Python 3.9+
- **Either** an OpenAI API Key **OR** an Anthropic API Key (or both)

## Setup

### Step 1: Configure the environment variables

1. Create or edit the `.env` file in the project root and add your API keys:

#### Option A: Using OpenAI

```
OPENAI_API_KEY="sk-..."  # Your OpenAI API key
OPENAI_MODEL="gpt-4o-mini"  # or "gpt-4", "gpt-4-turbo", etc.
```

#### Option B: Using Claude (Anthropic)

```
ANTHROPIC_API_KEY="sk-ant-..."  # Your Anthropic API key
```

#### Option C: Using Both APIs (recommended for flexibility)

```
OPENAI_API_KEY="sk-..."
OPENAI_MODEL="gpt-4o-mini"
ANTHROPIC_API_KEY="sk-ant-..."
```

**Note**: At least one API key must be provided. The application will use OpenAI by default if both are configured.

### Step 2: Install dependencies

#### Option 1: Setup with uv (Recommended)

[uv](https://github.com/astral-sh/uv) is a fast Python package installer and resolver.

1. Install uv, if not already installed:

```bash
pip install uv
```

2. Create and activate a virtual environment:

```bash
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:

```bash
uv pip install -e .
```

4. Run the project

```bash
uv run main.py
```

#### Option 2: Setup without uv

1. Create and activate a virtual environment:

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

2. Install dependencies:

```bash
pip install openai anthropic python-dotenv prompt-toolkit "mcp[cli]==1.8.0"
```

3. Run the project

```bash
python main.py
```

## Usage

### Switching Between LLM Providers

#### Using OpenAI (Default)

If you have `OPENAI_API_KEY` configured in your `.env`, the application will use OpenAI by default:

```bash
python main.py
```

This uses the model specified in `OPENAI_MODEL` (default: `gpt-4o-mini`)

#### Using Claude (Anthropic)

If you only have `ANTHROPIC_API_KEY` configured:

```bash
python main.py
```

The application will automatically detect and use Claude instead.

To explicitly use Claude even with OpenAI configured, you can modify the `main.py` to use the Claude service:

```python
# In main.py, uncomment or modify to use Claude:
from core.claude import Claude

ai_service = Claude(model="claude-3-5-sonnet-20241022")
```

### Basic Interaction

Simply type your message and press Enter to chat with the model.

### Document Retrieval

Use the @ symbol followed by a document ID to include document content in your query:

```
> Tell me about @deposition.md
```

### Commands

Use the / prefix to execute commands defined in the MCP server:

```
> /summarize deposition.md
```

Commands will auto-complete when you press Tab.

## Environment Variables Reference

| Variable | Required | Description | Example |
|----------|----------|-------------|---------|
| `OPENAI_API_KEY` | Optional | Your OpenAI API key | `sk-...` |
| `OPENAI_MODEL` | Optional | OpenAI model to use | `gpt-4o-mini`, `gpt-4`, `gpt-4-turbo` |
| `ANTHROPIC_API_KEY` | Optional | Your Anthropic API key | `sk-ant-...` |

**Note**: At least one API key (OpenAI or Anthropic) must be provided.

## Security

⚠️ **Important**: Never commit `.env` file with sensitive API keys to version control. The `.env` file is already in `.gitignore`. Always use environment-specific configuration:

```
.env              # Local development (git ignored)
.env.example      # Share this as template
```

### Creating `.env.example` for GitHub

```
OPENAI_API_KEY="your_openai_api_key_here"
OPENAI_MODEL="gpt-4o-mini"
ANTHROPIC_API_KEY="your_anthropic_api_key_here"
```

## Development

### Adding New Documents

Edit the `mcp_server.py` file to add new documents to the `docs` dictionary.

### Implementing MCP Features

To fully implement the MCP features:

1. Complete the TODOs in `mcp_server.py`
2. Implement the missing functionality in `mcp_client.py`

### Linting and Typing Check

There are no lint or type checks implemented.
