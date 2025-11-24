"""Processors module for LLM integrations"""

from .chatgpt_processor import ChatGPTProcessor
from .claude_processor import ClaudeProcessor

__all__ = ['ChatGPTProcessor', 'ClaudeProcessor']
