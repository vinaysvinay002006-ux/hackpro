"""Modular AI services for ATHLETIX: CV biomechanics, matching, parent Q&A, and document review flags."""

from ai_athletix.document_checker import inspect_document_for_review
from ai_athletix.opportunity_matcher import rank_opportunities_for_athlete
from ai_athletix.parent_assistant import answer_parent_question
from ai_athletix.video_analyzer import SUPPORTED_MOVEMENTS, analyze_training_video

__all__ = [
    "SUPPORTED_MOVEMENTS",
    "analyze_training_video",
    "answer_parent_question",
    "inspect_document_for_review",
    "rank_opportunities_for_athlete",
]
