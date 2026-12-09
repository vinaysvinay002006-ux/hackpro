"""Bridge module to import the modular ai-service package cleanly."""

import sys
from pathlib import Path

AI_SERVICE_DIR = Path(__file__).resolve().parents[3] / "ai-service"
if str(AI_SERVICE_DIR) not in sys.path:
    sys.path.insert(0, str(AI_SERVICE_DIR))

from ai_athletix import (  # noqa: E402
    SUPPORTED_MOVEMENTS,
    analyze_training_video,
    answer_parent_question,
    inspect_document_for_review,
    rank_opportunities_for_athlete,
)

__all__ = [
    "SUPPORTED_MOVEMENTS",
    "analyze_training_video",
    "answer_parent_question",
    "inspect_document_for_review",
    "rank_opportunities_for_athlete",
]
