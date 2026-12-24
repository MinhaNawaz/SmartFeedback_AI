"""Business logic independent of UI, Transformers and network access."""
from dataclasses import dataclass
from collections.abc import Mapping
from typing import Protocol
import logging
import math
import re

from .errors import FeedbackError, ModelError
from .validation import LanguageDetector, detect_language, validate_feedback

logger = logging.getLogger(__name__)
SENTIMENTS = ("Positive", "Neutral", "Negative")
CATEGORIES = (
    "Teaching quality", "Laboratory and IT facilities", "Course content",
    "Assessment and grading", "Administration and student support",
    "Campus facilities", "Other feedback",
)
MIXED_THRESHOLD = 0.75


class FeedbackModels(Protocol):
    """Dependency contract: each method receives validated text."""

    def sentiment(self, text: str) -> Mapping[str, float]: ...
    def category(self, text: str) -> Mapping[str, float]: ...
    def summarize(self, text: str) -> str: ...


@dataclass(frozen=True)
class AnalysisResult:
    """Immutable output data; score tuples are sorted by descending score."""

    sentiment: str
    sentiment_scores: tuple[tuple[str, float], ...]
    category: str
    category_scores: tuple[tuple[str, float], ...]
    summary: str
    word_count: int
    summary_word_count: int
    mixed_evidence: bool


def checked_scores(
    scores: Mapping[str, float], expected: tuple[str, ...]
) -> tuple[tuple[str, float], ...]:
    """Return sorted finite model scores with exactly the expected labels.

    For single-label models the scores must sum approximately to one.
    Invalid, incomplete or non-finite output is a controlled ModelError.
    """
    if not isinstance(scores, Mapping) or set(scores) != set(expected):
        raise ModelError("The AI returned unexpected result labels. Please try again.")
    try:
        if any(isinstance(value, bool) for value in scores.values()):
            raise ValueError("Boolean score")
        items = tuple((label, float(scores[label])) for label in expected)
    except (TypeError, ValueError, OverflowError) as exc:
        raise ModelError("The AI returned invalid scores. Please try again.") from exc
    if any(not math.isfinite(score) or not 0 <= score <= 1 for _, score in items):
        raise ModelError("The AI returned invalid scores. Please try again.")
    if abs(sum(score for _, score in items) - 1.0) > 0.02:
        raise ModelError("The AI returned incomplete scores. Please try again.")
    return tuple(sorted(items, key=lambda item: -item[1]))


class FeedbackAnalyzer:
    """Coordinate three NLP techniques and validate all returned results."""

    def __init__(self, models: FeedbackModels, detector: LanguageDetector = detect_language):
        self._models = models
        self._detector = detector

    def analyze(self, raw: object) -> AnalysisResult:
        """Validate raw input and return a complete analysis or a FeedbackError.

        No partial result is returned following failure. No feedback is stored.
        'Mixed' is a sentence-based heuristic, not a direct model label.
        """
        text = validate_feedback(raw, self._detector)
        stage = "sentiment"
        try:
            sentiment = checked_scores(self._models.sentiment(text), SENTIMENTS)
            # Limit additional model calls for predictable CPU use.
            sentences = [s.strip() for s in re.split(r"(?<=[.!?])\s+", text)
                         if len(s.split()) >= 4][:6]
            mixed = False
            if len(sentences) > 1:
                labels = set()
                for sentence in sentences:
                    scores = checked_scores(self._models.sentiment(sentence), SENTIMENTS)
                    label, score = scores[0]
                    if score >= MIXED_THRESHOLD:
                        labels.add(label)
                    if {"Positive", "Negative"} <= labels:
                        mixed = True
                        break
            stage = "category"
            category = checked_scores(self._models.category(text), CATEGORIES)
            stage = "summary"
            summary = self._models.summarize(text)
            if not isinstance(summary, str) or not summary.strip():
                raise ModelError("The AI returned an empty summary. Please try again.")
            return AnalysisResult(
                sentiment="Mixed" if mixed else sentiment[0][0],
                sentiment_scores=sentiment,
                category=category[0][0],
                category_scores=category,
                summary=summary.strip(),
                word_count=len(text.split()),
                summary_word_count=len(summary.split()),
                mixed_evidence=mixed,
            )
        except FeedbackError:
            raise
        except Exception as exc:
            # Do not include user text or exception messages in the logs.
            logger.warning("Analysis failed at %s (%s)", stage, type(exc).__name__)
            raise ModelError("The AI model could not complete the analysis. Please retry later.") from exc
