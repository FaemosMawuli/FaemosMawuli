# YouTube Multi-LLM Learning System

A comprehensive system to leverage YouTube content with ChatGPT and Claude for maximum learning and knowledge extraction.

## 🎯 Purpose

Transform YouTube videos into actionable knowledge using the unique strengths of each LLM:
- **ChatGPT (GPT-4)**: Creative synthesis, structured outputs, quiz generation
- **Claude**: Deep analysis, long-form content processing (200K tokens), technical deep-dives

## 🚀 Features

### Core Capabilities
- **YouTube Content Extraction**: Fetch transcripts, metadata, captions, and video info
- **Multi-LLM Processing**: Route tasks to the best model for each job
- **Intelligent Workflows**: Automated pipelines combining multiple LLMs
- **Rich Outputs**: Markdown notes, flashcards, quizzes, summaries, study guides

### Processing Modes

#### ChatGPT Strengths
- Quick summaries and overviews
- Creative content generation
- Quiz and flashcard creation
- Structured data extraction
- Multi-video synthesis
- Action item extraction

#### Claude Strengths
- Deep technical analysis
- Long-form content processing (entire courses/series)
- Critical reasoning and evaluation
- Research paper generation
- Philosophical/conceptual analysis
- Code tutorial breakdown

## 📁 Project Structure

```
youtube-llm-integration/
├── src/
│   ├── fetchers/
│   │   ├── youtube_fetcher.py      # YouTube API integration
│   │   └── transcript_fetcher.py   # Transcript extraction
│   ├── processors/
│   │   ├── chatgpt_processor.py    # OpenAI API integration
│   │   ├── claude_processor.py     # Anthropic API integration
│   │   └── gemini_processor.py     # Optional: Free Gemini
│   ├── workflows/
│   │   ├── learning_pipeline.py    # End-to-end learning workflows
│   │   ├── research_pipeline.py    # Research-focused workflows
│   │   └── content_creation.py     # Content repurposing
│   ├── outputs/
│   │   ├── markdown_generator.py   # Generate MD files
│   │   ├── flashcard_generator.py  # Anki-compatible flashcards
│   │   └── pdf_generator.py        # PDF reports
│   └── cli.py                      # Command-line interface
├── config/
│   ├── config.yaml                 # Configuration
│   └── .env.example                # API keys template
├── outputs/                        # Generated content
├── examples/                       # Example workflows
└── requirements.txt                # Python dependencies
```

## 🛠️ Installation

```bash
# Clone repository
git clone <repo-url>
cd youtube-llm-integration

# Install dependencies
pip install -r requirements.txt

# Configure API keys
cp config/.env.example config/.env
# Edit .env with your API keys
```

## 📖 Usage Examples

### Quick Start
```bash
# Process a single video with both LLMs
python src/cli.py process "https://youtube.com/watch?v=VIDEO_ID" --mode full

# Generate study guide using Claude
python src/cli.py study-guide "VIDEO_URL" --model claude

# Create flashcards using ChatGPT
python src/cli.py flashcards "VIDEO_URL" --model chatgpt

# Process entire playlist
python src/cli.py playlist "PLAYLIST_URL" --workflow research
```

### Advanced Workflows
```bash
# Multi-stage pipeline: ChatGPT summary → Claude deep-dive
python src/cli.py workflow hybrid "VIDEO_URL"

# Compare multiple videos on same topic
python src/cli.py compare "URL1" "URL2" "URL3"

# Generate comprehensive course notes from playlist
python src/cli.py course-notes "PLAYLIST_URL" --output-format pdf
```

## 🎓 Use Cases

### 1. **Technical Learning**
- Process programming tutorials with Claude for code analysis
- Generate practice exercises with ChatGPT
- Create comprehensive documentation

### 2. **Academic Research**
- Analyze lecture series with Claude (entire courses fit in context!)
- Synthesize multiple sources with ChatGPT
- Generate research notes and bibliographies

### 3. **Skill Development**
- Break down tutorial series into action steps
- Create progress tracking materials
- Generate quiz questions for self-testing

### 4. **Content Curation**
- Summarize videos before watching (save time!)
- Extract key insights across channels
- Build personal knowledge base

## 🔑 API Keys Required

- **OpenAI API Key**: For ChatGPT integration
- **Anthropic API Key**: For Claude integration
- **YouTube Data API v3 Key**: For video metadata (free tier sufficient)

## 📊 Output Formats

- **Markdown**: Structured notes with headings and timestamps
- **JSON**: Machine-readable data for further processing
- **PDF**: Professional study materials
- **Anki Decks**: Flashcards for spaced repetition
- **Mind Maps**: Visual concept organization (Mermaid diagrams)

## 🎯 Recommended Workflows

### Learning Pipeline
1. **ChatGPT**: Generate overview and key points
2. **Claude**: Deep technical analysis
3. **ChatGPT**: Create practice materials
4. **Output**: Complete study package

### Research Pipeline
1. **YouTube Fetch**: Get transcripts from multiple videos
2. **Claude**: Comprehensive analysis and synthesis
3. **ChatGPT**: Generate structured research notes
4. **Output**: Research document with citations

## 🤝 Contributing

This is a personal learning tool, but feel free to fork and customize!

## 📄 License

MIT License - Use freely for personal and educational purposes
