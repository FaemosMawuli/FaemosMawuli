# CLAUDE.md - YouTube Multi-LLM Learning System

## Project Overview

This is a Python-based system that processes YouTube content using multiple LLMs (ChatGPT/GPT-4, Claude, and optionally Gemini) to generate learning materials, study guides, flashcards, and research notes.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Configure API keys
cp config/.env.example config/.env
# Edit config/.env with your API keys (OPENAI_API_KEY, ANTHROPIC_API_KEY, YOUTUBE_API_KEY)

# Run the CLI
python src/cli.py --help
```

## Project Structure

```
├── src/
│   ├── cli.py                    # Main CLI entry point (Click-based)
│   ├── fetchers/                 # YouTube data fetching
│   │   └── youtube_fetcher.py    # YouTube API integration
│   ├── processors/               # LLM integrations
│   │   ├── chatgpt_processor.py  # OpenAI API wrapper
│   │   └── claude_processor.py   # Anthropic API wrapper
│   └── workflows/
│       └── orchestrator.py       # Multi-LLM workflow orchestration
├── config/
│   ├── config.yaml               # Workflow definitions & prompt templates
│   └── .env.example              # API key template
├── examples/                     # Usage examples
│   ├── basic_usage.py
│   └── advanced_usage.py
└── docs/                         # Documentation
```

## Key Architecture Concepts

### WorkflowOrchestrator (`src/workflows/orchestrator.py`)
- Central class that routes tasks to appropriate LLM processors
- Uses `model_routing` config to select optimal model per task
- Supports predefined workflows (full_learning_pipeline, research_pipeline, quick_review)

### Model Routing Strategy
- **ChatGPT**: Quick summaries, flashcards, quizzes, creative content
- **Claude**: Deep analysis, technical breakdowns, long-form content (200K context)

### CLI Commands
- `process`: Single video with any task
- `hybrid`: Multi-model workflow (ChatGPT + Claude)
- `playlist`: Batch process playlist videos
- `compare`: Compare multiple videos
- `workflow`: Run predefined workflows

## Common Tasks

### Adding a New Task Type
1. Add routing config in `config/config.yaml` under `model_routing`
2. Add prompt template under `prompts` section
3. Implement method in appropriate processor (`chatgpt_processor.py` or `claude_processor.py`)
4. Register task in `orchestrator.py` `_execute_task()` method

### Adding a New Workflow
1. Define workflow steps in `config/config.yaml` under `workflows`
2. Each step specifies: name, model, prompt_template, output file

## Dependencies

Key libraries:
- `click` / `typer`: CLI framework
- `rich`: Terminal formatting
- `openai`: ChatGPT API
- `anthropic`: Claude API
- `youtube-transcript-api`: Transcript extraction
- `google-api-python-client`: YouTube Data API
- `pyyaml`: Config parsing

## Environment Variables

Required in `config/.env`:
- `OPENAI_API_KEY`: For ChatGPT integration
- `ANTHROPIC_API_KEY`: For Claude integration
- `YOUTUBE_API_KEY`: For YouTube metadata (optional, transcripts work without it)

## Code Style

- Type hints used throughout
- Logging via `logging` module
- Error handling returns dict with `'error'` key
- Output formats: Markdown (default), JSON, PDF

## Testing

```bash
# Check configuration
python src/cli.py config-check

# List available tasks
python src/cli.py tasks

# List available workflows
python src/cli.py workflows-list
```

## Notes

- Caching enabled by default (24h) in `config.yaml`
- Max concurrent requests: 3
- Timeout: 300 seconds per request
- All outputs include timestamps and video metadata
