"""
Claude/Anthropic Processor
Handles integration with Anthropic's Claude for deep analysis and long-form content processing
Optimized for Claude Pro's 200K token context window
"""

import os
import time
from typing import Dict, List, Optional, Any
from anthropic import Anthropic
import logging
from tenacity import retry, stop_after_attempt, wait_exponential

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class ClaudeProcessor:
    """Process content using Anthropic's Claude models"""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
        temperature: float = 0.7,
        max_tokens: int = 4096
    ):
        """
        Initialize Claude processor

        Args:
            api_key: Anthropic API key
            model: Model to use (claude-3-5-sonnet-20241022 recommended)
            temperature: Sampling temperature (0-1)
            max_tokens: Maximum tokens in response
        """
        self.api_key = api_key or os.getenv('ANTHROPIC_API_KEY')
        self.model = model or os.getenv('ANTHROPIC_MODEL', 'claude-3-5-sonnet-20241022')
        self.temperature = temperature
        self.max_tokens = max_tokens

        if not self.api_key:
            raise ValueError("Anthropic API key is required")

        self.client = Anthropic(api_key=self.api_key)
        logger.info(f"Initialized Claude processor with model: {self.model}")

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
        Generate a completion using Claude

        Args:
            prompt: User prompt
            system_message: System message to set context
            temperature: Override default temperature
            max_tokens: Override default max_tokens
            **kwargs: Additional parameters for the API call

        Returns:
            Generated text response
        """
        try:
            message_kwargs = {
                "model": self.model,
                "max_tokens": max_tokens or self.max_tokens,
                "temperature": temperature or self.temperature,
                "messages": [{"role": "user", "content": prompt}]
            }

            if system_message:
                message_kwargs["system"] = system_message

            message_kwargs.update(kwargs)

            response = self.client.messages.create(**message_kwargs)

            content = response.content[0].text
            logger.info(f"Generated completion ({response.usage.input_tokens + response.usage.output_tokens} tokens)")
            return content

        except Exception as e:
            logger.error(f"Error generating completion: {e}")
            raise

    def deep_analysis(self, video_data: Dict) -> str:
        """
        Perform comprehensive deep analysis of video content
        Leverages Claude's superior reasoning and long context

        Args:
            video_data: Complete video data including transcript and metadata

        Returns:
            Detailed analysis
        """
        metadata = video_data.get('metadata', {})
        transcript = video_data.get('transcript', {})

        system_message = """You are an expert analyst specializing in comprehensive,
        deep content analysis. Your analyses are thorough, insightful, and identify
        connections that others miss."""

        # Claude can handle the full transcript!
        full_transcript = transcript.get('full_text', '')

        prompt = f"""
Perform a comprehensive deep analysis of this video content.

## Video Information
- Title: {metadata.get('title', 'Unknown')}
- Channel: {metadata.get('channel_name', 'Unknown')}
- Duration: {metadata.get('duration', 'Unknown')}
- Published: {metadata.get('published_at', 'Unknown')}
- Views: {metadata.get('view_count', 'Unknown'):,}

## Full Transcript
{full_transcript}

---

Provide a comprehensive analysis including:

## 🎯 Executive Summary
[2-3 paragraphs capturing the essence]

## 📚 Context & Background
- What prerequisite knowledge is assumed?
- What problem or question does this address?
- Historical or theoretical context

## 🔍 Detailed Content Breakdown

### Major Sections
[Break down the video into logical sections with timestamps]

### Key Concepts Explained
[Deep dive into each major concept with:
- Definition and explanation
- Why it matters
- How it connects to other ideas
- Real-world applications]

## 💎 Critical Insights
[What are the most valuable, non-obvious insights?]

## 🧠 Intellectual Framework
[What mental models or frameworks are being used?]

## ⚖️ Critical Evaluation
### Strengths
[What is done particularly well?]

