"""
ChatGPT/OpenAI Processor
Handles integration with OpenAI's GPT-4 for creative processing and structured outputs
"""

import os
import time
from typing import Dict, List, Optional, Any
from openai import OpenAI
import logging
from tenacity import retry, stop_after_attempt, wait_exponential

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ChatGPTProcessor:
    """Process content using OpenAI's GPT-4 models"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: Optional[int] = None
    ):
        """
        Initialize ChatGPT processor

        Args:
            api_key: OpenAI API key
            model: Model to use (gpt-4-turbo-preview, gpt-4, etc.)
            temperature: Sampling temperature (0-2)
            max_tokens: Maximum tokens in response
        """
        self.api_key = api_key or os.getenv('OPENAI_API_KEY')
        self.model = model or os.getenv('OPENAI_MODEL', 'gpt-4-turbo-preview')
        self.temperature = temperature
        self.max_tokens = max_tokens

        if not self.api_key:
            raise ValueError("OpenAI API key is required")

        self.client = OpenAI(api_key=self.api_key)
        logger.info(f"Initialized ChatGPT processor with model: {self.model}")

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10)
    )
    def generate_completion(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        Generate a completion using ChatGPT

        Args:
            prompt: User prompt
            system_message: System message to set context
            temperature: Override default temperature
            max_tokens: Override default max_tokens
            **kwargs: Additional parameters for the API call

        Returns:
            Generated text response
        """
        messages = []

        if system_message:
            messages.append({"role": "system", "content": system_message})

        messages.append({"role": "user", "content": prompt})

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=messages,
                temperature=temperature or self.temperature,
                max_tokens=max_tokens or self.max_tokens,
                **kwargs
            )

            content = response.choices[0].message.content
            logger.info(f"Generated completion ({response.usage.total_tokens} tokens)")
            return content

        except Exception as e:
            logger.error(f"Error generating completion: {e}")
            raise

    def quick_summary(self, video_data: Dict) -> str:
        """
        Generate a quick 5-paragraph summary of a video

        Args:
            video_data: Complete video data including transcript and metadata

        Returns:
            Formatted summary
        """
        metadata = video_data.get('metadata', {})
        transcript = video_data.get('transcript', {})

        system_message = "You are an expert at summarizing video content concisely and clearly."

        prompt = f"""
Video Title: {metadata.get('title', 'Unknown')}
Channel: {metadata.get('channel_name', 'Unknown')}
Duration: {metadata.get('duration', 'Unknown')}

Transcript:
{transcript.get('full_text', '')[:8000]}  # Limit to avoid token issues

Create a concise 5-paragraph summary:
1. Main topic and purpose
2. Key concepts (3-5 bullet points)
3. Important details or examples
4. Practical applications
5. Conclusion and takeaways

Format in clear markdown with appropriate headings.
"""

        return self.generate_completion(prompt, system_message)

    def generate_flashcards(self, video_data: Dict, num_cards: int = 20) -> str:
        """
        Generate flashcards for spaced repetition learning

        Args:
            video_data: Complete video data
            num_cards: Number of flashcards to generate

        Returns:
            Formatted flashcards
        """
        metadata = video_data.get('metadata', {})
        transcript = video_data.get('transcript', {})

        system_message = "You are an expert at creating effective study materials for spaced repetition learning."

        prompt = f"""
Based on this video, create {num_cards} high-quality flashcards.

Video: {metadata.get('title', 'Unknown')}
Transcript: {transcript.get('full_text', '')[:8000]}

Format each flashcard as:

**Card X**
Q: [Clear, specific question]
A: [Concise, accurate answer]

---

Focus on:
- Key concepts and definitions
- Important facts and figures
- Cause-and-effect relationships
- Practical applications
- Critical thinking questions

Make questions clear and answers complete but concise.
"""

        return self.generate_completion(prompt, system_message)

    def generate_quiz(self, video_data: Dict) -> str:
        """
        Generate a comprehensive quiz

        Args:
            video_data: Complete video data

        Returns:
            Formatted quiz with answers
        """
        metadata = video_data.get('metadata', {})
        transcript = video_data.get('transcript', {})

        system_message = "You are an expert educational content creator specializing in assessment design."

        prompt = f"""
Create a comprehensive 10-question quiz based on this video.

Video: {metadata.get('title', 'Unknown')}
Transcript: {transcript.get('full_text', '')[:8000]}

Include:
- 5 multiple choice questions (with 4 options each)
- 3 short answer questions
- 2 scenario-based application questions

Format:

## Multiple Choice

**Question 1**
[Question text]
A) [Option A]
B) [Option B]
C) [Option C]
D) [Option D]

[Continue for all MC questions]

## Short Answer

**Question 6**
[Question text]

[Continue for all SA questions]

## Scenario-Based

**Question 9**
[Scenario and question]

---

## Answer Key

1. [Answer with brief explanation]
2. [Answer with brief explanation]
...
"""

        return self.generate_completion(prompt, system_message)

    def extract_key_insights(self, video_data: Dict) -> str:
        """
        Extract key insights and actionable takeaways

        Args:
            video_data: Complete video data

        Returns:
            Formatted insights
        """
        metadata = video_data.get('metadata', {})
        transcript = video_data.get('transcript', {})

        system_message = "You are an expert at extracting actionable insights from educational content."

        prompt = f"""
Extract key insights and actionable takeaways from this video.

Video: {metadata.get('title', 'Unknown')}
Transcript: {transcript.get('full_text', '')[:8000]}

Provide:

## 🎯 Main Thesis
[One sentence capturing the core message]

## 💡 Key Insights
[5-7 bullet points of the most important insights]

## 🔑 Actionable Takeaways
[3-5 specific actions viewers can take]

## 📊 Supporting Evidence
[Key data points, examples, or case studies mentioned]

## 🔗 Related Concepts
[Connections to other topics or fields]

## ⚠️ Caveats & Limitations
[Any limitations or context viewers should be aware of]
"""

        return self.generate_completion(prompt, system_message)

    def compare_videos(self, video_data_list: List[Dict]) -> str:
        """
        Compare and synthesize content from multiple videos

        Args:
            video_data_list: List of video data dicts

        Returns:
            Comparative analysis
        """
        system_message = "You are an expert at comparing and synthesizing information from multiple sources."

        # Build comparison prompt
        videos_text = []
        for i, data in enumerate(video_data_list, 1):
            metadata = data.get('metadata', {})
            transcript = data.get('transcript', {})
            videos_text.append(f"""
### Video {i}: {metadata.get('title', 'Unknown')}
Channel: {metadata.get('channel_name', 'Unknown')}
Duration: {metadata.get('duration', 'Unknown')}

Transcript (excerpt): {transcript.get('full_text', '')[:3000]}
""")

        prompt = f"""
Compare and synthesize these videos on a similar topic:

{chr(10).join(videos_text)}

Provide:

## 📚 Overview
[What topic do these videos address? Who are the creators?]

## 🔄 Common Themes
[What ideas appear across multiple videos?]

## 🆚 Different Perspectives
[How do the approaches or viewpoints differ?]

## ⭐ Unique Contributions
[What does each video uniquely offer?]

## 🎓 Synthesized Learning Path
[How should someone approach learning from these videos?]

## 💎 Best Overall Insights
[The most valuable takeaways across all videos]
"""

        return self.generate_completion(prompt, system_message)

    def create_study_plan(self, video_data: Dict) -> str:
        """
        Create a structured study plan based on video content

        Args:
            video_data: Complete video data

        Returns:
            Formatted study plan
        """
        metadata = video_data.get('metadata', {})
        transcript = video_data.get('transcript', {})

        system_message = "You are an expert learning strategist."

        prompt = f"""
Create a structured study plan based on this video content.

Video: {metadata.get('title', 'Unknown')}
Duration: {metadata.get('duration', 'Unknown')}
Transcript: {transcript.get('full_text', '')[:8000]}

Create a study plan with:

## 📋 Learning Objectives
[3-5 specific, measurable objectives]

## 📖 Study Sessions
### Session 1: [Topic]
- Duration: [X minutes]
- Focus: [What to learn]
- Activities: [Specific tasks]
- Resources: [Video timestamps or additional materials]

[Continue for 3-5 sessions]

## ✅ Checkpoints
[How to verify understanding at each stage]

## 🏆 Final Project
[A capstone activity to demonstrate mastery]

## 📚 Additional Resources
[Recommended follow-up materials]
"""

        return self.generate_completion(prompt, system_message)


if __name__ == "__main__":
    # Example usage
    from dotenv import load_dotenv
    load_dotenv('config/.env')

    processor = ChatGPTProcessor()

    # Test with sample data
    test_data = {
        'metadata': {
            'title': 'Introduction to Machine Learning',
            'channel_name': 'AI Academy',
            'duration': '15:30'
        },
        'transcript': {
            'full_text': 'This is a sample transcript about machine learning concepts...'
        }
    }

    summary = processor.quick_summary(test_data)
    print("Generated Summary:")
    print(summary)
