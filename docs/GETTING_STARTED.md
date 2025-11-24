# Getting Started with YouTube Multi-LLM System

## 🚀 Quick Start Guide

### Prerequisites

- Python 3.8 or higher
- **Paid subscriptions**:
  - ChatGPT Plus/Pro (OpenAI API access)
  - Claude Pro (Anthropic API access)
  - YouTube Premium (recommended for best experience)
- YouTube Data API v3 key (free tier is sufficient)

### Installation

#### 1. Clone the Repository

```bash
git clone <repository-url>
cd youtube-llm-integration
```

#### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

#### 3. Configure API Keys

```bash
# Copy the example environment file
cp config/.env.example config/.env

# Edit the .env file with your API keys
nano config/.env  # or use your preferred editor
```

Add your API keys to `config/.env`:

```env
# OpenAI (ChatGPT)
OPENAI_API_KEY=sk-...
OPENAI_MODEL=gpt-4-turbo-preview

# Anthropic (Claude)
ANTHROPIC_API_KEY=sk-ant-...
ANTHROPIC_MODEL=claude-3-5-sonnet-20241022

# YouTube Data API
YOUTUBE_API_KEY=AIza...
```

#### 4. Verify Configuration

```bash
python src/cli.py config-check
```

You should see:
```
✓ OpenAI API Key: Configured
✓ Anthropic API Key: Configured
✓ YouTube API Key: Configured

✅ All configuration checks passed!
```

### Your First Commands

#### 1. Get a Quick Summary

```bash
python src/cli.py summary "https://www.youtube.com/watch?v=VIDEO_ID"
```

This uses ChatGPT to generate a concise 5-paragraph summary.

#### 2. Deep Analysis

```bash
python src/cli.py analyze "https://www.youtube.com/watch?v=VIDEO_ID"
```

This uses Claude for comprehensive deep-dive analysis.

#### 3. Hybrid Workflow (Best Results!)

```bash
python src/cli.py hybrid "https://www.youtube.com/watch?v=VIDEO_ID"
```

This runs a complete workflow:
- ChatGPT: Quick summary
- Claude: Deep analysis
- ChatGPT: Flashcards
- ChatGPT: Quiz

Outputs saved to `./outputs/`

### Common Workflows

#### For Learning

```bash
# Generate study materials
python src/cli.py flashcards "VIDEO_URL"
python src/cli.py quiz "VIDEO_URL"

# Create complete study package
python src/cli.py hybrid "VIDEO_URL" --output-dir ./study_materials
```

#### For Technical Content

```bash
# Technical breakdown (Claude)
python src/cli.py process "VIDEO_URL" --task technical_breakdown

# Generate documentation
python src/cli.py process "VIDEO_URL" --task documentation
```

#### For Research

```bash
# Research notes (Claude)
python src/cli.py process "VIDEO_URL" --task research_notes

# Compare multiple videos
python src/cli.py compare "URL1" "URL2" "URL3"
```

#### For Complete Courses

```bash
# Process entire playlist
python src/cli.py playlist "PLAYLIST_URL" --task deep_analysis
```

### Available Commands

View all commands:
```bash
python src/cli.py --help
```

View all tasks:
```bash
python src/cli.py tasks
```

View all workflows:
```bash
python src/cli.py workflows-list
```

### Output Files

By default, outputs are saved to:
- Single videos: `./outputs/`
- Playlists: `./outputs/playlist/`
- Hybrid workflows: `./outputs/hybrid/`

Customize output location:
```bash
python src/cli.py summary "VIDEO_URL" --output ./my_notes/summary.md
```

### Tips for Success

1. **Use Hybrid Workflows**: Leverage both models for comprehensive results
2. **Save Your Work**: Always specify output directories for important analysis
3. **Batch Processing**: Use playlist command for course content
4. **Right Model for the Job**: Use ChatGPT for creative/structured tasks, Claude for deep analysis

### Troubleshooting

#### "No transcript available"

Some videos don't have transcripts. Try:
- Videos with captions/subtitles
- Educational content (usually has transcripts)
- English videos (best support)

#### API Rate Limits

If you hit rate limits:
- Wait a few minutes between requests
- Process playlists in smaller batches
- Check your API quota on respective platforms

#### "Authentication failed"

Double-check your API keys:
1. Ensure they're correctly copied (no spaces)
2. Verify they're active on respective platforms
3. Check you have available credits/quota

### Next Steps

- Read [BEST_PRACTICES.md](BEST_PRACTICES.md) for optimization tips
- Check [USE_CASES.md](USE_CASES.md) for real-world examples
- Explore [examples/](../examples/) for code examples
- Customize workflows in `config/config.yaml`

### Getting Help

- Check existing documentation in `docs/`
- Review example scripts in `examples/`
- Open an issue on GitHub

---

**You're all set!** 🎉 Start processing YouTube content with the power of multiple LLMs!