### Limitations
[What's missing or could be improved?]

### Potential Biases
[Any assumptions or perspectives to be aware of?]

## 🔗 Connections & Implications
- How does this connect to other fields or topics?
- What are the broader implications?
- What questions does this raise?

## 🎓 Learning Pathway
### For Beginners
[How to approach this content as a newcomer]

### For Advanced Learners
[Deeper questions and advanced applications]

## 📖 Further Exploration
[Suggested topics, questions, or resources to explore next]

## 💡 Personal Application
[How can viewers apply this knowledge?]
"""

        return self.generate_completion(prompt, system_message, max_tokens=8000)

    def technical_breakdown(self, video_data: Dict) -> str:
        """
        Technical deep-dive for programming, engineering, or scientific content

        Args:
            video_data: Complete video data

        Returns:
            Technical analysis
        """
        metadata = video_data.get('metadata', {})
        transcript = video_data.get('transcript', {})

        system_message = """You are an expert technical instructor with deep expertise
        in software engineering, computer science, and related technical fields."""

        prompt = f"""
Provide a comprehensive technical breakdown of this content.

Title: {metadata.get('title', 'Unknown')}
Transcript: {transcript.get('full_text', '')}

Analyze as:

## 🔧 Technical Overview
[High-level technical summary]

## 📋 Concepts & Technologies
[List and explain each technical concept, tool, or technology mentioned]

## 💻 Code Analysis (if applicable)
[Break down any code examples with:
- Line-by-line explanation
- Design patterns used
- Best practices demonstrated
- Potential improvements]

## 🏗️ Architecture & Design
[System design, architecture patterns, or structural decisions]

## ⚡ Performance Considerations
[Efficiency, scalability, optimization techniques]

## 🛡️ Security & Best Practices
[Security considerations and best practices mentioned or implied]

## 🐛 Common Pitfalls
[What mistakes do beginners make in this area?]

## 🔬 Advanced Topics
[Deeper technical details for advanced practitioners]

## 🛠️ Practical Implementation
[Step-by-step guide to implementing what was taught]

## 🧪 Practice Exercises
[5-10 exercises of increasing difficulty to master this content]

## 📚 Prerequisites & Next Steps
[What to learn before and after this content]
"""

        return self.generate_completion(prompt, system_message, max_tokens=8000)

    def research_notes(self, video_data: Dict) -> str:
        """
        Generate comprehensive research notes suitable for academic use

        Args:
            video_data: Complete video data

        Returns:
            Academic-style research notes
        """
        metadata = video_data.get('metadata', {})
        transcript = video_data.get('transcript', {})

        system_message = """You are an expert academic researcher skilled at
        creating comprehensive, well-structured research notes."""

        prompt = f"""
Create detailed research notes from this video content.

Video: {metadata.get('title', 'Unknown')}
Channel: {metadata.get('channel_name', 'Unknown')}
Full Transcript: {transcript.get('full_text', '')}

Format as academic research notes:

## 📄 Bibliographic Information
- Title: [Full title]
- Creator/Author: [Channel name]
- Date: [Publication date]
- URL: {metadata.get('video_url', 'Unknown')}
- Duration: [Duration]
- Access Date: [Today's date]

## 🎯 Research Question / Thesis
[What central question or argument is being addressed?]

## 📚 Literature Context
[How does this fit into existing knowledge/literature?]

## 🔬 Methodology (if applicable)
[Research methods, experimental design, data collection]

## 📊 Main Findings / Arguments
[Structured presentation of key findings or arguments with evidence]

### Finding 1: [Title]
- Evidence: [What evidence supports this?]
- Significance: [Why does this matter?]
- Limitations: [Any caveats?]

[Repeat for all major findings]

## 💡 Theoretical Framework
[Underlying theories or frameworks used]

## 🔗 Related Work
[Connections to other research or thinkers]

## 💭 Critical Analysis
[Your analytical perspective on the content:
- Validity of arguments
- Quality of evidence
- Logical consistency
- Alternative interpretations]

## ❓ Open Questions
[What questions remain unanswered?]

## 📝 Key Quotes
[Important direct quotes with timestamps]

## 🔖 Personal Notes & Insights
[Your own thoughts and connections]

## 📖 Follow-up Research
[What to investigate next based on this content]

## 🏷️ Tags & Keywords
[Relevant tags for categorization]
"""

        return self.generate_completion(prompt, system_message, max_tokens=8000)

    def process_long_form_series(self, video_data_list: List[Dict]) -> str:
        """
        Process an entire series or course (leverages 200K context!)

        Args:
            video_data_list: List of videos in order

        Returns:
            Comprehensive series analysis
        """
        system_message = """You are an expert at synthesizing large amounts of
        information into coherent, comprehensive learning materials."""

        # Build complete transcript from series
        series_content = []
        for i, data in enumerate(video_data_list, 1):
            metadata = data.get('metadata', {})
            transcript = data.get('transcript', {})
            series_content.append(f"""
## Video {i}: {metadata.get('title', 'Unknown')}
Duration: {metadata.get('duration', 'Unknown')}

{transcript.get('full_text', '')}

---
""")

        prompt = f"""
Analyze this complete video series as a cohesive course.

{chr(10).join(series_content)}

Provide:

## 📚 Course Overview
[What is this series teaching? Who is it for?]

## 🗺️ Learning Journey
[How does knowledge build across videos?]

### Video-by-Video Progression
[For each video, explain its role in the overall learning arc]

## 🎯 Unified Learning Objectives
[What should students know after completing this series?]

## 📖 Comprehensive Concept Map
[Visual/structured representation of how all concepts relate]

## 💎 Meta-Insights
[What emerges when viewing the series as a whole?]

## 📝 Complete Study Guide
[Integrated study guide covering the entire series]

## ✅ Mastery Checklist
[Skills and knowledge to verify complete understanding]

## 🎓 Capstone Project
[A final project that integrates all learning]

## 🔄 Review Strategy
[How to review and retain this information long-term]
"""

        return self.generate_completion(prompt, system_message, max_tokens=8000)

    def philosophical_analysis(self, video_data: Dict) -> str:
        """
        Philosophical and conceptual deep-dive

        Args:
            video_data: Complete video data

        Returns:
            Philosophical analysis
        """
        metadata = video_data.get('metadata', {})
        transcript = video_data.get('transcript', {})

        system_message = """You are a philosopher and critical thinker skilled at
        identifying underlying assumptions, logical structures, and conceptual frameworks."""

        prompt = f"""
Provide a philosophical and conceptual analysis of this content.

Title: {metadata.get('title', 'Unknown')}
Transcript: {transcript.get('full_text', '')}

Analyze:

## 🧠 Conceptual Framework
[What concepts and ideas underpin this content?]

## 🎭 Underlying Assumptions
[What assumptions are being made? Are they justified?]

## 🔀 Logical Structure
[How are arguments constructed? Are they valid?]

## 💭 Epistemological Questions
[What does this assume about knowledge and truth?]

## ⚖️ Ethical Implications
[What ethical considerations arise?]

## 🌍 Worldview Analysis
[What perspective or worldview does this represent?]

## 🤔 Alternative Perspectives
[How might different philosophical traditions view this?]

## 🔍 Deeper Questions
[What fundamental questions does this raise?]

## 💡 Thought Experiments
[Relevant thought experiments to explore these ideas]

## 📚 Philosophical Connections
[Connections to philosophical traditions, thinkers, or works]
"""

        return self.generate_completion(prompt, system_message, max_tokens=6000)

    def create_comprehensive_documentation(self, video_data: Dict) -> str:
        """
        Create complete, professional documentation from tutorial content

        Args:
            video_data: Complete video data

        Returns:
            Professional documentation
        """
        metadata = video_data.get('metadata', {})
        transcript = video_data.get('transcript', {})

        system_message = """You are a technical writer creating clear,
        comprehensive, professional documentation."""

        prompt = f"""
Create complete professional documentation based on this tutorial/instructional video.

Title: {metadata.get('title', 'Unknown')}
Transcript: {transcript.get('full_text', '')}

Create documentation with:

# [Topic Title]

## Table of Contents
[Auto-generate based on content]

## Introduction
### Overview
[What is this? Why does it matter?]

### Prerequisites
[Required knowledge and tools]

### Learning Objectives
[What will users know/be able to do?]

## Getting Started
### Installation/Setup
[Step-by-step setup instructions]

### Quick Start
[Minimal example to get running immediately]

## Core Concepts
[Detailed explanations of fundamental concepts]

## Step-by-Step Guide
[Complete walkthrough with:
- Clear steps
- Code examples
- Expected outputs
- Common issues]

## Advanced Topics
[More complex applications]

## API Reference (if applicable)
[Detailed reference information]

## Examples
[Multiple examples of increasing complexity]

## Best Practices
[Recommendations and patterns]

## Troubleshooting
### Common Issues
[Problems and solutions]

### FAQ
[Frequently asked questions]

## Additional Resources
[Links to related materials]

## Glossary
[Terms and definitions]
"""

        return self.generate_completion(prompt, system_message, max_tokens=8000)


if __name__ == "__main__":
    # Example usage
    from dotenv import load_dotenv
    load_dotenv('config/.env')

    processor = ClaudeProcessor()

    test_data = {
        'metadata': {
            'title': 'Advanced Machine Learning Techniques',
            'channel_name': 'AI Research Lab',
            'duration': '45:00'
        },
        'transcript': {
            'full_text': 'This is a sample transcript about advanced ML concepts...'
        }
    }

    analysis = processor.deep_analysis(test_data)
    print("Deep Analysis:")
    print(analysis)
