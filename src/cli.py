#!/usr/bin/env python3
"""
YouTube Multi-LLM CLI
Command-line interface for processing YouTube content with multiple LLMs
"""

import os
import sys
from pathlib import Path
from typing import Optional, List
import click
from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich.panel import Panel
from rich.markdown import Markdown
from dotenv import load_dotenv

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from workflows import WorkflowOrchestrator

# Load environment variables
load_dotenv(Path(__file__).parent.parent / 'config' / '.env')

console = Console()


def display_result(result: str, title: str = "Result"):
    """Display result in a nice panel"""
    console.print(Panel(Markdown(result), title=title, border_style="green"))


@click.group()
@click.version_option(version="1.0.0")
def cli():
    """
    🎥 YouTube Multi-LLM Learning System

    Process YouTube videos with ChatGPT and Claude for maximum learning.
    """
    pass


@cli.command()
@click.argument('video_url')
@click.option('--task', '-t', default='quick_summary',
              help='Task to perform (quick_summary, deep_analysis, flashcards, quiz, etc.)')
@click.option('--model', '-m', type=click.Choice(['chatgpt', 'claude', 'auto']), default='auto',
              help='Model to use (auto selects best model for task)')
@click.option('--output', '-o', type=click.Path(), help='Output file path')
@click.option('--display/--no-display', default=True, help='Display result in terminal')
def process(video_url: str, task: str, model: str, output: Optional[str], display: bool):
    """
    Process a single YouTube video

    Example:
        ytllm process "https://youtube.com/watch?v=VIDEO_ID" --task deep_analysis
    """
    console.print(f"\n[bold cyan]🎥 Processing YouTube Video[/bold cyan]")
    console.print(f"URL: {video_url}")
    console.print(f"Task: {task}")
    console.print(f"Model: {model}\n")

    try:
        orchestrator = WorkflowOrchestrator()

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task_progress = progress.add_task("Processing...", total=None)

            model_param = None if model == 'auto' else model
            result = orchestrator.process_video(video_url, task, model_param, output)

            progress.update(task_progress, completed=True)

        if 'error' in result:
            console.print(f"[bold red]❌ Error:[/bold red] {result['error']}")
            sys.exit(1)

        console.print(f"[bold green]✅ Processing complete![/bold green]")
        console.print(f"Model used: {result['model_used']}")

        if output:
            console.print(f"Output saved to: {output}")

        if display and 'result' in result:
            console.print("\n" + "="*80 + "\n")
            display_result(result['result'], f"{result['video_title']} - {task}")

    except Exception as e:
        console.print(f"[bold red]❌ Error:[/bold red] {str(e)}")
        sys.exit(1)


@cli.command()
@click.argument('video_url')
@click.option('--output-dir', '-o', type=click.Path(), default='./outputs',
              help='Directory to save outputs')
def hybrid(video_url: str, output_dir: str):
    """
    Run hybrid workflow using both ChatGPT and Claude

    This workflow:
    1. ChatGPT: Quick summary
    2. Claude: Deep analysis
    3. ChatGPT: Flashcards
    4. ChatGPT: Quiz

    Example:
        ytllm hybrid "https://youtube.com/watch?v=VIDEO_ID"
    """
    console.print(f"\n[bold cyan]🚀 Running Hybrid Workflow[/bold cyan]")
    console.print(f"URL: {video_url}\n")

    try:
        orchestrator = WorkflowOrchestrator()

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task_progress = progress.add_task("Running hybrid workflow...", total=None)
            result = orchestrator.hybrid_analysis(video_url, output_dir)
            progress.update(task_progress, completed=True)

        if 'error' in result:
            console.print(f"[bold red]❌ Error:[/bold red] {result['error']}")
            sys.exit(1)

        console.print(f"[bold green]✅ Hybrid analysis complete![/bold green]")
        console.print(f"Video: {result['video_title']}")
        console.print(f"\nOutputs saved to: {output_dir}/")
        console.print("  • summary.md (ChatGPT)")
        console.print("  • deep_analysis.md (Claude)")
        console.print("  • flashcards.md (ChatGPT)")
        console.print("  • quiz.md (ChatGPT)")

    except Exception as e:
        console.print(f"[bold red]❌ Error:[/bold red] {str(e)}")
        sys.exit(1)


