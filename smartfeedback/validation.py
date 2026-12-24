"""Validate and normalize anonymous, English-only student feedback."""
import re
from collections.abc import Callable

from .errors import ModelError, ValidationError

MAX_CHARS = 1200
MIN_WORDS = 4
LanguageDetector = Callable[[str], tuple[str, float]]


def detect_language(text: str) -> tuple[str, float]:
    """Return the best language and its estimated confidence."""
    from langdetect import DetectorFactory, detect_langs
    from langdetect.lang_detect_exception import LangDetectException
    DetectorFactory.seed = 0
    try:
        result = detect_langs(text)[0]
    except (LangDetectException, IndexError) as exc:
        raise ValidationError("Could not identify the language. Enter English feedback.") from exc
    return result.lang, result.prob


def validate_feedback(
    raw: object, detector: LanguageDetector = detect_language
) -> str:
    """Return whitespace-normalized feedback.

    Preconditions: raw must be text with 4+ words and at most 1,200 characters;
    the language detector must identify English with confidence >= 0.70.
    Postconditions: returned text is nonempty, whitespace-normalized and
    within MAX_CHARS. Invalid input raises ValidationError, not a model call.
    Language identification is heuristic and can misclassify short text.
    """
    if not isinstance(raw, str):
        raise ValidationError("Feedback must be text.")
    if len(raw) > MAX_CHARS:
        raise ValidationError(f"Feedback is too long. Use at most {MAX_CHARS:,} characters.")
    if any(ord(c) < 32 and c not in "\t\n\r" for c in raw):
        raise ValidationError("Feedback contains unsupported control characters.")
    cleaned = " ".join(raw.split())
    if not cleaned:
        raise ValidationError("Please enter student feedback.")
    # Require several alphabetic words, not numbers, emoji or punctuation alone.
    words = re.findall(r"[^\W\d_]+", cleaned, flags=re.UNICODE)
    if len(words) < MIN_WORDS:
        raise ValidationError(f"Please enter at least {MIN_WORDS} words of feedback.")
    try:
        lang, confidence = detector(cleaned)
    except ValidationError:
        raise
    except Exception as exc:
        raise ModelError("Language checking is temporarily unavailable. Please try again.") from exc
    if lang != "en" or not (0.70 <= confidence <= 1.0):
        raise ValidationError("English feedback is required. Please use a clear English sentence.")
    return cleaned
