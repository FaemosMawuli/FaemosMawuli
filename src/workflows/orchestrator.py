"""
Multi-LLM Workflow Orchestrator
Intelligently routes tasks to the best model and manages complex multi-stage workflows
"""

import os
import json
import yaml
from typing import Dict, List, Optional, Any
from pathlib import Path
import logging
from datetime import datetime

from ..fetchers import YouTubeFetcher
from ..processors import ChatGPTProcessor, ClaudeProcessor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WorkflowOrchestrator:
    """Orchestrate multi-LLM workflows for YouTube content processing"""

    def __init__(self, config_path: Optional[str] = None):
        """
        Initialize workflow orchestrator

        Args:
            config_path: Path to config.yaml file
        """
        # Load configuration
        if config_path is None:
            config_path = Path(__file__).parent.parent.parent / 'config' / 'config.yaml'

        with open(config_path, 'r') as f:
            self.config = yaml.safe_load(f)

        # Initialize components
        self.youtube_fetcher = YouTubeFetcher()
        self.chatgpt = ChatGPTProcessor()
        self.claude = ClaudeProcessor()

        # Model routing configuration
        self.model_routing = self.config.get('model_routing', {})
        self.workflows = self.config.get('workflows', {})

        logger.info("Workflow orchestrator initialized")

    def get_best_model_for_task(self, task: str) -> str:
        """
        Determine the best model for a given task

        Args:
            task: Task name (e.g., 'quick_summary', 'deep_analysis')

        Returns:
            Model name ('chatgpt' or 'claude')
        """
        routing = self.model_routing.get(task, {})
        model = routing.get('primary', 'chatgpt')  # Default to ChatGPT
        logger.info(f"Task '{task}' routed to {model}: {routing.get('reason', 'Default')}")
        return model

    def process_video(
        self,
        video_url: str,
        task: str,
        model: Optional[str] = None,
        output_file: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process a single video with specified task

        Args:
            video_url: YouTube video URL or ID
            task: Task to perform (e.g., 'quick_summary', 'deep_analysis')
            model: Override automatic model selection
            output_file: Optional file to save output

        Returns:
            Dict with results
        """
        logger.info(f"Processing video: {video_url}")
        logger.info(f"Task: {task}")

        # Fetch video data
        video_data = self.youtube_fetcher.get_complete_video_data(video_url)
        if not video_data:
            logger.error("Failed to fetch video data")
            return {'error': 'Failed to fetch video data'}

        # Determine which model to use
        if model is None:
            model = self.get_best_model_for_task(task)

        # Route to appropriate processor
        result = self._execute_task(task, model, video_data)

        # Prepare output
        output = {
            'video_id': video_data['video_id'],
            'video_title': video_data['metadata']['title'] if video_data['metadata'] else 'Unknown',
            'task': task,
            'model_used': model,
            'result': result,
            'timestamp': datetime.now().isoformat()
        }

        # Save to file if specified
        if output_file:
            self._save_output(output, output_file)

        return output

    def _execute_task(self, task: str, model: str, video_data: Dict) -> str:
        """
        Execute a specific task with the chosen model

        Args:
            task: Task name
            model: Model to use
            video_data: Complete video data

        Returns:
            Task result
        """
        logger.info(f"Executing task '{task}' with {model}")

        # Map tasks to processor methods
        task_map = {
            # ChatGPT tasks
            'quick_summary': ('chatgpt', 'quick_summary'),
            'flashcards': ('chatgpt', 'generate_flashcards'),
            'quiz': ('chatgpt', 'generate_quiz'),
            'key_insights': ('chatgpt', 'extract_key_insights'),
            'study_plan': ('chatgpt', 'create_study_plan'),

            # Claude tasks
            'deep_analysis': ('claude', 'deep_analysis'),
            'technical_breakdown': ('claude', 'technical_breakdown'),
            'research_notes': ('claude', 'research_notes'),
            'philosophical_analysis': ('claude', 'philosophical_analysis'),
            'documentation': ('claude', 'create_comprehensive_documentation'),
        }

        if task not in task_map:
            logger.error(f"Unknown task: {task}")
            return f"Error: Unknown task '{task}'"

        default_model, method_name = task_map[task]

        # Use specified model or default
        processor = self.chatgpt if model == 'chatgpt' else self.claude

        # Get the method and execute
        if hasattr(processor, method_name):
            method = getattr(processor, method_name)
            return method(video_data)
        else:
            logger.error(f"Method {method_name} not found on {model} processor")
            return f"Error: Method not implemented"

    def run_workflow(
        self,
        workflow_name: str,
        video_url: str,
        output_dir: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Execute a predefined workflow

        Args:
            workflow_name: Name of workflow from config
            video_url: YouTube video URL
            output_dir: Directory to save outputs

        Returns:
            Dict with all workflow results
        """
        logger.info(f"Running workflow: {workflow_name}")

        if workflow_name not in self.workflows:
            logger.error(f"Unknown workflow: {workflow_name}")
            return {'error': f"Unknown workflow '{workflow_name}'"}

        workflow = self.workflows[workflow_name]
        steps = workflow.get('steps', [])

        # Fetch video data once
        video_data = self.youtube_fetcher.get_complete_video_data(video_url)
        if not video_data:
            return {'error': 'Failed to fetch video data'}

        results = {
            'workflow': workflow_name,
            'video_id': video_data['video_id'],
            'video_title': video_data['metadata']['title'] if video_data['metadata'] else 'Unknown',
            'steps': [],
            'timestamp': datetime.now().isoformat()
        }

        # Execute each step
        for i, step in enumerate(steps, 1):
            step_name = step.get('name', f'Step {i}')
            model = step.get('model')
            prompt_template = step.get('prompt_template')
            output_file = step.get('output')

            logger.info(f"Executing step {i}/{len(steps)}: {step_name}")

            if model == 'none':
                # Special handling for non-LLM steps
                continue

            # Execute the task
            result = self._execute_task(prompt_template, model, video_data)

            step_result = {
                'step': i,
                'name': step_name,
                'model': model,
                'result': result
            }

            results['steps'].append(step_result)

            # Save step output
            if output_dir and output_file:
                output_path = Path(output_dir) / output_file
                output_path.parent.mkdir(parents=True, exist_ok=True)

                with open(output_path, 'w', encoding='utf-8') as f:
                    f.write(f"# {step_name}\n\n")
                    f.write(f"**Model Used:** {model}\n\n")
                    f.write(f"---\n\n")
                    f.write(result)

                logger.info(f"Saved output to: {output_path}")

        return results

    def hybrid_analysis(
        self,
        video_url: str,
        output_dir: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Run a hybrid workflow using both ChatGPT and Claude

        Args:
            video_url: YouTube video URL
            output_dir: Directory to save outputs

        Returns:
            Complete analysis using both models
        """
        logger.info("Running hybrid analysis workflow")

        # Fetch video data
        video_data = self.youtube_fetcher.get_complete_video_data(video_url)
        if not video_data:
            return {'error': 'Failed to fetch video data'}

        results = {
            'workflow': 'hybrid_analysis',
            'video_id': video_data['video_id'],
            'video_title': video_data['metadata']['title'] if video_data['metadata'] else 'Unknown',
            'chatgpt_results': {},
            'claude_results': {},
            'timestamp': datetime.now().isoformat()
        }

        # Step 1: ChatGPT Quick Summary
        logger.info("Step 1/4: ChatGPT quick summary")
        results['chatgpt_results']['summary'] = self.chatgpt.quick_summary(video_data)

        # Step 2: Claude Deep Analysis
        logger.info("Step 2/4: Claude deep analysis")
        results['claude_results']['deep_analysis'] = self.claude.deep_analysis(video_data)

        # Step 3: ChatGPT Study Materials
        logger.info("Step 3/4: ChatGPT flashcards")
        results['chatgpt_results']['flashcards'] = self.chatgpt.generate_flashcards(video_data)

        # Step 4: ChatGPT Quiz
        logger.info("Step 4/4: ChatGPT quiz")
        results['chatgpt_results']['quiz'] = self.chatgpt.generate_quiz(video_data)

        # Save outputs if directory specified
        if output_dir:
            output_path = Path(output_dir)
            output_path.mkdir(parents=True, exist_ok=True)

            # Save each component
            with open(output_path / 'summary.md', 'w', encoding='utf-8') as f:
                f.write("# Quick Summary (ChatGPT)\n\n")
                f.write(results['chatgpt_results']['summary'])

            with open(output_path / 'deep_analysis.md', 'w', encoding='utf-8') as f:
                f.write("# Deep Analysis (Claude)\n\n")
                f.write(results['claude_results']['deep_analysis'])

            with open(output_path / 'flashcards.md', 'w', encoding='utf-8') as f:
                f.write("# Study Flashcards (ChatGPT)\n\n")
                f.write(results['chatgpt_results']['flashcards'])

            with open(output_path / 'quiz.md', 'w', encoding='utf-8') as f:
                f.write("# Practice Quiz (ChatGPT)\n\n")
                f.write(results['chatgpt_results']['quiz'])

            logger.info(f"Saved all outputs to: {output_path}")

        return results

    def process_playlist(
        self,
        playlist_url: str,
        task: str,
        model: Optional[str] = None,
        output_dir: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Process all videos in a playlist

        Args:
            playlist_url: YouTube playlist URL
            task: Task to perform on each video
            model: Model to use
            output_dir: Directory to save outputs

        Returns:
            Results for all videos
        """
        # Extract playlist ID
        import re
        match = re.search(r'list=([A-Za-z0-9_-]+)', playlist_url)
        if not match:
            return {'error': 'Invalid playlist URL'}

        playlist_id = match.group(1)
        logger.info(f"Processing playlist: {playlist_id}")

        # Get all video IDs
        video_ids = self.youtube_fetcher.get_playlist_videos(playlist_id)

        if not video_ids:
            return {'error': 'No videos found in playlist'}

        logger.info(f"Found {len(video_ids)} videos in playlist")

        results = {
            'playlist_id': playlist_id,
            'total_videos': len(video_ids),
            'task': task,
            'videos': [],
            'timestamp': datetime.now().isoformat()
        }

        # Process each video
        for i, video_id in enumerate(video_ids, 1):
            logger.info(f"Processing video {i}/{len(video_ids)}: {video_id}")

            video_url = f"https://www.youtube.com/watch?v={video_id}"

            if output_dir:
                output_file = Path(output_dir) / f"video_{i:03d}_{video_id}.md"
            else:
                output_file = None

            result = self.process_video(video_url, task, model, output_file)
            results['videos'].append(result)

        return results

    def compare_videos(
        self,
        video_urls: List[str],
        output_file: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Compare multiple videos on similar topics

        Args:
            video_urls: List of YouTube URLs
            output_file: Optional file to save comparison

        Returns:
            Comparative analysis
        """
        logger.info(f"Comparing {len(video_urls)} videos")

        # Fetch all video data
        video_data_list = []
        for url in video_urls:
            data = self.youtube_fetcher.get_complete_video_data(url)
            if data:
                video_data_list.append(data)

        if not video_data_list:
            return {'error': 'Failed to fetch video data'}

        # Use ChatGPT for comparison
        comparison = self.chatgpt.compare_videos(video_data_list)

        result = {
            'comparison': comparison,
            'videos_compared': len(video_data_list),
            'video_titles': [v['metadata']['title'] for v in video_data_list if v['metadata']],
            'timestamp': datetime.now().isoformat()
        }

        if output_file:
            self._save_output(result, output_file)

        return result

    def _save_output(self, data: Dict, output_file: str):
        """Save output to file"""
        output_path = Path(output_file)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Determine format from extension
        if output_path.suffix == '.json':
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        else:  # Default to markdown
            with open(output_path, 'w', encoding='utf-8') as f:
                # Format nicely as markdown
                if 'result' in data:
                    f.write(data['result'])
                else:
                    f.write(json.dumps(data, indent=2))

        logger.info(f"Output saved to: {output_path}")


if __name__ == "__main__":
    # Example usage
    from dotenv import load_dotenv
    load_dotenv('config/.env')

    orchestrator = WorkflowOrchestrator()

    # Test hybrid workflow
    video_url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
    results = orchestrator.hybrid_analysis(video_url, output_dir='./test_outputs')

    print("Hybrid analysis complete!")
    print(f"Results saved to: ./test_outputs")