@cli.command()
@click.argument('video_url')
@click.option('--output', '-o', type=click.Path(), help='Output file path')
def summary(video_url: str, output: Optional[str]):
    """
    Quick summary using ChatGPT

    Example:
        ytllm summary "https://youtube.com/watch?v=VIDEO_ID"
    """
    process.invoke(click.Context(process), video_url=video_url, task='quick_summary',
                   model='chatgpt', output=output, display=True)


@cli.command()
@click.argument('video_url')
@click.option('--output', '-o', type=click.Path(), help='Output file path')
def analyze(video_url: str, output: Optional[str]):
    """
    Deep analysis using Claude

    Example:
        ytllm analyze "https://youtube.com/watch?v=VIDEO_ID"
    """
    process.invoke(click.Context(process), video_url=video_url, task='deep_analysis',
                   model='claude', output=output, display=True)


@cli.command()
@click.argument('video_url')
@click.option('--num-cards', '-n', default=20, help='Number of flashcards to generate')
@click.option('--output', '-o', type=click.Path(), help='Output file path')
def flashcards(video_url: str, num_cards: int, output: Optional[str]):
    """
    Generate flashcards using ChatGPT

    Example:
        ytllm flashcards "https://youtube.com/watch?v=VIDEO_ID" -n 25
    """
    process.invoke(click.Context(process), video_url=video_url, task='flashcards',
                   model='chatgpt', output=output, display=True)


@cli.command()
@click.argument('video_url')
@click.option('--output', '-o', type=click.Path(), help='Output file path')
def quiz(video_url: str, output: Optional[str]):
    """
    Generate quiz using ChatGPT

    Example:
        ytllm quiz "https://youtube.com/watch?v=VIDEO_ID"
    """
    process.invoke(click.Context(process), video_url=video_url, task='quiz',
                   model='chatgpt', output=output, display=True)


@cli.command()
@click.argument('playlist_url')
@click.option('--task', '-t', default='quick_summary',
              help='Task to perform on each video')
@click.option('--model', '-m', type=click.Choice(['chatgpt', 'claude', 'auto']), default='auto',
              help='Model to use')
@click.option('--output-dir', '-o', type=click.Path(), default='./outputs/playlist',
              help='Directory to save outputs')
def playlist(playlist_url: str, task: str, model: str, output_dir: str):
    """
    Process all videos in a playlist

    Example:
        ytllm playlist "https://youtube.com/playlist?list=PLAYLIST_ID" --task deep_analysis
    """
    console.print(f"\n[bold cyan]📚 Processing Playlist[/bold cyan]")
    console.print(f"URL: {playlist_url}\n")

    try:
        orchestrator = WorkflowOrchestrator()

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task_progress = progress.add_task("Processing playlist...", total=None)

            model_param = None if model == 'auto' else model
            result = orchestrator.process_playlist(playlist_url, task, model_param, output_dir)

            progress.update(task_progress, completed=True)

        if 'error' in result:
            console.print(f"[bold red]❌ Error:[/bold red] {result['error']}")
            sys.exit(1)

        console.print(f"[bold green]✅ Playlist processing complete![/bold green]")
        console.print(f"Total videos: {result['total_videos']}")
        console.print(f"Outputs saved to: {output_dir}/")

    except Exception as e:
        console.print(f"[bold red]❌ Error:[/bold red] {str(e)}")
        sys.exit(1)


@cli.command()
@click.argument('video_urls', nargs=-1, required=True)
@click.option('--output', '-o', type=click.Path(), help='Output file path')
def compare(video_urls: tuple, output: Optional[str]):
    """
    Compare multiple videos using ChatGPT

    Example:
        ytllm compare "URL1" "URL2" "URL3"
    """
    console.print(f"\n[bold cyan]🔄 Comparing Videos[/bold cyan]")
    console.print(f"Videos: {len(video_urls)}\n")

    try:
        orchestrator = WorkflowOrchestrator()

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task_progress = progress.add_task("Comparing videos...", total=None)
            result = orchestrator.compare_videos(list(video_urls), output)
            progress.update(task_progress, completed=True)

        if 'error' in result:
            console.print(f"[bold red]❌ Error:[/bold red] {result['error']}")
            sys.exit(1)

        console.print(f"[bold green]✅ Comparison complete![/bold green]")
        console.print(f"Videos compared: {result['videos_compared']}")

        if output:
            console.print(f"Output saved to: {output}")

        console.print("\n" + "="*80 + "\n")
        display_result(result['comparison'], "Video Comparison")

    except Exception as e:
        console.print(f"[bold red]❌ Error:[/bold red] {str(e)}")
        sys.exit(1)


