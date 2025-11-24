#!/usr/bin/env python3
"""
Basic Usage Examples for YouTube Multi-LLM System
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from workflows import WorkflowOrchestrator
from dotenv import load_dotenv

# Load environment variables
load_dotenv(Path(__file__).parent.parent / 'config' / '.env')


def example_quick_summary():
    """Example: Get a quick summary of a video using ChatGPT"""
    print("\n" + "="*80)
    print("Example 1: Quick Summary with ChatGPT")
    print("="*80 + "\n")

    orchestrator = WorkflowOrchestrator()

    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

    result = orchestrator.process_video(
        video_url=video_url,
        task='quick_summary',
        model='chatgpt',
        output_file='./outputs/summary.md'
    )

    print(f"Video: {result['video_title']}")
    print(f"Model: {result['model_used']}")
    print(f"\nSummary:\n{result['result'][:500]}...")
    print("\n✓ Full output saved to: ./outputs/summary.md")


def example_deep_analysis():
    """Example: Deep analysis using Claude"""
    print("\n" + "="*80)
    print("Example 2: Deep Analysis with Claude")
    print("="*80 + "\n")

    orchestrator = WorkflowOrchestrator()

    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

    result = orchestrator.process_video(
        video_url=video_url,
        task='deep_analysis',
        model='claude',
        output_file='./outputs/deep_analysis.md'
    )

    print(f"Video: {result['video_title']}")
    print(f"Model: {result['model_used']}")
    print(f"\nAnalysis excerpt:\n{result['result'][:500]}...")
    print("\n✓ Full output saved to: ./outputs/deep_analysis.md")


def example_hybrid_workflow():
    """Example: Use both ChatGPT and Claude together"""
    print("\n" + "="*80)
    print("Example 3: Hybrid Workflow (ChatGPT + Claude)")
    print("="*80 + "\n")

    orchestrator = WorkflowOrchestrator()

    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

    result = orchestrator.hybrid_analysis(
        video_url=video_url,
        output_dir='./outputs/hybrid'
    )

    print(f"Video: {result['video_title']}")
    print(f"\nGenerated:")
    print("  ✓ Quick summary (ChatGPT)")
    print("  ✓ Deep analysis (Claude)")
    print("  ✓ Flashcards (ChatGPT)")
    print("  ✓ Quiz (ChatGPT)")
    print("\n✓ All outputs saved to: ./outputs/hybrid/")


def example_compare_videos():
    """Example: Compare multiple videos on the same topic"""
    print("\n" + "="*80)
    print("Example 4: Compare Multiple Videos")
    print("="*80 + "\n")

    orchestrator = WorkflowOrchestrator()

    video_urls = [
        "https://www.youtube.com/watch?v=VIDEO_ID_1",
        "https://www.youtube.com/watch?v=VIDEO_ID_2",
        "https://www.youtube.com/watch?v=VIDEO_ID_3",
    ]

    result = orchestrator.compare_videos(
        video_urls=video_urls,
        output_file='./outputs/comparison.md'
    )

    print(f"Videos compared: {result['videos_compared']}")
    print("\nComparison excerpt:")
    print(result['comparison'][:500] + "...")
    print("\n✓ Full output saved to: ./outputs/comparison.md")


def example_custom_workflow():
    """Example: Run a predefined workflow from config"""
    print("\n" + "="*80)
    print("Example 5: Custom Workflow from Config")
    print("="*80 + "\n")

    orchestrator = WorkflowOrchestrator()

    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"

    result = orchestrator.run_workflow(
        workflow_name='full_learning_pipeline',
        video_url=video_url,
        output_dir='./outputs/workflow'
    )

    print(f"Video: {result['video_title']}")
    print(f"Workflow: {result['workflow']}")
    print(f"Steps completed: {len(result['steps'])}")

    for step in result['steps']:
        print(f"  ✓ Step {step['step']}: {step['name']} ({step['model']})")

    print("\n✓ All outputs saved to: ./outputs/workflow/")


if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║                                                                ║
    ║        YouTube Multi-LLM Learning System - Examples           ║
    ║                                                                ║
    ╚════════════════════════════════════════════════════════════════╝
    """)

    # Run examples (comment out ones you don't want to run)
    try:
        example_quick_summary()
        # example_deep_analysis()
        # example_hybrid_workflow()
        # example_compare_videos()
        # example_custom_workflow()

        print("\n" + "="*80)
        print("Examples completed successfully!")
        print("="*80 + "\n")

    except Exception as e:
        print(f"\n❌ Error running examples: {e}")
        print("\nMake sure you have:")
        print("  1. Set up your API keys in config/.env")
        print("  2. Installed all requirements: pip install -r requirements.txt")
        print("  3. Valid YouTube video URLs")
