#!/usr/bin/env python3
"""
Advanced Usage Examples for YouTube Multi-LLM System
Shows more complex workflows and custom integrations
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / 'src'))

from workflows import WorkflowOrchestrator
from fetchers import YouTubeFetcher
from processors import ChatGPTProcessor, ClaudeProcessor
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / 'config' / '.env')


def example_process_full_course():
    """Process an entire course playlist with Claude's long context"""
    print("\n" + "="*80)
    print("Advanced Example 1: Process Complete Course Series")
    print("="*80 + "\n")

    orchestrator = WorkflowOrchestrator()
    fetcher = YouTubeFetcher()
    claude = ClaudeProcessor()

    playlist_url = "https://www.youtube.com/playlist?list=PLAYLIST_ID"

    # Get all videos
    import re
    match = re.search(r'list=([A-Za-z0-9_-]+)', playlist_url)
    playlist_id = match.group(1)

    video_ids = fetcher.get_playlist_videos(playlist_id)
    print(f"Found {len(video_ids)} videos in course")

    # Fetch all video data
    video_data_list = []
    for i, video_id in enumerate(video_ids[:5], 1):  # Limit to first 5 for demo
        print(f"Fetching video {i}/{min(5, len(video_ids))}...")
        url = f"https://www.youtube.com/watch?v={video_id}"
        data = fetcher.get_complete_video_data(url)
        if data:
            video_data_list.append(data)

    # Use Claude to analyze the entire series (leverages 200K context!)
    print(f"\nAnalyzing complete series with Claude...")
    series_analysis = claude.process_long_form_series(video_data_list)

    # Save output
    output_file = Path('./outputs/course_analysis.md')
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("# Complete Course Analysis\n\n")
        f.write(series_analysis)

    print(f"✓ Course analysis saved to: {output_file}")


def example_technical_tutorial_breakdown():
    """Deep technical breakdown of a programming tutorial"""
    print("\n" + "="*80)
    print("Advanced Example 2: Technical Tutorial Breakdown")
    print("="*80 + "\n")

    claude = ClaudeProcessor()
    fetcher = YouTubeFetcher()

    video_url = "https://www.youtube.com/watch?v=PROGRAMMING_TUTORIAL_ID"

    print("Fetching video data...")
    video_data = fetcher.get_complete_video_data(video_url)

    print("Performing technical breakdown with Claude...")
    breakdown = claude.technical_breakdown(video_data)

    # Save as comprehensive documentation
    output_file = Path('./outputs/technical_breakdown.md')
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(breakdown)

    print(f"✓ Technical breakdown saved to: {output_file}")


def example_research_workflow():
    """Academic research workflow for lecture content"""
    print("\n" + "="*80)
    print("Advanced Example 3: Academic Research Workflow")
    print("="*80 + "\n")

    orchestrator = WorkflowOrchestrator()
    claude = ClaudeProcessor()
    chatgpt = ChatGPTProcessor()
    fetcher = YouTubeFetcher()

    video_url = "https://www.youtube.com/watch?v=ACADEMIC_LECTURE_ID"

    print("Fetching lecture data...")
    video_data = fetcher.get_complete_video_data(video_url)

    # Step 1: Claude creates detailed research notes
    print("Step 1: Creating research notes (Claude)...")
    research_notes = claude.research_notes(video_data)

    # Step 2: Claude does philosophical analysis
    print("Step 2: Philosophical analysis (Claude)...")
    philosophical = claude.philosophical_analysis(video_data)

    # Step 3: ChatGPT extracts actionable insights
    print("Step 3: Extracting key insights (ChatGPT)...")
    insights = chatgpt.extract_key_insights(video_data)

    # Save all outputs
    output_dir = Path('./outputs/research')
    output_dir.mkdir(parents=True, exist_ok=True)

    with open(output_dir / 'research_notes.md', 'w', encoding='utf-8') as f:
        f.write(research_notes)

    with open(output_dir / 'philosophical_analysis.md', 'w', encoding='utf-8') as f:
        f.write(philosophical)

    with open(output_dir / 'insights.md', 'w', encoding='utf-8') as f:
        f.write(insights)

    print(f"✓ Research materials saved to: {output_dir}/")