@cli.command()
@click.argument('workflow_name')
@click.argument('video_url')
@click.option('--output-dir', '-o', type=click.Path(), default='./outputs',
              help='Directory to save outputs')
def workflow(workflow_name: str, video_url: str, output_dir: str):
    """
    Run a predefined workflow from config

    Available workflows:
    - full_learning_pipeline
    - research_pipeline
    - quick_review

    Example:
        ytllm workflow full_learning_pipeline "https://youtube.com/watch?v=VIDEO_ID"
    """
    console.print(f"\n[bold cyan]⚙️  Running Workflow: {workflow_name}[/bold cyan]")
    console.print(f"URL: {video_url}\n")

    try:
        orchestrator = WorkflowOrchestrator()

        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            task_progress = progress.add_task(f"Running {workflow_name}...", total=None)
            result = orchestrator.run_workflow(workflow_name, video_url, output_dir)
            progress.update(task_progress, completed=True)

        if 'error' in result:
            console.print(f"[bold red]❌ Error:[/bold red] {result['error']}")
            sys.exit(1)

        console.print(f"[bold green]✅ Workflow complete![/bold green]")
        console.print(f"Video: {result['video_title']}")
        console.print(f"Steps completed: {len(result['steps'])}")
        console.print(f"Outputs saved to: {output_dir}/")

    except Exception as e:
        console.print(f"[bold red]❌ Error:[/bold red] {str(e)}")
        sys.exit(1)


@cli.command()
def tasks():
    """
    List all available tasks and their recommended models
    """
    console.print("\n[bold cyan]📋 Available Tasks[/bold cyan]\n")

    tasks_info = {
        "Quick Tasks (ChatGPT)": [
            ("quick_summary", "5-paragraph video summary"),
            ("flashcards", "Generate spaced-repetition flashcards"),
            ("quiz", "Generate practice quiz"),
            ("key_insights", "Extract key insights and takeaways"),
            ("study_plan", "Create structured study plan"),
        ],
        "Deep Analysis (Claude)": [
            ("deep_analysis", "Comprehensive deep-dive analysis"),
            ("technical_breakdown", "Technical/programming deep-dive"),
            ("research_notes", "Academic research notes"),
            ("philosophical_analysis", "Philosophical and conceptual analysis"),
            ("documentation", "Professional documentation from tutorials"),
        ]
    }

    for category, task_list in tasks_info.items():
        console.print(f"[bold]{category}[/bold]")
        for task, description in task_list:
            console.print(f"  • {task:<25} - {description}")
        console.print()


@cli.command()
def workflows_list():
    """
    List all predefined workflows
    """
    console.print("\n[bold cyan]🔄 Available Workflows[/bold cyan]\n")

    workflows_info = {
        "full_learning_pipeline": "Complete learning package (summary → analysis → flashcards → quiz)",
        "research_pipeline": "Research-focused analysis (transcripts → analysis → insights)",
        "quick_review": "Fast review (TLDR + key timestamps)",
        "hybrid": "Best of both: ChatGPT + Claude (use 'ytllm hybrid' command)"
    }

    for name, description in workflows_info.items():
        console.print(f"  • [bold]{name}[/bold]")
        console.print(f"    {description}\n")


@cli.command()
def config_check():
    """
    Check configuration and API keys
    """
    console.print("\n[bold cyan]🔧 Configuration Check[/bold cyan]\n")

    checks = {
        "OpenAI API Key": os.getenv('OPENAI_API_KEY'),
        "Anthropic API Key": os.getenv('ANTHROPIC_API_KEY'),
        "YouTube API Key": os.getenv('YOUTUBE_API_KEY'),
    }

    all_good = True
    for name, value in checks.items():
        if value:
            console.print(f"[green]✓[/green] {name}: Configured")
        else:
            console.print(f"[red]✗[/red] {name}: Missing")
            all_good = False

    console.print()

    if all_good:
        console.print("[bold green]✅ All configuration checks passed![/bold green]")
    else:
        console.print("[bold yellow]⚠️  Some configuration missing. Check config/.env[/bold yellow]")


if __name__ == '__main__':
    cli()
