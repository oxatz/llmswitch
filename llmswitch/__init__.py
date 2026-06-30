"""llmswitch — multi-provider LLM router with fallback."""
from .router import Attempt, Result, Router

__version__ = "0.1.0"
__all__ = ["Router", "Result", "Attempt"]