def example_create_comprehensive_study_package():
    """Create a complete study package for a topic"""
    print("\n" + "="*80)
    print("Advanced Example 4: Complete Study Package")
    print("="*80 + "\n")

    orchestrator = WorkflowOrchestrator()
    chatgpt = ChatGPTProcessor()
    claude = ClaudeProcessor()
    fetcher = YouTubeFetcher()

    # Multiple videos on same topic
    video_urls = [
        "https://www.youtube.com/watch?v=VIDEO_1",
        "https://www.youtube.com/watch?v=VIDEO_2",
        "https://www.youtube.com/watch?v=VIDEO_3",
    ]

    output_dir = Path('./outputs/study_package')
    output_dir.mkdir(parents=True, exist_ok=True)

    # Fetch all videos
    print("Fetching all videos...")
    video_data_list = []
    for url in video_urls:
        data = fetcher.get_complete_video_data(url)
        if data:
            video_data_list.append(data)

    # 1. Compare and synthesize (ChatGPT)
    print("Step 1: Comparing all videos (ChatGPT)...")
    comparison = chatgpt.compare_videos(video_data_list)

    with open(output_dir / '01_comparison.md', 'w', encoding='utf-8') as f:
        f.write("# Video Comparison & Synthesis\n\n")
        f.write(comparison)

    # 2. Deep analysis of each (Claude)
    print("Step 2: Deep analysis of each video (Claude)...")
    for i, data in enumerate(video_data_list, 1):
        analysis = claude.deep_analysis(data)
        with open(output_dir / f'02_analysis_{i}.md', 'w', encoding='utf-8') as f:
            f.write(f"# Deep Analysis: {data['metadata']['title']}\n\n")
            f.write(analysis)

    # 3. Combined flashcards (ChatGPT)
    print("Step 3: Creating comprehensive flashcards (ChatGPT)...")
    all_flashcards = []
    for data in video_data_list:
        cards = chatgpt.generate_flashcards(data, num_cards=10)
        all_flashcards.append(cards)

    with open(output_dir / '03_flashcards.md', 'w', encoding='utf-8') as f:
        f.write("# Complete Flashcard Set\n\n")
        f.write("\n\n---\n\n".join(all_flashcards))

    # 4. Comprehensive quiz (ChatGPT)
    print("Step 4: Creating comprehensive quiz (ChatGPT)...")
    quizzes = []
    for data in video_data_list:
        quiz = chatgpt.generate_quiz(data)
        quizzes.append(quiz)

    with open(output_dir / '04_quiz.md', 'w', encoding='utf-8') as f:
        f.write("# Comprehensive Quiz\n\n")
        f.write("\n\n---\n\n".join(quizzes))

    # 5. Study plan (ChatGPT)
    print("Step 5: Creating integrated study plan (ChatGPT)...")
    # Use first video as base for study plan
    study_plan = chatgpt.create_study_plan(video_data_list[0])

    with open(output_dir / '05_study_plan.md', 'w', encoding='utf-8') as f:
        f.write("# Integrated Study Plan\n\n")
        f.write(study_plan)

    print(f"\n✓ Complete study package created in: {output_dir}/")
    print("  • Comparison & synthesis")
    print(f"  • {len(video_data_list)} deep analyses")
    print("  • Combined flashcards")
    print("  • Comprehensive quiz")
    print("  • Study plan")


def example_documentation_generation():
    """Convert tutorial video into professional documentation"""
    print("\n" + "="*80)
    print("Advanced Example 5: Generate Professional Documentation")
    print("="*80 + "\n")

    claude = ClaudeProcessor()
    fetcher = YouTubeFetcher()

    video_url = "https://www.youtube.com/watch?v=TUTORIAL_ID"

    print("Fetching tutorial video...")
    video_data = fetcher.get_complete_video_data(video_url)

    print("Generating comprehensive documentation with Claude...")
    documentation = claude.create_comprehensive_documentation(video_data)

    output_file = Path('./outputs/documentation.md')
    output_file.parent.mkdir(parents=True, exist_ok=True)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(documentation)

    print(f"✓ Professional documentation saved to: {output_file}")
    print("\nThis documentation includes:")
    print("  • Table of contents")
    print("  • Installation & setup")
    print("  • Core concepts")
    print("  • Step-by-step guide")
    print("  • API reference")
    print("  • Examples")
    print("  • Best practices")
    print("  • Troubleshooting")


if __name__ == "__main__":
    print("""
    ╔════════════════════════════════════════════════════════════════╗
    ║                                                                ║
    ║      YouTube Multi-LLM System - Advanced Examples            ║
    ║                                                                ║
    ╚════════════════════════════════════════════════════════════════╝
    """)

    print("\nThese examples demonstrate:")
    print("  • Processing complete course series")
    print("  • Technical tutorial breakdowns")
    print("  • Academic research workflows")
    print("  • Comprehensive study packages")
    print("  • Professional documentation generation")

    print("\n" + "="*80)
    print("Select an example to run (or modify the code to run all)")
    print("="*80 + "\n")

    # Uncomment the example you want to run
    # example_process_full_course()
    # example_technical_tutorial_breakdown()
    # example_research_workflow()
    # example_create_comprehensive_study_package()
    # example_documentation_generation()

    print("\n💡 Tip: Edit this file to uncomment and run specific examples")
