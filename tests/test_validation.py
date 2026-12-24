"""Input-contract tests including the real language detector."""
import pytest

from smartfeedback.errors import ModelError, ValidationError
from smartfeedback.validation import MAX_CHARS, validate_feedback


def english(_):
    return "en", 0.99


@pytest.mark.parametrize("raw", [None, 42, [], {}])
def test_reject_non_text(raw):
    with pytest.raises(ValidationError, match="must be text"):
        validate_feedback(raw, english)


@pytest.mark.parametrize("raw", ["", "   ", "\n\t"])
def test_reject_empty(raw):
    with pytest.raises(ValidationError, match="enter"):
        validate_feedback(raw, english)


def test_normalizes_whitespace():
    assert validate_feedback(" The   laboratory\nneeds faster computers. ", english) == (
        "The laboratory needs faster computers."
    )


def test_rejects_too_long_before_detector():
    def should_not_run(_):
        raise AssertionError("Detector should not run")
    with pytest.raises(ValidationError, match="too long"):
        validate_feedback("a" * (MAX_CHARS + 1), should_not_run)


def test_accepts_length_boundary():
    text = ("Good lecture and laboratory. " * 100)[:MAX_CHARS].rstrip()
    assert validate_feedback(text, english) == text


@pytest.mark.parametrize("raw", ["Good", "123 456 789 101", "😂😂😂😂", "!!!!", "Great course"])
def test_rejects_insufficient_words(raw):
    with pytest.raises(ValidationError, match="at least"):
        validate_feedback(raw, english)


def test_rejects_control_character():
    with pytest.raises(ValidationError, match="control"):
        validate_feedback("The lab\x00 needs better computers.", english)


def test_unsupported_language():
    with pytest.raises(ValidationError, match="English"):
        validate_feedback("Die Lehrerin erklärt alles sehr gut.", lambda _: ("de", 0.99))


def test_low_language_confidence():
    with pytest.raises(ValidationError, match="English"):
        validate_feedback("Some words are more ambiguous.", lambda _: ("en", 0.42))


def test_detector_failure():
    def broken(_):
        raise RuntimeError("private diagnostic")
    with pytest.raises(ModelError, match="temporarily unavailable"):
        validate_feedback("The course is clearly explained.", broken)


def test_real_english_detection():
    raw = "The lecturer explains the lessons clearly and gives helpful examples."
    assert validate_feedback(raw) == raw


def test_real_german_rejection():
    with pytest.raises(ValidationError, match="English"):
        validate_feedback("Der Unterricht ist sehr interessant und die Lehrerin erklärt alles verständlich.")
