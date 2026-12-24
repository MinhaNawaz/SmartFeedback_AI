"""Map service outputs into UI fields without importing Gradio."""
from .errors import FeedbackError
from .service import FeedbackAnalyzer

EMPTY_RESULT = ("", {}, "", {}, "", "")


def analyze_for_ui(analyzer: FeedbackAnalyzer, raw: object):
    """Return safe messages and clear old results if a request fails."""
    try:
        result = analyzer.analyze(raw)
    except FeedbackError as exc:
        return (f"Unable to analyze: {exc}", *EMPTY_RESULT)
    reason = ("Mixed — positive and negative sentences detected"
              if result.mixed_evidence else result.sentiment)
    counts = f"Original: {result.word_count} words  |  Summary: {result.summary_word_count} words"
    return (
        "Analysis completed. Review the AI predictions before acting on them.",
        reason, dict(result.sentiment_scores), result.category,
        dict(result.category_scores), result.summary, counts,
    )


def reset_fields():
    """Restore all UI fields, including input and status."""
    return ("", "", *EMPTY_RESULT)
